from datetime import datetime, timezone

from flask import Blueprint, jsonify, request
from flask_login import current_user, login_required

from app import db
from app.models import Task

api_bp = Blueprint("api", __name__)


def _serialize(task):
    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "priority": task.priority,
        "status": task.status,
        "created_at": task.created_at.isoformat() if task.created_at else None,
        "updated_at": task.updated_at.isoformat() if task.updated_at else None,
    }


@api_bp.route("/tasks", methods=["GET"])
@login_required
def get_tasks():
    tasks = Task.query.filter_by(user_id=current_user.id).order_by(Task.created_at.desc()).all()
    return jsonify([_serialize(t) for t in tasks])


@api_bp.route("/tasks", methods=["POST"])
@login_required
def create_task():
    data = request.get_json(force=True)
    task = Task(
        user_id=current_user.id,
        title=data.get("title", "").strip(),
        description=data.get("description", "").strip(),
        priority=data.get("priority", "Medium"),
    )
    db.session.add(task)
    db.session.commit()
    from app.socket.events import notify_task_created
    notify_task_created(task, current_user.id)
    return jsonify(_serialize(task)), 201


@api_bp.route("/tasks/<int:task_id>", methods=["PUT"])
@login_required
def update_task(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    data = request.get_json(force=True)
    task.title = data.get("title", task.title).strip()
    task.description = data.get("description", task.description).strip()
    task.priority = data.get("priority", task.priority)
    task.status = data.get("status", task.status)
    task.updated_at = datetime.now(timezone.utc)
    db.session.commit()
    from app.socket.events import notify_task_updated
    notify_task_updated(task, current_user.id)
    return jsonify(_serialize(task))


@api_bp.route("/tasks/<int:task_id>", methods=["DELETE"])
@login_required
def delete_task(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    db.session.delete(task)
    db.session.commit()
    from app.socket.events import notify_task_deleted
    notify_task_deleted(task_id, current_user.id)
    return jsonify({"message": "Task deleted"}), 200
