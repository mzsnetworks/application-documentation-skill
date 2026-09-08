from datetime import date

from flask import Blueprint, render_template
from flask_login import current_user, login_required

from ..models import Assignment, Chore, Completion, db
from ..rotation import current_streak, week_start

bp = Blueprint("dashboard", __name__)


@bp.route("/")
@login_required
def index():
    this_week = week_start(date.today())
    assignments = (
        Assignment.query.filter_by(member_id=current_user.id, week_starting=this_week)
        .order_by(Assignment.due_on)
        .all()
    )

    rows = []
    for assignment in assignments:
        chore = db.session.get(Chore, assignment.chore_id)
        completion = Completion.query.filter_by(assignment_id=assignment.id).first()
        rows.append({"assignment": assignment, "chore": chore, "completion": completion})

    total_points = sum(
        c.points_awarded
        for c in Completion.query.join(
            Assignment, Completion.assignment_id == Assignment.id
        ).filter(Assignment.member_id == current_user.id)
    )

    return render_template(
        "dashboard.html",
        rows=rows,
        week_starting=this_week,
        total_points=total_points,
        streak=current_streak(current_user.id),
    )
