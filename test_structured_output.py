import unittest
from structured_output import parse_and_validate

class ValidationTests(unittest.TestCase):
    def test_valid_json(self):
        data, errors = parse_and_validate('{"name":"Rahul","age":20,"course":"B.Tech CSE"}')
        self.assertEqual(errors, [])
        self.assertEqual(data["age"], 20)

    def test_invalid_json(self):
        data, errors = parse_and_validate('not json')
        self.assertIsNone(data)
        self.assertTrue(errors)

    def test_missing_field(self):
        data, errors = parse_and_validate('{"name":"Rahul","course":"B.Tech CSE"}')
        self.assertIsNone(data)
        self.assertIn("Missing required field: age", errors)

    def test_wrong_type(self):
        data, errors = parse_and_validate('{"name":"Rahul","age":"20","course":"B.Tech CSE"}')
        self.assertIsNone(data)
        self.assertTrue(any("integer" in e for e in errors))

if __name__ == "__main__":
    unittest.main()
