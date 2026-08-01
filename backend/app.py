from flask import Flask, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "frontend"))

app = Flask(__name__)
app.config["SECRET_KEY"] = "civilint_secret_2024"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///civilint.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = os.path.join(BASE_DIR, "uploads")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

if not os.path.exists(app.config["UPLOAD_FOLDER"]):
    os.makedirs(app.config["UPLOAD_FOLDER"])

db = SQLAlchemy(app)
CORS(app, supports_credentials=True)
sys.modules.setdefault("app", sys.modules[__name__])

from routes.auth import auth_bp
from routes.complaints import complaints_bp

app.register_blueprint(auth_bp)
app.register_blueprint(complaints_bp)


@app.get("/")
def home():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.get("/<path:filename>")
def frontend_file(filename):
    allowed_files = {
        "index.html",
        "login.html",
        "register.html",
        "dashboard.html",
        "report.html",
        "admin.html",
        "css/style.css",
    }
    if filename in allowed_files:
        return send_from_directory(FRONTEND_DIR, filename)
    return {"error": "Not found"}, 404


@app.get("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


with app.app_context():
    db.create_all()
    print("Database ready!")


if __name__ == "__main__":
    app.run(debug=True, port=5000)
