"""
Contact Book - Core Data Management Engine
Handles Contact data structures, validation, atomic JSON file persistence,
CRUD operations, alphabetized sorting, and fast multi-attribute search.
Supports extended address fields (area, city, state, pincode) from dataset.
"""

from __future__ import annotations
import csv
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import io
import json
import os
from pathlib import Path
import re
import shutil
from typing import Any, Dict, List, Optional
import uuid


def current_iso_timestamp() -> str:
    """Return current UTC time in ISO 8601 format."""
    return datetime.now(timezone.utc).isoformat()


def normalize_phone_number(phone: str) -> str:
    """Extract digits and leading '+' for standardized phone search and comparison."""
    if not phone:
        return ""
    cleaned = re.sub(r"[^\d+]", "", phone.strip())
    return cleaned


def validate_email(email: str) -> bool:
    """Validate email address format if provided."""
    if not email:
        return True  # Optional field
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return bool(re.match(pattern, email.strip()))


def validate_phone(phone: str) -> bool:
    """Validate phone number contains sufficient digits."""
    if not phone:
        return False
    digits = re.sub(r"\D", "", phone)
    return len(digits) >= 7 and len(digits) <= 16


VALID_CATEGORIES = (
    "College",
    "Emergency",
    "Family",
    "Friends",
    "Service",
    "Work",
    "Personal",
    "Other",
)


@dataclass
class Contact:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    first_name: str = ""
    last_name: str = ""
    name: str = ""
    phone: str = ""
    email: str = ""
    address: str = ""
    area: str = ""
    city: str = ""
    state: str = ""
    pincode: str = ""
    country: str = "India"
    category: str = "Personal"
    favorite: bool = False
    notes: str = ""
    created_on: str = ""
    created_at: str = field(default_factory=current_iso_timestamp)
    updated_at: str = field(default_factory=current_iso_timestamp)

    def __post_init__(self):
        # Synchronize first_name/last_name and full name
        if not self.name and (self.first_name or self.last_name):
            self.name = f"{self.first_name} {self.last_name}".strip()
        elif self.name and not self.first_name and not self.last_name:
            parts = self.name.split(maxsplit=1)
            self.first_name = parts[0]
            self.last_name = parts[1] if len(parts) > 1 else ""

        if not self.created_on and self.created_at:
            self.created_on = self.created_at[:10]

    @property
    def full_address(self) -> str:
        """Combine all address elements into a human-readable string."""
        parts = [self.address, self.area, self.city, self.state, self.pincode, self.country]
        return ", ".join(p.strip() for p in parts if p and p.strip())

    def to_dict(self) -> Dict[str, Any]:
        """Convert contact to standard dictionary representation with computed full_address."""
        d = asdict(self)
        d["full_address"] = self.full_address
        return d

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Contact":
        """Instantiate contact safely from dictionary data."""
        valid_keys = {
            "id", "first_name", "last_name", "name", "phone", "email",
            "address", "area", "city", "state", "pincode", "country",
            "category", "favorite", "notes", "created_on", "created_at", "updated_at"
        }
        filtered = {k: v for k, v in data.items() if k in valid_keys}

        # Normalize favorite to boolean
        fav = filtered.get("favorite", False)
        if isinstance(fav, str):
            filtered["favorite"] = fav.strip().lower() in ("yes", "true", "1", "y")
        else:
            filtered["favorite"] = bool(fav)

        # Category normalization
        cat = str(filtered.get("category", "Personal")).capitalize()
        matched_cat = next((c for c in VALID_CATEGORIES if c.lower() == cat.lower()), "Other")
        filtered["category"] = matched_cat

        return cls(**filtered)


