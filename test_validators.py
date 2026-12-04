import unittest

from validators import validate_location


class TestValidateLocation(unittest.TestCase):

    def test_valid_location(self):
        self.assertEqual(validate_location("Anna Nagar", []), (True, ""))

    def test_empty_location(self):
        ok, message = validate_location("", [])
        self.assertFalse(ok)
        self.assertEqual(message, "Location cannot be empty")

    def test_spaces_only(self):
        ok, message = validate_location("   ", [])
        self.assertFalse(ok)
        self.assertEqual(message, "Location cannot be empty")

    def test_numbers_only(self):
        ok, message = validate_location("123", [])
        self.assertFalse(ok)
        self.assertEqual(message, "Location cannot be only numbers")

    def test_duplicate_location_ignores_case_and_spaces(self):
        ok, message = validate_location("  chennai ", ["Chennai"])
        self.assertFalse(ok)
        self.assertEqual(message, "This location already exists")

    def test_too_long_location(self):
        ok, message = validate_location("a" * 51, [])
        self.assertFalse(ok)

    def test_location_with_number_and_text_is_allowed(self):
        self.assertEqual(validate_location("Bus Stand 2", []), (True, ""))


if __name__ == "__main__":
    unittest.main()
