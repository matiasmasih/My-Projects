"""
ShopMate - One-Time Shopping Forms
"""
from flask_wtf import FlaskForm
from wtforms import StringField, DecimalField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange, Optional
from wtforms.validators import DataRequired, Length, NumberRange, Optional


class ListForm(FlaskForm):
    title = StringField("List Title", validators=[DataRequired(), Length(min=1, max=120)])
    budget = StringField("Budget (optional)", validators=[Optional(), Length(max=20)])
    submit = SubmitField("Create List")

class ItemForm(FlaskForm):
    name = StringField("Item Name", validators=[DataRequired(), Length(min=1, max=120)])
    quantity = DecimalField("Quantity", validators=[DataRequired(), NumberRange(min=0.01)], default=1)
    unit = SelectField("Unit", choices=[("pcs", "pcs"), ("kg", "kg"), ("g", "g"), ("L", "L"), ("ml", "ml"), ("pack", "pack")], default="pcs")
    estimated_price = DecimalField("Estimated Price", validators=[Optional(), NumberRange(min=0, max=999999)], places=2)
    category_id = SelectField("Category", coerce=int, validators=[Optional()])
    barcode = StringField("Barcode", validators=[Optional(), Length(max=64)])
    submit = SubmitField("Add Item")
