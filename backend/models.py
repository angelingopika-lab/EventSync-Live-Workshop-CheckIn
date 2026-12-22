
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    event_name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.String(300))


class Session(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    session_name = db.Column(db.String(150), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)


class Participant(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    participant_code = db.Column(
        db.String(50), unique=True, nullable=False
    )
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150))


class Checkin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    participant_id = db.Column(
        db.Integer, db.ForeignKey("participant.id"), nullable=False
    )
    session_id = db.Column(
        db.Integer, db.ForeignKey("session.id"), nullable=False
    )
    checkin_time = db.Column(
        db.DateTime, default=datetime.utcnow
    )
    __table_args__ = (
        db.UniqueConstraint(
            "participant_id", "session_id",
            name="unique_participant_session"
        ),
    )


class AuditEntry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    action = db.Column(db.String(100), nullable=False)
    details = db.Column(db.String(300))
    created_at = db.Column(
        db.DateTime, default=datetime.utcnow
    )
