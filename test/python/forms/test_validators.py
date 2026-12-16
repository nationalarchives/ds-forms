import unittest
from unittest.mock import patch

from flask import Flask
from wtforms import ValidationError

from app.forms.lib.validators import Characters, RecordIAID, UKPostcode, Words


class FakeField:
    def __init__(self, data=""):
        self.data = data

    def gettext(self, message):
        return message

    def ngettext(self, singular, plural, number):
        return singular if number == 1 else plural


class FakeWordBreakIterator:
    def __init__(self, word_count):
        self.word_count = word_count
        self.text = None

    def setText(self, text):
        self.text = text

    def __iter__(self):
        return iter(range(self.word_count))

    def getRuleStatus(self):
        return 100


class CharactersTestCase(unittest.TestCase):
    def test_requires_a_limit(self):
        with self.assertRaises(AssertionError):
            Characters()

    def test_rejects_min_greater_than_max(self):
        with self.assertRaises(AssertionError):
            Characters(min=5, max=3)

    def test_accepts_values_within_limits(self):
        Characters(min=2, max=4)(None, FakeField("abc"))

    def test_counts_graphemes_instead_of_python_codepoints(self):
        Characters(min=2, max=2)(None, FakeField("A👨‍👩‍👧‍👦"))

    def test_empty_value_uses_minimum_message(self):
        with self.assertRaisesRegex(ValidationError, "at least 3"):
            Characters(min=3)(None, FakeField(""))

    def test_maximum_only_message(self):
        with self.assertRaisesRegex(ValidationError, "cannot be longer than 2"):
            Characters(max=2)(None, FakeField("abc"))

    def test_exact_message(self):
        with self.assertRaisesRegex(ValidationError, "exactly 3"):
            Characters(min=3, max=3)(None, FakeField("ab"))

    def test_range_message(self):
        with self.assertRaisesRegex(ValidationError, "between 2 and 4"):
            Characters(min=2, max=4)(None, FakeField("a"))

    def test_custom_message_is_formatted_with_length(self):
        validator = Characters(max=2, message="Only {length} of {max}")
        with self.assertRaisesRegex(ValidationError, "Only 3 of 2"):
            validator(None, FakeField("abc"))


class WordsTestCase(unittest.TestCase):
    def test_requires_a_limit(self):
        with self.assertRaises(AssertionError):
            Words()

    def test_rejects_min_greater_than_max(self):
        with self.assertRaises(AssertionError):
            Words(min=5, max=3)

    def _validate(self, data, min=-1, max=-1, word_count=None, message=None):
        if word_count is None:
            word_count = len(data.split())
        break_iterator = FakeWordBreakIterator(word_count)
        break_iterator_type = type(
            "BreakIterator", (), {"createWordInstance": lambda locale: break_iterator}
        )
        with (
            patch("app.forms.lib.validators.BreakIterator", break_iterator_type),
            patch("app.forms.lib.validators.Locale", return_value="en"),
        ):
            Words(min=min, max=max, message=message)(None, FakeField(data))
        return break_iterator

    def test_accepts_value_within_limits(self):
        self._validate("one two three", min=2, max=3, word_count=3)

    def test_empty_value_uses_minimum_message(self):
        with self.assertRaisesRegex(ValidationError, "at least 2 words"):
            self._validate("", min=2, word_count=0)

    def test_maximum_only_message(self):
        with self.assertRaisesRegex(ValidationError, "cannot have more than 2"):
            self._validate("one two three", max=2, word_count=3)

    def test_exact_message(self):
        with self.assertRaisesRegex(ValidationError, "exactly 3"):
            self._validate("one two", min=3, max=3, word_count=2)

    def test_range_message(self):
        with self.assertRaisesRegex(ValidationError, "between 2 and 4"):
            self._validate("one", min=2, max=4, word_count=1)

    def test_custom_message_is_formatted_with_length(self):
        with self.assertRaisesRegex(ValidationError, "Count 3 of 2"):
            self._validate(
                "one two three",
                max=2,
                word_count=3,
                message="Count {length} of {max}",
            )

    def test_uses_configured_locale_and_sets_field_text(self):
        break_iterator = FakeWordBreakIterator(1)
        break_iterator_type = type(
            "BreakIterator", (), {"createWordInstance": lambda locale: break_iterator}
        )
        with (
            patch("app.forms.lib.validators.BreakIterator", break_iterator_type),
            patch("app.forms.lib.validators.Locale", return_value="cy") as locale,
        ):
            Words(min=1, locale="cy")(None, FakeField("Un"))
        locale.assert_called_once_with("cy")
        self.assertEqual(break_iterator.text, "Un")

    def test_auto_detects_locale_from_accept_language(self):
        break_iterator = FakeWordBreakIterator(1)
        break_iterator_type = type(
            "BreakIterator", (), {"createWordInstance": lambda locale: break_iterator}
        )
        app = Flask(__name__)
        with (
            app.test_request_context(
                "/", headers={"Accept-Language": "cy-GB,cy;q=0.9,en;q=0.8"}
            ),
            patch("app.forms.lib.validators.BreakIterator", break_iterator_type),
            patch("app.forms.lib.validators.Locale", return_value="cy") as locale,
        ):
            Words(min=1)(None, FakeField("Un"))

        locale.assert_called_once_with("cy")

    def test_defaults_to_english_without_locale_information(self):
        break_iterator = FakeWordBreakIterator(1)
        break_iterator_type = type(
            "BreakIterator", (), {"createWordInstance": lambda locale: break_iterator}
        )
        app = Flask(__name__)
        with (
            app.test_request_context("/"),
            patch("app.forms.lib.validators.BreakIterator", break_iterator_type),
            patch("app.forms.lib.validators.Locale", return_value="en") as locale,
        ):
            Words(min=1)(None, FakeField("One"))

        locale.assert_called_once_with("en")


