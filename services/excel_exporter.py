import io
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from flask import send_file


def _header_style():
    return {
        "fill": PatternFill("solid", fgColor="0F1629"),
        "font": Font(color="06B6D4", bold=True, size=11),
        "alignment": Alignment(horizontal="center", vertical="center"),
    }

def _border():
    thin = Side(style="thin", color="1E2D4A")
    return Border(left=thin, right=thin, top=thin, bottom=thin)

def _apply_header(ws, headers, col_widths):
    b = _border()
    h = _header_style()
    for i, (header, width) in enumerate(zip(headers, col_widths), 1):
        cell = ws.cell(row=1, column=i, value=header)
        cell.fill = h["fill"]
        cell.font = h["font"]
        cell.alignment = h["alignment"]
        cell.border = b
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = width
    ws.row_dimensions[1].height = 22

def _color_fill(color):
    colors = {"red": "FEE2E2", "amber": "FEF3C7", "green": "F0FDF4"}
    return PatternFill("solid", fgColor=colors.get(color, "FFFFFF"))

def _data_cell(ws, row, col, value, fill=None, wrap=False):
    b = _border()
    cell = ws.cell(row=row, column=col, value=value)
    cell.border = b
    cell.alignment = Alignment(vertical="center", wrap_text=wrap)
    if fill:
        cell.fill = fill
    return cell

DIMENSION_LABELS = {
    "revenue_quality": "Revenue Quality & Growth",
    "unit_economics":  "Unit Economics",
    "cash_runway":     "Cash & Runway",
    "financial_model": "Financial Model & Reporting",
    "valuation":       "Valuation vs Fundamentals",
    "cap_table":       "Cap Table & Dilution Risk",
    "tax_compliance":  "Tax & Compliance",
}

SCORE_LABELS = {1: "Critical", 2: "Weak", 3: "Adequate", 4: "Good", 5: "Excellent"}


