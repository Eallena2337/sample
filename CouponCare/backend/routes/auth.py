from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from models import find_user_by_email, create_user, find_user_by_token
from database import connect
import secrets

bp=Blueprint("auth",__name__)

@bp.post("/register")
def register():
    d=request.get_json(silent=True) or {}
    name=d.get("name","").strip(); email=d.get("email","").strip().lower(); password=d.get("password","")
    if not name or "@" not in email or len(password)<8: return jsonify(error="Name, valid email and 8+ character password required"),400
    if find_user_by_email(email): return jsonify(error="Email already registered"),409
    token=secrets.token_urlsafe(32)
    create_user(name,email,generate_password_hash(password),token)
    return jsonify(message="Registered",token=token),201

@bp.post("/login")
def login():
    d=request.get_json(silent=True) or {}; user=find_user_by_email(d.get("email","").lower())
    if not user or not check_password_hash(user["password_hash"],d.get("password","")): return jsonify(error="Invalid credentials"),401
    token=secrets.token_urlsafe(32)
    with connect() as con: con.execute("UPDATE users SET auth_token=? WHERE id=?", (token,user["id"]))
    return jsonify(message="Logged in",token=token)

@bp.post("/logout")
def logout():
    token=request.headers.get("Authorization","").replace("Bearer ","",1); user=find_user_by_token(token)
    if user:
        with connect() as con: con.execute("UPDATE users SET auth_token=NULL WHERE id=?",(user["id"],))
    return jsonify(message="Logged out")

