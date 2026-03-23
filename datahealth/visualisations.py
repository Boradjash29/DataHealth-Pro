import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# FIXED: Removed unused import plotly.express as px

# ── Light theme colours ─────────────────────────────────────────
COLORS = {
    "excellent": "#22c55e",
    "good":      "#84cc16",
    "fair":      "#f59e0b",
    "poor":      "#f97316",
    "critical":  "#ef4444",
    "primary":   "#2563eb",
    "bg":        "#ffffff",
    "text":      "#334155",
    "muted":     "#64748b",
    "grid":      "#e2e8f0",
}

PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Plus Jakarta Sans, sans-serif", color=COLORS["text"]),
    margin=dict(l=20, r=20, t=40, b=20),
    xaxis=dict(
        gridcolor=COLORS["grid"],
        linecolor=COLORS["grid"],
        tickfont=dict(color=COLORS["muted"]),
        title_font=dict(color=COLORS["text"])
    ),
    yaxis=dict(
        gridcolor=COLORS["grid"],
        linecolor=COLORS["grid"],
        tickfont=dict(color=COLORS["muted"]),
        title_font=dict(color=COLORS["text"])
    )
)


# FIXED: hex_to_rgba at module level — used for all fillcolor to avoid 8-digit hex error
def hex_to_rgba(hex_color: str, alpha: float = 0.15) -> str:
    hex_color = hex_color.lstrip("#")
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return f"rgba({r}, {g}, {b}, {alpha})"


