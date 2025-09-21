from flask import Flask, request, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from datetime import datetime
import os
from geoalchemy2 import Geometry

# ---------------------------
# App + Config
# ---------------------------
app = Flask("_name_")
CORS(app, resources={r"/": {"origins": ""}})

# Charger la configuration depuis config.py
app.config.from_pyfile("config.py")

# S'assurer que le dossier upload existe
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db = SQLAlchemy(app)

# ---------------------------
# Modèle
# ---------------------------
class Signalement(db.Model):
    _tablename_ = "signalement"

    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(50), nullable=False)
    description = db.Column(db.String(255), nullable=True)
    photo = db.Column(db.String(255), nullable=True)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    geom = db.Column(Geometry("POINT", srid=4326))

    def to_dict(self):
        geom_text = None
        lat = None
        lng = None
        if self.geom is not None:
            geom_text = db.session.scalar(self.geom.ST_AsText())
            coords = geom_text.replace("POINT(", "").replace(")", "").split(" ")
            lng = float(coords[0])
            lat = float(coords[1])

        return {
            "id": self.id,
            "type": self.type,
            "description": self.description,
            "photo": self.photo,
            "date": self.date.isoformat() if self.date else None,
            "geom": geom_text,
            "latitude": lat,
            "longitude": lng
        }

# ---------------------------
# Route POST signalement
# ---------------------------
@app.route("/api/signalements", methods=["POST"])
def creer_signalement():
    try:
        form = request.form
        type_ = form.get("type")
        description = form.get("description")
        lat = form.get("latitude")
        lng = form.get("longitude")

        if not type_ or not lat or not lng:
            return jsonify({"error": "Champs obligatoires manquants: type, latitude, longitude"}), 400

        photo_file = request.files.get("photo")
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

# ---------------------------
# Route GET signalements
# ---------------------------
@app.route("/api/signalements", methods=["GET"])
def lister_signalements():
    try:
        signalements = Signalement.query.all()
        return jsonify([s.to_dict() for s in signalements])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ---------------------------
# Route pour servir les photos
# ---------------------------
@app.route("/uploads/<filename>")
def serve_upload(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# ---------------------------
# Main
# ---------------------------
if "_name_" == "_main_":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
