from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length

class LoginForm(FlaskForm):
    email    = StringField("メールアドレス", validators=[DataRequired(), Email()])
    password = PasswordField("パスワード",   validators=[DataRequired()])
    submit   = SubmitField("ログイン")

class RegisterForm(FlaskForm):
    username = StringField("名前",           validators=[DataRequired(), Length(2, 80)])
    email    = StringField("メールアドレス", validators=[DataRequired(), Email()])
    password = PasswordField("パスワード",   validators=[DataRequired(), Length(6)])
    confirm  = PasswordField("パスワード（確認）",
                             validators=[DataRequired(), EqualTo("password", message="パスワードが一致しません")])
    role     = SelectField("区分", choices=[("part", "アルバイト"), ("staff", "社員")])
    submit   = SubmitField("登録")
