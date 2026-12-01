"""
Integration tests for Contact Book Flask REST API endpoints.
"""

from __future__ import annotations
import json
import tempfile
from pathlib import Path
import unittest

from app import app
import contact_manager
from contact_manager import ContactBook


class TestContactBookAPI(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.test_storage = Path(self.temp_dir.name) / "api_contacts.json"
        
        # Patch app's book instance
        self.book = ContactBook(storage_path=self.test_storage)
        import app as app_module
        app_module.book = self.book

        self.client = app.test_client()
        self.client.testing = True

        # Preload two contacts
        self.c1 = self.book.add_contact(
            name="Alpha Agent",
            phone="+1 (555) 000-1111",
            email="alpha@shield.gov",
            category="Work",
            favorite=True
        )
        self.c2 = self.book.add_contact(
            name="Beta Bravo",
            phone="+1 (555) 000-2222",
            email="beta@bravo.org",
            category="Personal",
            favorite=False
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_get_contacts(self):
        res = self.client.get("/api/contacts")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["count"], 2)

    def test_search_contacts_endpoint(self):
        res = self.client.get("/api/contacts?q=Alpha")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(len(data["contacts"]), 1)
        self.assertEqual(data["contacts"][0]["name"], "Alpha Agent")

    def test_create_contact_endpoint(self):
        payload = {
            "name": "Charlie Chaplin",
            "phone": "+1 (555) 333-4444",
            "email": "charlie@silentfilm.com",
            "category": "Friends",
            "favorite": True,
            "address": "Hollywood Blvd",
            "notes": "Classic cinema icon"
        }
        res = self.client.post("/api/contacts", json=payload)
        self.assertEqual(res.status_code, 201)
        data = res.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["contact"]["name"], "Charlie Chaplin")
        self.assertEqual(len(self.book._contacts), 3)

    def test_update_contact_endpoint(self):
        payload = {"name": "Alpha Prime", "favorite": False}
        res = self.client.put(f"/api/contacts/{self.c1.id}", json=payload)
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["contact"]["name"], "Alpha Prime")
        self.assertFalse(data["contact"]["favorite"])

    def test_toggle_favorite_endpoint(self):
        res = self.client.post(f"/api/contacts/{self.c2.id}/favorite")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["contact"]["favorite"])

    def test_delete_contact_endpoint(self):
        res = self.client.delete(f"/api/contacts/{self.c2.id}")
        self.assertEqual(res.status_code, 200)
        self.assertIsNone(self.book.get_contact(self.c2.id))

    def test_export_and_import_endpoints(self):
        res = self.client.get("/api/export?format=json")
        self.assertEqual(res.status_code, 200)
        exported_data = res.data.decode("utf-8")
        self.assertIn("Alpha Agent", exported_data)

        # Import payload
        import_payload = {
            "content": json.dumps([
                {"name": "Zeta Zephyr", "phone": "555-999-8888", "category": "Other"}
            ]),
            "format": "json"
        }
        res_import = self.client.post("/api/import", json=import_payload)
        self.assertEqual(res_import.status_code, 200)
        data = res_import.get_json()
        self.assertEqual(data["imported_count"], 1)


if __name__ == "__main__":
    unittest.main()
