from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import os

app = Flask(__name__)

# ─── Config ───
app.config['SECRET_KEY'] = os.environ.get(
    'SECRET_KEY', 'civilint_secret_2024'
)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///civilint.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.config['SESSION_COOKIE_SECURE'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'None'
app.config['SESSION_COOKIE_HTTPONLY'] = True

# Create uploads folder
if not os.path.exists('uploads'):
    os.makedirs('uploads')

# ─── Extensions ───
db = SQLAlchemy(app)

# ─── CORS (Allow Vercel frontend) ───
CORS(app,
     supports_credentials=True,
     origins=[
         "http://127.0.0.1:5500",
         "http://localhost:5500",
         "https://civilint.vercel.app",
         "https://*.vercel.app",
         "*"
     ])

# ─── Blueprints ───
from routes.auth import auth_bp
from routes.complaints import complaints_bp
app.register_blueprint(auth_bp)
app.register_blueprint(complaints_bp)

# ─── Create Tables ───
with app.app_context():
    db.create_all()
    print("✅ Database ready!")

if __name__ == '__main__':
    app.run(debug=True, port=5000)
