"""
Automated Unit Tests for Contact Book Core Manager
Verifies CRUD operations, search mechanics, validation, alphabetized sorting,
and structured file persistence.
"""

from __future__ import annotations
import json
import os
from pathlib import Path
import tempfile
import unittest

from contact_manager import Contact, ContactBook, normalize_phone_number, validate_email, validate_phone


class TestContactManager(unittest.TestCase):
    def setUp(self):
        """Create a temporary directory and fresh ContactBook for isolated testing."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.storage_file = Path(self.temp_dir.name) / "test_contacts.json"
        self.book = ContactBook(storage_path=self.storage_file)

    def tearDown(self):
        """Clean up temporary directory after each test."""
        self.temp_dir.cleanup()

    def test_validation_helpers(self):
        """Test phone and email validation logic."""
        self.assertTrue(validate_phone("+1 (555) 123-4567"))
        self.assertTrue(validate_phone("9876543210"))
        self.assertTrue(validate_phone("123-4567"))
        self.assertFalse(validate_phone("12345"))  # Too short
        self.assertFalse(validate_phone(""))

        self.assertTrue(validate_email("test@example.com"))
        self.assertTrue(validate_email("user.name+tag@domain.co.uk"))
        self.assertTrue(validate_email(""))  # Optional
        self.assertFalse(validate_email("invalid-email"))
        self.assertFalse(validate_email("missing-at.com"))

        self.assertEqual(normalize_phone_number("+1 (555) 123-4567"), "+15551234567")
        self.assertEqual(normalize_phone_number("555.234.5678"), "5552345678")

    def test_create_and_read_contact(self):
        """Test adding a contact and reading it back."""
        contact = self.book.add_contact(
            name="Alice Walker",
            phone="+1 (555) 111-2222",
            email="alice@example.com",
            address="123 Wonderland Ave",
            category="Friends",
            favorite=True,
            notes="Author and friend"
        )
        self.assertIsNotNone(contact.id)
        self.assertEqual(contact.name, "Alice Walker")
        self.assertEqual(contact.category, "Friends")
        self.assertTrue(contact.favorite)

        # Retrieve
        retrieved = self.book.get_contact(contact.id)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.phone, "+1 (555) 111-2222")
        self.assertEqual(retrieved.address, "123 Wonderland Ave")

    def test_add_contact_validation_failures(self):
        """Test that invalid name or phone raises ValueError."""
        with self.assertRaises(ValueError):
            self.book.add_contact(name="", phone="555-123-4567")

        with self.assertRaises(ValueError):
            self.book.add_contact(name="John Doe", phone="123")  # Too short

        with self.assertRaises(ValueError):
            self.book.add_contact(name="John Doe", phone="555-123-4567", email="bad-email")

    def test_update_contact(self):
        """Test updating fields on an existing contact."""
        c = self.book.add_contact(name="Bob Smith", phone="555-000-1111", category="Personal")
        updated = self.book.update_contact(
            c.id,
            name="Robert Smith",
            email="robert.smith@corp.com",
            favorite=True,
            category="Work"
        )
        self.assertEqual(updated.name, "Robert Smith")
        self.assertEqual(updated.email, "robert.smith@corp.com")
        self.assertTrue(updated.favorite)
        self.assertEqual(updated.category, "Work")

        # Nonexistent contact update should raise KeyError
        with self.assertRaises(KeyError):
            self.book.update_contact("non-existent-id", name="Ghost")

    def test_delete_contact(self):
        """Test contact removal."""
        c = self.book.add_contact(name="Charlie Chaplin", phone="555-333-4444")
        self.assertTrue(self.book.delete_contact(c.id))
        self.assertIsNone(self.book.get_contact(c.id))
        self.assertFalse(self.book.delete_contact(c.id))  # Second delete returns False

    def test_instant_search_by_name_and_phone(self):
        """Test instant search matches by name and phone number (raw and formatted)."""
        self.book.add_contact(name="David Copperfield", phone="+1 (555) 987-6543", email="magic@illusion.com")
        self.book.add_contact(name="Elena Rostova", phone="+44 20 7946 0958", email="elena@rostov.ru")
        self.book.add_contact(name="Frank Castle", phone="555-987-0000", address="New York City")

        # Search by partial name
        results = self.book.search_contacts("david")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].name, "David Copperfield")

        # Search by digits without punctuation
        results = self.book.search_contacts("9876543")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].name, "David Copperfield")

        # Search matching multiple entries
        results = self.book.search_contacts("555")
        self.assertEqual(len(results), 2)  # David and Frank

        # Search by email
        results = self.book.search_contacts("rostov.ru")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].name, "Elena Rostova")

        # Empty search returns all contacts
        self.assertEqual(len(self.book.search_contacts("")), 3)

    def test_alphabetical_sorting_and_grouping(self):
        """Test alphabetized sorting and A-Z grouping."""
        self.book.add_contact(name="Zachary Taylor", phone="555-111-0001")
        self.book.add_contact(name="Alice Cooper", phone="555-111-0002")
        self.book.add_contact(name="Benjamin Franklin", phone="555-111-0003")
        self.book.add_contact(name="alan Turing", phone="555-111-0004")  # Lowercase test

        # Ascending sort
        sorted_asc = self.book.list_contacts(sort_by="name", sort_order="asc")
        names_asc = [c.name for c in sorted_asc]
        self.assertEqual(names_asc, ["alan Turing", "Alice Cooper", "Benjamin Franklin", "Zachary Taylor"])

        # Descending sort
        sorted_desc = self.book.list_contacts(sort_by="name", sort_order="desc")
        names_desc = [c.name for c in sorted_desc]
        self.assertEqual(names_desc, ["Zachary Taylor", "Benjamin Franklin", "Alice Cooper", "alan Turing"])

        # Grouping by alphabet letter
        grouped = self.book.group_by_alphabet()
        self.assertIn("A", grouped)
        self.assertEqual(len(grouped["A"]), 2)
        self.assertIn("B", grouped)
        self.assertIn("Z", grouped)

    def test_structured_file_persistence_and_reloading(self):
        """Test that data is securely saved in JSON format and successfully reloaded."""
        c = self.book.add_contact(
            name="Grace Hopper",
            phone="555-444-5555",
            email="grace@navy.mil",
            address="Arlington, VA"
        )
        self.assertTrue(self.storage_file.exists())

        # Inspect raw JSON file content
        with open(self.storage_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertIn("contacts", data)
        self.assertEqual(len(data["contacts"]), 1)
        self.assertEqual(data["contacts"][0]["name"], "Grace Hopper")

        # Create new ContactBook instance pointing to same file
        new_book = ContactBook(storage_path=self.storage_file)
        self.assertEqual(len(new_book._contacts), 1)
        reloaded_contact = new_book.get_contact(c.id)
        self.assertIsNotNone(reloaded_contact)
        self.assertEqual(reloaded_contact.name, "Grace Hopper")
        self.assertEqual(reloaded_contact.email, "grace@navy.mil")

    def test_export_and_import(self):
        """Test export to JSON/CSV and import back."""
        self.book.add_contact(name="John Watson", phone="555-888-9999", email="watson@bakerst.co.uk")
        self.book.add_contact(name="Sherlock Holmes", phone="555-221-1234", category="Services")

        # Export JSON
        exported_json = self.book.export_data(format_type="json")
        self.assertIn("Sherlock Holmes", exported_json)

        # Export CSV
        exported_csv = self.book.export_data(format_type="csv")
        self.assertIn("John Watson", exported_csv)
        self.assertIn("phone", exported_csv)

        # Import into fresh book
        fresh_storage = Path(self.temp_dir.name) / "fresh_contacts.json"
        fresh_book = ContactBook(storage_path=fresh_storage)
        imported_count = fresh_book.import_data(exported_json, format_type="json")
        self.assertEqual(imported_count, 2)
        self.assertEqual(len(fresh_book.list_contacts()), 2)


if __name__ == "__main__":
    unittest.main()
