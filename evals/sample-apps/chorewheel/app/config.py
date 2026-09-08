import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-not-for-production")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///chorewheel.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    WEEK_START_DAY = os.environ.get("WEEK_START_DAY", "monday")
    LATE_COMPLETION_MULTIPLIER = float(os.environ.get("LATE_COMPLETION_MULTIPLIER", "0.5"))

    # Optional. Every completion is POSTed here when set.
    SHEETS_WEBHOOK_URL = os.environ.get("SHEETS_WEBHOOK_URL", "")

    # Reminder delivery. There is no default and no .env.example entry; reminders are
    # silently skipped when this is unset.
    SMTP_URL = os.environ.get("SMTP_URL", "")
