import json
from threading import Lock

from pathlib import Path

from flask import Flask

def create_app():
    app = Flask(__name__)
    config_path = Path(__file__).resolve().parent.parent / "config.json"
    app.config.update(json.loads(config_path.read_text(encoding="utf-8")))
    initialization_lock = Lock()

    @app.before_request
    def initialize_database():
        if app.extensions.get("database_initialized"):
            return
        with initialization_lock:
            if app.extensions.get("database_initialized"):
                return
            if __package__:
                from .models.database import initialize_database as initialize
            else:
                from models.database import initialize_database as initialize
            initialize()
            app.extensions["database_initialized"] = True

    if __package__:
        from .routes import main
    else:
        from routes import main
    
    app.register_blueprint(main, url_prefix=app.config["routes"]["prefix"])
    return app

app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
        