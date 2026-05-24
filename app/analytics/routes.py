from flask import Blueprint, jsonify, render_template
from flask_login import login_required, current_user
import numpy as np
import pandas as pd

from app import db
from app.models import Task

analytics_bp = Blueprint("analytics", __name__)


def _compute_stats(user_id):
    tasks = Task.query.filter_by(user_id=user_id).all()
    if not tasks:
        return {
            "total": 0, "completed": 0, "pending": 0,
            "in_progress": 0, "completion_pct": 0.0,
            "priority_distribution": {}, "tasks_per_day": [],
        }
    data = [
        {
            "priority": t.priority,
            "status": t.status,
            "created_at": t.created_at,
        }
        for t in tasks
    ]
    df = pd.DataFrame(data)
    total = len(df)
    completed = int((df["status"] == "Done").sum())
    pending = int((df["status"] == "Pending").sum())
    in_progress = int((df["status"] == "In Progress").sum())
    completion_pct = round(float(np.divide(completed, total) * 100), 1) if total else 0.0
    priority_dist = df["priority"].value_counts().to_dict()
    priority_dist = {str(k): int(v) for k, v in priority_dist.items()}
    df["date"] = pd.to_datetime(df["created_at"]).dt.date
    per_day = df.groupby("date").size().reset_index(name="count")
    per_day["date"] = per_day["date"].astype(str)
    tasks_per_day = per_day.to_dict("records")
    return {
        "total": total,
        "completed": completed,
        "pending": pending,
        "in_progress": in_progress,
        "completion_pct": completion_pct,
        "priority_distribution": priority_dist,
        "tasks_per_day": tasks_per_day,
    }


@analytics_bp.route("/")
@login_required
def analytics_page():
    return render_template("analytics.html")


@analytics_bp.route("/data")
@login_required
def analytics_data():
    return jsonify(_compute_stats(current_user.id))
