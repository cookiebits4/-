from flask import Blueprint, request, jsonify
from sqlalchemy import select
from db import SessionLocal
from models import User
from auth import generate_token, problem

bp = Blueprint("sessions", __name__, url_prefix="/api/sessions")

@bp.post("/")
def create_session():
    data = request.get_json(force=True, silent=True) or {}
    username = data.get("username"); password = data.get("password")
    if not username or not password:
        return problem(400, "Invalid input", "username and password required")
    db = SessionLocal()
    try:
        user = db.execute(select(User).where(User.username == username)).scalar_one_or_none()
        if not user or user.password != password:
            return problem(401, "Unauthorized", "Wrong username or password")
        token = generate_token(user)
        return jsonify({"token": token, "user": {"id": user.id_user, "username": user.username, "fullName": user.full_name, "role": user.role}})
    finally:
        db.close()

@bp.delete("/current")
def delete_session():
    return ("", 204)