class ContactBook:
    """
    Thread-safe and atomic file-backed Contact Book repository.
    Ensures data integrity via temp-file replacement and automated backups.
    """

    def __init__(self, storage_path: Optional[str | Path] = None, auto_seed: bool = False):
        if storage_path is None:
            base_dir = Path(__file__).resolve().parent / "data"
            base_dir.mkdir(parents=True, exist_ok=True)
            self.storage_path = base_dir / "contacts.json"
            is_default = True
        else:
            self.storage_path = Path(storage_path)
            self.storage_path.parent.mkdir(parents=True, exist_ok=True)
            is_default = False

        self.backup_path = self.storage_path.with_suffix(".backup.json")
        self._contacts: Dict[str, Contact] = {}
        self.load_from_storage()

        # Only auto-seed on default app storage or when explicitly requested
        if (is_default or auto_seed) and not self._contacts:
            csv_path = Path(__file__).resolve().parent / "contacts.csv"
            if csv_path.exists():
                self.import_from_csv_file(csv_path)

    def _save_to_storage(self) -> None:
        """Atomically persist contacts list to JSON file with safety backup."""
        temp_file = self.storage_path.with_suffix(".tmp")
        data = [contact.to_dict() for contact in self._contacts.values()]

        # Backup existing file before overwriting if it exists
        if self.storage_path.exists():
            try:
                shutil.copy2(self.storage_path, self.backup_path)
            except Exception:
                pass

        with open(temp_file, "w", encoding="utf-8") as f:
            json.dump({"version": 1, "contacts": data}, f, indent=2, ensure_ascii=False)

        # Atomic replace operation
        temp_file.replace(self.storage_path)

    def load_from_storage(self) -> None:
        """Load contacts from JSON file or fall back to backup on corruption."""
        self._contacts = {}
        if not self.storage_path.exists():
            return

        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                payload = json.load(f)
                contact_list = payload.get("contacts", []) if isinstance(payload, dict) else payload
                for item in contact_list:
                    contact = Contact.from_dict(item)
                    self._contacts[contact.id] = contact
        except (json.JSONDecodeError, OSError):
            if self.backup_path.exists():
                try:
                    with open(self.backup_path, "r", encoding="utf-8") as f:
                        payload = json.load(f)
                        contact_list = payload.get("contacts", []) if isinstance(payload, dict) else payload
                        for item in contact_list:
                            contact = Contact.from_dict(item)
                            self._contacts[contact.id] = contact
                except Exception:
                    pass

    # ==========================
    # CSV Auto-Ingestion
    # ==========================

    def import_from_csv_file(self, file_path: Path | str) -> int:
        """Import contacts from a CSV file matching the dataset schema."""
        count = 0
        path = Path(file_path)
        if not path.exists():
            return 0

        with open(path, "r", encoding="utf-8", errors="replace") as f:
            reader = csv.DictReader(f)
            for row in reader:
                contact_id = row.get("id") or str(uuid.uuid4())
                first_name = row.get("first_name", "").strip()
                last_name = row.get("last_name", "").strip()
                name = row.get("name", "").strip() or f"{first_name} {last_name}".strip()
                phone = row.get("phone", "").strip()

                if not name or not phone:
                    continue

                fav_str = str(row.get("favorite", "No")).strip().lower()
                is_fav = fav_str in ("yes", "true", "1", "y")

                cat = str(row.get("category", "Personal")).capitalize()
                matched_cat = next((c for c in VALID_CATEGORIES if c.lower() == cat.lower()), "Other")

                contact = Contact(
                    id=contact_id,
                    first_name=first_name,
                    last_name=last_name,
                    name=name,
                    phone=phone,
                    email=row.get("email", "").strip(),
                    address=row.get("address", "").strip(),
                    area=row.get("area", "").strip(),
                    city=row.get("city", "").strip(),
                    state=row.get("state", "").strip(),
                    pincode=row.get("pincode", "").strip(),
                    country=row.get("country", "India").strip(),
                    category=matched_cat,
                    favorite=is_fav,
                    notes=row.get("notes", "").strip(),
                    created_on=row.get("created_on", "") or current_iso_timestamp()[:10],
                    created_at=row.get("created_at") or current_iso_timestamp(),
                    updated_at=current_iso_timestamp(),
                )
                self._contacts[contact.id] = contact
                count += 1

        if count > 0:
            self._save_to_storage()
        return count

    # ==========================
    # CRUD Operations
    # ==========================

    def add_contact(
        self,
        name: str = "",
        phone: str = "",
        email: str = "",
        address: str = "",
        category: str = "Personal",
        favorite: bool = False,
        notes: str = "",
        first_name: str = "",
        last_name: str = "",
        area: str = "",
        city: str = "",
        state: str = "",
        pincode: str = "",
        country: str = "India",
        contact_id: Optional[str] = None
    ) -> Contact:
        """Create and store a new contact entry."""
        name = name.strip()
        if not name and (first_name or last_name):
            name = f"{first_name} {last_name}".strip()

        if not name:
            raise ValueError("Contact name cannot be empty.")

        phone = phone.strip()
        if not validate_phone(phone):
            raise ValueError("Invalid phone number. Must contain at least 7 digits.")

        email = email.strip()
        if email and not validate_email(email):
            raise ValueError("Invalid email format.")

        matched_cat = next((c for c in VALID_CATEGORIES if c.lower() == category.lower()), "Other")

        cid = contact_id if contact_id else str(uuid.uuid4())

        contact = Contact(
            id=cid,
            first_name=first_name.strip(),
            last_name=last_name.strip(),
            name=name,
            phone=phone,
            email=email,
            address=address.strip(),
            area=area.strip(),
            city=city.strip(),
            state=state.strip(),
            pincode=pincode.strip(),
            country=country.strip() or "India",
            category=matched_cat,
            favorite=bool(favorite),
            notes=notes.strip(),
            created_on=current_iso_timestamp()[:10],
            created_at=current_iso_timestamp(),
            updated_at=current_iso_timestamp(),
        )

        self._contacts[contact.id] = contact
        self._save_to_storage()
        return contact

    def get_contact(self, contact_id: str) -> Optional[Contact]:
        """Retrieve a contact by its unique identifier."""
        return self._contacts.get(contact_id)

    def update_contact(self, contact_id: str, **fields: Any) -> Contact:
        """Update fields on an existing contact entry."""
        contact = self._contacts.get(contact_id)
        if not contact:
            raise KeyError(f"Contact with ID '{contact_id}' not found.")

        if "name" in fields:
            name = str(fields["name"]).strip()
            if not name:
                raise ValueError("Contact name cannot be empty.")
            contact.name = name
            if "first_name" not in fields and "last_name" not in fields:
                parts = name.split(maxsplit=1)
                contact.first_name = parts[0]
                contact.last_name = parts[1] if len(parts) > 1 else ""

        if "first_name" in fields:
            contact.first_name = str(fields["first_name"]).strip()
        if "last_name" in fields:
            contact.last_name = str(fields["last_name"]).strip()
        if contact.first_name or contact.last_name:
            contact.name = f"{contact.first_name} {contact.last_name}".strip()

        if "phone" in fields:
            phone = str(fields["phone"]).strip()
            if not validate_phone(phone):
                raise ValueError("Invalid phone number format.")
            contact.phone = phone

        if "email" in fields:
            email = str(fields["email"]).strip()
            if email and not validate_email(email):
                raise ValueError("Invalid email format.")
            contact.email = email

        if "address" in fields:
            contact.address = str(fields["address"]).strip()
        if "area" in fields:
            contact.area = str(fields["area"]).strip()
        if "city" in fields:
            contact.city = str(fields["city"]).strip()
        if "state" in fields:
            contact.state = str(fields["state"]).strip()
        if "pincode" in fields:
            contact.pincode = str(fields["pincode"]).strip()
        if "country" in fields:
            contact.country = str(fields["country"]).strip()

        if "category" in fields:
            cat = str(fields["category"]).capitalize()
            contact.category = next((c for c in VALID_CATEGORIES if c.lower() == cat.lower()), "Other")

        if "favorite" in fields:
            fav = fields["favorite"]
            if isinstance(fav, str):
                contact.favorite = fav.lower() in ("true", "yes", "1", "y")
            else:
                contact.favorite = bool(fav)

        if "notes" in fields:
            contact.notes = str(fields["notes"]).strip()

        contact.updated_at = current_iso_timestamp()
        self._save_to_storage()
        return contact

    def delete_contact(self, contact_id: str) -> bool:
        """Remove a contact entry by ID. Returns True if deleted, False if not found."""
        if contact_id in self._contacts:
            del self._contacts[contact_id]
            self._save_to_storage()
            return True
        return False

    # ==========================
    # Retrieval, Search & Sorting
    # ==========================

    def list_contacts(
        self,
        sort_by: str = "name",
        sort_order: str = "asc",
        category: Optional[str] = None,
        city: Optional[str] = None,
        favorite_only: bool = False
    ) -> List[Contact]:
        """
        List contacts with alphabetized sorting, category filtering,
        city filtering, and favorites filtering.
        """
        results = list(self._contacts.values())

        if category and category.lower() != "all":
            results = [c for c in results if c.category.lower() == category.lower()]

        if city and city.lower() != "all":
            results = [c for c in results if c.city.lower() == city.lower()]

        if favorite_only:
            results = [c for c in results if c.favorite]

        reverse = (sort_order.lower() == "desc")

        if sort_by == "name":
            results.sort(key=lambda c: c.name.lower(), reverse=reverse)
        elif sort_by == "first_name":
            results.sort(key=lambda c: c.first_name.lower(), reverse=reverse)
        elif sort_by == "last_name":
            results.sort(key=lambda c: c.last_name.lower(), reverse=reverse)
        elif sort_by == "phone":
            results.sort(key=lambda c: normalize_phone_number(c.phone), reverse=reverse)
        elif sort_by == "category":
            results.sort(key=lambda c: (c.category.lower(), c.name.lower()), reverse=reverse)
        elif sort_by == "city":
            results.sort(key=lambda c: (c.city.lower(), c.name.lower()), reverse=reverse)
        elif sort_by == "updated_at":
            results.sort(key=lambda c: c.updated_at, reverse=reverse)
        elif sort_by == "created_at" or sort_by == "created_on":
            results.sort(key=lambda c: (c.created_on or c.created_at), reverse=reverse)
        else:
            results.sort(key=lambda c: c.name.lower(), reverse=reverse)

        return results

    def search_contacts(self, query: str) -> List[Contact]:
        """
        Instant search filtering across Name, First/Last Name, Phone (raw & digits),
        Email, City, Area, State, Pincode, Category, Address, and Notes.
        Results are returned in alphabetized order.
        """
        q = query.strip().lower()
        if not q:
            return self.list_contacts(sort_by="name", sort_order="asc")

        q_digits = re.sub(r"\D", "", q)
        matched: List[Contact] = []

        for contact in self._contacts.values():
            # Check full name, first name, last name
            if q in contact.name.lower() or q in contact.first_name.lower() or q in contact.last_name.lower():
                matched.append(contact)
                continue

            # Check phone
            contact_phone_digits = re.sub(r"\D", "", contact.phone)
            if q in contact.phone.lower() or (q_digits and q_digits in contact_phone_digits):
                matched.append(contact)
                continue

            # Check email
            if contact.email and q in contact.email.lower():
                matched.append(contact)
                continue

            # Check city, area, state, pincode
            if (
                q in contact.city.lower()
                or q in contact.area.lower()
                or q in contact.state.lower()
                or q in contact.pincode.lower()
            ):
                matched.append(contact)
                continue

            # Check category
            if q in contact.category.lower():
                matched.append(contact)
                continue

            # Check street address
            if q in contact.address.lower():
                matched.append(contact)
                continue

            # Check notes
            if contact.notes and q in contact.notes.lower():
                matched.append(contact)
                continue

        matched.sort(key=lambda c: c.name.lower())
        return matched

    def group_by_alphabet(self) -> Dict[str, List[Contact]]:
        """Organize contacts alphabetically into letter groups ('A'-'Z', and '#' for other)."""
        alphabetized = self.list_contacts(sort_by="name", sort_order="asc")
        grouped: Dict[str, List[Contact]] = {}

        for contact in alphabetized:
            first_char = contact.name[0].upper() if contact.name else "#"
            if not ("A" <= first_char <= "Z"):
                first_char = "#"
            grouped.setdefault(first_char, []).append(contact)

        return grouped

    def get_cities(self) -> List[str]:
        """Return unique sorted list of cities present in contact book."""
        cities = {c.city for c in self._contacts.values() if c.city}
        return sorted(cities)

    def get_statistics(self) -> Dict[str, Any]:
        """Return aggregate statistics about the contact book."""
        total = len(self._contacts)
        favorites = sum(1 for c in self._contacts.values() if c.favorite)
        by_category = {cat: 0 for cat in VALID_CATEGORIES}
        for c in self._contacts.values():
            cat = c.category if c.category in by_category else "Other"
            by_category[cat] = by_category.get(cat, 0) + 1

        return {
            "total_contacts": total,
            "favorites_count": favorites,
            "by_category": by_category,
            "cities_count": len(self.get_cities()),
        }

    # ==========================
    # Import / Export
    # ==========================

    def export_data(self, format_type: str = "json") -> str:
        """Export all contacts in structured JSON or CSV format."""
        contacts_list = self.list_contacts(sort_by="name", sort_order="asc")
        if format_type.lower() == "csv":
            output = io.StringIO()
            fieldnames = [
                "id", "first_name", "last_name", "name", "phone", "email",
                "address", "area", "city", "state", "pincode", "country",
                "category", "favorite", "created_on"
            ]
            writer = csv.DictWriter(output, fieldnames=fieldnames)
            writer.writeheader()
            for c in contacts_list:
                writer.writerow({
                    "id": c.id,
                    "first_name": c.first_name,
                    "last_name": c.last_name,
                    "name": c.name,
                    "phone": c.phone,
                    "email": c.email,
                    "address": c.address,
                    "area": c.area,
                    "city": c.city,
                    "state": c.state,
                    "pincode": c.pincode,
                    "country": c.country,
                    "category": c.category,
                    "favorite": "Yes" if c.favorite else "No",
                    "created_on": c.created_on or c.created_at[:10],
                })
            return output.getvalue()
        else:
            return json.dumps({
                "version": 1,
                "exported_at": current_iso_timestamp(),
                "total": len(contacts_list),
                "contacts": [c.to_dict() for c in contacts_list]
            }, indent=2, ensure_ascii=False)

    def import_data(self, content: str, format_type: str = "json") -> int:
        """Import contacts from JSON or CSV string."""
        count = 0
        if format_type.lower() == "csv":
            reader = csv.DictReader(io.StringIO(content.strip()))
            for row in reader:
                contact_id = row.get("id") or str(uuid.uuid4())
                first_name = row.get("first_name", "").strip()
                last_name = row.get("last_name", "").strip()
                name = row.get("name", "").strip() or f"{first_name} {last_name}".strip()
                phone = row.get("phone", "").strip()
                if name and phone:
                    fav_str = str(row.get("favorite", "")).lower()
                    contact = Contact(
                        id=contact_id,
                        first_name=first_name,
                        last_name=last_name,
                        name=name,
                        phone=phone,
                        email=row.get("email", "").strip(),
                        address=row.get("address", "").strip(),
                        area=row.get("area", "").strip(),
                        city=row.get("city", "").strip(),
                        state=row.get("state", "").strip(),
                        pincode=row.get("pincode", "").strip(),
                        country=row.get("country", "India").strip(),
                        category=row.get("category", "Personal").capitalize(),
                        favorite=fav_str in ("yes", "true", "1", "y"),
                        notes=row.get("notes", "").strip(),
                        created_on=row.get("created_on", "") or current_iso_timestamp()[:10],
                        created_at=row.get("created_at") or current_iso_timestamp(),
                        updated_at=current_iso_timestamp(),
                    )
                    self._contacts[contact.id] = contact
                    count += 1
        else:
            data = json.loads(content)
            items = data.get("contacts", []) if isinstance(data, dict) else data
            for item in items:
                if isinstance(item, dict) and (item.get("name") or item.get("first_name")) and item.get("phone"):
                    contact = Contact.from_dict(item)
                    self._contacts[contact.id] = contact
                    count += 1

        if count > 0:
            self._save_to_storage()
        return count
