from datetime import datetime

from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Household(db.Model):
    __tablename__ = "households"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    members = db.relationship("Member", back_populates="household")
    chores = db.relationship("Chore", back_populates="household")


class Member(UserMixin, db.Model):
    __tablename__ = "members"

    id = db.Column(db.Integer, primary_key=True)
    household_id = db.Column(db.Integer, db.ForeignKey("households.id"), nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    display_name = db.Column(db.String(80), nullable=False)
    # "admin" or "member". The first account in a household is its admin.
    role = db.Column(db.String(16), nullable=False, default="member")
    joined_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    household = db.relationship("Household", back_populates="members")

    @property
    def is_admin(self):
        return self.role == "admin"


class Vacation(db.Model):
    __tablename__ = "vacations"

    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(db.Integer, db.ForeignKey("members.id"), nullable=False)
    starts_on = db.Column(db.Date, nullable=False)
    ends_on = db.Column(db.Date, nullable=False)


class Chore(db.Model):
    __tablename__ = "chores"

    id = db.Column(db.Integer, primary_key=True)
    household_id = db.Column(db.Integer, db.ForeignKey("households.id"), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text)
    # Points awarded for an on-time completion. Late = weight * LATE_COMPLETION_MULTIPLIER.
    weight = db.Column(db.Integer, nullable=False, default=1)
    is_archived = db.Column(db.Boolean, default=False, nullable=False)

    household = db.relationship("Household", back_populates="chores")


class Assignment(db.Model):
    __tablename__ = "assignments"

    id = db.Column(db.Integer, primary_key=True)
    chore_id = db.Column(db.Integer, db.ForeignKey("chores.id"), nullable=False)
    member_id = db.Column(db.Integer, db.ForeignKey("members.id"), nullable=False)
    week_starting = db.Column(db.Date, nullable=False, index=True)
    due_on = db.Column(db.Date, nullable=False)
    # Set once the rotation for a week is locked; locked weeks are never recomputed.
    is_locked = db.Column(db.Boolean, default=False, nullable=False)


class Completion(db.Model):
    __tablename__ = "completions"

    id = db.Column(db.Integer, primary_key=True)
    assignment_id = db.Column(db.Integer, db.ForeignKey("assignments.id"), nullable=False)
    completed_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    points_awarded = db.Column(db.Integer, nullable=False)
    was_late = db.Column(db.Boolean, default=False, nullable=False)


class SwapRequest(db.Model):
    __tablename__ = "swap_requests"

    id = db.Column(db.Integer, primary_key=True)
    assignment_id = db.Column(db.Integer, db.ForeignKey("assignments.id"), nullable=False)
    requested_by = db.Column(db.Integer, db.ForeignKey("members.id"), nullable=False)
    offered_to = db.Column(db.Integer, db.ForeignKey("members.id"))
    # "pending", "approved", "declined"
    status = db.Column(db.String(16), nullable=False, default="pending")
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
