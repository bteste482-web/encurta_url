from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Link(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    link_original = db.Column(db.String(255), nullable=False, unique=True)
    link_encurtado = db.Column(db.String(255), nullable=False, unique=True)