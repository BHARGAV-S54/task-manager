from datetime import datetime, timezone

from datetime import datetime, timezone

from flask import Blueprint, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app import db
from app.models import Task

tasks_bp = Blueprint("tasks", __name__)


@tasks_bp.route("/")
@login_required
def dashboard():
    return render_template("dashboard.html")


@tasks_bp.route("/tasks", methods=["POST"])
@login_required
def add_task():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    priority = request.form.get("priority", "Medium")
    if title:
        task = Task(
            user_id=current_user.id,
            title=title,
            description=description,
            priority=priority,
        )
        db.session.add(task)
        db.session.commit()
        from app.socket.events import notify_task_created
        notify_task_created(task, current_user.id)
    return redirect(url_for("tasks.dashboard"))


@tasks_bp.route("/tasks/<int:task_id>/edit", methods=["POST"])
@login_required
def edit_task(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    task.title = request.form.get("title", task.title).strip()
    task.description = request.form.get("description", task.description).strip()
    task.priority = request.form.get("priority", task.priority)
    task.status = request.form.get("status", task.status)
    task.updated_at = datetime.now(timezone.utc)
    db.session.commit()
    from app.socket.events import notify_task_updated
    notify_task_updated(task, current_user.id)
    return redirect(url_for("tasks.dashboard"))


@tasks_bp.route("/tasks/<int:task_id>/delete", methods=["POST"])
@login_required
def delete_task(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    db.session.delete(task)
    db.session.commit()
    from app.socket.events import notify_task_deleted
    notify_task_deleted(task_id, current_user.id)
    return redirect(url_for("tasks.dashboard"))
