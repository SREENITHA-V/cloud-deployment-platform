
import os
from dotenv import load_dotenv
from flask import Flask
from app.models import db

load_dotenv()


def create_app(test_config=None):
    app = Flask(__name__)

    app.config.from_mapping(
        SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL"),
        SQLALCHEMY_TRACK_MODIFICATIONS=False
    )

    # Override configuration when running automated tests
    if test_config is not None:
        app.config.update(test_config)

    db.init_app(app)

    from app import models
    from app.routes import main

    app.register_blueprint(main)

    return app
