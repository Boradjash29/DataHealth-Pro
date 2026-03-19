"""
report_generator.py
Generates a full PDF analysis report for DataHealth Pro.
Compatible with Windows + ReportLab built-in fonts (no emoji/unicode).
Call: generate_pdf_report(result, suggestions, filename) -> bytes
"""

import io
from datetime import datetime

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, Flowable
)

# -- Brand colours ----------------------------------------------
C_PRIMARY  = colors.HexColor("#2563eb")
C_DARK     = colors.HexColor("#0f172a")
C_TEXT     = colors.HexColor("#334155")
C_MUTED    = colors.HexColor("#64748b")
C_BORDER   = colors.HexColor("#e2e8f0")
C_BG_LIGHT = colors.HexColor("#f8fafc")
C_WHITE    = colors.HexColor("#ffffff")

C_EXCELLENT = colors.HexColor("#22c55e")
C_GOOD      = colors.HexColor("#84cc16")
C_FAIR      = colors.HexColor("#f59e0b")
C_POOR      = colors.HexColor("#f97316")
C_CRITICAL  = colors.HexColor("#ef4444")

SEV_COLOR = {
    "critical": C_CRITICAL,
    "high":     C_POOR,
    "medium":   C_FAIR,
    "low":      C_EXCELLENT,
    "none":     C_MUTED,
}

SEV_LABEL = {
    "critical": "CRITICAL",
    "high":     "HIGH",
    "medium":   "MEDIUM",
    "low":      "LOW",
    "none":     "NONE",
}


def _grade_color(score: float):
    if score >= 90: return C_EXCELLENT
    if score >= 75: return C_GOOD
    if score >= 60: return C_FAIR
    if score >= 45: return C_POOR
    return C_CRITICAL


# -- Horizontal rule flowable -----------------------------------
class HLine(Flowable):
    def __init__(self, width, color=C_BORDER, thickness=0.75):
        super().__init__()
        self.width     = width
        self.linecolor = color
        self.thickness = thickness
        self.height    = thickness + 6

    def draw(self):
        self.canv.setStrokeColor(self.linecolor)
        self.canv.setLineWidth(self.thickness)
        self.canv.line(0, self.thickness / 2, self.width, self.thickness / 2)


# -- Score progress bar flowable --------------------------------
class ScoreBar(Flowable):
    def __init__(self, score: float, width: float = 3.5 * inch, height: float = 10):
        super().__init__()
        self.score  = score
        self.width  = width
        self.height = height

    def draw(self):
        bar_color = _grade_color(self.score)
        filled    = self.width * (self.score / 100)
        r         = self.height / 2

        # Background (empty)
        self.canv.setFillColor(C_BORDER)
        self.canv.roundRect(0, 0, self.width, self.height, r, fill=1, stroke=0)

        # Filled portion
        if filled > 0:
            self.canv.setFillColor(bar_color)
            self.canv.roundRect(0, 0, max(filled, r * 2), self.height, r, fill=1, stroke=0)


# -- Styles -----------------------------------------------------
def _get_styles():
    s = {}

    def add(name, **kw):
        s[name] = ParagraphStyle(name, **kw)

    add("Title",
        fontName="Helvetica-Bold", fontSize=26,
        textColor=C_DARK, alignment=TA_CENTER,
        spaceAfter=4, leading=32)

    add("Subtitle",
        fontName="Helvetica", fontSize=12,
        textColor=C_MUTED, alignment=TA_CENTER,
        spaceAfter=4)

    add("H1",
        fontName="Helvetica-Bold", fontSize=15,
        textColor=C_DARK, spaceBefore=16, spaceAfter=6)

    add("H2",
        fontName="Helvetica-Bold", fontSize=11,
        textColor=C_PRIMARY, spaceBefore=10, spaceAfter=4)

    add("Body",
        fontName="Helvetica", fontSize=10,
        textColor=C_TEXT, spaceAfter=4, leading=15)

    add("BodySmall",
        fontName="Helvetica", fontSize=9,
        textColor=C_MUTED, spaceAfter=3, leading=13)

    add("Code",
        fontName="Courier", fontSize=8,
        textColor=C_TEXT, spaceAfter=2, leading=12,
        leftIndent=6, rightIndent=6,
        backColor=C_BG_LIGHT)

    add("Footer",
        fontName="Helvetica", fontSize=8,
        textColor=C_MUTED, alignment=TA_CENTER)

    add("TableHeader",
        fontName="Helvetica-Bold", fontSize=9,
        textColor=C_WHITE, alignment=TA_CENTER)

    add("CellText",
        fontName="Helvetica", fontSize=8,
        textColor=C_TEXT, leading=12)

    add("CellCode",
        fontName="Courier", fontSize=7.5,
        textColor=C_TEXT, leading=11)

    return s


