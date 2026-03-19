import pandas as pd


def check_uniqueness(df: pd.DataFrame) -> dict:
    """
    Checks for duplicate rows and near-duplicate patterns.
    Returns a score (0-100) and detailed results.
    """
    total_rows = len(df)
    if total_rows == 0:
        return {"score": 100, "details": [], "summary": {}}

    # Full duplicate rows
    duplicate_mask = df.duplicated(keep=False)
    duplicate_count = df.duplicated().sum()  # count of rows to remove (keep first)
    duplicate_pct = round((duplicate_count / total_rows) * 100, 2)

    score = round((1 - duplicate_count / total_rows) * 100, 2)

    # Per-column uniqueness
    details = []
    for col in df.columns:
        unique_count = df[col].nunique()
        unique_pct = round((unique_count / total_rows) * 100, 2)
        details.append({
            "column": col,
            "unique_count": int(unique_count),
            "unique_pct": unique_pct,
            "total_count": total_rows,
            "is_likely_id": unique_pct > 95
        })

    summary = {
        "total_rows": int(total_rows),
        "duplicate_rows": int(duplicate_count),
        "duplicate_pct": duplicate_pct,
        "unique_rows": int(total_rows - duplicate_count),
        "suggestion": _get_suggestion(duplicate_count, duplicate_pct)
    }

    return {"score": score, "details": details, "summary": summary}


def _get_suggestion(duplicate_count: int, duplicate_pct: float) -> str:
    if duplicate_count == 0:
        return "No duplicate rows found. No action needed."
    elif duplicate_pct < 1:
        return f"{duplicate_count} duplicate rows found (<1%). Run: df.drop_duplicates(inplace=True)"
    elif duplicate_pct < 10:
        return f"{duplicate_count} duplicate rows ({duplicate_pct}%). Run: df = df.drop_duplicates().reset_index(drop=True)"
    else:
        return f"WARNING: {duplicate_count} duplicate rows ({duplicate_pct}%). This is significant — investigate why duplicates exist before dropping them."