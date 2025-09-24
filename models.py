# models.py
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Trieuse(db.Model):
    __tablename__ = 'trieuses'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    matricule = db.Column(db.String(50), unique=True, nullable=False)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relation avec les tris
    tris = db.relationship('Tri', backref='trieuse', lazy=True, cascade='all, delete-orphan')

class Tri(db.Model):
    __tablename__ = 'tris'
    
    id = db.Column(db.Integer, primary_key=True)
    type_tri = db.Column(db.String(20), nullable=False)  # 'Manuel', 'Mécanique', 'Contrôle'
    quantite = db.Column(db.Float, nullable=False)  # en kg
    date_tri = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Clé étrangère vers Trieuse
    trieuse_id = db.Column(db.Integer, db.ForeignKey('trieuses.id'), nullable=False)
    
    # Méthode pour calculer la prime d'un tri
    def calculer_prime(self):
        if self.type_tri == 'Manuel':
            return 100 * self.quantite
        elif self.type_tri == 'Mécanique':
            return 150 * self.quantite
        elif self.type_tri == 'Contrôle':
            return 200 * self.quantite
        return 0