import os
import json
import threading
import anthropic

from services.database import (
    get_deal, get_documents, update_deal_status, update_deal_step, save_analysis
)
from services.prompt_builder import build_prompts, build_funding_prompt


def resolve_key(request_api_key=None):
    key = (request_api_key or "").strip() or os.environ.get("ANTHROPIC_API_KEY", "")
    return key if key and key != "your-api-key-here" else None


def has_api_key(request_api_key=None):
    return bool(resolve_key(request_api_key))


def extract_json_from_response(text):
    text = text.strip()
    try:
        return json.loads(text)
    except Exception:
        pass
    # strip markdown fences
    if "```" in text:
        import re
        m = re.search(r"```(?:json)?\s*([\s\S]+?)```", text)
        if m:
            try:
                return json.loads(m.group(1).strip())
            except Exception:
                pass
    # find outermost { }
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        try:
            return json.loads(text[start:end + 1])
        except Exception:
            pass
    return None


def run_analysis_job(deal_id, api_key=None):
    try:
        update_deal_status(deal_id, "processing", step="extracting")
        deal = get_deal(deal_id)
        docs = get_documents(deal_id)

        update_deal_step(deal_id, "analyzing")
        system_prompt, user_message = build_prompts(deal, docs)

        client = anthropic.Anthropic(api_key=resolve_key(api_key))
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=16000,
            system=system_prompt,
            messages=[{"role": "user", "content": user_message}],
        )
        raw = response.content[0].text
        parsed = extract_json_from_response(raw)

        if parsed is None:
            reason = "Response truncated (hit max_tokens). " if response.stop_reason == "max_tokens" else ""
            update_deal_status(deal_id, "error", error_message=(reason + raw[:800]))
            return

        # Call 2 — funding suggestions
        update_deal_step(deal_id, "funding")
        funding_prompt = build_funding_prompt(deal, parsed)
        funding_response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=800,
            messages=[{"role": "user", "content": funding_prompt}],
        )
        funding_raw = funding_response.content[0].text
        funding_data = extract_json_from_response(funding_raw)
        if isinstance(funding_data, list):
            parsed["funding_suggestions"] = funding_data
        else:
            parsed["funding_suggestions"] = []

        save_analysis(deal_id, parsed)
        update_deal_status(deal_id, "complete", step="complete")

    except Exception as e:
        update_deal_status(deal_id, "error", error_message=str(e)[:800])


def start_analysis(deal_id, api_key=None):
    t = threading.Thread(target=run_analysis_job, args=(deal_id, api_key), daemon=True)
    t.start()
