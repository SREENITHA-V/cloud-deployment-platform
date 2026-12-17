
from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class DeploymentRequest(db.Model):

    __tablename__ = "deployment_requests"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    application_name = db.Column(
        db.String(100),
        nullable=False
    )

    environment = db.Column(
        db.String(50),
        nullable=False
    )

    version = db.Column(
        db.String(50),
        nullable=False
    )

    status = db.Column(
        db.String(30),
        nullable=False,
        default="pending"
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    def to_dict(self):
        return {
            "id": self.id,
            "application_name": self.application_name,
            "environment": self.environment,
            "version": self.version,
            "status": self.status,
            "created_at": self.created_at.isoformat()
        }
