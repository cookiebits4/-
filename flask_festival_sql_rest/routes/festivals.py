from flask import Blueprint, request, jsonify, url_for
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from db import SessionLocal
from models import Festival, User
from auth import require_auth, problem

bp = Blueprint("festivals", __name__, url_prefix="/api/festivals")

def festival_to_json(f: Festival):
    return {
        "id": f.id_festival,
        "creationDate": f.creation_date.isoformat() if f.creation_date else None,
        "festivalName": f.festival_name,
        "description": f.description,
        "festivalDate": f.festival_date,
        "venue": f.venue,
        "festivalStates": f.festival_states,
        "organizerUserId": f.id_organizer
    }

@bp.get("/")
def list_festivals():
    db = SessionLocal()
    try:
        page = max(int(request.args.get("page", 1)), 1)
        limit = min(max(int(request.args.get("limit", 20)), 1), 100)
        q = request.args.get("q")
        stmt = select(Festival)
        if q:
            stmt = stmt.where(Festival.festival_name.ilike(f"%{q}%"))
        stmt = stmt.order_by(Festival.creation_date.desc()).offset((page-1)*limit).limit(limit)
        rows = db.execute(stmt).scalars().all()
        return jsonify({"items": [festival_to_json(f) for f in rows], "page": page, "limit": limit})
    finally:
        db.close()

@bp.post("/")
@require_auth(roles=["Organizer"])
def create_festival():
    data = request.get_json(force=True, silent=True) or {}
    required = ["festivalName","description","festivalDate","venue","organizerUserId"]
    missing = [k for k in required if data.get(k) in (None, "", [])]
    if missing:
        return problem(400, "Invalid input", f"Missing: {', '.join(missing)}")
    db = SessionLocal()
    try:
        org = db.get(User, data["organizerUserId"])
        if not org or org.role != "Organizer":
            return problem(400, "Invalid input", "organizerUserId must be a User with role Organizer")
        f = Festival(
            festival_name=data["festivalName"],
            description=data["description"],
            festival_date=int(data["festivalDate"]),
            venue=data["venue"],
            festival_states=data.get("festivalStates","a.CREATED"),
            id_organizer=data["organizerUserId"]
        )
        db.add(f); db.commit(); db.refresh(f)
        resp = jsonify({"festival": festival_to_json(f)}); resp.status_code = 201
        resp.headers["Location"] = url_for("festivals.get_festival", fid=f.id_festival, _external=True)
        return resp
    except IntegrityError:
        db.rollback(); return problem(400, "Invalid input", "festivalName must be unique")
    finally:
        db.close()

@bp.get("/<int:fid>")
def get_festival(fid: int):
    db = SessionLocal()
    try:
        f = db.get(Festival, fid)
        if not f: return problem(404, "Not Found")
        return jsonify({"festival": festival_to_json(f)})
    finally:
        db.close()

@bp.patch("/<int:fid>")
@require_auth(roles=["Organizer","Staff"])
def update_festival(fid: int):
    data = request.get_json(force=True, silent=True) or {}
    db = SessionLocal()
    try:
        f = db.get(Festival, fid)
        if not f: return problem(404, "Not Found")
        if "festivalName" in data and data["festivalName"]:
            f.festival_name = data["festivalName"]
        if "description" in data and data["description"]:
            f.description = data["description"]
        if "festivalDate" in data and data["festivalDate"] is not None:
            f.festival_date = int(data["festivalDate"])
        if "venue" in data and data["venue"]:
            f.venue = data["venue"]
        if "festivalStates" in data and data["festivalStates"]:
            f.festival_states = data["festivalStates"]
        if "organizerUserId" in data and data["organizerUserId"]:
            org = db.get(User, data["organizerUserId"])
            if not org or org.role != "Organizer":
                return problem(400, "Invalid input", "organizerUserId must be an Organizer user")
            f.id_organizer = data["organizerUserId"]
        db.commit(); db.refresh(f)
        return jsonify({"festival": festival_to_json(f)})
    finally:
        db.close()

@bp.delete("/<int:fid>")
@require_auth(roles=["Organizer"])
def delete_festival(fid: int):
    db = SessionLocal()
    try:
        f = db.get(Festival, fid)
        if not f: return problem(404, "Not Found")
        db.delete(f); db.commit()
        return ("", 204)
    finally:
        db.close()

