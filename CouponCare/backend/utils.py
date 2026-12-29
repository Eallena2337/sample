from datetime import date, datetime, timezone
from functools import wraps
from flask import request, jsonify
from models import find_user_by_token

def auth_required(fn):
    @wraps(fn)
    def inner(*args,**kwargs):
        token=request.headers.get("Authorization","").replace("Bearer ","",1)
        user=find_user_by_token(token) if token else None
        if not user: return jsonify(error="Authentication required"),401
        return fn(user,*args,**kwargs)
    return inner

def expiry_status(expiry, used=False):
    if used: return "used"
    d=date.fromisoformat(expiry)
    today=datetime.now(timezone.utc).date()
    if d<today: return "expired"
    if d-today<=__import__("datetime").timedelta(days=7): return "expiring-soon"
    return "active"

