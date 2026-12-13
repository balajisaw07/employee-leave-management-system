import requests
from flask import Blueprint, jsonify, redirect, render_template, request, session, url_for, current_app


client_bp = Blueprint("client", __name__)


def api(method, path, data=None, params=None):
    token = session.get("api_token")
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    try:
        response = requests.request(
            method,
            f"{current_app.config['API_BASE_URL']}{path}",
            json=data,
            params=params,
            headers=headers,
            timeout=5,
        )
        payload = response.json() if response.content else {}
        return response.status_code, payload
    except requests.RequestException:
        current_app.logger.error("API request failed method=%s path=%s", method, path)
        return 503, {"error": "API service is unavailable"}


def signed_in():
    return bool(session.get("api_token") and session.get("user"))


def role_required(role):
    if not signed_in():
        return False
    return session["user"]["role"] == role


@client_bp.get("/")
def index():
    if signed_in():
        return redirect(url_for("client.dashboard"))
    return redirect(url_for("client.login"))


@client_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        if signed_in():
            return redirect(url_for("client.dashboard"))
        return render_template("login.html")

    status, payload = api("POST", "/api/auth/login", {
        "email": request.get_json(silent=True).get("email") if request.is_json else request.form.get("email"),
        "password": request.get_json(silent=True).get("password") if request.is_json else request.form.get("password"),
    })
    if status == 200:
        session.clear()
        session["api_token"] = payload["access_token"]
        session["user"] = payload["user"]
        current_app.logger.info("Client login success user_id=%s role=%s", payload["user"]["id"], payload["user"]["role"])
        return jsonify({"ok": True, "redirect": url_for("client.dashboard")}), 200

    current_app.logger.warning("Client login failed")
    return jsonify(payload), status


@client_bp.post("/logout")
def logout():
    user = session.get("user")
    session.clear()
    if user:
        current_app.logger.info("Client logout user_id=%s", user["id"])
    return jsonify({"ok": True, "redirect": url_for("client.login")}), 200


@client_bp.get("/dashboard")
def dashboard():
    if not signed_in():
        return redirect(url_for("client.login"))
    return render_template("dashboard.html", user=session["user"])


@client_bp.get("/api/leaves")
def leave_list():
    if not signed_in():
        return jsonify({"error": "Authentication required"}), 401
    status, payload = api("GET", "/api/leaves", params=request.args.to_dict(flat=True))
    if status == 401:
        session.clear()
    return jsonify(payload), status


@client_bp.post("/api/leaves")
def leave_create():
    if not signed_in():
        return jsonify({"error": "Authentication required"}), 401
    if not role_required("Employee"):
        return jsonify({"error": "Only employees can create leave requests"}), 403
    data = request.get_json(silent=True) or {}
    status, payload = api("POST", "/api/leaves", data)
    if status == 401:
        session.clear()
    return jsonify(payload), status


@client_bp.route("/api/leaves/<int:leave_id>", methods=["PUT", "PATCH", "DELETE"])
def leave_mutate(leave_id):
    if not signed_in():
        return jsonify({"error": "Authentication required"}), 401
    if request.method == "DELETE":
        status, payload = api("DELETE", f"/api/leaves/{leave_id}")
    else:
        status, payload = api(request.method, f"/api/leaves/{leave_id}", request.get_json(silent=True) or {})
    if status == 401:
        session.clear()
    return jsonify(payload), status


@client_bp.patch("/api/leaves/<int:leave_id>/decision")
def leave_decide(leave_id):
    if not signed_in():
        return jsonify({"error": "Authentication required"}), 401
    if not role_required("Admin"):
        return jsonify({"error": "Admin role required"}), 403
    status, payload = api("PATCH", f"/api/leaves/{leave_id}/decision", request.get_json(silent=True) or {})
    if status == 401:
        session.clear()
    return jsonify(payload), status
