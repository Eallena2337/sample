from flask import Blueprint, jsonify
from utils import auth_required, expiry_status
from models import coupon_query

bp=Blueprint("dashboard",__name__)
@bp.get("/dashboard")
@auth_required
def dashboard(user):
    coupons=coupon_query(user["id"])
    statuses=[expiry_status(c["expiry_date"],bool(c["is_used"])) for c in coupons]
    return jsonify(total=len(coupons),active=statuses.count("active"),used=statuses.count("used"),
                   expired=statuses.count("expired"),expiring_soon=statuses.count("expiring-soon"),
                   recently_added=coupons[:5])

@bp.get("/calendar")
@auth_required
def calendar(user):
    return jsonify(events=[{"title":c["title"],"date":c["expiry_date"],"brand":c["brand"]}
                           for c in coupon_query(user["id"],order="c.expiry_date ASC") if not c["is_used"]])