# -- Table style helpers ----------------------------------------
def _base_table_style(n_rows: int, header_color=C_PRIMARY):
    style = [
        # Header row
        ("BACKGROUND",    (0, 0), (-1, 0),  header_color),
        ("TEXTCOLOR",     (0, 0), (-1, 0),  C_WHITE),
        ("FONTNAME",      (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, 0),  9),
        ("ALIGN",         (0, 0), (-1, 0),  "CENTER"),
        # Body
        ("FONTNAME",      (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE",      (0, 1), (-1, -1), 8),
        ("TEXTCOLOR",     (0, 1), (-1, -1), C_TEXT),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING",    (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING",   (0, 0), (-1, -1), 7),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 7),
        # Alternating rows
        *[("BACKGROUND", (0, i), (-1, i), C_BG_LIGHT)
          for i in range(2, n_rows, 2)],
        # Grid
        ("LINEBELOW",  (0, 0), (-1, -1), 0.4, C_BORDER),
        ("BOX",        (0, 0), (-1, -1), 0.8, C_BORDER),
    ]
    return style


# -- Page footer/header callback --------------------------------
def _page_decorations(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(C_MUTED)

    # Footer line
    y = 0.55 * inch
    canvas.setStrokeColor(C_BORDER)
    canvas.setLineWidth(0.5)
    canvas.line(doc.leftMargin, y + 10,
                doc.leftMargin + doc.width, y + 10)

    canvas.drawString(doc.leftMargin, y,
                      "DataHealth Pro  |  Data Quality Report")
    canvas.drawCentredString(doc.leftMargin + doc.width / 2, y,
                             f"Page {doc.page}")
    canvas.drawRightString(doc.leftMargin + doc.width, y,
                           datetime.now().strftime("%d %b %Y"))
    canvas.restoreState()


# ==============================================================
#  SECTION BUILDERS
# ==============================================================

def _build_cover(story, S, result, filename, PAGE_W):
    """Cover page with big score."""
    composite = result["composite_score"]
    grade     = result["grade"]
    label     = result["grade_label"]
    gc        = _grade_color(composite)
    ds        = result.get("dataset_info", {})

    story.append(Spacer(1, 0.5 * inch))

    # App name banner
    banner_data = [["DataHealth Pro"]]
    banner = Table(banner_data, colWidths=[PAGE_W])
    banner.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), C_PRIMARY),
        ("TEXTCOLOR",     (0, 0), (-1, -1), C_WHITE),
        ("FONTNAME",      (0, 0), (-1, -1), "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, -1), 22),
        ("ALIGN",         (0, 0), (-1, -1), "CENTER"),
        ("TOPPADDING",    (0, 0), (-1, -1), 18),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 18),
    ]))
    story.append(banner)
    story.append(Spacer(1, 4))

    story.append(Paragraph("Data Quality Analysis Report", S["Subtitle"]))
    story.append(Spacer(1, 0.3 * inch))
    story.append(HLine(PAGE_W, color=C_BORDER))
    story.append(Spacer(1, 0.3 * inch))

    # Big score + grade side by side
    score_para = Paragraph(
        f'<font size="52" color="{gc.hexval()}">'
        f'<b>{composite}</b></font>',
        ParagraphStyle("SP", alignment=TA_CENTER, leading=60))

    grade_para = Paragraph(
        f'<font size="32" color="{gc.hexval()}"><b>{grade}</b></font>'
        f'<br/><font size="13" color="#64748b">{label}</font>',
        ParagraphStyle("GP", alignment=TA_CENTER, leading=40))

    score_row = Table([[score_para, grade_para]],
                      colWidths=[PAGE_W * 0.4, PAGE_W * 0.6])
    score_row.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), C_BG_LIGHT),
        ("BOX",           (0, 0), (-1, -1), 1, C_BORDER),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING",    (0, 0), (-1, -1), 22),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 22),
        ("LEFTPADDING",   (0, 0), (-1, -1), 16),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 16),
    ]))
    story.append(score_row)
    story.append(Spacer(1, 0.3 * inch))

    # Meta table
    rows = [
        ["Dataset",   filename],
        ["Rows",      f"{ds.get('rows', 'N/A'):,}" if isinstance(ds.get('rows'), int) else "N/A"],
        ["Columns",   str(ds.get('columns', 'N/A'))],
        ["Generated", datetime.now().strftime("%d %B %Y  %I:%M %p")],
    ]
    mt = Table(rows, colWidths=[PAGE_W * 0.25, PAGE_W * 0.75])
    mt.setStyle(TableStyle([
        ("FONTNAME",      (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, -1), 9),
        ("TEXTCOLOR",     (0, 0), (0, -1), C_MUTED),
        ("TEXTCOLOR",     (1, 0), (1, -1), C_TEXT),
        ("TOPPADDING",    (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LINEBELOW",     (0, 0), (-1, -1), 0.3, C_BORDER),
    ]))
    story.append(mt)
    story.append(PageBreak())


def _build_dimensions(story, S, result, PAGE_W):
    """Section 1  -  dimension overview table with score bars."""
    story.append(Paragraph("1.  Dimension Score Overview", S["H1"]))
    story.append(HLine(PAGE_W, color=C_BORDER))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "The overall health score is a weighted composite of four quality dimensions. "
        "Each dimension scores 0-100 and contributes to the final grade based on its weight.",
        S["Body"]))
    story.append(Spacer(1, 10))

    dims    = result["dimension_scores"]
    weights = result["weights"]
    BAR_W   = PAGE_W * 0.35

    header = ["Dimension", "Score", "Weight", "Health Bar"]
    col_w  = [PAGE_W*0.25, PAGE_W*0.18, PAGE_W*0.14, PAGE_W*0.43]
    rows   = [header]

    dim_names = {
        "completeness": "Completeness",
        "uniqueness":   "Uniqueness",
        "consistency":  "Consistency",
        "validity":     "Validity",
    }
    for key, name in dim_names.items():
        sc = dims.get(key, 0)
        wt = weights.get(key, 0)
        rows.append([
            name,
            f"{sc:.1f} / 100",
            f"{round(wt * 100)}%",
            ScoreBar(sc, width=BAR_W, height=10),
        ])

    t = Table(rows, colWidths=col_w, rowHeights=[None] + [26] * 4)
    t.setStyle(TableStyle([
        *_base_table_style(len(rows)),
        ("ALIGN",  (1, 1), (2, -1), "CENTER"),
        ("ALIGN",  (0, 1), (0, -1), "LEFT"),
        ("VALIGN", (3, 1), (3, -1), "MIDDLE"),
    ]))
    story.append(t)
    story.append(Spacer(1, 12))

    # Grade scale bar
    story.append(Paragraph("Grade Scale:", S["BodySmall"]))
    story.append(Spacer(1, 4))
    grade_data  = [["F  (0-44)", "D  (45-59)", "C  (60-74)", "B  (75-89)", "A  (90-100)"]]
    grade_cols  = [C_CRITICAL, C_POOR, C_FAIR, C_GOOD, C_EXCELLENT]
    gt = Table(grade_data, colWidths=[PAGE_W / 5] * 5)
    gt.setStyle(TableStyle([
        *[("BACKGROUND", (i, 0), (i, 0), grade_cols[i]) for i in range(5)],
        ("TEXTCOLOR",     (0, 0), (-1, -1), C_WHITE),
        ("FONTNAME",      (0, 0), (-1, -1), "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, -1), 9),
        ("ALIGN",         (0, 0), (-1, -1), "CENTER"),
        ("TOPPADDING",    (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(gt)
    story.append(PageBreak())


def _build_completeness(story, S, result, PAGE_W):
    """Section 2  -  completeness."""
    comp    = result["details"]["completeness"]
    comp_s  = comp["summary"]
    story.append(Paragraph("2.  Completeness Analysis", S["H1"]))
    story.append(HLine(PAGE_W, color=C_BORDER))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        f"<b>Score: {comp['score']:.1f} / 100</b>   -   "
        f"{comp_s.get('missing_cells', 0):,} missing cells in "
        f"{comp_s.get('columns_with_missing', 0)} column(s) "
        f"out of {comp_s.get('total_cells', 0):,} total cells.",
        S["Body"]))
    story.append(Spacer(1, 8))

    missing = [d for d in comp["details"] if d["missing_count"] > 0]
    if not missing:
        story.append(Paragraph("No missing values found in any column. All data is complete.", S["Body"]))
    else:
        col_w = [PAGE_W*0.38, PAGE_W*0.20, PAGE_W*0.20, PAGE_W*0.22]
        rows  = [["Column", "Missing Count", "Missing %", "Severity"]]
        for d in missing:
            rows.append([
                d["column"],
                str(d["missing_count"]),
                f"{d['missing_pct']}%",
                d["severity"].upper(),
            ])
        n = len(rows)
        t = Table(rows, colWidths=col_w)

        sev_styles = []
        for i, d in enumerate(missing, start=1):
            c = SEV_COLOR.get(d["severity"], C_MUTED)
            sev_styles += [
                ("TEXTCOLOR", (3, i), (3, i), c),
                ("FONTNAME",  (3, i), (3, i), "Helvetica-Bold"),
            ]
        t.setStyle(TableStyle([
            *_base_table_style(n),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"),
            *sev_styles,
        ]))
        story.append(t)
    story.append(Spacer(1, 0.25 * inch))


def _build_uniqueness(story, S, result, PAGE_W):
    """Section 3  -  uniqueness."""
    uniq = result["details"]["uniqueness"]
    usum = uniq["summary"]
    story.append(Paragraph("3.  Uniqueness Analysis", S["H1"]))
    story.append(HLine(PAGE_W, color=C_BORDER))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        f"<b>Score: {uniq['score']:.1f} / 100</b>   -   "
        f"{usum.get('duplicate_rows', 0):,} duplicate rows found "
        f"out of {usum.get('total_rows', 0):,} total rows "
        f"({usum.get('duplicate_pct', 0)}%).",
        S["Body"]))

    if usum.get("duplicate_rows", 0) > 0:
        story.append(Spacer(1, 6))
        story.append(Paragraph(
            f"Recommendation: {usum.get('suggestion', '')}",
            S["Body"]))
    else:
        story.append(Spacer(1, 6))
        story.append(Paragraph("No duplicate rows found. Dataset is fully unique.", S["Body"]))

    story.append(Spacer(1, 0.25 * inch))


def _build_consistency(story, S, result, PAGE_W):
    """Section 4  -  consistency."""
    cons = result["details"]["consistency"]
    csum = cons["summary"]
    story.append(Paragraph("4.  Consistency Analysis", S["H1"]))
    story.append(HLine(PAGE_W, color=C_BORDER))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        f"<b>Score: {cons['score']:.1f} / 100</b>   -   "
        f"{csum.get('columns_with_issues', 0)} column(s) with type or format issues "
        f"out of {csum.get('total_columns', 0)} total columns.",
        S["Body"]))
    story.append(Spacer(1, 8))

    issues = [d for d in cons["details"] if d["has_issue"]]
    if not issues:
        story.append(Paragraph("No consistency issues found in any column.", S["Body"]))
    else:
        col_w = [PAGE_W*0.22, PAGE_W*0.16, PAGE_W*0.22, PAGE_W*0.40]
        rows  = [["Column", "Data Type", "Issue", "Detail"]]
        for d in issues:
            rows.append([
                d["column"],
                d["detected_type"],
                (d["issue_type"] or "").replace("_", " ").title(),
                Paragraph(d["issue_detail"] or "", S["CellText"]),
            ])
        n = len(rows)
        t = Table(rows, colWidths=col_w)
        t.setStyle(TableStyle([
            *_base_table_style(n),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        story.append(t)
    story.append(PageBreak())


def _build_validity(story, S, result, PAGE_W):
    """Section 5  -  validity / outliers."""
    val  = result["details"]["validity"]
    vsum = val["summary"]
    story.append(Paragraph("5.  Validity Analysis  (Outlier Detection)", S["H1"]))
    story.append(HLine(PAGE_W, color=C_BORDER))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        f"<b>Score: {val['score']:.1f} / 100</b>   -   "
        f"{vsum.get('total_outliers_found', 0)} outlier(s) found across "
        f"{vsum.get('numeric_columns_checked', 0)} numeric column(s). "
        "Detection method: IQR (Interquartile Range).",
        S["Body"]))
    story.append(Spacer(1, 8))

    outliers = [d for d in val["details"] if d["outlier_count"] > 0]
    if not outliers:
        story.append(Paragraph("No outliers detected in any numeric column.", S["Body"]))
    else:
        col_w = [PAGE_W*0.20, PAGE_W*0.11, PAGE_W*0.11,
                 PAGE_W*0.14, PAGE_W*0.14, PAGE_W*0.15, PAGE_W*0.15]
        rows  = [["Column", "Outliers", "Outlier %",
                  "Lower Fence", "Upper Fence", "Min", "Max"]]
        for d in outliers:
            rows.append([
                d["column"],
                str(d["outlier_count"]),
                f"{d['outlier_pct']}%",
                str(d["lower_fence"]),
                str(d["upper_fence"]),
                str(d["min"]),
                str(d["max"]),
            ])
        n = len(rows)
        t = Table(rows, colWidths=col_w)
        t.setStyle(TableStyle([
            *_base_table_style(n),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ]))
        story.append(t)
    story.append(Spacer(1, 0.25 * inch))


def _build_suggestions(story, S, suggestions, PAGE_W):
    """Section 6  -  fix suggestions."""
    story.append(PageBreak())
    story.append(Paragraph("6.  Fix Suggestions", S["H1"]))
    story.append(HLine(PAGE_W, color=C_BORDER))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        f"{len(suggestions)} issue(s) found, sorted by severity: "
        "Critical  >  High  >  Medium  >  Low",
        S["Body"]))
    story.append(Spacer(1, 8))

    if not suggestions:
        story.append(Paragraph(
            "No issues found! Your dataset looks clean.", S["Body"]))
        return

    col_w = [PAGE_W*0.17, PAGE_W*0.19, PAGE_W*0.10, PAGE_W*0.54]
    rows  = [["Dimension", "Column", "Severity", "Fix Suggestion"]]

    for sug in suggestions:
        rows.append([
            sug.get("dimension", ""),
            sug.get("column", ""),
            SEV_LABEL.get(sug.get("severity", ""), ""),
            Paragraph(sug.get("message", ""), S["CellCode"]),
        ])

    n = len(rows)
    t = Table(rows, colWidths=col_w)

    sev_styles = []
    for i, sug in enumerate(suggestions, start=1):
        c = SEV_COLOR.get(sug.get("severity", "none"), C_MUTED)
        sev_styles += [
            ("TEXTCOLOR", (2, i), (2, i), c),
            ("FONTNAME",  (2, i), (2, i), "Helvetica-Bold"),
        ]

    t.setStyle(TableStyle([
        *_base_table_style(n),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN",  (2, 0), (2, -1), "CENTER"),
        *sev_styles,
    ]))
    story.append(t)


