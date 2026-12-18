
from datetime import datetime, timezone

from flask import Blueprint, jsonify, render_template, request
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.models import db, DeploymentRequest


main = Blueprint("main", __name__)


@main.route("/")
def home():

    return render_template("index.html")


@main.route("/health")
def health_check():

    return jsonify({
        "status": "healthy",
        "application": "Cloud Deployment Platform",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }), 200


@main.route("/ready")
def readiness_check():

    try:
        db.session.execute(text("SELECT 1"))

        return jsonify({
            "status": "ready",
            "database": "connected"
        }), 200

    except SQLAlchemyError:
        db.session.rollback()

        return jsonify({
            "status": "not_ready",
            "database": "disconnected"
        }), 503


@main.route("/api/v1/info")
def application_info():

    return jsonify({
        "application": "Cloud Deployment Platform",
        "version": "1.0.0",
        "environment": "development",
        "language": "Python",
        "framework": "Flask",
        "database": "PostgreSQL"
    }), 200


@main.route("/api/v1/deployments", methods=["POST"])
def create_deployment():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "A valid JSON object is required"
        }), 400

    required_fields = [
        "application_name",
        "environment",
        "version"
    ]

    for field in required_fields:

        if not isinstance(data.get(field), str) or not data[field].strip():
            return jsonify({
                "error": f"{field} is required"
            }), 400

    if data["environment"] not in ["development", "testing", "production"]:
        return jsonify({
            "error": "Invalid environment"
        }), 400

    deployment = DeploymentRequest(
        application_name=data["application_name"].strip(),
        environment=data["environment"],
        version=data["version"].strip()
    )

    try:
        db.session.add(deployment)
        db.session.commit()

        return jsonify({
            "message": "Deployment request created successfully",
            "deployment": deployment.to_dict()
        }), 201

    except SQLAlchemyError:
        db.session.rollback()

        return jsonify({
            "error": "Unable to save deployment request"
        }), 500


@main.route("/api/v1/deployments", methods=["GET"])
def get_deployments():

    deployments = db.session.execute(
        db.select(DeploymentRequest).order_by(
            DeploymentRequest.id.desc()
        )
    ).scalars().all()

    return jsonify({
        "total": len(deployments),
        "deployments": [
            deployment.to_dict()
            for deployment in deployments
        ]
    }), 200


@main.route("/api/v1/deployments/<int:deployment_id>", methods=["GET"])
def get_deployment(deployment_id):

    deployment = db.session.get(
        DeploymentRequest,
        deployment_id
    )

    if deployment is None:
        return jsonify({
            "error": "Deployment request not found"
        }), 404

    return jsonify({
        "deployment": deployment.to_dict()
    }), 200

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
