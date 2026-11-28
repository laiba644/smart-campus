from flask import Flask

from presentation.routes import pages
from presentation.visualizer_routes import visualizer_pages


def create_app():
    """Create the Flask app and register its page blueprints."""
    app = Flask(
        __name__,
        template_folder="presentation/templates",
        static_folder="presentation/static",
    )

    app.json.sort_keys = False
    app.register_blueprint(pages)
    app.register_blueprint(visualizer_pages)

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000)