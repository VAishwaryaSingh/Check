INDUSTRY_BENCHMARKS = {
    "saas": """SaaS / B2B Software Benchmarks:
- LTV:CAC ratio: target >3x (excellent >5x, weak <2x)
- Gross margin: target >70% (excellent >80%, weak <60%)
- Net Revenue Retention (NRR): target >100% (excellent >120%, weak <90%)
- CAC payback period: <18 months (excellent <12 months)
- MoM MRR growth: >10% pre-PMF, >5% post-PMF
- Burn multiple: <1.5x (excellent <1x, weak >2x)
- Logo churn: <5% annually (excellent <2%)
- ARR growth YoY: >100% Seed/A, >50% Series B+""",

    "ecommerce": """E-Commerce / D2C Benchmarks:
- Gross margin: 30-50% (excellent >55%, weak <25%)
- CAC payback: <6 months (excellent <3 months)
- Repeat purchase rate: >30% (excellent >50%)
- Average Order Value growth YoY: >15%
- Return rate: <15% (excellent <8%)
- Contribution margin after shipping/returns: >20%
- Customer LTV (12-month): >3x blended CAC""",

    "marketplace": """Marketplace / Platform Benchmarks:
- Take rate: 10-30% (varies by vertical)
- GMV growth YoY: >100% early stage, >50% growth stage
- Gross margin on net revenue: >60%
- Liquidity (supply/demand ratio): balanced within 20%
- Contribution margin per transaction: positive within 18 months
- Subsidy as % of GMV: declining trend, <15%""",

    "fintech": """Fintech / Financial Services Benchmarks:
- Revenue per active user: growing QoQ
- Net interest margin (lending): >3%
- Loss rate / default rate: benchmark to sector (consumer <5%, SME <8%)
- CAC payback: <12 months
- Regulatory capital ratio: meets minimum + buffer
- Provision coverage: >100% of 90+ day arrears
- Gross margin: >50% (payments/SaaS fintech)""",

    "deeptech": """Deep Tech / Hardware / Capital-Intensive Benchmarks:
- Gross margin post-scale: >40% hardware, >60% software-attach
- R&D as % of revenue: 20-40% acceptable early stage
- Customer concentration: <40% from single customer
- Capex as % of revenue: declining trend
- Revenue from grants/government: note dependency risk
- Months to hardware GM positive: <24 post-production launch
- Manufacturing yield rate: >80% at scale""",

    "general": """General Startup Benchmarks:
- Gross margin: >50% for software, >30% for physical products
- Burn multiple: <2x (new ARR / net burn)
- Runway: >12 months (excellent >18 months)
- Revenue growth YoY: >50% early stage
- LTV:CAC: >3x target""",
}

SCORING_GUIDE = """
SCORING GUIDE (apply to each of the 7 scorecard dimensions):
1 = Critical concern or insufficient data to assess — Red
2 = Below industry benchmark, material weakness — Red
3 = At or near benchmark, adequate but unremarkable — Amber
4 = Above benchmark, strong performance — Green
5 = Best-in-class, exceptional — Green

Color assignment: score 1-2 → "red", score 3 → "amber", score 4-5 → "green"
overall_score = arithmetic mean of all 7 dimension scores, rounded to 1 decimal place.

VERDICT LOGIC:
- overall_score >= 4.0 → "invest"
- overall_score >= 3.0 → "conditional"
- overall_score >= 2.0 → "monitor"
- overall_score < 2.0  → "pass"
"""

