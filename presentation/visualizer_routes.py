from flask import Blueprint, jsonify, render_template, request

from services.search_visualizer_service import process_visualization


visualizer_pages = Blueprint("visualizer_pages", __name__)


@visualizer_pages.route("/visualizer")
def visualizer_page():
    """Show the campus search visualization page."""
    return render_template("visualizer.html")


@visualizer_pages.route("/api/visualize", methods=["POST"])
def visualize():
    """Return BFS animation data through the visualization service."""
    raw_request = request.get_json(silent=True)
    result = process_visualization(raw_request)

    if result["status"] == "error" and "steps" not in result:
        return jsonify(result), 400

    return jsonify(result)