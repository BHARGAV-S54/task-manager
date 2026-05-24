from flask import request
from flask_login import current_user
from flask_socketio import emit, join_room

from app import socketio


@socketio.on("connect")
def handle_connect():
    if current_user.is_authenticated:
        join_room(str(current_user.id))
        emit("notification", {"message": "Connected to live updates"})


def notify_task_created(task, user_id):
    socketio.emit(
        "task_created",
        {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "priority": task.priority,
            "status": task.status,
        },
        room=str(user_id),
    )


def notify_task_updated(task, user_id):
    socketio.emit(
        "task_updated",
        {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "priority": task.priority,
            "status": task.status,
        },
        room=str(user_id),
    )


def notify_task_deleted(task_id, user_id):
    socketio.emit("task_deleted", {"id": task_id}, room=str(user_id))
