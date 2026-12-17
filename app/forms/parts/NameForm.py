from flask_wtf import FlaskForm
from tna_frontend_jinja.wtforms import TnaTextInputWidget
from wtforms import StringField
from wtforms.validators import DataRequired, Length, Optional

MAX_NAME_PART_LENGTH = 1000


class NameForm(FlaskForm):
    class Meta:
        csrf = False

    title = StringField(
        "Title (optional)",
        validators=[
            Optional(),
            Length(
                max=MAX_NAME_PART_LENGTH,
                message=f"Title must be {MAX_NAME_PART_LENGTH:,} characters or fewer",
            ),
        ],
        widget=TnaTextInputWidget(),
        render_kw={"headingSize": "xs", "autocomplete": "honorific-prefix"},
    )

    first_name = StringField(
        "First name",
        validators=[
            DataRequired(message="Enter your first name"),
            Length(
                max=MAX_NAME_PART_LENGTH,
                message=f"First name must be {MAX_NAME_PART_LENGTH:,} characters or fewer",
            ),
        ],
        widget=TnaTextInputWidget(),
        render_kw={"headingSize": "xs", "autocomplete": "given-name"},
    )

    last_name = StringField(
        "Last name",
        validators=[
            DataRequired(message="Enter your last name"),
            Length(
                max=MAX_NAME_PART_LENGTH,
                message=f"Last name must be {MAX_NAME_PART_LENGTH:,} characters or fewer",
            ),
        ],
        widget=TnaTextInputWidget(),
        render_kw={"headingSize": "xs", "autocomplete": "family-name"},
    )
