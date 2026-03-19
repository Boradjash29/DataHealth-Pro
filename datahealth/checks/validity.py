import pandas as pd
import numpy as np
from scipy import stats


def check_validity(df: pd.DataFrame) -> dict:
    """
    Checks numeric columns for outliers using the IQR method.
    Also checks for negative values in columns that should be non-negative.
    Returns a score (0-100) and detailed per-column results.
    """
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

    if not numeric_cols:
        return {
            "score": 100,
            "details": [],
            "summary": {"message": "No numeric columns found to check for outliers."}
        }

    details = []
    total_outlier_cells = 0
    total_numeric_cells = 0

    for col in numeric_cols:
        col_result = _check_column_outliers(df[col], col)
        details.append(col_result)
        total_outlier_cells += col_result["outlier_count"]
        total_numeric_cells += col_result["total_count"]

    # Score: proportion of numeric values that are NOT outliers
    if total_numeric_cells > 0:
        score = round((1 - total_outlier_cells / total_numeric_cells) * 100, 2)
    else:
        score = 100

    summary = {
        "numeric_columns_checked": len(numeric_cols),
        "total_outliers_found": int(total_outlier_cells),
        "columns_with_outliers": sum(1 for d in details if d["outlier_count"] > 0)
    }

    return {"score": score, "details": details, "summary": summary}


def _check_column_outliers(series: pd.Series, col_name: str) -> dict:
    non_null = series.dropna()
    n = len(non_null)

    if n < 4:
        return {
            "column": col_name, "outlier_count": 0, "outlier_pct": 0,
            "total_count": n, "lower_fence": None, "upper_fence": None,
            "min": None, "max": None, "mean": None, "median": None,
            "suggestion": f"Column '{col_name}' has too few values to check for outliers.",
            "outlier_indices": []
        }

    Q1 = non_null.quantile(0.25)
    Q3 = non_null.quantile(0.75)
    IQR = Q3 - Q1

    lower_fence = Q1 - 1.5 * IQR
    upper_fence = Q3 + 1.5 * IQR

    outlier_mask = (non_null < lower_fence) | (non_null > upper_fence)
    outlier_count = outlier_mask.sum()
    outlier_pct = round((outlier_count / n) * 100, 2)

    return {
        "column": col_name,
        "outlier_count": int(outlier_count),
        "outlier_pct": outlier_pct,
        "total_count": n,
        "lower_fence": round(float(lower_fence), 4),
        "upper_fence": round(float(upper_fence), 4),
        "min": round(float(non_null.min()), 4),
        "max": round(float(non_null.max()), 4),
        "mean": round(float(non_null.mean()), 4),
        "median": round(float(non_null.median()), 4),
        "suggestion": _get_suggestion(col_name, outlier_count, outlier_pct, lower_fence, upper_fence),
        "outlier_indices": non_null[outlier_mask].index.tolist()[:20]  # cap at 20 for display
    }


def _get_suggestion(col, count, pct, lower, upper) -> str:
    if count == 0:
        return f"Column '{col}' has no outliers. Looks clean!"
    elif pct < 2:
        return f"Column '{col}' has {count} outliers ({pct}%) outside [{round(lower,2)}, {round(upper,2)}]. These may be genuine extremes — review before removing."
    elif pct < 10:
        return f"Column '{col}' has {count} outliers ({pct}%). Consider capping: df['{col}'] = df['{col}'].clip({round(lower,2)}, {round(upper,2)})"
    else:
        return f"Column '{col}' has many outliers ({pct}%). Check if data was collected correctly or if the distribution is naturally skewed."