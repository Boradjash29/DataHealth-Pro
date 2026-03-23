import pandas as pd
from checks.completeness import check_completeness
from checks.uniqueness import check_uniqueness
from checks.consistency import check_consistency
from checks.validity import check_validity

# Default weights – used if user does not provide custom weights
DEFAULT_WEIGHTS = {
    "completeness": 0.30,
    "uniqueness":   0.25,
    "consistency":  0.25,
    "validity":     0.20
}

def calculate_health_score(df: pd.DataFrame, weights: dict = None) -> dict:
    """
    Master scoring function.
    If weights is None, uses DEFAULT_WEIGHTS.
    Weights are automatically normalised to sum to 1.0.
    """
    if weights is None:
        weights = DEFAULT_WEIGHTS.copy()
    else:
        # Ensure all dimensions are present
        for dim in DEFAULT_WEIGHTS:
            if dim not in weights:
                weights[dim] = DEFAULT_WEIGHTS[dim]
        # Normalise to sum 1.0
        total = sum(weights.values())
        if total != 1.0:
            weights = {k: v/total for k, v in weights.items()}

    results = {
        "completeness": check_completeness(df),
        "uniqueness":   check_uniqueness(df),
        "consistency":  check_consistency(df),
        "validity":     check_validity(df),
    }

    # Weighted composite score
    composite = sum(
        results[dim]["score"] * weights[dim]
        for dim in weights
    )
    composite = round(composite, 1)

    grade, grade_color, grade_label = _get_grade(composite)

    return {
        "composite_score": composite,
        "grade": grade,
        "grade_color": grade_color,
        "grade_label": grade_label,
        "weights": weights,
        "dimension_scores": {
            dim: round(results[dim]["score"], 1) for dim in results
        },
        "details": results,
        "dataset_info": {
            "rows": df.shape[0],
            "columns": df.shape[1],
            "column_names": df.columns.tolist(),
            "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()}
        }
    }


def _get_grade(score: float):
    if score >= 90:
        return "A", "#22c55e", "Excellent"
    elif score >= 75:
        return "B", "#84cc16", "Good"
    elif score >= 60:
        return "C", "#f59e0b", "Fair — Needs Attention"
    elif score >= 45:
        return "D", "#f97316", "Poor"
    else:
        return "F", "#ef4444", "Critical Issues Found"


def get_all_suggestions(score_result: dict) -> list:
    """
    Collects all fix suggestions across all dimensions, sorted by severity.
    """
    suggestions = []

    # Completeness suggestions
    for item in score_result["details"]["completeness"]["details"]:
        if item["missing_count"] > 0:
            suggestions.append({
                "dimension": "Completeness",
                "column": item["column"],
                "severity": item["severity"],
                "message": item["suggestion"]
            })

    # Uniqueness suggestion
    summary = score_result["details"]["uniqueness"]["summary"]
    if summary.get("duplicate_rows", 0) > 0:
        suggestions.append({
            "dimension": "Uniqueness",
            "column": "Entire Dataset",
            "severity": "high" if summary["duplicate_pct"] > 5 else "medium",
            "message": summary["suggestion"]
        })

    # Consistency suggestions
    for item in score_result["details"]["consistency"]["details"]:
        if item["has_issue"]:
            suggestions.append({
                "dimension": "Consistency",
                "column": item["column"],
                "severity": "medium",
                "message": item["suggestion"]
            })

    # Validity (outlier) suggestions
    for item in score_result["details"]["validity"]["details"]:
        if item["outlier_count"] > 0:
            suggestions.append({
                "dimension": "Validity",
                "column": item["column"],
                "severity": "high" if item["outlier_pct"] > 10 else "low",
                "message": item["suggestion"]
            })

    # Sort: critical → high → medium → low
    order = {"critical": 0, "high": 1, "medium": 2, "low": 3, "none": 4}
    suggestions.sort(key=lambda x: order.get(x["severity"], 5))

    return suggestions


def apply_fixes(df: pd.DataFrame, score_result: dict) -> pd.DataFrame:
    """
    Applies recommended fixes to the dataframe automatically.
    """
    clean_df = df.copy()

    # 1. Handle Completeness (Missing Values)
    comp = score_result["details"]["completeness"]
    for item in comp["details"]:
        col = item["column"]
        if item["missing_count"] > 0:
            if item["missing_pct"] > 70:
                clean_df.drop(columns=[col], inplace=True)
                continue
            if pd.api.types.is_numeric_dtype(clean_df[col]):
                clean_df[col] = clean_df[col].fillna(clean_df[col].median())
            else:
                mode_val = clean_df[col].mode()
                if not mode_val.empty:
                    clean_df[col] = clean_df[col].fillna(mode_val[0])

    # 2. Handle Consistency
    cons = score_result["details"]["consistency"]
    for item in cons["details"]:
        col = item["column"]
        if col not in clean_df.columns:
            continue
        if item["issue_type"] == "whitespace":
            clean_df[col] = clean_df[col].astype(str).str.strip()
        elif item["issue_type"] == "numeric_as_string":
            clean_df[col] = pd.to_numeric(clean_df[col], errors='coerce')
        elif item["issue_type"] == "date_as_string":
            clean_df[col] = pd.to_datetime(clean_df[col], errors='coerce', format='mixed')
        elif item["issue_type"] == "inconsistent_case":
            clean_df[col] = clean_df[col].astype(str).str.lower()

    # 3. Handle Validity (Outliers) - Optional: Capping
    val = score_result["details"]["validity"]
    for item in val["details"]:
        col = item["column"]
        if col in clean_df.columns and item["outlier_count"] > 0 and item["outlier_pct"] < 10:
            low = item["lower_fence"]
            high = item["upper_fence"]
            clean_df[col] = clean_df[col].clip(low, high)

    # 4. Handle Uniqueness
    if score_result["details"]["uniqueness"]["summary"]["duplicate_rows"] > 0:
        clean_df = clean_df.drop_duplicates()

    return clean_df