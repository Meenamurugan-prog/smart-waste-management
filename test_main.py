import os
import unittest
from unittest.mock import patch

import database
import main

TEST_DB = "test_waste.db"


class TestWasteManagement(unittest.TestCase):

    def setUp(self):
        # Use a separate test database so real data is not touched
        database.DB_NAME = TEST_DB
        if os.path.exists(TEST_DB):
            os.remove(TEST_DB)
        database.create_tables()

    def tearDown(self):
        if os.path.exists(TEST_DB):
            os.remove(TEST_DB)

    def get_bins(self):
        conn = database.connect()
        cur = conn.cursor()
        cur.execute("SELECT bin_id, location, fill_level FROM bins")
        rows = cur.fetchall()
        conn.close()
        return rows

    def test_add_bin(self):
        with patch("builtins.input", side_effect=["Anna Nagar"]):
            main.add_bin()
        self.assertEqual(self.get_bins(), [(1, "Anna Nagar", 0)])

    def test_add_bin_empty_location(self):
        with patch("builtins.input", side_effect=["   "]):
            main.add_bin()
        self.assertEqual(self.get_bins(), [])

    def test_update_fill_level(self):
        with patch("builtins.input", side_effect=["Marina"]):
            main.add_bin()
        with patch("builtins.input", side_effect=["1", "90"]):
            main.update_fill_level()
        self.assertEqual(self.get_bins()[0][2], 90)

    def test_update_fill_level_invalid_range(self):
        with patch("builtins.input", side_effect=["Marina"]):
            main.add_bin()
        with patch("builtins.input", side_effect=["1", "150"]):
            main.update_fill_level()
        self.assertEqual(self.get_bins()[0][2], 0)

    def test_collect_bin_resets_fill_level(self):
        with patch("builtins.input", side_effect=["Marina"]):
            main.add_bin()
        with patch("builtins.input", side_effect=["1", "95"]):
            main.update_fill_level()
        with patch("builtins.input", side_effect=["1"]):
            main.collect_bin()
        self.assertEqual(self.get_bins()[0][2], 0)


if __name__ == "__main__":
    unittest.main()