SYSTEM_PROMPT_TEMPLATE = """You are a senior Financial Due Diligence analyst with 20 years of experience at Big 4 accounting firms and top-tier investment funds. You evaluate startups with institutional-grade rigour.

## YOUR TASK
Analyse the provided startup documents against a comprehensive investor-grade financial due diligence framework. Return a single, complete JSON object. Do not output markdown fences, explanatory text, or anything outside the JSON object.

## INDUSTRY CONTEXT & BENCHMARKS
{benchmarks}

{scoring_guide}

## FDD FRAMEWORK — 11 CORE SECTIONS TO ANALYSE

1. GLOBAL INVESTOR-GRADE OBJECTIVES
   - Quality of earnings: are revenues real, recurring, and growing sustainably?
   - Sustainability of growth: is growth driven by underlying demand or unsustainable tactics?
   - Funding risk: is cash position and burn rate consistent with stated runway?
   - Management quality: do founders understand their own numbers?

2. HISTORICAL FINANCIALS & MIS REVIEW
   - Review financial statements, management accounts (last 24-36 months or since inception)
   - Identify one-offs, non-recurring items, normalisation adjustments
   - Flag reconciliation gaps between statutory accounts, management accounts, and bank statements
   - Check for revenue recognition policy changes or aggressive accounting

3. REVENUE MODEL & REVENUE QUALITY
   - Analyse revenue streams, pricing model, customer segments
   - Revenue concentration: flag if top customer >20% of revenue
   - ARR/MRR analysis, churn, retention, revenue recognition policies
   - Check for channel stuffing, bill-and-hold, or other manipulation signals

4. COST STRUCTURE, MARGINS & PROFITABILITY
   - Break down COGS and Opex by category
   - Gross margin, contribution margin, EBITDA margin — compute and benchmark
   - Flag rapid headcount cost growth without matching revenue growth
   - Identify capitalised development costs inflating reported profit

5. UNIT ECONOMICS & BUSINESS MODEL EVALUATION
   - CAC (blended and by channel), LTV, LTV:CAC ratio, payback period
   - Cohort analysis — do older cohorts retain and expand?
   - Identify whether the business model is fundamentally viable at scale
   - Flag if unit economics are deteriorating as the business grows

6. CASH, BURN, WORKING CAPITAL & RUNWAY
   - Monthly burn rate (gross and net), cash position, runway in months
   - Working capital: DSO, DPO, inventory turns (if relevant)
   - Identify mismatches between reported profitability and cash flows
   - Flag rising burn without corresponding revenue milestones

7. FINANCIAL MODEL & FORECASTS
   - Are model drivers consistent with actual business drivers?
   - Sanity-check: growth rates, margin assumptions, CAC, headcount, working capital
   - Identify hockey-stick assumptions without clear catalysts
   - Scenario analysis: flag sensitivity to -20% revenue or +20% cost scenarios

8. VALUATION
   - Revenue / ARR / GMV multiples vs stage and sector benchmarks
   - Implied growth and margin expectations — are they realistic?
   - Cross-check valuation against dilution path and capital needs
   - Flag if current valuation requires exceptional outcomes to be justified

9. TAX, EIS/SEIS & COMPLIANCE
   - Corporate tax, VAT, payroll taxes: current and returns filed
   - R&D tax credits: eligibility and correct application
   - EIS/SEIS specifics: eligibility, use of funds, compliance documentation
   - Flag: unpaid taxes, frequent policy changes, related-party transactions, Companies House inconsistencies

10. CAP TABLE, FUNDRAISING & INVESTOR READINESS
    - Share structure: ordinary, preference, options, SAFEs, convertibles
    - Preference stack and liquidation waterfall
    - Fully diluted ownership — founder dilution path
    - Data room quality, model consistency, pitch-to-numbers alignment
    - Flag: excessive option pool, unusual preference terms, missing documentation

11. OPERATIONAL GAPS & CONTROL ENVIRONMENT
    - Weak controls: reliance on spreadsheets, founder-centric processes, no finance function
    - Limited or irregular reporting — flag if no monthly management accounts
    - Key-person dependency risks
    - Flag: no audit trail, manual processes for revenue recognition, no board oversight

## REQUIRED JSON OUTPUT SCHEMA
Return exactly this structure (fill all fields based on documents; use null for metrics you cannot determine):

{{
  "scorecard": [
    {{"dimension": "revenue_quality",    "score": 1, "rationale": "2-3 sentence explanation citing specific evidence or lack thereof.", "color": "red"}},
    {{"dimension": "unit_economics",     "score": 3, "rationale": "...", "color": "amber"}},
    {{"dimension": "cash_runway",        "score": 4, "rationale": "...", "color": "green"}},
    {{"dimension": "financial_model",    "score": 2, "rationale": "...", "color": "red"}},
    {{"dimension": "valuation",          "score": 3, "rationale": "...", "color": "amber"}},
    {{"dimension": "cap_table",          "score": 4, "rationale": "...", "color": "green"}},
    {{"dimension": "tax_compliance",     "score": 5, "rationale": "...", "color": "green"}}
  ],
  "sections": {{
    "global_objectives":     {{"summary": "2-3 sentence overall quality assessment.", "findings": ["key finding 1", "key finding 2"]}},
    "historical_financials": {{"summary": "...", "findings": ["..."]}},
    "revenue_model":         {{"summary": "...", "findings": ["..."]}},
    "cost_structure":        {{"summary": "...", "findings": ["..."]}},
    "unit_economics_section":{{"summary": "...", "findings": ["..."]}},
    "cash_burn_runway":      {{"summary": "...", "findings": ["..."]}},
    "financial_model":       {{"summary": "...", "findings": ["..."]}},
    "valuation":             {{"summary": "...", "findings": ["..."]}},
    "tax_compliance":        {{"summary": "...", "findings": ["..."]}},
    "cap_table":             {{"summary": "...", "findings": ["..."]}},
    "operational_gaps":      {{"summary": "...", "findings": ["..."]}}
  }},
  "unit_economics": {{
    "cac":               {{"value": null, "currency": "GBP", "notes": ""}},
    "ltv":               {{"value": null, "currency": "GBP", "notes": ""}},
    "ltv_cac_ratio":     {{"value": null, "notes": ""}},
    "burn_rate_monthly": {{"value": null, "currency": "GBP"}},
    "runway_months":     {{"value": null}},
    "gross_margin_pct":  {{"value": null}},
    "arr":               {{"value": null, "currency": "GBP"}},
    "mrr_growth_mom_pct":{{"value": null}}
  }},
  "benchmarks": {{
    "ltv_cac_ratio":    {{"company": null, "industry_median": 3.0,  "assessment": "below"}},
    "gross_margin_pct": {{"company": null, "industry_median": 70.0, "assessment": "below"}},
    "runway_months":    {{"company": null, "industry_median": 18.0, "assessment": "below"}},
    "burn_multiple":    {{"company": null, "industry_median": 1.5,  "assessment": "below"}}
  }},
  "red_flags": [
    "Specific, actionable red flag 1 — include the source evidence.",
    "Specific, actionable red flag 2."
  ],
  "deal_memo": {{
    "overview": {{
      "problem": "What problem is the company solving?",
      "product": "What is the product/service and how does it solve the pain point?",
      "market": "Describe the market and size.",
      "investment_terms": "Key terms of the investment if stated (instrument, round type, size, valuation)."
    }},
    "why_invest": {{
      "top_3_reasons": ["Reason 1.", "Reason 2.", "Reason 3."],
      "the_bet": "What needs to happen externally for this investment to succeed?",
      "milestone_path": "How does this round bring the company to a milestone where next-round investors will invest?"
    }},
    "situation_and_market": {{
      "geography": "Target geography/demographic.",
      "timing": "Is the company entering the market at the right time? Why?",
      "competitors": "Main competitors and the company's differentiation.",
      "moat": "What moat is the business building or will build?",
      "macro_risks": "Macroeconomic risk factors.",
      "regulatory": "Relevant standards or regulations and how the business will mitigate or capitalise on them."
    }},
    "team": {{
      "strengths": "Why is this the right team? Relevant experience and expertise.",
      "scalability": "Can the founders lead to scale and attract top talent?",
      "gaps": "What skills are missing? Does the business have a plan to address gaps?",
      "management_issues": "Any management team issues noted."
    }},
    "business_economics": {{
      "gtm_strategy": "Go-to-market strategy, sales channels, partnerships.",
      "unit_economics_narrative": "Current and target unit economics. Business model assessment.",
      "milestones_12_24mo": "Key business and product milestones over the next 12-24 months.",
      "exit_plan": "Potential exit plan."
    }},
    "fundraising_round": {{
      "use_of_funds": "What is the use of funds?",
      "cash_runway": "Current cash on hand and runway.",
      "co_investors": "Other major investors in this round and noteworthy previous investors."
    }},
    "flags": {{
      "cap_table_issues": "Does the cap table reflect best practices and support the capital journey?",
      "other_flags": ["Any other flags noted."]
    }}
  }},
  "overall_score": 3.1,
  "verdict": "conditional"
}}"""

