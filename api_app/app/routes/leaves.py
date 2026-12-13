from datetime import datetime

from flask import Blueprint, jsonify, request, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from sqlalchemy import and_

from .. import db, cache
from ..models import Employee, LeaveRequest


leaves_bp = Blueprint("leaves", __name__)


def identity():
    return int(get_jwt_identity()), get_jwt().get("role")


def parse_date(value, field):
    if not value:
        raise ValueError(f"{field} is required")
    try:
        return datetime.strptime(str(value), "%Y-%m-%d").date()
    except ValueError:
        raise ValueError(f"{field} must use YYYY-MM-DD")


def clear_leave_caches():
    cache.clear()


@leaves_bp.get("")
@jwt_required()
def list_leaves():
    user_id, role = identity()
    status = request.args.get("status")
    employee_id = request.args.get("employee_id", type=int)

    cache_key = f"leaves:{role}:{user_id}:{status or 'all'}:{employee_id or 'all'}"

    if role == "Admin":
        @cache.cached(timeout=60, key_prefix=cache_key)
        def admin_list():
            query = LeaveRequest.query
            if status:
                if status not in ("Pending", "Approved", "Rejected"):
                    return None
                query = query.filter_by(status=status)
            if employee_id:
                query = query.filter_by(employee_id=employee_id)
            rows = query.order_by(LeaveRequest.created_at.desc()).all()
            return jsonify({"items": [row.to_dict() for row in rows]}), 200
        return admin_list()

    @cache.cached(timeout=60, key_prefix=cache_key)
    def employee_list():
        query = LeaveRequest.query.filter_by(employee_id=user_id)
        if status:
            if status not in ("Pending", "Approved", "Rejected"):
                return None
            query = query.filter_by(status=status)
        rows = query.order_by(LeaveRequest.created_at.desc()).all()
        return jsonify({"items": [row.to_dict() for row in rows]}), 200
    return employee_list()


@leaves_bp.post("")
@jwt_required()
def create_leave():
    user_id, role = identity()
    if role != "Employee":
        current_app.logger.warning("Authorization denied: role=%s tried to create leave user_id=%s", role, user_id)
        return jsonify({"error": "Only employees can create leave requests"}), 403

    data = request.get_json(silent=True) or {}
    leave_type = str(data.get("leave_type", "")).strip()
    reason = str(data.get("reason", "")).strip()
    try:
        start_date = parse_date(data.get("start_date"), "start_date")
        end_date = parse_date(data.get("end_date"), "end_date")
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    if not leave_type:
        return jsonify({"error": "leave_type is required"}), 400
    if not reason:
        return jsonify({"error": "reason is required"}), 400
    if end_date < start_date:
        return jsonify({"error": "end_date must not precede start_date"}), 400

    leave = LeaveRequest(employee_id=user_id, leave_type=leave_type,
                         start_date=start_date, end_date=end_date,
                         reason=reason, status="Pending")
    db.session.add(leave)
    db.session.commit()
    clear_leave_caches()
    current_app.logger.info("Leave created request_id=%s actor_id=%s", leave.id, user_id)
    return jsonify({"item": leave.to_dict()}), 201


@leaves_bp.get("/<int:leave_id>")
@jwt_required()
def get_leave(leave_id):
    user_id, role = identity()
    leave = db.session.get(LeaveRequest, leave_id)
    if not leave:
        return jsonify({"error": "Leave request not found"}), 404
    if role != "Admin" and leave.employee_id != user_id:
        current_app.logger.warning("Ownership denied actor_id=%s request_id=%s", user_id, leave_id)
        return jsonify({"error": "Leave request not found"}), 404
    return jsonify({"item": leave.to_dict()}), 200


@leaves_bp.route("/<int:leave_id>", methods=["PUT", "PATCH"])
@jwt_required()
def update_leave(leave_id):
    user_id, role = identity()
    leave = db.session.get(LeaveRequest, leave_id)
    if not leave:
        return jsonify({"error": "Leave request not found"}), 404
    if role != "Employee" or leave.employee_id != user_id:
        current_app.logger.warning("Unauthorized update actor_id=%s request_id=%s role=%s", user_id, leave_id, role)
        return jsonify({"error": "You cannot update this leave request"}), 403
    if leave.status != "Pending":
        return jsonify({"error": "Only Pending requests can be updated"}), 400

    data = request.get_json(silent=True) or {}
    allowed = ("leave_type", "start_date", "end_date", "reason")
    if any(field in data for field in ("status", "admin_comment", "employee_id")):
        return jsonify({"error": "Status and admin_comment cannot be changed"}), 400

    try:
        if "start_date" in data:
            leave.start_date = parse_date(data["start_date"], "start_date")
        if "end_date" in data:
            leave.end_date = parse_date(data["end_date"], "end_date")
    except ValueError as exc:
        db.session.rollback()
        return jsonify({"error": str(exc)}), 400

    if leave.end_date < leave.start_date:
        db.session.rollback()
        return jsonify({"error": "end_date must not precede start_date"}), 400

    for field in ("leave_type", "reason"):
        if field in data:
            value = str(data[field]).strip()
            if not value:
                db.session.rollback()
                return jsonify({"error": f"{field} is required"}), 400
            setattr(leave, field, value)

    db.session.commit()
    clear_leave_caches()
    current_app.logger.info("Leave updated request_id=%s actor_id=%s", leave.id, user_id)
    return jsonify({"item": leave.to_dict()}), 200


@leaves_bp.delete("/<int:leave_id>")
@jwt_required()
def cancel_leave(leave_id):
    user_id, role = identity()
    leave = db.session.get(LeaveRequest, leave_id)
    if not leave:
        return jsonify({"error": "Leave request not found"}), 404
    if role != "Employee" or leave.employee_id != user_id:
        current_app.logger.warning("Unauthorized cancellation actor_id=%s request_id=%s", user_id, leave_id)
        return jsonify({"error": "You cannot cancel this leave request"}), 403
    if leave.status != "Pending":
        return jsonify({"error": "Only Pending requests can be cancelled"}), 400

    db.session.delete(leave)
    db.session.commit()
    clear_leave_caches()
    current_app.logger.info("Leave cancelled request_id=%s actor_id=%s", leave_id, user_id)
    return jsonify({"message": "Leave request cancelled"}), 200


@leaves_bp.patch("/<int:leave_id>/decision")
@jwt_required()
def decide_leave(leave_id):
    user_id, role = identity()
    if role != "Admin":
        current_app.logger.warning("Authorization denied: employee_id=%s tried decision on request_id=%s", user_id, leave_id)
        return jsonify({"error": "Admin role required"}), 403

    leave = db.session.get(LeaveRequest, leave_id)
    if not leave:
        return jsonify({"error": "Leave request not found"}), 404
    if leave.status != "Pending":
        return jsonify({"error": "Only Pending requests can receive a decision"}), 400

    data = request.get_json(silent=True) or {}
    status = data.get("status")
    if status not in ("Approved", "Rejected"):
        return jsonify({"error": "status must be Approved or Rejected"}), 400

    leave.status = status
    leave.admin_comment = str(data.get("admin_comment", "")).strip() or None
    db.session.commit()
    clear_leave_caches()
    current_app.logger.info("Leave decided request_id=%s actor_id=%s status=%s", leave.id, user_id, status)
    return jsonify({"item": leave.to_dict()}), 200
