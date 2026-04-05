from flask import Flask, request, jsonify, send_from_directory, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from datetime import datetime
import os
from geoalchemy2 import Geometry
from sqlalchemy import func, create_engine
from sqlalchemy.pool import QueuePool

# ---------------------------
# App + Config
# ---------------------------
app = Flask(__name__)
CORS(app)

# Récupère l'URI depuis les variables d'environnement Render
DATABASE_URL = os.environ.get(
    "SQLALCHEMY_DATABASE_URI",
    "postgresql://postgres:SAD@localhost/zacmbao"  # fallback local uniquement
)

# Fix SSL pour Render : remplace "postgres://" par "postgresql://" si nécessaire
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

# Ajoute sslmode=require si absent (obligatoire sur Render)
if "sslmode" not in DATABASE_URL:
    separator = "&" if "?" in DATABASE_URL else "?"
    DATABASE_URL = DATABASE_URL + separator + "sslmode=require"

app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
app.config['UPLOAD_FOLDER'] = os.environ.get("UPLOAD_FOLDER", "uploads")
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# ✅ FIX PRINCIPAL : reconnexion automatique quand la connexion est morte
# pool_pre_ping : teste la connexion avant chaque utilisation
# pool_recycle  : recycle les connexions après 5 min (avant que Render les tue)
# pool_size / max_overflow : limite les connexions simultanées (plan gratuit limité)
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    "pool_pre_ping": True,
    "pool_recycle": 280,
    "pool_size": 5,
    "max_overflow": 2,
    "pool_timeout": 30,
    "connect_args": {
        "connect_timeout": 10,
        "keepalives": 1,
        "keepalives_idle": 30,
        "keepalives_interval": 10,
        "keepalives_count": 5,
    }
}

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db = SQLAlchemy(app)

# ---------------------------
# Modèle
# ---------------------------
class Signalement(db.Model):
    __tablename__ = "signalement"

    id          = db.Column(db.Integer, primary_key=True)
    type        = db.Column(db.String(50), nullable=False)
    description = db.Column(db.String(255), nullable=True)
    photo       = db.Column(db.String(255), nullable=True)
    date        = db.Column(db.DateTime, default=datetime.utcnow)
    geom        = db.Column(Geometry("POINT", srid=4326))

    def to_dict(self):
        geom_text = db.session.scalar(func.ST_AsText(self.geom)) if self.geom else None
        lat, lng = None, None
        if geom_text:
            coords = geom_text.replace("POINT(", "").replace(")", "").split(" ")
            lng, lat = float(coords[0]), float(coords[1])
        return {
            "id":          self.id,
            "type":        self.type,
            "description": self.description,
            "photo":       self.photo,
            "date":        self.date.isoformat() if self.date else None,
            "geom":        geom_text,
            "latitude":    lat,
            "longitude":   lng
        }

# ---------------------------
# Routes
# ---------------------------
@app.route("/")
def index():
    return render_template("carte_zac_mbao.html")


@app.route("/api/signalements", methods=["POST"])
def creer_signalement():
    try:
        form        = request.form
        type_       = form.get("type")
        description = form.get("description")
        lat         = form.get("latitude")
        lng         = form.get("longitude")

        if not type_ or not lat or not lng:
            return jsonify({"error": "Champs obligatoires manquants : type, latitude, longitude"}), 400

        photo_file     = request.files.get("photo")
        photo_filename = None
        if photo_file:
            photo_filename = f"{datetime.utcnow().timestamp()}_{photo_file.filename}"
            photo_file.save(os.path.join(app.config['UPLOAD_FOLDER'], photo_filename))

        new_signalement = Signalement(
            type=type_,
            description=description,
            photo=photo_filename,
            geom=f"SRID=4326;POINT({lng} {lat})"
        )
        db.session.add(new_signalement)
        db.session.commit()
        return jsonify({"message": "Signalement créé", "id": new_signalement.id}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@app.route("/api/signalements", methods=["GET"])
def lister_signalements():
    try:
        signalements = Signalement.query.all()
        return jsonify([s.to_dict() for s in signalements])
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/uploads/<filename>")
def serve_upload(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


# ---------------------------
# Main
# ---------------------------
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, host="0.0.0.0", port=port)
