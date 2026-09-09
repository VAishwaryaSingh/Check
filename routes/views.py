from flask import Blueprint, render_template, redirect, url_for, abort
from services.database import get_deal, list_deals, get_analysis
from services.fdd_analyzer import has_api_key

views_bp = Blueprint("views", __name__)

@views_bp.route("/")
def index():
    return render_template("index.html")

@views_bp.route("/analyse")
def analyse():
    return render_template("analyse.html", mode="fdd")

@views_bp.route("/deal-memo")
def deal_memo():
    return render_template("analyse.html", mode="memo")

@views_bp.route("/deals")
def deals_list():
    deals = list_deals()
    return render_template("deals.html", deals=deals)

@views_bp.route("/deals/<int:deal_id>/processing")
def processing(deal_id):
    deal = get_deal(deal_id)
    if not deal:
        abort(404)
    if deal["status"] == "complete":
        return redirect(url_for("views.report", deal_id=deal_id))
    return render_template("processing.html", deal=deal)

@views_bp.route("/deals/<int:deal_id>/report")
def report(deal_id):
    deal = get_deal(deal_id)
    if not deal:
        abort(404)
    if deal["status"] != "complete":
        return redirect(url_for("views.processing", deal_id=deal_id))
    analysis = get_analysis(deal_id)
    return render_template("report.html", deal=deal, analysis=analysis, has_api_key=has_api_key())
