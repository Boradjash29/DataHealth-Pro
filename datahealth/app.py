import streamlit as st
import pandas as pd

# ── Page config (MUST be first Streamlit call) ─────────────────
st.set_page_config(
    page_title="DataHealth Pro",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── Custom CSS (modern SaaS light theme) ──────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

/* FIXED: Hide Streamlit default dark top navbar */
#MainMenu {visibility: hidden;}
header[data-testid="stHeader"] {background: transparent; height: 0; min-height: 0;}
footer {visibility: hidden;}
[data-testid="stToolbar"] {display: none !important;}
[data-testid="stDecoration"] {display: none !important;}

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
}

/* FIXED: Full light background */
.stApp {
    background: #f8fafc !important;
    color: #334155;
}
[data-testid="stAppViewContainer"] {
    background: #f8fafc !important;
}
[data-testid="stMain"] {
    background: #f8fafc !important;
}
section[data-testid="stSidebar"] {
    background: #ffffff !important;
    border-right: 1px solid #e2e8f0;
}

h1, h2, h3, h4, h5, h6 {
    color: #0f172a;
    font-weight: 600;
}

/* Cards */
.metric-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.06);
    padding: 1.2rem 1rem;
    text-align: center;
}
.metric-label {
    color: #64748b;
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 0.5rem;
}
.metric-value {
    font-size: 1.8rem;
    font-weight: 700;
    line-height: 1.2;
}

/* Score card */
.score-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.06);
    padding: 2rem 1.5rem;
    text-align: center;
}

/* Header */
.dh-header {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 1.2rem 0 1.5rem 0;
    border-bottom: 1px solid #e2e8f0;
    margin-bottom: 2rem;
}
.dh-title {
    font-size: 1.8rem;
    font-weight: 700;
    color: #0f172a;
    letter-spacing: -0.02em;
}
.dh-subtitle {
    color: #64748b;
    font-size: 0.9rem;
    margin-left: auto;
}

/* Suggestion cards */
.suggestion-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 1rem;
    margin-bottom: 0.75rem;
    border-left-width: 4px;
    border-left-style: solid;
    display: flex;
    align-items: flex-start;
    gap: 0.75rem;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
}
.suggestion-icon { font-size: 1.1rem; min-width: 1.5rem; }
.suggestion-content { flex: 1; }
.suggestion-header {
    display: flex;
    gap: 0.4rem;
    align-items: center;
    margin-bottom: 0.3rem;
    flex-wrap: wrap;
}
.suggestion-dim {
    color: #64748b;
    font-size: 0.68rem;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    background: #f1f5f9;
    padding: 2px 6px;
    border-radius: 4px;
}
.suggestion-col {
    color: #2563eb;
    font-size: 0.78rem;
    font-family: 'JetBrains Mono', monospace;
    background: #eff6ff;
    padding: 2px 6px;
    border-radius: 4px;
}
.suggestion-sev {
    color: #94a3b8;
    font-size: 0.68rem;
    text-transform: uppercase;
}
.suggestion-msg {
    color: #334155;
    font-size: 0.82rem;
    font-family: 'JetBrains Mono', monospace;
    line-height: 1.5;
    background: #f8fafc;
    padding: 0.5rem 0.75rem;
    border-radius: 6px;
    margin-top: 0.3rem;
    border: 1px solid #e2e8f0;
}