# ==============================================================
#  MAIN ENTRY POINT
# ==============================================================
def generate_pdf_report(result: dict, suggestions: list,
                        filename: str = "dataset.csv") -> bytes:
    """
    Generates a complete multi-page PDF report.
    Returns raw bytes suitable for st.download_button.
    """
    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=0.75 * inch,
        rightMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
        title="DataHealth Pro Report",
        author="DataHealth Pro",
    )

    PAGE_W = doc.width
    S      = _get_styles()
    story  = []

    # Build all sections
    _build_cover(story, S, result, filename, PAGE_W)
    _build_dimensions(story, S, result, PAGE_W)
    _build_completeness(story, S, result, PAGE_W)
    _build_uniqueness(story, S, result, PAGE_W)
    _build_consistency(story, S, result, PAGE_W)
    _build_validity(story, S, result, PAGE_W)
    _build_suggestions(story, S, suggestions, PAGE_W)

    # Final footer note
    story.append(Spacer(1, 0.4 * inch))
    story.append(HLine(PAGE_W, color=C_BORDER))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        f"Report generated by DataHealth Pro on "
        f"{datetime.now().strftime('%d %B %Y at %I:%M %p')}",
        S["Footer"]))

    doc.build(story,
              onFirstPage=_page_decorations,
              onLaterPages=_page_decorations)

    buffer.seek(0)
    return buffer.read()