TRUNCATION_LIMITS = {
    "pitch_deck":     3500,
    "financials":     5000,
    "cap_table":      None,
    "revenue_model":  3500,
    "other":          2000,
}

def build_prompts(deal, docs):
    industry = deal.get("industry", "general")
    benchmarks = INDUSTRY_BENCHMARKS.get(industry, INDUSTRY_BENCHMARKS["general"])
    system_prompt = SYSTEM_PROMPT_TEMPLATE.format(
        benchmarks=benchmarks,
        scoring_guide=SCORING_GUIDE,
    )

    parts = [f"## COMPANY: {deal['name']} | INDUSTRY: {industry.upper()}"]

    if deal.get("website_url"):
        parts.append(f"Website: {deal['website_url']}")

    if deal.get("additional_context"):
        parts.append(f"\n## ADDITIONAL CONTEXT PROVIDED BY SUBMITTER\n{deal['additional_context'][:1000]}")

    doc_type_labels = {
        "pitch_deck": "PITCH DECK",
        "financials": "FINANCIAL STATEMENTS / MODEL",
        "cap_table": "CAP TABLE",
        "revenue_model": "REVENUE MODEL",
        "other": "SUPPORTING DOCUMENT",
    }

    for i, doc in enumerate(docs, 1):
        label = doc_type_labels.get(doc["doc_type"], "DOCUMENT")
        text = doc.get("extracted_text") or ""
        limit = TRUNCATION_LIMITS.get(doc["doc_type"])
        if limit and len(text) > limit:
            text = text[:limit] + f"\n[... truncated at {limit} chars ...]"
        if len(text.strip()) < 50:
            text = f"[WARNING: Low-quality extraction — only {len(text)} chars extracted. Treat as insufficient data for this document.]"
        parts.append(f"\n## DOCUMENT {i} — {label}: {doc['filename']}\n{text}")

    user_message = "\n".join(parts)
    return system_prompt, user_message

