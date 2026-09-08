from datetime import date, timedelta

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user

from ..auth import admin_required
from ..models import Assignment, Chore, Member, SwapRequest, Vacation, db
from ..rotation import generate_week, week_start

bp = Blueprint("admin", __name__)


@bp.route("/")
@admin_required
def index():
    members = Member.query.filter_by(household_id=current_user.household_id).all()
    chores = Chore.query.filter_by(household_id=current_user.household_id).all()
    swaps = SwapRequest.query.filter_by(status="pending").all()
    return render_template("admin.html", members=members, chores=chores, swaps=swaps)


@bp.route("/chores", methods=["POST"])
@admin_required
def create_chore():
    db.session.add(
        Chore(
            household_id=current_user.household_id,
            name=request.form["name"],
            description=request.form.get("description", ""),
            weight=int(request.form.get("weight", 1)),
        )
    )
    db.session.commit()
    flash("Chore added. It joins the wheel next week.")
    return redirect(url_for("admin.index"))


@bp.route("/members/<int:member_id>/vacation", methods=["POST"])
@admin_required
def set_vacation(member_id):
    db.session.add(
        Vacation(
            member_id=member_id,
            starts_on=date.fromisoformat(request.form["starts_on"]),
            ends_on=date.fromisoformat(request.form["ends_on"]),
        )
    )
    db.session.commit()
    flash("Vacation recorded. The wheel will skip them.")
    return redirect(url_for("admin.index"))


@bp.route("/rotation", methods=["GET", "POST"])
@admin_required
def rotation():
    next_week = week_start(date.today()) + timedelta(days=7)

    if request.method == "POST":
        if request.form.get("action") == "lock":
            for assignment in Assignment.query.filter_by(week_starting=next_week):
                assignment.is_locked = True
            db.session.commit()
            flash("Next week is locked.")
        else:
            generate_week(current_user.household_id, next_week)
            flash("Rotation generated. Review it, then lock it.")
        return redirect(url_for("admin.rotation"))

    preview = Assignment.query.filter_by(week_starting=next_week).all()
    return render_template("admin.html", preview=preview, week_starting=next_week)


@bp.route("/swaps/<int:swap_id>/approve", methods=["POST"])
@admin_required
def approve_swap(swap_id):
    swap = db.session.get(SwapRequest, swap_id)
    assignment = db.session.get(Assignment, swap.assignment_id)
    if swap.offered_to:
        assignment.member_id = swap.offered_to
    swap.status = "approved"
    db.session.commit()
    flash("Swap approved.")
    return redirect(url_for("admin.index"))
