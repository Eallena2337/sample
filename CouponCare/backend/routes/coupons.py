from flask import Blueprint, request, jsonify
from utils import auth_required
from models import *
from database import connect
from datetime import date

bp=Blueprint("coupons",__name__)

@bp.get("/coupons")
@auth_required
def all(user):
    q=request.args; where=""; args=[]
    if q.get("brand"): where+=" AND c.brand LIKE ?"; args.append("%"+q["brand"]+"%")
    if q.get("category"): where+=" AND cat.name=?"; args.append(q["category"])
    if q.get("search"): where+=" AND (c.title LIKE ? OR c.code LIKE ?)"; args += ["%"+q["search"]+"%"]*2
    order="c.expiry_date ASC" if q.get("sort")=="expiry" else "c.created_at DESC"
    return jsonify(coupons=coupon_query(user["id"],where,args,order))

@bp.post("/coupons")
@auth_required
def create(user):
    d=request.get_json(silent=True) or {}
    required=["title","brand","code","discount","expiry_date"]
    if any(not str(d.get(k,"")).strip() for k in required): return jsonify(error="Required fields missing"),400
    try: date.fromisoformat(d["expiry_date"])
    except ValueError: return jsonify(error="expiry_date must be YYYY-MM-DD"),400
    cid=create_coupon(user["id"],d); return jsonify(id=cid,message="Coupon added"),201

@bp.get("/coupons/<int:cid>")
@auth_required
def get(user,cid):
    c=coupon_by_id(user["id"],cid); return (jsonify(coupon=c) if c else (jsonify(error="Not found"),404))

@bp.put("/coupons/<int:cid>")
@auth_required
def edit(user,cid):
    d=request.get_json(silent=True) or {}
    if not coupon_by_id(user["id"],cid): return jsonify(error="Not found"),404
    update_coupon(user["id"],cid,d); return jsonify(message="Coupon updated")

@bp.delete("/coupons/<int:cid>")
@auth_required
def delete(user,cid):
    return jsonify(message="Coupon deleted") if delete_coupon(user["id"],cid) else (jsonify(error="Not found"),404)

@bp.post("/coupons/<int:cid>/used")
@auth_required
def used(user,cid):
    d=request.get_json(silent=True) or {}; used=bool(d.get("used",True))
    if not coupon_by_id(user["id"],cid): return jsonify(error="Not found"),404
    set_used(user["id"],cid,used); return jsonify(message="Usage updated")

@bp.post("/coupons/<int:cid>/favourite")
@auth_required
def favourite(user,cid):
    d=request.get_json(silent=True) or {}
    with connect() as con:
        cur=con.execute("UPDATE coupons SET is_favourite=? WHERE user_id=? AND id=?", (int(bool(d.get("favourite",True))),user["id"],cid))
    return jsonify(message="Favourite updated") if cur.rowcount else (jsonify(error="Not found"),404)

@bp.get("/usage-history")
@auth_required
def history(user):
    with connect() as con:
        rows=con.execute("""SELECT h.*,c.title,c.brand,c.code FROM usage_history h JOIN coupons c ON c.id=h.coupon_id
                         WHERE h.user_id=? ORDER BY h.used_at DESC""",(user["id"],)).fetchall()
    return jsonify(history=[dict(r) for r in rows])