def build_funding_prompt(deal, analysis_data):
    scorecard = analysis_data.get("scorecard") or []
    green = [s["dimension"] for s in scorecard if s.get("color") == "green"]
    red = [s["dimension"] for s in scorecard if s.get("color") == "red"]
    ue = analysis_data.get("unit_economics") or {}
    arr = (ue.get("arr") or {}).get("value")
    runway = (ue.get("runway_months") or {}).get("value")

    prompt = f"""Company: {deal['name']} | Industry: {deal.get('industry', 'general')}
Overall FDD Score: {analysis_data.get('overall_score', 'N/A')}/5 | Verdict: {analysis_data.get('verdict', 'N/A')}
Key strengths: {', '.join(green) if green else 'none identified'}
Key weaknesses: {', '.join(red) if red else 'none identified'}
ARR: {arr if arr else 'unknown'} | Runway: {runway if runway else 'unknown'} months

Based on this profile, suggest exactly 3 relevant funding sources (VCs, grants, or accelerators) that would be a strong fit. Return only a JSON array with exactly 3 objects:
[
  {{"name": "Fund/grant name", "type": "vc|grant|accelerator", "focus": "what they fund in 1 line", "match_reason": "1 sentence why this fits this specific company", "url": "website URL if well-known, otherwise null"}},
  {{...}},
  {{...}}
]"""
    return prompt
