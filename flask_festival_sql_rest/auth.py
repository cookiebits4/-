from functools import wraps
from flask import request, jsonify, g
import jwt
from datetime import datetime, timedelta
from config import Config

def generate_token(user):
    payload = {
        "sub": user.id_user,
        "username": user.username,
        "role": user.role,
        "exp": datetime.utcnow() + timedelta(hours=8)
    }
    return jwt.encode(payload, Config.JWT_SECRET, algorithm="HS256")

def problem(status, title, detail=None, type_url=None):
    payload = {"type": type_url or f"https://httpstatuses.com/{status}","title": title,"status": status}
    if detail: payload["detail"] = detail
    resp = jsonify(payload); resp.status_code = status
    return resp

def require_auth(roles=None):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            auth_header = request.headers.get("Authorization", "")
            token = auth_header.split(" ")[1] if auth_header.startswith("Bearer ") else None
            if not token:
                return problem(401, "Unauthorized", "Token not provided")
            try:
                decoded = jwt.decode(token, Config.JWT_SECRET, algorithms=["HS256"])
                g.user = decoded
                if roles and decoded.get("role") not in roles:
                    return problem(403, "Forbidden", "Insufficient role")
            except jwt.ExpiredSignatureError:
                return problem(401, "Unauthorized", "Token expired")
            except jwt.InvalidTokenError:
                return problem(401, "Unauthorized", "Invalid token")
            return f(*args, **kwargs)
        return wrapper
    return decorator

