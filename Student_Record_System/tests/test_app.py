"""Unit and integration tests for the Student Record Management System."""

import os
import tempfile
import unittest

from app import create_app


class StudentRecordAppTestCase(unittest.TestCase):
    """Test CRUD routes, validation, search, CSV export, and API."""

    def setUp(self):
        self.db_fd, self.db_path = tempfile.mkstemp(suffix=".db")
        self.app = create_app(
            {"TESTING": True, "DATABASE_PATH": self.db_path}
        )
        self.client = self.app.test_client()

    def tearDown(self):
        os.close(self.db_fd)
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def _sample_form(self, roll="BT24CS101", email="test.student@college.edu"):
        return {
            "roll_number": roll,
            "full_name": "Test Student",
            "email": email,
            "phone": "9876543210",
            "dob": "2005-05-10",
            "gender": "Male",
            "department": "CSE",
            "semester": "5",
            "cgpa": "8.75",
            "address": "123 Campus Hostel",
            "status": "Active",
        }

    def test_dashboard_loads_empty(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Academic Dashboard", resp.data)
        self.assertIn(b"No Student Records Yet", resp.data)

    def test_seed_demo_data_and_dashboard_stats(self):
        resp = self.client.post("/students/seed", follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Loaded 7 sample student records!", resp.data)
        self.assertIn(b"Vikram Reddy", resp.data)

        list_resp = self.client.get("/students")
        self.assertEqual(list_resp.status_code, 200)
        self.assertIn(b"Aarav Sharma", list_resp.data)

    def test_create_view_edit_delete_student(self):
        # Create
        resp = self.client.post(
            "/students/add", data=self._sample_form(), follow_redirects=True
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Test Student", resp.data)
        self.assertIn(b"BT24CS101", resp.data)

        # Search in list
        resp = self.client.get("/students?search=BT24CS101")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Test Student", resp.data)

        # Edit
        updated = self._sample_form()
        updated["full_name"] = "Updated Student"
        updated["cgpa"] = "9.25"
        resp = self.client.post(
            "/students/1/edit", data=updated, follow_redirects=True
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Updated Student", resp.data)
        self.assertIn(b"9.25", resp.data)

        # CSV export
        resp = self.client.get("/students/export")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.mimetype, "text/csv")
        self.assertIn(b"Updated Student", resp.data)

        # JSON API
        resp = self.client.get("/api/students")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["roll_number"], "BT24CS101")

        # Delete
        resp = self.client.post("/students/1/delete", follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Deleted record for", resp.data)
        self.assertIn(b"Showing 0 student record(s)", resp.data)

    def test_validation_rejects_invalid_cgpa_and_duplicate_roll(self):
        bad_form = self._sample_form()
        bad_form["cgpa"] = "11.5"
        resp = self.client.post("/students/add", data=bad_form)
        self.assertEqual(resp.status_code, 400)
        self.assertIn(b"CGPA must be between 0.00 and 10.00", resp.data)

        # Insert valid first
        self.client.post("/students/add", data=self._sample_form())
        # Duplicate roll number
        resp = self.client.post(
            "/students/add",
            data=self._sample_form(roll="BT24CS101", email="other@college.edu"),
        )
        self.assertEqual(resp.status_code, 400)
        self.assertIn(b"already exists", resp.data)

    def test_404_for_missing_student(self):
        resp = self.client.get("/students/999")
        self.assertEqual(resp.status_code, 404)


if __name__ == "__main__":
    unittest.main()
