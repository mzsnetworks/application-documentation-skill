from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required, login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash

from .models import Household, Member, db

bp = Blueprint("auth", __name__)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        member = Member.query.filter_by(email=request.form["email"].lower()).first()
        if member and check_password_hash(member.password_hash, request.form["password"]):
            if not member.is_active:
                flash("That account has been deactivated.")
                return render_template("login.html"), 403
            login_user(member, remember=True)
            return redirect(url_for("dashboard.index"))
        flash("Wrong email or password.")
    return render_template("login.html")


@bp.route("/signup", methods=["GET", "POST"])
def signup():
    """Join a household by name. The first account in a household becomes its admin."""
    if request.method == "POST":
        household = Household.query.filter_by(name=request.form["household"]).first()
        if household is None:
            household = Household(name=request.form["household"])
            db.session.add(household)
            db.session.flush()

        role = "member" if household.members else "admin"
        member = Member(
            household_id=household.id,
            email=request.form["email"].lower(),
            password_hash=generate_password_hash(request.form["password"]),
            display_name=request.form["display_name"],
            role=role,
        )
        db.session.add(member)
        db.session.commit()
        login_user(member)
        return redirect(url_for("dashboard.index"))
    return render_template("login.html", signup=True)


@bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))


def admin_required(view):
    """Guard admin views. Members hitting an admin route get a 403, not a redirect."""
    from functools import wraps

    from flask_login import current_user

    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if not current_user.is_admin:
            return render_template("403.html"), 403
        return view(*args, **kwargs)

    return wrapped
