import re

import grapheme
from flask import has_request_context, request
from icu import BreakIterator, Locale
from wtforms import ValidationError

from app.lib.records_api import is_iaid_valid


class Characters:
    """
    Counts the number of logical characters in a string.

    :param message:
        Error message to raise in case of a validation error.
    """

    def __init__(self, min=-1, max=-1, message=None):
        assert min != -1 or max != -1, (
            "At least one of `min` or `max` must be specified."
        )
        assert max == -1 or min <= max, "`min` cannot be more than `max`."
        self.min = min
        self.max = max
        self.message = message

    def __call__(self, form, field):
        data = field.data or ""
        length = grapheme.length(data) or 0

        if length < self.min or self.max != -1 and length > self.max:
            message = self.message
            if message is None:
                if self.max == -1:
                    message = field.ngettext(
                        "Field must be at least {min:,} character long.",
                        "Field must be at least {min:,} characters long.",
                        self.min,
                    )
                elif self.min == -1:
                    message = field.ngettext(
                        "Field cannot be longer than {max:,} character.",
                        "Field cannot be longer than {max:,} characters.",
                        self.max,
                    )
                elif self.min == self.max:
                    message = field.ngettext(
                        "Field must be exactly {max:,} character long.",
                        "Field must be exactly {max:,} characters long.",
                        self.max,
                    )
                else:
                    message = field.gettext(
                        "Field must be between {min:,} and {max:,} characters long."
                    )

            raise ValidationError(
                message.format_map({"min": self.min, "max": self.max, "length": length})
            )


class Words:
    """
    Counts the number of words in a string.

    :param message:
        Error message to raise in case of a validation error.
    """

    def __init__(self, min=-1, max=-1, message=None, locale=None):
        assert min != -1 or max != -1, (
            "At least one of `min` or `max` must be specified."
        )
        assert max == -1 or min <= max, "`min` cannot be more than `max`."
        self.min = min
        self.max = max
        self.message = message
        self.locale = locale

    def _get_locale(self, form, field):
        if self.locale:
            return self.locale

        field_locale = getattr(field, "locale", None)
        if field_locale:
            return field_locale

        form_locale = getattr(form, "locale", None)
        if form_locale:
            return form_locale

        locales = getattr(getattr(field, "meta", None), "locales", None)
        if locales and isinstance(locales, (list, tuple)):
            return locales[0]

        if has_request_context():
            accept_languages = request.accept_languages
            if accept_languages:
                return next(iter(accept_languages))[0].split("-", 1)[0].lower()

        return "en"

    def __call__(self, form, field):
        data = field.data or ""
        locale = self._get_locale(form, field)
        bi = BreakIterator.createWordInstance(Locale(locale))
        bi.setText(data)
        length = sum(1 for _ in bi if 100 <= bi.getRuleStatus() < 500)

        if length < self.min or self.max != -1 and length > self.max:
            message = self.message
            if message is None:
                if self.max == -1:
                    message = field.ngettext(
                        "Field must have at least {min:,} word.",
                        "Field must have at least {min:,} words.",
                        self.min,
                    )
                elif self.min == -1:
                    message = field.ngettext(
                        "Field cannot have more than {max:,} word.",
                        "Field cannot have more than {max:,} words.",
                        self.max,
                    )
                elif self.min == self.max:
                    message = field.ngettext(
                        "Field must have exactly {max:,} word.",
                        "Field must have exactly {max:,} words.",
                        self.max,
                    )
                else:
                    message = field.gettext(
                        "Field must have between {min:,} and {max:,} words."
                    )

            raise ValidationError(
                message.format_map({"min": self.min, "max": self.max, "length": length})
            )


class UKPostcode:
    """
    Validates a postcode in the UK format.

    :param message:
        Error message to raise in case of a validation error.
    """

    def __init__(self, message=None):
        self.message = message

    def __call__(self, form, field):
        message = self.message
        if message is None:
            message = field.gettext("Enter a full UK postcode")
        try:
            if not field.data:
                raise ValidationError(message)
            postcode = field.data.strip()
            # https://assets.publishing.service.gov.uk/media/5a7f3ff4ed915d74e33f5438/Bulk_Data_Transfer_-_additional_validation_valid_from_12_November_2015.pdf?googsrc=ai-uk
            if not re.match(
                r"^([Gg][Ii][Rr] 0[Aa]{2})|((([A-Za-z][0-9]{1,2})|(([A-Za-z][A-Ha-hJ-Yj-y][0-9]{1,2})|(([A-Za-z][0-9][A-Za-z])|([A-Za-z][A-Ha-hJ-Yj-y][0-9]?[A-Za-z])))) ?[0-9][A-Za-z]{2})$",
                postcode,
            ):
                raise ValueError(message)
        except ValueError as exc:
            raise ValidationError(message) from exc


class RecordIAID:
    """
    Validates a record IAID by checking if it exists in the records API.

    :param message:
        Error message to raise in case of a validation error.
    """

    def __init__(self, message=None):
        self.message = message

    def __call__(self, form, field):
        message = self.message
        if message is None:
            message = field.gettext("Record IAID is not valid")
        try:
            if not field.data:
                raise ValidationError(message)
            iaid = field.data.strip()
            if not iaid:
                raise ValidationError(message)
            if not is_iaid_valid(iaid):
                raise ValueError(message)
        except ValueError as exc:
            raise ValidationError(message) from exc
