import pandas as pd
import re


def check_consistency(df: pd.DataFrame) -> dict:
    """
    Checks for data type consistency, mixed-type columns,
    and common format issues (dates stored as strings, etc.)
    Returns a score (0-100) and detailed per-column results.
    """
    if df.empty:
        return {"score": 100, "details": [], "summary": {}}

    details = []
    issues_found = 0

    for col in df.columns:
        col_result = _analyse_column(df[col], col)
        details.append(col_result)
        if col_result["has_issue"]:
            issues_found += 1

    total_cols = len(df.columns)
    clean_cols = total_cols - issues_found
    score = round((clean_cols / total_cols) * 100, 2) if total_cols > 0 else 100

    summary = {
        "total_columns": total_cols,
        "columns_with_issues": issues_found,
        "clean_columns": clean_cols,
    }

    return {"score": score, "details": details, "summary": summary}


def _analyse_column(series: pd.Series, col_name: str) -> dict:
    result = {
        "column": col_name,
        "detected_type": str(series.dtype),
        "has_issue": False,
        "issue_type": None,
        "issue_detail": None,
        "suggestion": None
    }

    non_null = series.dropna()
    if len(non_null) == 0:
        return result

    # Check: numeric stored as object (mixed types)
    if series.dtype == object:
        numeric_count = pd.to_numeric(non_null, errors='coerce').notna().sum()
        numeric_pct = numeric_count / len(non_null)

        if 0.1 < numeric_pct < 0.9:
            result["has_issue"] = True
            result["issue_type"] = "mixed_types"
            result["issue_detail"] = f"{round(numeric_pct*100)}% of values look numeric but column is stored as text"
            result["suggestion"] = f"Column '{col_name}' has mixed types. Clean non-numeric values then run: df['{col_name}'] = pd.to_numeric(df['{col_name}'], errors='coerce')"
            return result

        if numeric_pct > 0.9:
            result["has_issue"] = True
            result["issue_type"] = "numeric_as_string"
            result["issue_detail"] = "Numeric data stored as string/object type"
            result["suggestion"] = f"Column '{col_name}' should be numeric. Run: df['{col_name}'] = pd.to_numeric(df['{col_name}'], errors='coerce')"
            return result

        # Check: date stored as string
        date_count = pd.to_datetime(non_null, errors='coerce', infer_datetime_format=True).notna().sum()
        date_pct = date_count / len(non_null)
        if date_pct > 0.85:
            result["has_issue"] = True
            result["issue_type"] = "date_as_string"
            result["issue_detail"] = "Date/time data stored as string type"
            result["suggestion"] = f"Column '{col_name}' looks like dates. Run: df['{col_name}'] = pd.to_datetime(df['{col_name}'], errors='coerce')"
            return result

        # Check: whitespace / extra spaces in strings
        has_leading_trailing = non_null.astype(str).apply(lambda x: x != x.strip()).any()
        if has_leading_trailing:
            result["has_issue"] = True
            result["issue_type"] = "whitespace"
            result["issue_detail"] = "Some values have leading/trailing whitespace"
            result["suggestion"] = f"Column '{col_name}' has whitespace issues. Run: df['{col_name}'] = df['{col_name}'].str.strip()"
            return result

        # Check: inconsistent capitalisation
        if series.dtype == object:
            lower_count = non_null.astype(str).apply(lambda x: x == x.lower()).sum()
            upper_count = non_null.astype(str).apply(lambda x: x == x.upper()).sum()
            title_count = non_null.astype(str).apply(lambda x: x == x.title()).sum()
            n = len(non_null)
            dominant = max(lower_count, upper_count, title_count)
            if dominant < n * 0.85 and n > 5:
                result["has_issue"] = True
                result["issue_type"] = "inconsistent_case"
                result["issue_detail"] = "Mixed capitalisation detected (e.g. 'India', 'india', 'INDIA')"
                result["suggestion"] = f"Column '{col_name}' has mixed case. Standardise: df['{col_name}'] = df['{col_name}'].str.lower()"

    return result