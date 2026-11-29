import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv

load_dotenv()
db = SQLAlchemy()

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.getenv("SECRET_KEY", "dev-change-this-secret"),
        SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL", "sqlite:///blood_donation.db"),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )
    if test_config:
        app.config.update(test_config)
    db.init_app(app)

    from app.routes import main
    app.register_blueprint(main)

    with app.app_context():
        from app import models
        db.create_all()
        # Seed realistic demo data only when the database is empty.
        if models.Donor.query.count() == 0:
            demo = [
                models.Donor(name="Aarav Sharma", age=25, gender="Male", blood_group="O+",
                             phone="9876543210", email="aarav@example.com", city="Bengaluru",
                             available=True, last_donation=None),
                models.Donor(name="Ananya Rao", age=29, gender="Female", blood_group="A+",
                             phone="9876501234", email="ananya@example.com", city="Mysuru",
                             available=True, last_donation=None),
                models.Donor(name="Rahul Kumar", age=32, gender="Male", blood_group="B+",
                             phone="9988776655", email="rahul@example.com", city="Bengaluru",
                             available=False, last_donation=None),
                models.Donor(name="Meera Nair", age=23, gender="Female", blood_group="AB-",
                             phone="9123456780", email="meera@example.com", city="Tumakuru",
                             available=True, last_donation=None),
            ]
            db.session.add_all(demo)
            db.session.commit()
    return app
