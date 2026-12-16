from flask_wtf import FlaskForm
from tna_frontend_jinja.wtforms import (
    TnaEmailInputWidget,
    TnaFieldsetWidget,
    TnaRadiosWidget,
    TnaTextareaWidget,
    TnaTextInputWidget,
)
from wtforms import (
    EmailField,
    FormField,
    RadioField,
    SelectChoice,
    StringField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Email, Length, Optional

from app.forms.lib.validators import Words

MAX_NAME_LENGTH = 1000
MAX_EMAIL_LENGTH = 1000
MAX_ENQUIRY_WORDS = 1000
MAX_ENQUIRY_LENGTH = 100_000
MAX_REFERENCE_LENGTH = 100


class YourDetailsFields(FlaskForm):
    class Meta:
        csrf = False

    name = StringField(
        "Full name",
        validators=[
            DataRequired(message="Enter your full name"),
            Length(
                max=MAX_NAME_LENGTH,
                message=f"Full name must be {MAX_NAME_LENGTH:,} characters or fewer",
            ),
        ],
        widget=TnaTextInputWidget(),
        render_kw={"headingSize": "xs", "autocomplete": "name"},
    )

    email = EmailField(
        "Email address",
        validators=[
            DataRequired(message="Enter an email address"),
            Length(
                max=MAX_EMAIL_LENGTH,
                message=f"Email must be {MAX_EMAIL_LENGTH:,} characters or fewer",
            ),
            Email(
                message="Enter an email address in the correct format, like name@example.com"
            ),
        ],
        widget=TnaEmailInputWidget(),
        render_kw={"headingSize": "xs", "autocomplete": "email"},
    )


class YourViews(FlaskForm):
    details = FormField(
        YourDetailsFields,
        label="Your details",
        widget=TnaFieldsetWidget(),
        render_kw={"headingSize": "m"},
    )

    reason = RadioField(
        "Reason for contact",
        choices=[
            SelectChoice("compliment", "Compliment"),
            SelectChoice("records", "Suggestion or comment"),
            SelectChoice("criticism", "Criticism or concern"),
            SelectChoice("complaint", "Complaint"),
        ],
        invalid_choice_message="Select a reason for contact",
        validators=[
            DataRequired(message="Select a reason for contact"),
        ],
        widget=TnaRadiosWidget(),
        render_kw={"headingSize": "m"},
    )

    enquiry = TextAreaField(
        "Your enquiry",
        validators=[
            DataRequired(message="Enter details of your enquiry"),
            # Limit the enquiry to a maximum of 1000 logical characters
            Words(
                max=MAX_ENQUIRY_WORDS,
                message="Enquiry must be {max:,} words or fewer",
            ),
            # Limit the enquiry to a maximum of 100000 raw characters to account for multi-byte characters
            Length(
                max=MAX_ENQUIRY_LENGTH,
                message=f"Enquiry must be {MAX_ENQUIRY_LENGTH:,} characters or fewer, including emojis and non-Latin characters",
            ),
        ],
        widget=TnaTextareaWidget(),
        render_kw={
            "headingSize": "m",
            "characterCount": {
                "max": MAX_ENQUIRY_WORDS,
                "countType": "words",
            },
        },
    )

    additional = StringField(
        "Order number or catalogue reference (optional)",
        validators=[
            Optional(),
            Length(
                max=MAX_REFERENCE_LENGTH,
                message=f"Order number or catalogue reference must be {MAX_REFERENCE_LENGTH:,} characters or fewer",
            ),
        ],
        widget=TnaTextInputWidget(),
        render_kw={"headingSize": "m", "size": "m"},
    )
