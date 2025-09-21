from flask import Blueprint, request, jsonify, url_for
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from db import SessionLocal
from models import Performance, Artist, Staff
from auth import require_auth, problem

bp = Blueprint("performances", __name__, url_prefix="/api/performances")

def performance_to_json(p: Performance):
    return {
        "id": p.id_performance,
        "creationDate": p.creation_date.isoformat() if p.creation_date else None,
        "performanceName": p.performance_name,
        "description": p.description,
        "genre": p.genre,
        "duration": p.duration,
        "bandMembers": p.band_members,
        "role": p.role,
        "artistId": p.id_artist,
        "staffId": p.id_staff
    }

@bp.get("/")
def list_performances():
    db = SessionLocal()
    try:
        page = max(int(request.args.get("page", 1)), 1)
        limit = min(max(int(request.args.get("limit", 20)), 1), 100)
        stmt = select(Performance).order_by(Performance.creation_date.desc()).offset((page-1)*limit).limit(limit)
        rows = db.execute(stmt).scalars().all()
        return jsonify({"items":[performance_to_json(p) for p in rows], "page":page, "limit":limit})
    finally:
        db.close()

@bp.post("/")
@require_auth(roles=["Artist"])
def create_performance():
    data = request.get_json(force=True, silent=True) or {}
    required = ["performanceName","description","genre","duration","bandMembers","artistId"]
    missing = [k for k in required if data.get(k) in (None, "", [])]
    if missing:
        return problem(400, "Invalid input", f"Missing: {', '.join(missing)}")
    db = SessionLocal()
    try:
        artist = db.get(Artist, data["artistId"])
        if not artist:
            return problem(400, "Invalid input", "artistId invalid")
        staff_id = data.get("staffId")
        if staff_id is not None and staff_id != "" and db.get(Staff, staff_id) is None:
            return problem(400, "Invalid input", "staffId invalid")
        p = Performance(
            performance_name=data["performanceName"],
            description=data["description"],
            genre=data["genre"],
            duration=int(data["duration"]),
            band_members=data["bandMembers"],
            role=data.get("role","a.CREATED"),
            id_artist=data["artistId"],
            id_staff=staff_id if staff_id not in ("", None) else None
        )
        db.add(p); db.commit(); db.refresh(p)
        resp = jsonify({"performance": performance_to_json(p)}); resp.status_code = 201
        resp.headers["Location"] = url_for("performances.get_performance", pid=p.id_performance, _external=True)
        return resp
    except IntegrityError:
        db.rollback(); return problem(400, "Invalid input", "performanceName must be unique")
    finally:
        db.close()

@bp.get("/<int:pid>")
def get_performance(pid: int):
    db = SessionLocal()
    try:
        p = db.get(Performance, pid)
        if not p: return problem(404, "Not Found")
        return jsonify({"performance": performance_to_json(p)})
    finally:
        db.close()

@bp.patch("/<int:pid>")
@require_auth(roles=["Artist"])
def update_performance(pid: int):
    data = request.get_json(force=True, silent=True) or {}
    db = SessionLocal()
    try:
        p = db.get(Performance, pid)
        if not p: return problem(404, "Not Found")
        if "performanceName" in data and data["performanceName"]:
            p.performance_name = data["performanceName"]
        if "description" in data and data["description"]:
            p.description = data["description"]
        if "genre" in data and data["genre"]:
            p.genre = data["genre"]
        if "duration" in data and data["duration"] is not None:
            p.duration = int(data["duration"])
        if "bandMembers" in data and data["bandMembers"] is not None:
            p.band_members = data["bandMembers"]
        if "role" in data and data["role"]:
            p.role = data["role"]
        if "artistId" in data and data["artistId"]:
            artist = db.get(Artist, data["artistId"])
            if not artist:
                return problem(400, "Invalid input", "artistId invalid")
            p.id_artist = data["artistId"]
        if "staffId" in data:
            staff_id = data["staffId"]
            if staff_id not in ("", None) and db.get(Staff, staff_id) is None:
                return problem(400, "Invalid input", "staffId invalid")
            p.id_staff = staff_id if staff_id not in ("", None) else None
        db.commit(); db.refresh(p)
        return jsonify({"performance": performance_to_json(p)})
    finally:
        db.close()

@bp.delete("/<int:pid>")
@require_auth(roles=["Artist"])
def delete_performance(pid: int):
    db = SessionLocal()
    try:
        p = db.get(Performance, pid)
        if not p: return problem(404, "Not Found")
        db.delete(p); db.commit()
        return ("", 204)
    finally:
        db.close()

