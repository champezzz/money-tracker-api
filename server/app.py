import os
from flask import Flask, request, session
from flask_migrate import Migrate
from flask_restful import Api, Resource

from config import db, bcrypt
from models import User, Transaction

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
    "DATABASE_URI", "sqlite:///app.db"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-in-prod")
app.json.compact = False

db.init_app(app)
bcrypt.init_app(app)
migrate = Migrate(app, db)
api = Api(app)


if __name__ == "__main__":
    app.run(port=5555, debug=True)