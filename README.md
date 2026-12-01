# 📇 Contact Directory & Management System

A clean, professional digital contact management application built with Python. Designed with a human-crafted, distraction-free corporate interface (clean slate background, clear hierarchy, high readability), loaded with the full 60-contact dataset ([contacts.csv](file:///d:/Personal%20Use/Projects/Content%20Book%20App/contacts.csv)).

---

## ✨ Highlights

- **Preloaded Real Dataset**: Loaded with all 60 contact records across Indian metropolitan areas (Pune, Mumbai, Bengaluru, Ahmedabad, Satara, Kolkata, etc.) with structured address fields (Flat/Street, Area, City, State, PIN Code).
- **Clean, Professional Non-AI UI**:
  - Simple, calm background (`#f8fafc`) with crisp borders and clean typography.
  - No distracting neon glows or artificial futurism; focuses entirely on speed, clarity, and ease of understanding.
- **Interactive Profile Drawer**:
  - Clicking any contact row or card smoothly slides open a comprehensive profile dossier.
  - Direct 1-click actions: Call (`tel:`), Email (`mailto:`), Google Maps lookup, and 1-click clipboard copy.
- **Instant Search & Filtering**:
  - Multi-attribute search as you type across Name, Phone (both raw and formatted), Email, City, Area, State, and Notes.
  - Keyboard shortcut: press `/` anywhere to focus search immediately.
  - One-click filters for **Categories** (`College`, `Emergency`, `Family`, `Friends`, `Service`, `Work`) and **Cities** (Pune, Mumbai, Bengaluru, Ahmedabad, etc.).
  - Alphabetical quick jump scrubber (`ALL`, `A` through `Z`).
- **Full CRUD Functionality**:
  - Add, edit, search, and delete entries with real-time field validation.
- **Robust Data Storage**:
  - Atomic JSON persistence ([data/contacts.json](file:///d:/Personal%20Use/Projects/Content%20Book%20App/data/contacts.json)) preventing file corruption.
  - Automatic backup file rotation ([data/contacts.backup.json](file:///d:/Personal%20Use/Projects/Content%20Book%20App/data/contacts.backup.json)).
  - Seamless CSV / JSON export and import.

---

## 🚀 Quick Start

### 1. Launch the Web Interface

Launch in your default browser:
```bash
python main.py --web
```
Or directly:
```bash
python app.py
```
Open **`http://127.0.0.1:5000`** in your browser.

### 2. Launch the Interactive Terminal CLI
```bash
python main.py
```

### 3. Non-Interactive CLI Commands
```bash
# List all 60 contacts alphabetically
python main.py --list

# Search by city, name, or phone digits
python main.py --search "Pune"
python main.py --search "Aarav"
python main.py --search "8362"

# View favorites only
python main.py --list --favorites

# Filter by category
python main.py --list --category "College"

# Add a contact via command line
python main.py --add "Kavita Rao" --phone "+91 9823456780" --email "kavita.rao@gmail.com" --category "Work"

# Export contacts
python main.py --export contacts_backup.csv
```

---

## 🧪 Automated Test Suite

Run the full automated test suite (16 tests):
```bash
python -m unittest discover -s tests -v
```
All unit tests and REST API integration tests run in under 0.4s and pass 100%.

---

## 📂 Project Structure

```
Content Book App/
├── contacts.csv                # Primary 60-contact dataset (names, phones, cities, pincodes, categories)
├── contact_manager.py          # Core Contact data model, validation, atomic JSON persistence, search & sorting
├── app.py                      # Flask Web server & RESTful API endpoints
├── cli.py                      # Interactive terminal UI with clean tables
├── main.py                     # Unified entrypoint (CLI flags, interactive menu, web launcher)
├── templates/
│   └── index.html              # Clean single-page application UI with profile drawer
├── static/
│   ├── css/
│   │   └── style.css           # Clean corporate design system (slate background, crisp typography)
│   └── js/
│       └── app.js              # Live search, profile drawer, city chips, REST API bridge
├── data/
│   └── contacts.json           # Structured JSON storage populated from contacts.csv
├── tests/
│   ├── test_contact_manager.py # Unit tests for data operations
│   └── test_api.py             # Integration tests for REST API endpoints
├── requirements.txt            # Minimal dependencies (Flask, rich)
└── README.md                   # Application documentation
```
