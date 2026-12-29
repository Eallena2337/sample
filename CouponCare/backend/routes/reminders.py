from flask import Blueprint, request, jsonify
from utils import auth_required
from database import connect
from models import coupon_query
from datetime import date, datetime, timezone

bp=Blueprint("reminders",__name__)

@bp.get("/notification-settings")
@auth_required
def get_settings(user):
    with connect() as con:
        row=con.execute("SELECT * FROM notification_settings WHERE user_id=?",(user["id"],)).fetchone()
    return jsonify(settings=dict(row) if row else {"enabled":1,"reminder_7":1,"reminder_3":1,"reminder_0":1})

@bp.put("/notification-settings")
@auth_required
def put_settings(user):
    d=request.get_json(silent=True) or {}
    with connect() as con:
        con.execute("""INSERT INTO notification_settings(user_id,enabled,reminder_7,reminder_3,reminder_0)
                       VALUES(?,?,?,?,?) ON CONFLICT(user_id) DO UPDATE SET enabled=excluded.enabled,
                       reminder_7=excluded.reminder_7,reminder_3=excluded.reminder_3,reminder_0=excluded.reminder_0""",
                    (user["id"],int(bool(d.get("enabled",1))),int(bool(d.get("reminder_7",1))),
                     int(bool(d.get("reminder_3",1))),int(bool(d.get("reminder_0",1)))))
    return jsonify(message="Notification settings updated")

@bp.post("/reminders/check")
@auth_required
def check(user):
    with connect() as con:
        settings=con.execute("SELECT * FROM notification_settings WHERE user_id=?",(user["id"],)).fetchone()
    if not settings or not settings["enabled"]: return jsonify(reminders=[])
    today=datetime.now(timezone.utc).date(); created=[]
    for coupon in coupon_query(user["id"]):
        if coupon["is_used"]: continue
        days=(date.fromisoformat(coupon["expiry_date"])-today).days
        day={7:"reminder_7",3:"reminder_3",0:"reminder_0"}.get(days)
        if not day or not settings[day]: continue
        with connect() as con:
            cur=con.execute("INSERT OR IGNORE INTO reminders(coupon_id,user_id,reminder_day) VALUES(?,?,?)",
                            (coupon["id"],user["id"],days))
            if cur.rowcount: created.append({"coupon_id":coupon["id"],"title":coupon["title"],"expiry_date":coupon["expiry_date"],"days":days})
    return jsonify(reminders=created)