def score_gauge(score: float, grade: str, grade_color: str) -> go.Figure:
    """Gauge chart — kept for compatibility."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number={"font": {"size": 52, "color": grade_color}},
        gauge={
            # FIXED: axis range is [0, 100] — not [-10, 10]
            "axis": {
                "range": [0, 100],
                "tickwidth": 1,
                "tickcolor": COLORS["grid"],
                "tickfont": {"size": 11, "color": COLORS["muted"]}
            },
            "bar": {"color": grade_color, "thickness": 0.25},
            "bgcolor": COLORS["bg"],
            "borderwidth": 0,
            "steps": [
                {"range": [0,  44],  "color": "rgba(239,68,68,0.1)"},
                {"range": [44, 59],  "color": "rgba(249,115,22,0.1)"},
                {"range": [59, 74],  "color": "rgba(245,158,11,0.1)"},
                {"range": [74, 89],  "color": "rgba(132,204,22,0.1)"},
                {"range": [89, 100], "color": "rgba(34,197,94,0.1)"},
            ],
            "threshold": {
                "line": {"color": grade_color, "width": 4},
                "thickness": 0.85,
                "value": score
            }
        },
        title={"text": f"Grade <b>{grade}</b>", "font": {"size": 18, "color": grade_color}}
    ))
    fig.update_layout(**PLOTLY_LAYOUT, height=280)
    return fig


def dimension_bar_chart(dimension_scores: dict) -> go.Figure:
    """Horizontal bar chart for 4 dimension scores."""
    dims   = list(dimension_scores.keys())
    scores = list(dimension_scores.values())
    colors = [_score_to_color(s) for s in scores]
    labels = [d.capitalize() for d in dims]

    fig = go.Figure(go.Bar(
        x=scores,
        y=labels,
        orientation="h",
        marker=dict(color=colors, line=dict(width=0)),
        text=[f"{s:.1f}" for s in scores],
        textposition="outside",
        textfont=dict(size=13, color=COLORS["text"]),
        hovertemplate="<b>%{y}</b><br>Score: %{x:.1f}/100<extra></extra>",
        width=0.55
    ))

    fig.add_vline(x=75, line_dash="dot", line_color=COLORS["muted"],
                  annotation_text="Target 75",
                  annotation_font_color=COLORS["muted"],
                  annotation_position="top right")

    # FIXED: x-axis range [0, 110] — clean fit for labels without odd 115
    fig.update_xaxes(range=[0, 110], showgrid=True, gridcolor=COLORS["grid"],
                     zeroline=False, tickfont=dict(color=COLORS["muted"]))
    fig.update_yaxes(showgrid=False, tickfont=dict(size=13, color=COLORS["text"]))
    fig.update_layout(**PLOTLY_LAYOUT, height=240,
                      title=dict(text="Dimension Scores",
                                 font=dict(size=14, color=COLORS["muted"])))
    return fig


def missing_values_heatmap(df: pd.DataFrame) -> go.Figure:
    """Bar chart of missing value % per column."""
    missing_pct       = (df.isnull().sum() / len(df) * 100).round(2)
    cols_with_missing = missing_pct[missing_pct > 0]

    if cols_with_missing.empty:
        fig = go.Figure()
        fig.add_annotation(text="✅ No missing values found!", x=0.5, y=0.5,
                           xref="paper", yref="paper", showarrow=False,
                           font=dict(size=18, color=COLORS["excellent"]))
        fig.update_layout(**PLOTLY_LAYOUT, height=200)
        return fig

    colors = [_pct_to_color(p) for p in cols_with_missing.values]

    fig = go.Figure(go.Bar(
        x=cols_with_missing.index.tolist(),
        y=cols_with_missing.values,
        marker=dict(color=colors, line=dict(width=0)),
        text=[f"{p:.1f}%" for p in cols_with_missing.values],
        textposition="outside",
        textfont=dict(size=11, color=COLORS["text"]),
        hovertemplate="<b>%{x}</b><br>Missing: %{y:.1f}%<extra></extra>",
    ))

    fig.add_hline(y=20, line_dash="dot", line_color=COLORS["poor"],
                  annotation_text="20% threshold",
                  annotation_font_color=COLORS["poor"])

    fig.update_xaxes(showgrid=False, tickfont=dict(size=11, color=COLORS["text"]),
                     tickangle=-35)
    fig.update_yaxes(showgrid=True, gridcolor=COLORS["grid"],
                     title="Missing %", tickfont=dict(color=COLORS["muted"]),
                     range=[0, min(105, cols_with_missing.max() * 1.25)])
    fig.update_layout(**PLOTLY_LAYOUT, height=320,
                      title=dict(text="Missing Values by Column",
                                 font=dict(size=14, color=COLORS["muted"])))
    return fig


def outlier_box_plots(df: pd.DataFrame, validity_details: list) -> go.Figure:
    """Box plots for numeric columns with outlier highlighting."""
    numeric_cols = df.select_dtypes(include=np.number).columns.tolist()

    if not numeric_cols:
        fig = go.Figure()
        fig.add_annotation(text="No numeric columns to display.", x=0.5, y=0.5,
                           xref="paper", yref="paper", showarrow=False,
                           font=dict(size=16, color=COLORS["muted"]))
        fig.update_layout(**PLOTLY_LAYOUT, height=200)
        return fig

    outlier_lookup = {d["column"]: d["outlier_count"] for d in validity_details}
    cols_to_show   = numeric_cols[:8]
    n              = len(cols_to_show)

    fig = make_subplots(
        rows=1, cols=n,
        shared_yaxes=False,
        subplot_titles=[
            f"{c}<br><sup>{outlier_lookup.get(c, 0)} outliers</sup>"
            for c in cols_to_show
        ]
    )

    for i, col in enumerate(cols_to_show, start=1):
        outlier_count = outlier_lookup.get(col, 0)
        box_color     = COLORS["poor"] if outlier_count > 0 else COLORS["excellent"]
        # FIXED: hex_to_rgba converts hex to rgba — Plotly no longer receives 8-digit hex
        fill_color    = hex_to_rgba(box_color, alpha=0.15)

        fig.add_trace(
            go.Box(
                y=df[col].dropna(),
                name=col,
                marker=dict(color=box_color, size=3, opacity=0.6),
                line=dict(color=box_color, width=1.5),
                fillcolor=fill_color,
                boxmean=True,
                hovertemplate=f"<b>{col}</b><br>%{{y}}<extra></extra>",
                showlegend=False
            ),
            row=1, col=i
        )

    fig.update_layout(
        **PLOTLY_LAYOUT, height=350,
        title=dict(text="Outlier Distribution (Box Plots)",
                   font=dict(size=14, color=COLORS["muted"]))
    )
    fig.update_annotations(font=dict(size=10, color=COLORS["muted"]))
    return fig


def consistency_issues_chart(consistency_details: list) -> go.Figure:
    """Bar chart of consistency issue types."""
    issues = [d for d in consistency_details if d["has_issue"]]

    if not issues:
        fig = go.Figure()
        fig.add_annotation(text="✅ No consistency issues found!", x=0.5, y=0.5,
                           xref="paper", yref="paper", showarrow=False,
                           font=dict(size=18, color=COLORS["excellent"]))
        fig.update_layout(**PLOTLY_LAYOUT, height=160)
        return fig

    issue_types: dict = {}
    for item in issues:
        t = item["issue_type"].replace("_", " ").title()
        issue_types[t] = issue_types.get(t, 0) + 1

    fig = go.Figure(go.Bar(
        x=list(issue_types.keys()),
        y=list(issue_types.values()),
        marker=dict(color=COLORS["fair"], line=dict(width=0)),
        text=list(issue_types.values()),
        textposition="outside",
        textfont=dict(color=COLORS["text"]),
        hovertemplate="<b>%{x}</b><br>Count: %{y}<extra></extra>",
    ))
    fig.update_xaxes(showgrid=False, tickfont=dict(color=COLORS["text"]))
    fig.update_yaxes(showgrid=True, gridcolor=COLORS["grid"],
                     tickfont=dict(color=COLORS["muted"]))
    fig.update_layout(**PLOTLY_LAYOUT, height=260,
                      title=dict(text="Consistency Issues by Type",
                                 font=dict(size=14, color=COLORS["muted"])))
    return fig


def correlation_heatmap(df: pd.DataFrame) -> go.Figure:
    """Heatmap showing correlation between numeric columns."""
    num_df = df.select_dtypes(include=[np.number])
    if num_df.shape[1] < 2:
        fig = go.Figure()
        fig.add_annotation(text="At least 2 numeric columns required for correlation.", x=0.5, y=0.5, showarrow=False)
        fig.update_layout(**PLOTLY_LAYOUT, height=200)
        return fig
    
    corr = num_df.corr().round(2)
    fig = go.Figure(data=go.Heatmap(
        z=corr.values,
        x=corr.columns,
        y=corr.index,
        colorscale='RdBu',
        zmin=-1, zmax=1,
        text=corr.values,
        texttemplate="%{text}",
        hoverongaps=False,
    ))
    fig.update_layout(**PLOTLY_LAYOUT, height=450, title="Feature Correlation Heatmap")
    return fig


# ── Helpers ────────────────────────────────────────────────────

def _score_to_color(score: float) -> str:
    if score >= 90: return COLORS["excellent"]
    if score >= 75: return COLORS["good"]
    if score >= 60: return COLORS["fair"]
    if score >= 45: return COLORS["poor"]
    return COLORS["critical"]


def _pct_to_color(pct: float) -> str:
    if pct == 0:   return COLORS["excellent"]
    if pct <= 5:   return COLORS["good"]
    if pct <= 20:  return COLORS["fair"]
    if pct <= 50:  return COLORS["poor"]
    return COLORS["critical"]