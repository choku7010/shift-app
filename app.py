from flask import Flask
from flask_login import LoginManager
from config import Config
from models import db, User

login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # DB・LoginManager 初期化
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "ログインが必要です。"

    # Blueprint 登録
    from auth.routes import auth_bp
    from shifts.routes import shifts_bp
    app.register_blueprint(auth_bp,   url_prefix="/auth")
    app.register_blueprint(shifts_bp, url_prefix="/shifts")

    # ルートを shifts トップにリダイレクト
    from flask import redirect, url_for
    @app.route("/")
    def index():
        return redirect(url_for("shifts.calendar"))

    # DB テーブル作成（初回起動時）
    with app.app_context():
        db.create_all()

    return app

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
