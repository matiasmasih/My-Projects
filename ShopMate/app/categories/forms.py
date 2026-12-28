"""
ShopMate - Categories Forms
"""
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired, Length


class CategoryForm(FlaskForm):
    name = StringField(
        "Category Name",
        validators=[DataRequired(), Length(min=1, max=80)],
    )
    icon = StringField(
        "Icon (emoji or name)",
        validators=[Length(max=50)],
    )
    submit = SubmitField("Save Category")
