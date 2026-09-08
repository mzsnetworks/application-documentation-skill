from datetime import date

import urllib.request
import json

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ..models import Assignment, Chore, Completion, SwapRequest, db
from ..rotation import award_points, week_start

bp = Blueprint("chores", __name__)


@bp.route("/chores")
@login_required
def index():
    this_week = week_start(date.today())
    chores = (
        Chore.query.filter_by(household_id=current_user.household_id, is_archived=False)
        .order_by(Chore.name)
        .all()
    )
    assignments = {
        a.chore_id: a
        for a in Assignment.query.filter_by(week_starting=this_week).all()
    }
    return render_template("chores.html", chores=chores, assignments=assignments)


@bp.route("/chores/<int:assignment_id>/complete", methods=["POST"])
@login_required
def complete(assignment_id):
    assignment = db.session.get(Assignment, assignment_id)
    if assignment is None or assignment.member_id != current_user.id:
        return render_template("403.html"), 403

    completion = award_points(assignment)
    notify_ledger(completion)
    flash(f"Nice. +{completion.points_awarded} points.")
    return redirect(url_for("dashboard.index"))


@bp.route("/chores/<int:assignment_id>/swap", methods=["POST"])
@login_required
def request_swap(assignment_id):
    db.session.add(
        SwapRequest(
            assignment_id=assignment_id,
            requested_by=current_user.id,
            offered_to=request.form.get("offered_to") or None,
        )
    )
    db.session.commit()
    flash("Swap requested. An admin has to approve it.")
    return redirect(url_for("chores.index"))


def notify_ledger(completion: Completion):
    """POST a completion to the household spreadsheet webhook, if one is configured.

    The receiving end is a Google Apps Script someone in the original household wrote; its
    expected payload is not recorded anywhere in this repository.
    """
    url = current_app.config["SHEETS_WEBHOOK_URL"]
    if not url:
        return
    payload = json.dumps(
        {"assignment_id": completion.assignment_id, "points": completion.points_awarded}
    ).encode()
    try:
        urllib.request.urlopen(url, data=payload, timeout=3)
    except Exception:
        current_app.logger.warning("ledger webhook failed", exc_info=True)
