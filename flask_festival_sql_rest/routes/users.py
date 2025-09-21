from flask import Blueprint, request, jsonify, url_for
from sqlalchemy.exc import IntegrityError
from db import SessionLocal
from models import User, Artist, Organizer, Staff, Visitor
from auth import problem

bp = Blueprint("users", __name__, url_prefix="/api/users")

def user_to_json(u: User):
    return {"id": u.id_user,"username": u.username,"fullName": u.full_name,"role": u.role}

@bp.post("/")
def create_user():
    data = request.get_json(force=True, silent=True) or {}
    username = data.get("username"); password = data.get("password")
    full_name = data.get("fullName") or data.get("full_name"); role = data.get("role")
    if not username or not password or not role:
        return problem(400, "Invalid input", "username, password, role required")
    db = SessionLocal()
    try:
        user = User(username=username, password=password, full_name=full_name or "", role=role)
        db.add(user); db.flush()
        if role == "Artist":
            db.add(Artist(id_user=user.id_user))
        elif role == "Organizer":
            db.add(Organizer(id_user=user.id_user))
        elif role == "Staff":
            db.add(Staff(id_user=user.id_user))
        elif role == "Visitor":
            db.add(Visitor(id_user=user.id_user))
        else:
            return problem(400, "Invalid input", "role must be one of Artist, Organizer, Staff, Visitor")
        db.commit(); db.refresh(user)
        resp = jsonify({"user": user_to_json(user)}); resp.status_code = 201
        resp.headers["Location"] = url_for("users.get_user", uid=user.id_user, _external=True)
        return resp
    except IntegrityError:
        db.rollback(); return problem(400, "Invalid input", "Username may already exist")
    finally:
        db.close()

@bp.get("/<int:uid>")
def get_user(uid: int):
    db = SessionLocal()
    try:
        u = db.get(User, uid)
        if not u: return problem(404, "Not Found")
        return jsonify({"user": user_to_json(u)})
    finally:
        db.close()

