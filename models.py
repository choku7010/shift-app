from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = "users"

    id       = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email    = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    # role: "staff"（社員） or "part"（バイト）
    role     = db.Column(db.String(10), nullable=False, default="part")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    wishes = db.relationship("ShiftWish", backref="user", lazy=True, cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def is_staff(self):
        return self.role == "staff"

    def __repr__(self):
        return f"<User {self.username} ({self.role})>"


class ShiftWish(db.Model):
    __tablename__ = "shift_wishes"

    id       = db.Column(db.Integer, primary_key=True)
    user_id  = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    # 希望日 (YYYY-MM-DD)
    date     = db.Column(db.String(10), nullable=False)
    # 開始・終了時刻 (HH:MM)
    start_time = db.Column(db.String(5), nullable=False)
    end_time   = db.Column(db.String(5), nullable=False)
    note       = db.Column(db.String(200), default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 同一ユーザーが同じ日に複数希望を出せないよう制約
    __table_args__ = (
        db.UniqueConstraint("user_id", "date", name="uq_user_date"),
    )

    def to_fullcalendar_event(self):
        """FullCalendar用のイベント辞書を返す"""
        return {
            "id":    self.id,
            "title": f"{self.start_time}〜{self.end_time}",
            "start": f"{self.date}T{self.start_time}",
            "end":   f"{self.date}T{self.end_time}",
            "extendedProps": {"note": self.note},
        }

    def __repr__(self):
        return f"<ShiftWish user={self.user_id} date={self.date} {self.start_time}-{self.end_time}>"