def export_deal(deal, analysis):
    wb = openpyxl.Workbook()

    # ── Sheet 1: Summary ─────────────────────────────────────────
    ws1 = wb.active
    ws1.title = "Summary"
    summary_data = [
        ("Company", deal.get("name", "")),
        ("Industry", deal.get("industry", "").upper()),
        ("Overall Score", f"{analysis.get('overall_score', '')}/5"),
        ("Verdict", (analysis.get("verdict") or "").upper()),
        ("Analysis Date", (analysis.get("created_at") or "")[:10]),
        ("Status", deal.get("status", "")),
    ]
    ws1.column_dimensions["A"].width = 22
    ws1.column_dimensions["B"].width = 40
    for r, (k, v) in enumerate(summary_data, 1):
        ka = ws1.cell(row=r, column=1, value=k)
        ka.font = Font(bold=True, color="06B6D4")
        ka.border = _border()
        vb = ws1.cell(row=r, column=2, value=v)
        vb.border = _border()

    # ── Sheet 2: Scorecard ───────────────────────────────────────
    ws2 = wb.create_sheet("Scorecard")
    headers = ["Dimension", "Score", "Rating", "Rationale"]
    widths = [30, 10, 15, 70]
    _apply_header(ws2, headers, widths)
    scorecard = analysis.get("scorecard") or []
    for r, dim in enumerate(scorecard, 2):
        color = dim.get("color", "amber")
        fill = _color_fill(color)
        _data_cell(ws2, r, 1, DIMENSION_LABELS.get(dim.get("dimension", ""), dim.get("dimension", "")), fill)
        _data_cell(ws2, r, 2, dim.get("score"), fill)
        _data_cell(ws2, r, 3, SCORE_LABELS.get(dim.get("score"), ""), fill)
        _data_cell(ws2, r, 4, dim.get("rationale", ""), fill, wrap=True)
        ws2.row_dimensions[r].height = 45

    # ── Sheet 3: Unit Economics ──────────────────────────────────
    ws3 = wb.create_sheet("Unit Economics")
    headers3 = ["Metric", "Company Value", "Industry Median", "Assessment"]
    widths3 = [30, 20, 20, 20]
    _apply_header(ws3, headers3, widths3)
    benchmarks = analysis.get("benchmarks") or {}
    ue = analysis.get("unit_economics") or {}
    ue_rows = [
        ("LTV:CAC Ratio", ue.get("ltv_cac_ratio", {}).get("value"), benchmarks.get("ltv_cac_ratio", {}).get("industry_median"), benchmarks.get("ltv_cac_ratio", {}).get("assessment")),
        ("Gross Margin %", ue.get("gross_margin_pct", {}).get("value"), benchmarks.get("gross_margin_pct", {}).get("industry_median"), benchmarks.get("gross_margin_pct", {}).get("assessment")),
        ("Runway (months)", ue.get("runway_months", {}).get("value"), benchmarks.get("runway_months", {}).get("industry_median"), benchmarks.get("runway_months", {}).get("assessment")),
        ("Burn Multiple", None, benchmarks.get("burn_multiple", {}).get("industry_median"), benchmarks.get("burn_multiple", {}).get("assessment")),
        ("CAC", ue.get("cac", {}).get("value"), None, None),
        ("LTV", ue.get("ltv", {}).get("value"), None, None),
        ("ARR", ue.get("arr", {}).get("value"), None, None),
        ("Monthly Burn", ue.get("burn_rate_monthly", {}).get("value"), None, None),
        ("MoM MRR Growth %", ue.get("mrr_growth_mom_pct", {}).get("value"), None, None),
    ]
    for r, (metric, company, median, assessment) in enumerate(ue_rows, 2):
        _data_cell(ws3, r, 1, metric)
        _data_cell(ws3, r, 2, company if company is not None else "N/A")
        _data_cell(ws3, r, 3, median if median is not None else "N/A")
        _data_cell(ws3, r, 4, (assessment or "").upper() if assessment else "N/A")

    # ── Sheet 4: Deal Memo ───────────────────────────────────────
    ws4 = wb.create_sheet("Deal Memo")
    ws4.column_dimensions["A"].width = 25
    ws4.column_dimensions["B"].width = 80
    memo = analysis.get("deal_memo") or {}
    r = 1
    section_font = Font(bold=True, color="06B6D4", size=12)
    field_font = Font(bold=True)

    def write_section(title, fields):
        nonlocal r
        ws4.cell(row=r, column=1, value=title).font = section_font
        ws4.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
        ws4.row_dimensions[r].height = 20
        r += 1
        for label, value in fields:
            ka = ws4.cell(row=r, column=1, value=label)
            ka.font = field_font
            ka.alignment = Alignment(vertical="top")
            vb = ws4.cell(row=r, column=2, value=str(value) if value else "")
            vb.alignment = Alignment(wrap_text=True, vertical="top")
            ws4.row_dimensions[r].height = max(40, min(120, len(str(value or "")) // 2))
            r += 1
        r += 1

    overview = memo.get("overview") or {}
    write_section("OVERVIEW", [
        ("Problem", overview.get("problem")),
        ("Product", overview.get("product")),
        ("Market", overview.get("market")),
        ("Investment Terms", overview.get("investment_terms")),
    ])
    wi = memo.get("why_invest") or {}
    reasons = wi.get("top_3_reasons") or []
    write_section("WHY INVEST", [
        ("Top 3 Reasons", "\n".join(f"{i+1}. {r_}" for i, r_ in enumerate(reasons))),
        ("The Bet", wi.get("the_bet")),
        ("Milestone Path", wi.get("milestone_path")),
    ])
    sm = memo.get("situation_and_market") or {}
    write_section("SITUATION & MARKET", [
        ("Geography", sm.get("geography")),
        ("Timing", sm.get("timing")),
        ("Competitors", sm.get("competitors")),
        ("Moat", sm.get("moat")),
        ("Macro Risks", sm.get("macro_risks")),
        ("Regulatory", sm.get("regulatory")),
    ])
    team = memo.get("team") or {}
    write_section("TEAM", [
        ("Strengths", team.get("strengths")),
        ("Scalability", team.get("scalability")),
        ("Gaps", team.get("gaps")),
        ("Management Issues", team.get("management_issues")),
    ])
    be = memo.get("business_economics") or {}
    write_section("BUSINESS, ECONOMICS & ETHICS", [
        ("GTM Strategy", be.get("gtm_strategy")),
        ("Unit Economics", be.get("unit_economics_narrative")),
        ("Milestones 12-24mo", be.get("milestones_12_24mo")),
        ("Exit Plan", be.get("exit_plan")),
    ])
    fr = memo.get("fundraising_round") or {}
    write_section("FUNDRAISING ROUND", [
        ("Use of Funds", fr.get("use_of_funds")),
        ("Cash & Runway", fr.get("cash_runway")),
        ("Co-investors", fr.get("co_investors")),
    ])
    flags = memo.get("flags") or {}
    other_flags = flags.get("other_flags") or []
    write_section("FLAGS", [
        ("Cap Table Issues", flags.get("cap_table_issues")),
        ("Other Flags", "\n".join(f"• {f}" for f in other_flags)),
    ])

    # ── Sheet 5: Full Analysis ───────────────────────────────────
    ws5 = wb.create_sheet("Full Analysis")
    ws5.column_dimensions["A"].width = 30
    ws5.column_dimensions["B"].width = 90
    sections = analysis.get("sections") or {}
    section_labels = {
        "global_objectives": "1. Global Investor-Grade Objectives",
        "historical_financials": "2. Historical Financials & MIS Review",
        "revenue_model": "3. Revenue Model & Revenue Quality",
        "cost_structure": "4. Cost Structure, Margins & Profitability",
        "unit_economics_section": "5. Unit Economics & Business Model",
        "cash_burn_runway": "6. Cash, Burn, Working Capital & Runway",
        "financial_model": "7. Financial Model & Forecasts",
        "valuation": "8. Valuation",
        "tax_compliance": "9. Tax, EIS/SEIS & Compliance",
        "cap_table": "10. Cap Table, Fundraising & Investor Readiness",
        "operational_gaps": "11. Operational Gaps & Control Environment",
    }
    r5 = 1
    for key, label in section_labels.items():
        section = sections.get(key) or {}
        header_cell = ws5.cell(row=r5, column=1, value=label)
        header_cell.font = Font(bold=True, color="06B6D4", size=11)
        ws5.merge_cells(start_row=r5, start_column=1, end_row=r5, end_column=2)
        r5 += 1
        summary_cell = ws5.cell(row=r5, column=1, value="Summary")
        summary_cell.font = Font(bold=True)
        sv = ws5.cell(row=r5, column=2, value=section.get("summary", ""))
        sv.alignment = Alignment(wrap_text=True)
        r5 += 1
        for finding in (section.get("findings") or []):
            ws5.cell(row=r5, column=1, value="")
            fc = ws5.cell(row=r5, column=2, value=f"• {finding}")
            fc.alignment = Alignment(wrap_text=True)
            ws5.row_dimensions[r5].height = max(30, len(finding) // 3)
            r5 += 1
        r5 += 1

    # ── Stream ───────────────────────────────────────────────────
    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    safe_name = "".join(c if c.isalnum() or c in " -_" else "_" for c in (deal.get("name") or "deal"))
    return send_file(
        buf,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name=f"Check_{safe_name}_FDD_Report.xlsx",
    )
