# Check

A free financial due diligence (FDD) tool for startup founders and investors — upload pitch decks, financials, and cap tables, and get back an AI-generated health scorecard, deal memo, and funding analysis.

**Live:** [check-u7lf.onrender.com](https://check-u7lf.onrender.com)

## Features

- **Upload & parse** — pitch decks, financials, cap tables as PDF, CSV, XLSX, or DOCX.
- **Financial Health Scorecard** — automated read on the deal's financial standing, with red flags surfaced up front.
- **Unit economics dashboard** — key metrics visualised with charts.
- **Deal memo** — follows the Hub Deal Memo Template V3.0 structure investors expect.
- **Industry benchmarking** — compares the deal against sector norms.
- **Funding suggestions** — AI-generated guidance on funding strategy and next steps.
- **Excel export** — a 5-sheet workbook of the full analysis to take offline.

## Bring your own API key

Uploading and browsing deals works for everyone with no setup. Running an AI analysis calls Claude, so this project runs on a **bring-your-own-key** model: click **API Key** in the nav and paste your own [Anthropic API key](https://console.anthropic.com/settings/keys). It's stored only in your browser (`localStorage`) and sent along with your own analysis requests — never saved on the server.

## Running locally

```bash
pip install -r requirements.txt
python3 app.py
```

The app runs at `http://127.0.0.1:5002`.

For local testing without opening the in-browser key modal each time, you can set a fallback key in `.env`:

```
ANTHROPIC_API_KEY=sk-ant-...
```

## Deploying

The included `render.yaml` lets [Render](https://render.com) auto-configure a free web service: **New → Blueprint → select this repo → Apply**. No API key needs to be set there — it's BYOK, so nothing secret to configure. Free-tier instances sleep after ~15 minutes idle and take ~30-50s to wake on the next request.

**Known limitation:** OCR on scanned PDFs/images (`pytesseract`/`pdf2image`) needs system binaries not present on Render's default runtime, so it fails gracefully rather than crashing — text-based PDFs, CSV/XLSX/DOCX all work fine either way.

## Stack

Python 3.11 + Flask + gunicorn + SQLite + pdfplumber + openpyxl + Vanilla JS + the Anthropic API (Claude).

## Disclaimer

This is an educational/portfolio tool for exploring FDD workflows. It is not a substitute for professional due diligence, legal advice, or licensed financial analysis.
