import os
from flask import Flask, request, session, jsonify
from flask_migrate import Migrate
from flask_restful import Api, Resource
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError

from config import db, bcrypt
from models import User, Transaction
from schemas import user_schema, transaction_schema, transactions_schema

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


@app.before_request
def check_if_logged_in():
    open_routes = ["signup", "login", "check_session"]
    if request.endpoint not in open_routes and not session.get("user_id"):
        return jsonify({"errors": ["Unauthorized"]}), 401


class Signup(Resource):
    def post(self):
        data = request.get_json() or {}
        username = (data.get("username") or "").strip()
        password = data.get("password")
        password_confirmation = data.get("password_confirmation")

        if not username or not password:
            return {"errors": ["Username and password are required."]}, 422

        if password != password_confirmation:
            return {"errors": ["Passwords do not match."]}, 422

        user = User(username=username)
        user.password_hash = password

        try:
            db.session.add(user)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return {"errors": ["Username already taken."]}, 422

        session["user_id"] = user.id
        return user_schema.dump(user), 201


class Login(Resource):
    def post(self):
        data = request.get_json() or {}
        username = (data.get("username") or "").strip()
        password = data.get("password") or ""

        user = User.query.filter_by(username=username).first()
        if user and user.authenticate(password):
            session["user_id"] = user.id
            return user_schema.dump(user), 200

        return {"errors": ["Invalid username or password."]}, 401


class CheckSession(Resource):
    def get(self):
        user_id = session.get("user_id")
        user = db.session.get(User, user_id) if user_id else None
        if user:
            return user_schema.dump(user), 200
        return {"errors": ["Unauthorized"]}, 401


class Logout(Resource):
    def delete(self):
        session.pop("user_id", None)
        return {}, 204


class Transactions(Resource):
    def get(self):
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 10, type=int)

        pagination = (
            Transaction.query.filter_by(user_id=session["user_id"])
            .order_by(Transaction.transaction_date.desc())
            .paginate(page=page, per_page=per_page, error_out=False)
        )

        return {
            "transactions": transactions_schema.dump(pagination.items),
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total,
            "pages": pagination.pages,
        }, 200

    def post(self):
        data = request.get_json() or {}
        data.pop("user_id", None)

        try:
            validated = transaction_schema.load(data)
            transaction = Transaction(**validated, user_id=session["user_id"])
            db.session.add(transaction)
            db.session.commit()
        except ValidationError as err:
            return {"errors": err.messages}, 422
        except ValueError as err:
            db.session.rollback()
            return {"errors": [str(err)]}, 422

        return transaction_schema.dump(transaction), 201


class TransactionByID(Resource):
    def patch(self, id):
        transaction = Transaction.query.filter_by(
            id=id, user_id=session["user_id"]
        ).first()
        if not transaction:
            return {"errors": ["Transaction not found."]}, 404

        data = request.get_json() or {}
        data.pop("user_id", None)
        data.pop("id", None)

        try:
            validated = transaction_schema.load(data, partial=True)
            for key, value in validated.items():
                setattr(transaction, key, value)
            db.session.commit()
        except ValidationError as err:
            return {"errors": err.messages}, 422
        except ValueError as err:
            db.session.rollback()
            return {"errors": [str(err)]}, 422

        return transaction_schema.dump(transaction), 200

    def delete(self, id):
        transaction = Transaction.query.filter_by(
            id=id, user_id=session["user_id"]
        ).first()
        if not transaction:
            return {"errors": ["Transaction not found."]}, 404

        db.session.delete(transaction)
        db.session.commit()
        return {}, 204


api.add_resource(Signup, "/signup", endpoint="signup")
api.add_resource(Login, "/login", endpoint="login")
api.add_resource(CheckSession, "/check_session", endpoint="check_session")
api.add_resource(Logout, "/logout", endpoint="logout")
api.add_resource(Transactions, "/transactions", endpoint="transactions")
api.add_resource(TransactionByID, "/transactions/<int:id>", endpoint="transaction_by_id")


if __name__ == "__main__":
    app.run(port=5555, debug=True)