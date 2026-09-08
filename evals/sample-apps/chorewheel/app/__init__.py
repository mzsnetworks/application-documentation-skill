import click
from flask import Flask
from flask_login import LoginManager

from .config import Config
from .models import db, Member

login_manager = LoginManager()
login_manager.login_view = "auth.login"


def create_app(config_object=Config):
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.init_app(app)
    login_manager.init_app(app)

    from .views.dashboard import bp as dashboard_bp
    from .views.chores import bp as chores_bp
    from .views.admin import bp as admin_bp
    from .auth import bp as auth_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(chores_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")

    @app.cli.command("init-db")
    def init_db():
        """Create tables. There is no migration tool; schema changes are manual."""
        with app.app_context():
            db.create_all()
        click.echo("tables created")

    return app


@login_manager.user_loader
def load_member(member_id):
    return db.session.get(Member, int(member_id))
