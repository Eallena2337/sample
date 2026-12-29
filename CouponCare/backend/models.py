from database import connect

def row_dict(row): return dict(row) if row else None

def find_user_by_email(email):
    with connect() as con: return row_dict(con.execute("SELECT * FROM users WHERE email=?", (email.lower(),)).fetchone())

def find_user_by_token(token):
    with connect() as con: return row_dict(con.execute("SELECT * FROM users WHERE auth_token=?", (token,)).fetchone())

def create_user(name, email, password_hash, token):
    with connect() as con:
        cur=con.execute("INSERT INTO users(name,email,password_hash,auth_token) VALUES(?,?,?,?)",
                        (name,email.lower(),password_hash,token))
        con.execute("INSERT INTO notification_settings(user_id) VALUES(?)",(cur.lastrowid,))
        return cur.lastrowid

def coupon_query(user_id, where="", args=(), order="created_at DESC"):
    with connect() as con:
        sql=f"""SELECT c.*, cat.name category FROM coupons c LEFT JOIN categories cat ON cat.id=c.category_id
                WHERE c.user_id=? {where} ORDER BY {order}"""
        return [row_dict(r) for r in con.execute(sql,(user_id,*args)).fetchall()]

def coupon_by_id(user_id, coupon_id):
    with connect() as con:
        return row_dict(con.execute("""SELECT c.*,cat.name category FROM coupons c LEFT JOIN categories cat ON cat.id=c.category_id
                                  WHERE c.user_id=? AND c.id=?""",(user_id,coupon_id)).fetchone())

def create_coupon(user_id,data):
    with connect() as con:
        cur=con.execute("""INSERT INTO coupons(user_id,category_id,title,brand,code,discount,minimum_purchase,expiry_date,description,terms)
        VALUES(?,?,?,?,?,?,?,?,?,?)""",(user_id,data.get("category_id"),data["title"],data["brand"],data["code"],data["discount"],
        data.get("minimum_purchase",0),data["expiry_date"],data.get("description"),data.get("terms")))
        return cur.lastrowid

def update_coupon(user_id,coupon_id,data):
    fields=["category_id","title","brand","code","discount","minimum_purchase","expiry_date","description","terms"]
    values=[data.get(k) for k in fields]
    with connect() as con:
        cur=con.execute(f"""UPDATE coupons SET category_id=?,title=?,brand=?,code=?,discount=?,minimum_purchase=?,
                         expiry_date=?,description=?,terms=?,updated_at=CURRENT_TIMESTAMP
                         WHERE user_id=? AND id=?""",(*values,user_id,coupon_id))
        return cur.rowcount

def delete_coupon(user_id,coupon_id):
    with connect() as con: return con.execute("DELETE FROM coupons WHERE user_id=? AND id=?", (user_id,coupon_id)).rowcount

def set_used(user_id,coupon_id,used):
    with connect() as con:
        cur=con.execute("""UPDATE coupons SET is_used=?,used_at=CASE WHEN ?=1 THEN CURRENT_TIMESTAMP ELSE NULL END
                           WHERE user_id=? AND id=?""",(int(used),int(used),user_id,coupon_id))
        if used and cur.rowcount: con.execute("INSERT INTO usage_history(coupon_id,user_id) VALUES(?,?)",(coupon_id,user_id))
        return cur.rowcount

