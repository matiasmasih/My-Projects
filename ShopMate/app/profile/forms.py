"""
ShopMate - Profile Forms
"""
from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, SubmitField, DateField, TextAreaField
from wtforms.validators import Length, Optional, Email, DataRequired


class ProfileForm(FlaskForm):
    full_name = StringField("Full Name", validators=[DataRequired(), Length(min=2, max=120)])
    email = StringField("Email Address", validators=[DataRequired(), Email(), Length(max=190)])
    phone = StringField("Phone", validators=[Optional(), Length(max=30)])
    date_of_birth = DateField("Date of Birth", validators=[Optional()])
    country = StringField("Country", validators=[Optional(), Length(max=80)])
    city = StringField("City", validators=[Optional(), Length(max=80)])
    address = TextAreaField("Address", validators=[Optional(), Length(max=255)])

    profile_image = FileField("Profile Image", validators=[
        FileAllowed(['jpg', 'png', 'jpeg', 'webp'], 'err_images_only')
    ])

    submit = SubmitField("Save Profile")
