"""
Contact Book Application - Main Entrypoint
Supports interactive CLI, non-interactive command line flags, and web GUI launching.
"""

from __future__ import annotations
import argparse
import sys
from typing import Optional

from contact_manager import ContactBook
from cli import (
    display_contacts_table,
    display_contact_details,
    run_interactive_cli,
)


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="📇 Contact Book Application - Digital Contact Management System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                              # Interactive CLI mode
  python main.py --web                        # Launch modern Web UI
  python main.py --list                       # Print all contacts (Alphabetized)
  python main.py --search "Alice"             # Search contacts by name, phone, or email
  python main.py --search "555"               # Search by phone digits
  python main.py --add "Sarah Connor" --phone "555-123-4567" --email "sarah@resistance.org"
  python main.py --export contacts.json       # Export contacts
  python main.py --import contacts.json       # Import contacts
"""
    )

    parser.add_argument("--web", action="store_true", help="Launch the Web Interface in your default browser")
    parser.add_argument("--port", type=int, default=5000, help="Port to run the web server on (default: 5000)")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Host interface (default: 127.0.0.1)")
    parser.add_argument("--no-browser", action="store_true", help="Do not automatically open browser on web launch")

    parser.add_argument("--list", action="store_true", help="List all contacts sorted alphabetically")
    parser.add_argument("--search", type=str, metavar="QUERY", help="Search contacts by name, phone number, or email")
    parser.add_argument("--category", type=str, metavar="CAT", help="Filter contact list by category")
    parser.add_argument("--favorites", action="store_true", help="List favorite contacts only")

    parser.add_argument("--add", type=str, metavar="NAME", help="Add new contact with specified Full Name")
    parser.add_argument("--phone", type=str, metavar="PHONE", help="Phone number for contact creation")
    parser.add_argument("--email", type=str, default="", metavar="EMAIL", help="Email address for contact creation")
    parser.add_argument("--address", type=str, default="", metavar="ADDR", help="Physical address for contact creation")
    parser.add_argument("--notes", type=str, default="", metavar="NOTES", help="Notes for contact creation")
    parser.add_argument("--favorite", action="store_true", help="Flag new contact as favorite")

    parser.add_argument("--delete", type=str, metavar="ID", help="Delete contact by unique ID")
    parser.add_argument("--export", type=str, metavar="FILE", help="Export contacts to JSON or CSV file")
    parser.add_argument("--import-file", type=str, metavar="FILE", help="Import contacts from JSON or CSV file")

    return parser.parse_args()


def main() -> None:
    args = parse_arguments()
    book = ContactBook()

    # Launch Web App if requested
    if args.web:
        from app import run_web_app
        run_web_app(host=args.host, port=args.port, open_browser=not args.no_browser)
        return

    # Check non-interactive CLI flags
    if args.list:
        contacts = book.list_contacts(
            sort_by="name",
            sort_order="asc",
            category=args.category,
            favorite_only=args.favorites
        )
        title = "All Contacts (Alphabetized)"
        if args.favorites:
            title = "Favorite Contacts"
        elif args.category:
            title = f"Contacts in Category: {args.category}"
        display_contacts_table(contacts, title)
        return

    if args.search:
        results = book.search_contacts(args.search)
        display_contacts_table(results, f"Search Results for '{args.search}'")
        return

    if args.add:
        if not args.phone:
            print("Error: --phone is required when adding a contact via CLI. Example: --add 'John' --phone '555-1234'")
            sys.exit(1)
        try:
            new_contact = book.add_contact(
                name=args.add,
                phone=args.phone,
                email=args.email,
                address=args.address,
                category=args.category if args.category else "Personal",
                favorite=args.favorite,
                notes=args.notes
            )
            print(f"✔ Contact created successfully! ID: {new_contact.id}")
            display_contact_details(new_contact)
        except Exception as e:
            print(f"Error creating contact: {e}")
            sys.exit(1)
        return

    if args.delete:
        if book.delete_contact(args.delete):
            print(f"✔ Contact with ID '{args.delete}' deleted successfully.")
        else:
            print(f"Error: Contact with ID '{args.delete}' not found.")
            sys.exit(1)
        return

    if args.export:
        fmt = "csv" if args.export.lower().endswith(".csv") else "json"
        data = book.export_data(format_type=fmt)
        with open(args.export, "w", encoding="utf-8") as f:
            f.write(data)
        print(f"✔ Exported {len(book._contacts)} contacts to '{args.export}'")
        return

    if args.import_file:
        fmt = "csv" if args.import_file.lower().endswith(".csv") else "json"
        with open(args.import_file, "r", encoding="utf-8") as f:
            content = f.read()
        count = book.import_data(content, format_type=fmt)
        print(f"✔ Successfully imported {count} contacts from '{args.import_file}'")
        return

    # If no flags passed, launch interactive CLI
    run_interactive_cli(book)


if __name__ == "__main__":
    main()
