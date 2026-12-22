
from flask import Blueprint, request, jsonify
from backend.models import (
    db, Event, AuditEntry, Participant, Session, Checkin
)
import uuid

event_bp = Blueprint("events", __name__)


# CREATE EVENT
@event_bp.route("/api/events", methods=["POST"])
def create_event():
    data = request.get_json(silent=True) or {}

    event_name = data.get("event_name", "").strip()
    description = data.get("description", "").strip()

    if not event_name:
        return jsonify({
            "status": "error",
            "message": "Event name is required"
        }), 400

    event = Event(
        event_name=event_name,
        description=description
    )

    db.session.add(event)
    db.session.flush()

    db.session.add(AuditEntry(
        action="Event Created",
        details=f"Event ID: {event.id}"
    ))

    db.session.commit()

    return jsonify({
        "status": "success",
        "event_id": event.id,
        "event_name": event.event_name
    }), 201


# GET EVENTS
@event_bp.route("/api/events", methods=["GET"])
def get_events():
    events = Event.query.all()

    return jsonify([
        {
            "id": e.id,
            "event_name": e.event_name,
            "description": e.description
        }
        for e in events
    ])


# REGISTER PARTICIPANT
@event_bp.route("/api/participants", methods=["POST"])
def register_participant():
    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    email = data.get("email", "").strip()

    if not name or not email:
        return jsonify({
            "status": "error",
            "message": "Name and email are required"
        }), 400

    if Participant.query.filter_by(email=email).first():
        return jsonify({
            "status": "error",
            "message": "Email already registered"
        }), 409

    code = "EVT-" + uuid.uuid4().hex[:8].upper()

    participant = Participant(
        participant_code=code,
        name=name,
        email=email
    )

    db.session.add(participant)
    db.session.add(AuditEntry(
        action="Participant Registered",
        details=f"Participant: {name}"
    ))

    db.session.commit()

    return jsonify({
        "status": "success",
        "message": "Registration successful",
        "participant_code": code,
        "name": name
    }), 201


# GET PARTICIPANTS
@event_bp.route("/api/participants", methods=["GET"])
def get_participants():
    participants = Participant.query.all()

    return jsonify([
        {
            "id": p.id,
            "name": p.name,
            "email": p.email,
            "participant_code": p.participant_code
        }
        for p in participants
    ])


# CREATE SESSION
@event_bp.route("/api/sessions", methods=["POST"])
def create_session():
    data = request.get_json(silent=True) or {}

    session_name = data.get("session_name", "").strip()
    capacity = data.get("capacity", 0)

    if not session_name:
        return jsonify({
            "status": "error",
            "message": "Session name is required"
        }), 400

    try:
        capacity = int(capacity)
        if capacity <= 0:
            raise ValueError
    except (ValueError, TypeError):
        return jsonify({
            "status": "error",
            "message": "Capacity must be a positive number"
        }), 400

    session = Session(
        session_name=session_name,
        capacity=capacity
    )

    db.session.add(session)
    db.session.flush()

    db.session.add(AuditEntry(
        action="Session Created",
        details=f"Session ID: {session.id}"
    ))

    db.session.commit()

    return jsonify({
        "status": "success",
        "session_id": session.id,
        "session_name": session.session_name,
        "capacity": session.capacity
    }), 201


# GET SESSIONS
@event_bp.route("/api/sessions", methods=["GET"])
def get_sessions():
    sessions = Session.query.all()

    return jsonify([
        {
            "id": s.id,
            "session_name": s.session_name,
            "capacity": s.capacity
        }
        for s in sessions
    ])


# PARTICIPANT CHECK-IN
@event_bp.route("/api/checkin", methods=["POST"])
def participant_checkin():
    data = request.get_json(silent=True) or {}

    code = data.get("participant_code", "").strip()
    session_id = data.get("session_id")

    if not code or session_id is None:
        return jsonify({
            "status": "error",
            "message": "Participant code and session ID are required"
        }), 400

    participant = Participant.query.filter_by(
        participant_code=code
    ).first()

    if not participant:
        return jsonify({
            "status": "error",
            "message": "Invalid participant code"
        }), 404

    session = db.session.get(Session, session_id)

    if not session:
        return jsonify({
            "status": "error",
            "message": "Session not found"
        }), 404

    existing = Checkin.query.filter_by(
        participant_id=participant.id,
        session_id=session.id
    ).first()

    if existing:
        return jsonify({
            "status": "error",
            "message": "Participant already checked in"
        }), 409

    attendance = Checkin.query.filter_by(
        session_id=session.id
    ).count()

    if attendance >= session.capacity:
        return jsonify({
            "status": "error",
            "message": "Session is full"
        }), 409

    checkin = Checkin(
        participant_id=participant.id,
        session_id=session.id
    )

    db.session.add(checkin)
    db.session.add(AuditEntry(
        action="Participant Checked In",
        details=f"Participant code: {code}"
    ))

    db.session.commit()

    return jsonify({
        "status": "success",
        "message": "Check-in successful",
        "participant": participant.name,
        "session": session.session_name
    }), 201


# GET CHECK-IN RECORDS
@event_bp.route("/api/checkin", methods=["GET"])
def get_checkins():
    records = Checkin.query.all()

    return jsonify([
        {
            "id": c.id,
            "participant": c.participant_id,
            "session": c.session_id,
            "checkin_time": c.checkin_time.isoformat()
        }
        for c in records
    ])
