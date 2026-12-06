from django.test import TestCase

from datetime import timedelta, date

from django.core.exceptions import ValidationError
from django.test import TestCase, SimpleTestCase
from accounts.models import validate_birth_date


class BirthDateValidatorsTests(SimpleTestCase):
    def test_future_date_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_birth_date(date.today() + timedelta(days=1))

    def test_adult_is_accepted(self):
        validate_birth_date(date(1990, 1, 1))
