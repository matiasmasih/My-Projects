"""
ShopMate - Weekly Shopping Forms
"""
from flask_wtf import FlaskForm
from flask_login import current_user
from wtforms import (
    StringField, DecimalField, TextAreaField, SelectField, SubmitField
)
from wtforms.validators import DataRequired, Length, NumberRange, Optional


class WeeklyItemForm(FlaskForm):
    name = StringField(
        "Item Name",
        validators=[DataRequired(), Length(min=1, max=120)],
    )
    quantity = DecimalField(
        "Quantity",
        validators=[DataRequired(), NumberRange(min=0.01, max=99999)],
        places=2,
        default=1,
    )

    unit = SelectField(
        "Unit",
        choices=[
            ("pcs", "pcs"), ("kg", "kg"), ("g", "g"),
            ("L", "L"), ("ml", "ml"), ("pack", "pack"), ("box", "box"),
        ],
        default=lambda: current_user.default_unit if current_user.is_authenticated else "pcs",
    )

    estimated_price = DecimalField(
        "Estimated Price",
        validators=[Optional(), NumberRange(min=0, max=999999)],
        places=2,
    )
    category_id = SelectField(
        "Category",
        coerce=int,
        validators=[Optional()],
    )
    barcode = StringField(
        "Barcode",
        validators=[Optional(), Length(max=64)],
    )
    notes = TextAreaField(
        "Notes",
        validators=[Optional(), Length(max=255)],
    )
    submit = SubmitField("Save Item")
