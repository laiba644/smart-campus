from flask import Blueprint, jsonify, render_template, request

from services.campus_service import get_options, process_request
from services.search_comparison_service import process_comparison


pages = Blueprint("pages", __name__)


@pages.route("/")
def home():
    """Show the main page."""
    return render_template("index.html")


@pages.route("/comparison")
def comparison_page():
    """Show the search algorithm comparison page."""
    return render_template("comparison.html")


@pages.route("/api/options")
def options():
    """Send the choices needed by the request form."""
    return jsonify(get_options())


@pages.route("/api/process", methods=["POST"])
def process():
    """Process a campus request received as JSON."""
    raw_request = request.get_json(silent=True)
    return jsonify(process_request(raw_request))


@pages.route("/api/compare", methods=["POST"])
def compare():
    """Run the search comparison through the service layer."""
    raw_request = request.get_json(silent=True)
    result = process_comparison(raw_request)

    if result["status"] == "error":
        return jsonify(result), 400

    return jsonify(result)