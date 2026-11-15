from flask import Flask

from presentation.routes import pages


def create_app():
    """Creates the Flask app and connects the page routes."""
    app = Flask(
        __name__,
        template_folder="presentation/templates",
        static_folder="presentation/static",
    )
    app.json.sort_keys = False
    app.register_blueprint(pages)
    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000)
