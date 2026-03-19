import pandas as pd


def check_completeness(df: pd.DataFrame) -> dict:
    """
    Checks for missing values across all columns.
    Returns a score (0-100) and detailed per-column results.
    """
    total_cells = df.shape[0] * df.shape[1]
    missing_cells = df.isnull().sum().sum()

    if total_cells == 0:
        return {"score": 100, "details": [], "summary": {}}

    completeness_ratio = 1 - (missing_cells / total_cells)
    score = round(completeness_ratio * 100, 2)

    # Per-column breakdown
    details = []
    for col in df.columns:
        missing_count = df[col].isnull().sum()
        missing_pct = round((missing_count / len(df)) * 100, 2)
        details.append({
            "column": col,
            "missing_count": int(missing_count),
            "missing_pct": missing_pct,
            "severity": _get_severity(missing_pct),
            "suggestion": _get_suggestion(col, missing_pct, df[col])
        })

    # Sort by worst first
    details.sort(key=lambda x: x["missing_pct"], reverse=True)

    summary = {
        "total_cells": int(total_cells),
        "missing_cells": int(missing_cells),
        "missing_pct": round((missing_cells / total_cells) * 100, 2),
        "columns_with_missing": sum(1 for d in details if d["missing_count"] > 0)
    }

    return {"score": score, "details": details, "summary": summary}


def _get_severity(missing_pct: float) -> str:
    if missing_pct == 0:
        return "none"
    elif missing_pct <= 5:
        return "low"
    elif missing_pct <= 20:
        return "medium"
    elif missing_pct <= 50:
        return "high"
    else:
        return "critical"


def _get_suggestion(col: str, missing_pct: float, series: pd.Series) -> str:
    if missing_pct == 0:
        return "No action needed."
    elif missing_pct > 70:
        return f"Column '{col}' has {missing_pct}% missing — consider dropping this column entirely."
    elif pd.api.types.is_numeric_dtype(series):
        return f"Column '{col}' has {missing_pct}% missing values. Consider imputing with median: df['{col}'].fillna(df['{col}'].median())"
    else:
        return f"Column '{col}' has {missing_pct}% missing values. Consider imputing with mode: df['{col}'].fillna(df['{col}'].mode()[0])"