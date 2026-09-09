import os
from flask import Blueprint, request, jsonify
from services.database import (
    create_deal, get_deal, list_deals, delete_deal,
    add_document, delete_document, get_documents,
    update_deal_status, get_analysis
)
from services.document_parser import extract_text
from services.fdd_analyzer import start_analysis, has_api_key
from services.excel_exporter import export_deal

api_bp = Blueprint("api", __name__)

ALLOWED_TYPES = {"pdf", "csv", "xlsx", "xls", "docx", "png", "jpg", "jpeg"}
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")

# ── DEALS ─────────────────────────────────────────────────────────

@api_bp.route("/api/deals", methods=["GET"])
def get_deals():
    return jsonify(list_deals())

@api_bp.route("/api/deals", methods=["POST"])
def new_deal():
    data = request.get_json() or {}
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "Company name is required"}), 400
    deal_id = create_deal(
        name=name,
        website_url=data.get("website_url") or None,
        additional_context=data.get("additional_context") or None,
        industry=data.get("industry") or "general",
    )
    return jsonify({"id": deal_id, "name": name}), 201

@api_bp.route("/api/deals/<int:deal_id>", methods=["GET"])
def get_deal_detail(deal_id):
    deal = get_deal(deal_id)
    if not deal:
        return jsonify({"error": "Not found"}), 404
    return jsonify(deal)

@api_bp.route("/api/deals/<int:deal_id>", methods=["DELETE"])
def remove_deal(deal_id):
    delete_deal(deal_id)
    return jsonify({"ok": True})

# ── DOCUMENTS ─────────────────────────────────────────────────────

@api_bp.route("/api/deals/<int:deal_id>/upload", methods=["POST"])
def upload_document(deal_id):
    deal = get_deal(deal_id)
    if not deal:
        return jsonify({"error": "Deal not found"}), 404

    f = request.files.get("file")
    if not f or f.filename == "":
        return jsonify({"error": "No file provided"}), 400

    ext = f.filename.rsplit(".", 1)[-1].lower() if "." in f.filename else ""
    if ext not in ALLOWED_TYPES:
        return jsonify({"error": f"File type .{ext} not supported"}), 400

    doc_type = (request.form.get("doc_type") or "other").strip()
    if doc_type not in ("pitch_deck", "financials", "cap_table", "revenue_model", "other"):
        doc_type = "other"

    try:
        file_bytes = f.read()
        extracted = extract_text(file_bytes, f.filename)
        status = "complete" if len(extracted.strip()) >= 20 else "failed"
    except Exception as e:
        extracted = ""
        status = "failed"

    doc_id = add_document(deal_id, f.filename, doc_type, extracted, status)
    return jsonify({
        "id": doc_id,
        "filename": f.filename,
        "doc_type": doc_type,
        "extraction_status": status,
        "char_count": len(extracted),
    }), 201

@api_bp.route("/api/deals/<int:deal_id>/documents/<int:doc_id>", methods=["DELETE"])
def remove_document(deal_id, doc_id):
    delete_document(doc_id)
    return jsonify({"ok": True})

# ── ANALYSIS ──────────────────────────────────────────────────────

@api_bp.route("/api/deals/<int:deal_id>/analyze", methods=["POST"])
def analyze_deal(deal_id):
    data = request.get_json(silent=True) or {}
    api_key = data.get("api_key")
    if not has_api_key(api_key):
        return jsonify({"error": "api_key_required"}), 400
    deal = get_deal(deal_id)
    if not deal:
        return jsonify({"error": "Deal not found"}), 404
    if deal["status"] == "processing":
        return jsonify({"status": "already_processing"}), 200
    update_deal_status(deal_id, "processing", step="extracting")
    start_analysis(deal_id, api_key=api_key)
    return jsonify({"status": "processing"}), 202

STEP_LABELS = {
    "idle":       "Preparing...",
    "extracting": "Extracting document text...",
    "analyzing":  "Running financial analysis (15–25 sec)...",
    "funding":    "Finding funding matches...",
    "complete":   "Analysis complete",
}

@api_bp.route("/api/deals/<int:deal_id>/status", methods=["GET"])
def deal_status(deal_id):
    deal = get_deal(deal_id)
    if not deal:
        return jsonify({"error": "Not found"}), 404
    step = deal.get("processing_step") or "idle"
    return jsonify({
        "status": deal["status"],
        "step": step,
        "step_label": STEP_LABELS.get(step, "Processing..."),
        "error_message": deal.get("error_message"),
    })

@api_bp.route("/api/deals/<int:deal_id>/results", methods=["GET"])
def deal_results(deal_id):
    deal = get_deal(deal_id)
    if not deal or deal["status"] != "complete":
        return jsonify({"error": "Analysis not complete"}), 404
    analysis = get_analysis(deal_id)
    return jsonify(analysis)

# ── EXPORT ────────────────────────────────────────────────────────

@api_bp.route("/api/deals/<int:deal_id>/export/excel", methods=["GET"])
def export_excel(deal_id):
    deal = get_deal(deal_id)
    if not deal:
        return jsonify({"error": "Not found"}), 404
    analysis = get_analysis(deal_id)
    if not analysis:
        return jsonify({"error": "No analysis available"}), 404
    return export_deal(deal, analysis)
