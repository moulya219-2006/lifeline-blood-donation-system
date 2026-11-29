from datetime import datetime, date
from app import db

BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]

class Donor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    gender = db.Column(db.String(20), nullable=False)
    blood_group = db.Column(db.String(3), nullable=False, index=True)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120), nullable=True)
    city = db.Column(db.String(80), nullable=False, index=True)
    available = db.Column(db.Boolean, default=True, nullable=False)
    last_donation = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    donations = db.relationship("Donation", backref="donor", cascade="all, delete-orphan")

class BloodRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(100), nullable=False)
    blood_group = db.Column(db.String(3), nullable=False, index=True)
    units = db.Column(db.Integer, nullable=False)
    hospital = db.Column(db.String(120), nullable=False)
    city = db.Column(db.String(80), nullable=False, index=True)
    contact = db.Column(db.String(20), nullable=False)
    required_date = db.Column(db.Date, nullable=False)
    urgency = db.Column(db.String(20), nullable=False, default="Normal")
    notes = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), nullable=False, default="Pending")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Donation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    donor_id = db.Column(db.Integer, db.ForeignKey("donor.id"), nullable=False)
    donation_date = db.Column(db.Date, nullable=False)
    units = db.Column(db.Float, nullable=False, default=1.0)
    location = db.Column(db.String(120), nullable=False)
    notes = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
