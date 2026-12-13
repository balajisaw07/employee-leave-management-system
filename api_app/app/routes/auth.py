from flask import Blueprint, jsonify, request, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity

from .. import db
from ..models import Employee
from ...services.auth_service import create_user_token


auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    password = data.get("password", "")

    employee = Employee.query.filter_by(email=email).first()
    if not employee or not employee.is_active or not employee.check_password(password):
        current_app.logger.warning("Authentication failed for email=%s", email)
        return jsonify({"error": "Invalid email or password"}), 401

    token = create_user_token(employee)
    current_app.logger.info("Authentication success user_id=%s role=%s", employee.id, employee.role)
    return jsonify({"access_token": token, "user": employee.to_dict()}), 200


@auth_bp.get("/me")
@jwt_required()
def me():
    user_id = int(get_jwt_identity())
    employee = db.session.get(Employee, user_id)
    if not employee or not employee.is_active:
        return jsonify({"error": "Account is unavailable"}), 401
    return jsonify({"user": employee.to_dict()}), 200
