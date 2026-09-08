"""The whole business rule set for the wheel.

Rotation is deliberately boring: round-robin over active members ordered by joined_at,
skipping anyone on vacation for the week being generated. Boring means a member can predict
their own turn without opening the app, which is the main thing households asked for.
"""

from datetime import date, timedelta

from flask import current_app

from .models import Assignment, Chore, Completion, Member, Vacation, db

WEEKDAYS = {
    "monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3,
    "friday": 4, "saturday": 5, "sunday": 6,
}


def week_start(day: date) -> date:
    """The start of the week containing `day`, per WEEK_START_DAY."""
    offset = WEEKDAYS[current_app.config["WEEK_START_DAY"].lower()]
    return day - timedelta(days=(day.weekday() - offset) % 7)


def eligible_members(household_id: int, week_starting: date):
    """Active members not on vacation during the week, in rotation order."""
    members = (
        Member.query.filter_by(household_id=household_id, is_active=True)
        .order_by(Member.joined_at)
        .all()
    )
    week_end = week_starting + timedelta(days=6)
    away = {
        v.member_id
        for v in Vacation.query.filter(
            Vacation.starts_on <= week_end, Vacation.ends_on >= week_starting
        ).all()
    }
    return [m for m in members if m.id not in away]


def generate_week(household_id: int, week_starting: date):
    """Assign every active chore for one week. Locked weeks are left alone.

    Chores are dealt to members in a round robin that starts where the previous week ended,
    so a household with 3 members and 4 chores doesn't hand the same person the extra chore
    every single week.
    """
    if Assignment.query.filter_by(week_starting=week_starting, is_locked=True).count():
        return []

    members = eligible_members(household_id, week_starting)
    if not members:
        return []

    chores = (
        Chore.query.filter_by(household_id=household_id, is_archived=False)
        .order_by(Chore.id)
        .all()
    )

    previous = week_starting - timedelta(days=7)
    dealt_last_week = Assignment.query.filter_by(week_starting=previous).count()
    cursor = dealt_last_week % len(members)

    assignments = []
    for chore in chores:
        member = members[cursor % len(members)]
        cursor += 1
        assignments.append(
            Assignment(
                chore_id=chore.id,
                member_id=member.id,
                week_starting=week_starting,
                due_on=week_starting + timedelta(days=6),
            )
        )

    db.session.add_all(assignments)
    db.session.commit()
    return assignments


def award_points(assignment: Assignment, when: date = None) -> Completion:
    """Score a completion: full weight on time, half late, and nothing twice.

    Missing a chore entirely deducts its weight, but that is applied by the weekly sweep in
    `settle_week`, not here — a member never triggers their own penalty.
    """
    when = when or date.today()
    chore = db.session.get(Chore, assignment.chore_id)

    existing = Completion.query.filter_by(assignment_id=assignment.id).first()
    if existing:
        return existing

    late = when > assignment.due_on
    multiplier = current_app.config["LATE_COMPLETION_MULTIPLIER"] if late else 1.0
    completion = Completion(
        assignment_id=assignment.id,
        points_awarded=int(chore.weight * multiplier),
        was_late=late,
    )
    db.session.add(completion)
    db.session.commit()
    return completion


def settle_week(household_id: int, week_starting: date):
    """Close out a week: penalise every assignment with no completion."""
    open_assignments = (
        Assignment.query.filter_by(week_starting=week_starting)
        .outerjoin(Completion, Completion.assignment_id == Assignment.id)
        .filter(Completion.id.is_(None))
        .all()
    )

    for assignment in open_assignments:
        chore = db.session.get(Chore, assignment.chore_id)
        db.session.add(
            Completion(
                assignment_id=assignment.id,
                points_awarded=-chore.weight,
                was_late=True,
            )
        )
    db.session.commit()
    return len(open_assignments)


def current_streak(member_id: int) -> int:
    """Consecutive weeks in which the member completed every assignment on time."""
    streak = 0
    cursor = week_start(date.today()) - timedelta(days=7)
    while True:
        assignments = Assignment.query.filter_by(
            member_id=member_id, week_starting=cursor
        ).all()
        if not assignments:
            break
        completions = [
            Completion.query.filter_by(assignment_id=a.id).first() for a in assignments
        ]
        if any(c is None or c.was_late for c in completions):
            break
        streak += 1
        cursor -= timedelta(days=7)
    return streak
