from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False) # New field
    role = db.Column(db.String(20), nullable=False) # 'driver' or 'admin'

class TripRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    driver_name = db.Column(db.String(80))
    start_time = db.Column(db.DateTime, default=datetime.utcnow)
    end_time = db.Column(db.DateTime)
    simulated_hours = db.Column(db.Float, default=0.0)
    harsh_events = db.Column(db.Integer, default=0)
    risk_score = db.Column(db.Float, default=0.0)
    baseline_at_start = db.Column(db.Float, default=0.0) # <--- ADD THIS
    verdict = db.Column(db.String(200))
    status = db.Column(db.String(20), default='active') # 'active' or 'crashed'
    