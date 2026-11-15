from flask import Blueprint, jsonify, render_template, request

from services.campus_service import get_options, process_request

pages = Blueprint("pages", __name__)


@pages.route("/")
def home():
    """Shows the main page."""
    return render_template("index.html")


@pages.route("/api/options")
def options():
    """Sends the choices the form needs (roles, places, groups and so on)."""
    return jsonify(get_options())


@pages.route("/api/process", methods=["POST"])
def process():
    """Receives a request as JSON and sends back the final response."""
    raw_request = request.get_json(silent=True)
    return jsonify(process_request(raw_request))
