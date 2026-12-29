from flask import Flask, jsonify
from flask_cors import CORS
from config import SECRET_KEY, DEBUG
from database import init_db
from routes.auth import bp as auth_bp
from routes.coupons import bp as coupons_bp
from routes.dashboard import bp as dashboard_bp
from routes.reminders import bp as reminders_bp

app=Flask(__name__)
app.config["SECRET_KEY"]=SECRET_KEY or "development-only-change-me"
CORS(app)
app.register_blueprint(auth_bp,url_prefix="/api")
app.register_blueprint(coupons_bp,url_prefix="/api")
app.register_blueprint(dashboard_bp,url_prefix="/api")
app.register_blueprint(reminders_bp,url_prefix="/api")

@app.get("/api/health")
def health(): return jsonify(status="ok")

@app.errorhandler(404)
def missing(_): return jsonify(error="Not found"),404
@app.errorhandler(500)
def server(_): return jsonify(error="Internal server error"),500

init_db()
if __name__=="__main__": app.run(host="0.0.0.0",port=5000,debug=DEBUG)
