from flask_wtf import FlaskForm
from tna_frontend_jinja.wtforms import (
    TnaEmailInputWidget,
    TnaFieldsetWidget,
    TnaSelectWidget,
    TnaTextareaWidget,
)
from wtforms import (
    EmailField,
    FormField,
    SelectChoice,
    SelectField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Email, Length, Optional

from app.forms.lib.validators import Characters
from app.forms.parts.NameForm import NameForm
from app.lib.constants import COUNTRIES

MAX_EMAIL_LENGTH = 1000
MAX_ENQUIRY_CHARACTERS = 1000
MAX_ENQUIRY_LENGTH = 100_000


class RecordsEnquiry(FlaskForm):
    name = FormField(
        NameForm,
        label="Full name",
        widget=TnaFieldsetWidget(),
        render_kw={"headingSize": "m"},
    )

    email = EmailField(
        "Email address",
        validators=[
            DataRequired(message="Enter your email address"),
            Length(
                max=MAX_EMAIL_LENGTH,
                message=f"Email must be {MAX_EMAIL_LENGTH:,} characters or fewer",
            ),
            Email(
                message="Enter an email address in the correct format, like name@example.com"
            ),
        ],
        widget=TnaEmailInputWidget(),
        render_kw={"autocomplete": "email", "size": "l"},
    )

    country = SelectField(
        "Country (optional)",
        choices=[
            SelectChoice("", "Select country"),
            SelectChoice("GB", "United Kingdom"),
        ]
        + [SelectChoice(code, name) for code, name in COUNTRIES if code != "GB"],
        validators=[
            Optional(),
            DataRequired(message="Enter your country"),
        ],
        invalid_choice_message="Select a country",
        widget=TnaSelectWidget(),
        render_kw={"autocomplete": "country-name", "size": "m"},
    )

    enquiry = TextAreaField(
        "Your enquiry",
        description="Please provide specific details of the information you are looking for, including any relevant catalogue references you have found and research guides you have used.",
        validators=[
            DataRequired(message="Enter details of your enquiry"),
            # Limit the enquiry to a maximum of 1000 logical characters
            Characters(
                max=MAX_ENQUIRY_CHARACTERS,
                message="Enquiry must be {max:,} characters or fewer",
            ),
            # Limit the enquiry to a maximum of 100000 raw characters to account for multi-byte characters
            Length(
                max=MAX_ENQUIRY_LENGTH,
                message=f"Enquiry must be {MAX_ENQUIRY_LENGTH:,} characters or fewer, including emojis and non-Latin characters",
            ),
        ],
        widget=TnaTextareaWidget(),
        render_kw={
            "characterCount": {
                "max": MAX_ENQUIRY_CHARACTERS,
                "countType": "characters",
            }
        },
    )
