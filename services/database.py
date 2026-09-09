import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "check.db")

def get_db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS deals (
            id                INTEGER PRIMARY KEY AUTOINCREMENT,
            name              TEXT NOT NULL,
            website_url       TEXT,
            additional_context TEXT,
            industry          TEXT DEFAULT 'general',
            status            TEXT DEFAULT 'draft',
            processing_step   TEXT DEFAULT 'idle',
            error_message     TEXT,
            created_at        TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS deal_documents (
            id                 INTEGER PRIMARY KEY AUTOINCREMENT,
            deal_id            INTEGER NOT NULL REFERENCES deals(id) ON DELETE CASCADE,
            filename           TEXT NOT NULL,
            doc_type           TEXT NOT NULL,
            extracted_text     TEXT,
            extraction_status  TEXT DEFAULT 'pending',
            uploaded_at        TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS deal_analysis (
            id                       INTEGER PRIMARY KEY AUTOINCREMENT,
            deal_id                  INTEGER NOT NULL UNIQUE REFERENCES deals(id) ON DELETE CASCADE,
            scorecard_json           TEXT,
            sections_json            TEXT,
            unit_economics_json      TEXT,
            red_flags_json           TEXT,
            benchmarks_json          TEXT,
            deal_memo_json           TEXT,
            funding_json             TEXT,
            overall_score            REAL,
            verdict                  TEXT,
            created_at               TEXT DEFAULT CURRENT_TIMESTAMP
        );
    """)
    conn.commit()
    conn.close()

def _safe_float(val):
    try:
        return float(val)
    except (TypeError, ValueError):
        return None

# ── DEALS ─────────────────────────────────────────────────────────

def create_deal(name, website_url=None, additional_context=None, industry="general"):
    conn = get_db()
    cur = conn.execute(
        "INSERT INTO deals (name, website_url, additional_context, industry) VALUES (?,?,?,?)",
        (name, website_url, additional_context, industry)
    )
    deal_id = cur.lastrowid
    conn.commit()
    conn.close()
    return deal_id

def get_deal(deal_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM deals WHERE id=?", (deal_id,)).fetchone()
    if not row:
        conn.close()
        return None
    deal = dict(row)
    docs = conn.execute(
        "SELECT * FROM deal_documents WHERE deal_id=? ORDER BY uploaded_at",
        (deal_id,)
    ).fetchall()
    deal["documents"] = [dict(d) for d in docs]
    conn.close()
    return deal

def list_deals():
    conn = get_db()
    rows = conn.execute("SELECT * FROM deals ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def delete_deal(deal_id):
    conn = get_db()
    conn.execute("DELETE FROM deals WHERE id=?", (deal_id,))
    conn.commit()
    conn.close()

def update_deal_status(deal_id, status, step=None, error_message=None):
    conn = get_db()
    if step:
        conn.execute(
            "UPDATE deals SET status=?, processing_step=?, error_message=? WHERE id=?",
            (status, step, error_message, deal_id)
        )
    else:
        conn.execute(
            "UPDATE deals SET status=?, error_message=? WHERE id=?",
            (status, error_message, deal_id)
        )
    conn.commit()
    conn.close()

def update_deal_step(deal_id, step):
    conn = get_db()
    conn.execute("UPDATE deals SET processing_step=? WHERE id=?", (step, deal_id))
    conn.commit()
    conn.close()

# ── DOCUMENTS ─────────────────────────────────────────────────────

def add_document(deal_id, filename, doc_type, extracted_text, extraction_status):
    conn = get_db()
    cur = conn.execute(
        "INSERT INTO deal_documents (deal_id, filename, doc_type, extracted_text, extraction_status) VALUES (?,?,?,?,?)",
        (deal_id, filename, doc_type, extracted_text, extraction_status)
    )
    doc_id = cur.lastrowid
    conn.commit()
    conn.close()
    return doc_id

def delete_document(doc_id):
    conn = get_db()
    conn.execute("DELETE FROM deal_documents WHERE id=?", (doc_id,))
    conn.commit()
    conn.close()

def get_documents(deal_id):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM deal_documents WHERE deal_id=? ORDER BY uploaded_at",
        (deal_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

# ── ANALYSIS ──────────────────────────────────────────────────────

def save_analysis(deal_id, data):
    import json
    conn = get_db()
    conn.execute("""
        INSERT OR REPLACE INTO deal_analysis
        (deal_id, scorecard_json, sections_json, unit_economics_json,
         red_flags_json, benchmarks_json, deal_memo_json, funding_json,
         overall_score, verdict)
        VALUES (?,?,?,?,?,?,?,?,?,?)
    """, (
        deal_id,
        json.dumps(data.get("scorecard")),
        json.dumps(data.get("sections")),
        json.dumps(data.get("unit_economics")),
        json.dumps(data.get("red_flags")),
        json.dumps(data.get("benchmarks")),
        json.dumps(data.get("deal_memo")),
        json.dumps(data.get("funding_suggestions")),
        data.get("overall_score"),
        data.get("verdict"),
    ))
    conn.commit()
    conn.close()

def get_analysis(deal_id):
    import json
    conn = get_db()
    row = conn.execute("SELECT * FROM deal_analysis WHERE deal_id=?", (deal_id,)).fetchone()
    conn.close()
    if not row:
        return None
    result = dict(row)
    for field in ("scorecard_json", "sections_json", "unit_economics_json",
                  "red_flags_json", "benchmarks_json", "deal_memo_json", "funding_json"):
        key = field.replace("_json", "")
        if key == "funding":
            key = "funding_suggestions"
        try:
            result[key] = json.loads(result[field]) if result[field] else None
        except Exception:
            result[key] = None
    return result
