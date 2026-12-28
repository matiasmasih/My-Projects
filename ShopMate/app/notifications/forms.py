"""
ShopMate - Notification Forms
"""
from flask_wtf import FlaskForm
from wtforms import BooleanField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Regexp


class NotificationForm(FlaskForm):
    email_enabled = BooleanField("Enable Email Reminders")
    reminder_day = SelectField(
        "Reminder Day",
        choices=[
            (0, "Monday"),
            (1, "Tuesday"),
            (2, "Wednesday"),
            (3, "Thursday"),
            (4, "Friday"),
            (5, "Saturday"),
            (6, "Sunday"),
        ],
        coerce=int,
    )
    reminder_time = StringField(
        "Reminder Time",
        validators=[
            DataRequired(),
            Regexp(r'^(([01]?\d|2[0-3]):[0-5]\d|(1[0-2]|0?[1-9]):[0-5]\d\s?(AM|PM|am|pm))$',
                   message="err_time_format")
        ],
        render_kw={"placeholder": "15:30 or 3:30 PM", "id": "reminderTimeInput"},
    )
    submit = SubmitField("Save Settings")