class UKPostcodeTestCase(unittest.TestCase):
    def test_empty_postcode_is_invalid(self):
        with self.assertRaisesRegex(ValidationError, "Enter a full UK postcode"):
            UKPostcode()(None, FakeField(""))

    def test_custom_error_message(self):
        with self.assertRaisesRegex(ValidationError, "Postcode required"):
            UKPostcode(message="Postcode required")(None, FakeField(" "))

    def test_accepts_common_postcode_formats(self):
        for postcode in (
            "SW1A 1AA",
            "SW1A1AA",
            "M1 1AA",
            "EC1A 1BB",
            "W1A 0AX",
            "GIR 0AA",
        ):
            with self.subTest(postcode=postcode):
                UKPostcode()(None, FakeField(postcode))

    def test_rejects_malformed_postcodes(self):
        for postcode in ("12345", "SW1A", "SW1A 1", "not a postcode"):
            with self.subTest(postcode=postcode), self.assertRaises(ValidationError):
                UKPostcode()(None, FakeField(postcode))


class RecordIAIDTestCase(unittest.TestCase):
    def test_empty_iaid_is_invalid(self):
        with (
            patch("app.forms.lib.validators.is_iaid_valid") as is_valid,
            self.assertRaisesRegex(ValidationError, "Record IAID is not valid"),
        ):
            RecordIAID()(None, FakeField(""))
        is_valid.assert_not_called()

    def test_whitespace_iaid_is_invalid(self):
        with (
            patch("app.forms.lib.validators.is_iaid_valid") as is_valid,
            self.assertRaises(ValidationError),
        ):
            RecordIAID()(None, FakeField("   "))
        is_valid.assert_not_called()

    def test_accepts_valid_iaid_after_trimming(self):
        with patch(
            "app.forms.lib.validators.is_iaid_valid", return_value=True
        ) as is_valid:
            RecordIAID()(None, FakeField("  C123456  "))
        is_valid.assert_called_once_with("C123456")

    def test_rejects_iaid_not_found_by_api(self):
        with (
            patch("app.forms.lib.validators.is_iaid_valid", return_value=False),
            self.assertRaisesRegex(ValidationError, "Record IAID is not valid"),
        ):
            RecordIAID()(None, FakeField("C999999"))

    def test_custom_error_message(self):
        with (
            patch("app.forms.lib.validators.is_iaid_valid", return_value=False),
            self.assertRaisesRegex(ValidationError, "Enter a valid record"),
        ):
            RecordIAID(message="Enter a valid record")(None, FakeField("C999999"))


if __name__ == "__main__":
    unittest.main()
