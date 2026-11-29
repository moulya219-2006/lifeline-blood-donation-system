import pytest
from app import create_app, db
from app.models import Donor

@pytest.fixture()
def client():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite://",
        "SECRET_KEY": "test-secret",
    })
    with app.test_client() as client:
        yield client
    with app.app_context():
        db.session.remove()
        db.drop_all()

def test_dashboard_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Dashboard overview" in response.data

def test_donor_registration(client):
    response = client.post("/donors/new", data={
        "name": "Test Donor", "age": "24", "gender": "Female",
        "blood_group": "O+", "phone": "9876543210", "email": "test@example.com",
        "city": "Bengaluru", "available": "yes"
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Test Donor" in response.data

def test_invalid_donor_age_is_rejected(client):
    response = client.post("/donors/new", data={
        "name": "Underage", "age": "16", "gender": "Female",
        "blood_group": "O+", "phone": "9876543210", "city": "Bengaluru",
        "available": "yes"
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"18" in response.data
