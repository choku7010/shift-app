from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Regexp, Optional

TIME_RE = r"^([01]\d|2[0-3]):[0-5]\d$"

class WishForm(FlaskForm):
    """カレンダーからの希望登録・編集フォーム（Ajax経由でも使用）"""
    date       = StringField("日付",   validators=[DataRequired(), Regexp(r"^\d{4}-\d{2}-\d{2}$")])
    start_time = StringField("開始時刻", validators=[DataRequired(), Regexp(TIME_RE)])
    end_time   = StringField("終了時刻", validators=[DataRequired(), Regexp(TIME_RE)])
    note       = TextAreaField("メモ",  validators=[Optional()])
    submit     = SubmitField("保存")