/* Severity border colors */
.sug-critical { border-left-color: #ef4444 !important; }
.sug-high     { border-left-color: #f97316 !important; }
.sug-medium   { border-left-color: #f59e0b !important; }
.sug-low      { border-left-color: #84cc16 !important; }
.sug-none     { border-left-color: #94a3b8 !important; }

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: transparent !important;
    border-bottom: 2px solid #e2e8f0;
    gap: 2rem;
    padding: 0;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    color: #64748b;
    font-size: 0.9rem;
    font-weight: 500;
    padding: 0.6rem 0;
    border-radius: 0;
    border: none !important;
}
.stTabs [aria-selected="true"] {
    color: #2563eb !important;
    background: transparent !important;
    box-shadow: inset 0 -2px 0 #2563eb !important;
    font-weight: 600;
}

/* FIXED: Upload zone - light with dashed border */
[data-testid="stFileUploader"] {
    background: #ffffff !important;
    border: 2px dashed #cbd5e1 !important;
    border-radius: 12px !important;
    padding: 1rem !important;
}
[data-testid="stFileUploaderDropzone"] {
    background: transparent !important;
    border: none !important;
}

/* FIXED: Upload zone text — force dark color so visible on white bg */
[data-testid="stFileUploaderDropzone"] p,
[data-testid="stFileUploaderDropzone"] span,
[data-testid="stFileUploaderDropzone"] small,
[data-testid="stFileUploaderDropzone"] div {
    color: #475569 !important;
}
[data-testid="stFileUploaderDropzoneInstructions"],
[data-testid="stFileUploaderDropzoneInstructions"] * {
    color: #64748b !important;
}
/* FIXED: Uploaded filename text */
[data-testid="stFileUploader"] span,
[data-testid="stFileUploader"] p,
[data-testid="stFileUploader"] small,
[data-testid="stFileUploader"] li {
    color: #334155 !important;
}

/* FIXED: Browse files button - blue instead of black */
[data-testid="stFileUploaderDropzone"] button,
[data-testid="stFileUploaderDropzoneInput"] + div button {
    background-color: #2563eb !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
}
[data-testid="stFileUploaderDropzone"] button:hover {
    background-color: #1d4ed8 !important;
}

/* Expanders */
[data-testid="stExpander"] {
    background: #ffffff !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 12px !important;
    margin-bottom: 0.75rem !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04) !important;
}

/* Download button */
[data-testid="stDownloadButton"] button {
    background: #2563eb !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}
[data-testid="stDownloadButton"] button:hover {
    background: #1d4ed8 !important;
}

/* Divider */
hr { border-color: #e2e8f0; margin: 1.5rem 0; }

/* General text */
p, li, label { color: #334155; }

/* FIXED: Force all upload zone text to be visible dark color */
[data-testid="stFileUploader"] * {
    color: #334155 !important;
}
[data-testid="stFileUploaderDropzone"] * {
    color: #475569 !important;
}
[data-testid="stFileUploaderDropzoneInstructions"] * {
    color: #475569 !important;
}
[data-testid="stFileUploaderDropzoneInstructions"] span {
    color: #475569 !important;
    opacity: 1 !important;
}
[data-testid="stFileUploaderDropzoneInstructions"] small {
    color: #64748b !important;
    opacity: 1 !important;
}
/* Override any inherited white or transparent text */
.stFileUploader label,
.stFileUploader span,
.stFileUploader p,
.stFileUploader small,
.stFileUploader div {
    color: #475569 !important;
    opacity: 1 !important;
}
</style>
""", unsafe_allow_html=True)

# ── Imports ────────────────────────────────────────────────────
from scorer import calculate_health_score, get_all_suggestions, apply_fixes
from report_generator import generate_pdf_report
import visualisations as viz

# FIXED: get_score_color defined once at top level — not inside loop
def get_score_color(s: float) -> str:
    if s >= 90: return "#22c55e"
    if s >= 75: return "#84cc16"
    if s >= 60: return "#f59e0b"
    if s >= 45: return "#f97316"
    return "#ef4444"


# ══════════════════════════════════════════════════════════════
#  HEADER
# ══════════════════════════════════════════════════════════════
st.markdown("""
<div class="dh-header">
    <span style="font-size:2rem;">🩺</span>
    <span class="dh-title">DataHealth Pro</span>
    <span class="dh-subtitle">SaaS data quality dashboard</span>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
#  FILE UPLOAD
# ══════════════════════════════════════════════════════════════
col_upload, col_info = st.columns([2, 1])

with col_upload:
    uploaded_file = st.file_uploader(
        "Drop your CSV or Excel file here",
        type=["csv", "xlsx"],
        help="Supports CSV and Excel files up to 50MB"
    )

with col_info:
    st.markdown("""
    <div class="metric-card" style="border-top:4px solid #2563eb; text-align:left; padding:1.2rem;">
        <div class="metric-label">How It Works</div>
        <div style="color:#334155; font-size:0.85rem; margin-top:0.6rem; line-height:1.9;">
            📂 <b>Upload</b> your file<br>
            🔍 <b>Analyse</b> 4 quality dimensions<br>
            📊 <b>Get</b> a 0–100 health score<br>
            🛠 <b>Fix</b> issues with suggestions
        </div>
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
#  WEIGHT CONFIGURATION
# ══════════════════════════════════════════════════════════════
with st.expander("⚖️ Adjust dimension weights (optional)", expanded=False):
    st.markdown("Customise how much each dimension contributes to the overall score.")
    col1, col2, col3, col4 = st.columns(4)
    w_comp = col1.slider("Completeness", 0.0, 1.0, 0.30, 0.05)
    w_uniq = col2.slider("Uniqueness",   0.0, 1.0, 0.25, 0.05)
    w_cons = col3.slider("Consistency",  0.0, 1.0, 0.25, 0.05)
    w_val  = col4.slider("Validity",     0.0, 1.0, 0.20, 0.05)
    user_weights = {
        "completeness": w_comp,
        "uniqueness":   w_uniq,
        "consistency":  w_cons,
        "validity":     w_val
    }


# ══════════════════════════════════════════════════════════════
#  MAIN ANALYSIS
# ══════════════════════════════════════════════════════════════
if uploaded_file is not None:
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        elif uploaded_file.name.endswith('.xlsx'):
            xl = pd.ExcelFile(uploaded_file)
            sheet_names = xl.sheet_names
            selected_sheet = st.selectbox("Select sheet", sheet_names) if len(sheet_names) > 1 else sheet_names[0]
            df = pd.read_excel(uploaded_file, sheet_name=selected_sheet)
        else:
            st.error("Unsupported file type.")
            st.stop()
    except Exception as e:
        st.error(f"❌ Could not read file: {e}")
        st.stop()

    # ── NEW: Data Sampling for large files ─────────────────────
    if df.shape[0] > 100000:
        st.warning(f"⚠️ Large dataset detected ({df.shape[0]:,} rows). Sampling 100,000 rows for analysis performance.")
        df_full = df.copy()
        df = df.sample(100000, random_state=42)
    else:
        df_full = df

    st.divider()

    # ── Dataset Preview ────────────────────────────────────────
    with st.expander("📋 Dataset Preview", expanded=False):
        c1, c2, c3, c4 = st.columns(4)
        c1.markdown(f'<div class="metric-card" style="border-top:4px solid #2563eb"><div class="metric-label">Rows</div><div class="metric-value" style="color:#0f172a">{df.shape[0]:,}</div></div>', unsafe_allow_html=True)
        c2.markdown(f'<div class="metric-card" style="border-top:4px solid #2563eb"><div class="metric-label">Columns</div><div class="metric-value" style="color:#0f172a">{df.shape[1]}</div></div>', unsafe_allow_html=True)
        c3.markdown(f'<div class="metric-card" style="border-top:4px solid #2563eb"><div class="metric-label">File Size</div><div class="metric-value" style="color:#0f172a">{uploaded_file.size / 1024:.1f} KB</div></div>', unsafe_allow_html=True)
        c4.markdown(f'<div class="metric-card" style="border-top:4px solid #2563eb"><div class="metric-label">Memory</div><div class="metric-value" style="color:#0f172a">{df.memory_usage(deep=True).sum() / 1024:.1f} KB</div></div>', unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        st.dataframe(df.head(10), use_container_width=True)

    # ── Run Scoring ────────────────────────────────────────────
    with st.spinner("🔍 Analysing your dataset..."):
        result      = calculate_health_score(df, weights=user_weights)
        suggestions = get_all_suggestions(result)

    # ══════════════════════════════════════════════════════════
    #  SCORE SUMMARY
    # ══════════════════════════════════════════════════════════
    st.markdown("## 📊 Health Score Report")

    score_col, dims_col = st.columns([1, 2], gap="large")

    with score_col:
        grade_color = result["grade_color"]
        st.markdown(f"""
        <div class="score-card">
            <div style="color:#64748b; font-size:0.75rem; text-transform:uppercase;
                        letter-spacing:1px; margin-bottom:1rem;">Overall Health Score</div>
            <div style="display:flex; align-items:baseline; justify-content:center; gap:0.75rem;">
                <span style="font-size:5rem; font-weight:700; line-height:1; color:#0f172a;">
                    {result['composite_score']}
                </span>
                <span style="font-size:2rem; font-weight:600; color:{grade_color};">
                    {result['grade']}
                </span>
            </div>
            <div style="color:#64748b; font-size:1rem; margin-top:0.6rem;">
                {result['grade_label']}
            </div>
            <div style="margin-top:1.5rem; background:#f8fafc; border-radius:8px;
                        padding:0.75rem; border:1px solid #e2e8f0;">
                <div style="font-size:0.72rem; color:#94a3b8; margin-bottom:0.4rem; text-transform:uppercase; letter-spacing:0.5px;">Grade Scale</div>
                <div style="display:flex; justify-content:space-between; font-size:0.78rem; font-weight:600;">
                    <span style="color:#ef4444;">F &lt;45</span>
                    <span style="color:#f97316;">D 45</span>
                    <span style="color:#f59e0b;">C 60</span>
                    <span style="color:#84cc16;">B 75</span>
                    <span style="color:#22c55e;">A 90+</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with dims_col:
        fig_bar = viz.dimension_bar_chart(result["dimension_scores"])
        st.plotly_chart(fig_bar, use_container_width=True, config={"displayModeBar": False})

        # FIXED: using top-level get_score_color — no lambda redefined in loop
        dim_cols   = st.columns(4)
        dim_labels = {
            "completeness": ("🔵", "Complete"),
            "uniqueness":   ("🟣", "Unique"),
            "consistency":  ("🟠", "Consistent"),
            "validity":     ("🟢", "Valid"),
        }
        for i, (dim, (icon, label)) in enumerate(dim_labels.items()):
            score_val = result["dimension_scores"][dim]
            color     = get_score_color(score_val)
            dim_cols[i].markdown(f"""
            <div class="metric-card" style="border-top:4px solid {color};">
                <div class="metric-label">{icon} {label}</div>
                <div class="metric-value" style="color:{color};">{score_val}</div>
            </div>
            """, unsafe_allow_html=True)

    st.divider()

    # ══════════════════════════════════════════════════════════
    #  DETAILED TABS
    # ══════════════════════════════════════════════════════════
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "🔵 Completeness", "🟣 Uniqueness", "🟠 Consistency", "🟢 Validity", "🛠 Fix Suggestions", "📈 Analytics"
    ])

    with tab1:
        comp = result["details"]["completeness"]
        st.markdown(f"### Score: **{comp['score']:.1f} / 100**")
        st.markdown(f"*{comp['summary']['missing_cells']:,} missing cells across {comp['summary']['columns_with_missing']} columns*")
        fig_missing = viz.missing_values_heatmap(df)
        st.plotly_chart(fig_missing, use_container_width=True, config={"displayModeBar": False})
        comp_df = pd.DataFrame([
            {"Column": d["column"], "Missing Count": d["missing_count"],
             "Missing %": f"{d['missing_pct']}%", "Severity": d["severity"].capitalize()}
            for d in comp["details"] if d["missing_count"] > 0
        ])
        if not comp_df.empty:
            st.dataframe(comp_df, use_container_width=True, hide_index=True)
        else:
            st.success("✅ No missing values found!")

    with tab2:
        uniq    = result["details"]["uniqueness"]
        summary = uniq["summary"]
        st.markdown(f"### Score: **{uniq['score']:.1f} / 100**")
        st.markdown(f"*{summary.get('duplicate_rows',0):,} duplicate rows out of {summary.get('total_rows',0):,} total*")
        c1, c2, c3 = st.columns(3)
        c1.markdown(f'<div class="metric-card" style="border-top:4px solid #2563eb"><div class="metric-label">Total Rows</div><div class="metric-value" style="color:#0f172a">{summary.get("total_rows",0):,}</div></div>', unsafe_allow_html=True)
        c2.markdown(f'<div class="metric-card" style="border-top:4px solid #f97316"><div class="metric-label">Duplicate Rows</div><div class="metric-value" style="color:#f97316">{summary.get("duplicate_rows",0):,}</div></div>', unsafe_allow_html=True)
        c3.markdown(f'<div class="metric-card" style="border-top:4px solid #22c55e"><div class="metric-label">Unique Rows</div><div class="metric-value" style="color:#22c55e">{summary.get("unique_rows",0):,}</div></div>', unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        if summary.get("duplicate_rows", 0) > 0:
            st.warning(f"⚠️ {summary['suggestion']}")
        else:
            st.success("✅ No duplicate rows found!")
        st.markdown("#### Column Uniqueness")
        uniq_df = pd.DataFrame([
            {"Column": d["column"], "Unique Values": d["unique_count"],
             "Uniqueness %": f"{d['unique_pct']}%",
             "Likely ID Column": "✅ Yes" if d["is_likely_id"] else "No"}
            for d in uniq["details"]
        ])
        st.dataframe(uniq_df, use_container_width=True, hide_index=True)

    with tab3:
        cons = result["details"]["consistency"]
        st.markdown(f"### Score: **{cons['score']:.1f} / 100**")
        st.markdown(f"*{cons['summary']['columns_with_issues']} columns with type/format issues*")
        fig_cons = viz.consistency_issues_chart(cons["details"])
        st.plotly_chart(fig_cons, use_container_width=True, config={"displayModeBar": False})
        issues_df = pd.DataFrame([
            {"Column": d["column"], "Detected Type": d["detected_type"],
             "Issue": d["issue_type"].replace("_", " ").title() if d["issue_type"] else "—",
             "Detail": d["issue_detail"] or "Clean"}
            for d in cons["details"]
        ])
        st.dataframe(issues_df, use_container_width=True, hide_index=True)

    with tab4:
        val = result["details"]["validity"]
        st.markdown(f"### Score: **{val['score']:.1f} / 100**")
        st.markdown(f"*{val['summary'].get('total_outliers_found', 0)} outliers across {val['summary'].get('numeric_columns_checked', 0)} numeric columns*")
        fig_box = viz.outlier_box_plots(df, val["details"])
        st.plotly_chart(fig_box, use_container_width=True, config={"displayModeBar": False})
        if val["details"]:
            val_df = pd.DataFrame([
                {"Column": d["column"], "Outliers": d["outlier_count"],
                 "Outlier %": f"{d['outlier_pct']}%", "Lower Fence": d["lower_fence"],
                 "Upper Fence": d["upper_fence"], "Min": d["min"], "Max": d["max"],
                 "Mean": d["mean"], "Median": d["median"]}
                for d in val["details"]
            ])
            st.dataframe(val_df, use_container_width=True, hide_index=True)

    with tab5:
        st.markdown("### 🛠 Recommended Fixes")
        st.markdown(f"*{len(suggestions)} issues found — sorted by severity*")
        if not suggestions:
            st.success("🎉 No issues found! Your dataset looks clean.")
        else:
            for sug in suggestions:
                sev  = sug["severity"]
                icon = {"critical":"🔴","high":"🟠","medium":"🟡","low":"🟢","none":"⚪"}.get(sev,"🔵")
                st.markdown(f"""
                <div class="suggestion-card sug-{sev}">
                    <div class="suggestion-icon">{icon}</div>
                    <div class="suggestion-content">
                        <div class="suggestion-header">
                            <span class="suggestion-dim">{sug['dimension']}</span>
                            <span class="suggestion-col">{sug['column']}</span>
                            <span class="suggestion-sev">{sev}</span>
                        </div>
                        <div class="suggestion-msg">{sug['message']}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            # ── NEW: Automated Cleaning ────────────────────────
            st.divider()
            st.markdown("#### ⚡ Automated Data Cleaning")
            st.info("Applying all fixes will handle missing values, standardize casing, strip whitespace, and clip outliers according to the recommendations above.")
            
            if st.button("🪄 Apply All Recommended Fixes", use_container_width=True):
                with st.spinner("Cleaning dataset..."):
                    cleaned_df = apply_fixes(df_full, result)
                    st.session_state['cleaned_df'] = cleaned_df
                st.success("✅ Dataset cleaned successfully! Previews below updated.")

            if 'cleaned_df' in st.session_state:
                st.markdown("##### Cleaned Data Preview (First 5 rows)")
                st.dataframe(st.session_state['cleaned_df'].head(5), use_container_width=True)
                
                csv_clean = st.session_state['cleaned_df'].to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="💾 Download Cleaned Dataset (CSV)",
                    data=csv_clean,
                    file_name=f"cleaned_{uploaded_file.name}",
                    mime="text/csv",
                    use_container_width=True
                )

        st.divider()
        st.markdown("#### 📥 Download Report")

        dl_col1, dl_col2 = st.columns(2)

        # CSV download
        report_df = pd.DataFrame(suggestions) if suggestions else pd.DataFrame(
            columns=["dimension","column","severity","message"])
        report_df.insert(0, "dataset",      uploaded_file.name)
        report_df.insert(1, "health_score", result["composite_score"])
        report_df.insert(2, "grade",        result["grade"])
        csv_bytes = report_df.to_csv(index=False).encode("utf-8")

        with dl_col1:
            st.download_button(
                label="⬇️ Download CSV Report",
                data=csv_bytes,
                file_name=f"datahealth_report_{uploaded_file.name}",
                mime="text/csv",
                use_container_width=True
            )

        # PDF download
        with dl_col2:
            with st.spinner("Generating PDF..."):
                pdf_bytes = generate_pdf_report(
                    result, suggestions,
                    filename=uploaded_file.name
                )
            base_name = uploaded_file.name.rsplit(".", 1)[0]
            st.download_button(
                label="📄 Download Full PDF Report",
                data=pdf_bytes,
                file_name=f"datahealth_report_{base_name}.pdf",
                mime="application/pdf",
                use_container_width=True
            )

    # 📈 Analytics Tab Content
    with tab6:
        st.markdown("### 📈 Advanced Analytics")
        st.markdown("Explore relationships and distributions within your numeric features.")
        col_corr, col_info = st.columns([2, 1], gap="large")
        with col_corr:
            fig_corr = viz.correlation_heatmap(df_full)
            st.plotly_chart(fig_corr, use_container_width=True, config={"displayModeBar": False})
        with col_info:
            st.markdown("""
            <div class="metric-card" style="border-top:4px solid #2563eb; text-align:left; padding:1.2rem;">
                <div class="metric-label">Relationship Analysis</div>
                <div style="font-size:0.85rem; color:#64748b; line-height:1.6; margin-top:0.5rem;">
                    The heatmap shows <b>Pearson Correlation</b> between numeric fields.<br><br>
                    🔴 <b>High Positive</b>: Fields move together.<br>
                    🔵 <b>High Negative</b>: Fields move oppositely.<br><br>
                    <i>Tip: Values >0.9 may indicate redundant data.</i>
                </div>
            </div>
            """, unsafe_allow_html=True)

else:
    st.markdown("<br>", unsafe_allow_html=True)
    cols    = st.columns(4)
    metrics = [
        ("🔵", "Completeness", "Detects missing values per column with severity levels"),
        ("🟣", "Uniqueness",   "Finds duplicate rows across your entire dataset"),
        ("🟠", "Consistency",  "Checks data types, formats and mixed values"),
        ("🟢", "Validity",     "IQR outlier detection on all numeric columns"),
    ]
    for col, (icon, title, desc) in zip(cols, metrics):
        col.markdown(f"""
        <div class="metric-card" style="border-top:4px solid #2563eb; text-align:left;">
            <div style="font-size:1.8rem; margin-bottom:0.75rem;">{icon}</div>
            <div style="font-weight:600; color:#0f172a; font-size:0.95rem; margin-bottom:0.4rem;">{title}</div>
            <div style="color:#64748b; font-size:0.8rem; line-height:1.5;">{desc}</div>
        </div>
        """, unsafe_allow_html=True)
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.info("💡 **Try it now** — upload any CSV or Excel file above to get your free data health score.")