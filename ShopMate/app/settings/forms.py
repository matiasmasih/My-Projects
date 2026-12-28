"""
ShopMate - Settings Forms
"""
from flask_wtf import FlaskForm
from wtforms import PasswordField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Length, EqualTo, Regexp


class PasswordChangeForm(FlaskForm):
    current_password = PasswordField("Current Password", validators=[DataRequired()])
    new_password = PasswordField(
        "New Password",
        validators=[
            DataRequired(),
            Length(min=8, max=128),
            Regexp(r"^(?=.*[A-Za-z])(?=.*\d).+$",
                   message="password_letters_numbers"),
        ],
    )
    confirm = PasswordField(
        "Confirm New Password",
        validators=[DataRequired(), EqualTo("new_password", message="passwords_must_match")],
    )
    submit = SubmitField("Change Password")


class PreferencesForm(FlaskForm):
    language = SelectField(
        "Language",
        choices=[
            ("en", "English"),
            ("fa", "دری (Dari)"),
            ("fi", "Suomi (Finnish)"),
        ],
        default="en",
    )
    submit = SubmitField("Save Preferences")


class DeleteAccountForm(FlaskForm):
    password = PasswordField("Password", validators=[DataRequired()])
    confirm = StringField("Type DELETE to confirm", validators=[DataRequired()])
    submit = SubmitField("Delete My Account")
