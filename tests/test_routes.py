
import pytest

from app import create_app
from app.models import db


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SQLALCHEMY_TRACK_MODIFICATIONS": False
    })

    with app.app_context():
        db.create_all()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()

def test_home_page(client):
    response = client.get("/")

    assert response.status_code == 200


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_readiness_endpoint(client):
    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json["status"] == "ready"


def test_application_info(client):
    response = client.get("/api/v1/info")

    assert response.status_code == 200
    assert response.json["application"] == "Cloud Deployment Platform"
    assert response.json["language"] == "Python"


def test_create_deployment(client):
    payload = {
        "application_name": "Payment Service",
        "environment": "development",
        "version": "1.0.0"
    }

    response = client.post(
        "/api/v1/deployments",
        json=payload
    )

    assert response.status_code == 201


def test_get_deployments(client):
    payload = {
        "application_name": "Payment Service",
        "environment": "development",
        "version": "1.0.0"
    }

    client.post("/api/v1/deployments", json=payload)

    response = client.get("/api/v1/deployments")

    assert response.status_code == 200
    assert "Payment Service" in response.get_data(as_text=True)


def test_get_single_deployment(client):
    payload = {
        "application_name": "Payment Service",
        "environment": "development",
        "version": "1.0.0"
    }

    client.post("/api/v1/deployments", json=payload)

    response = client.get("/api/v1/deployments/1")

    assert response.status_code == 200


def test_invalid_deployment(client):
    payload = {
        "application_name": "Payment Service"
    }

    response = client.post(
        "/api/v1/deployments",
        json=payload
    )

    assert response.status_code == 400


def test_missing_deployment(client):
    response = client.get("/api/v1/deployments/999")

    assert response.status_code == 404
