"""
Interactive and non-interactive Command-Line Interface for Contact Book.
Features styled tables, input validation, alphabetized views, instant search,
and CRUD workflows.
"""

from __future__ import annotations
import argparse
import os
import sys
from typing import List, Optional

from contact_manager import Contact, ContactBook, VALID_CATEGORIES, validate_email, validate_phone

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.prompt import Prompt, Confirm
    from rich.text import Text
    RICH_AVAILABLE = True
    console = Console()
except ImportError:
    RICH_AVAILABLE = False
    console = None


def clear_screen() -> None:
    """Clear terminal screen cross-platform."""
    os.system("cls" if os.name == "nt" else "clear")


def print_banner() -> None:
    """Display stylized application header."""
    if RICH_AVAILABLE:
        console.print(
            Panel.fit(
                "[bold cyan]📇 CONTACT BOOK APPLICATION[/bold cyan]\n"
                "[dim]Digital Contact Management System • Instant Search • CRUD Engine[/dim]",
                border_style="cyan"
            )
        )
    else:
        print("=" * 60)
        print("           📇 CONTACT BOOK APPLICATION")
        print("   Digital Contact Management • Instant Search • CRUD")
        print("=" * 60)


def display_contacts_table(contacts: List[Contact], title: str = "Contacts List") -> None:
    """Render contacts in a formatted table."""
    if not contacts:
        if RICH_AVAILABLE:
            console.print(f"[yellow]No contacts found in '{title}'.[/yellow]")
        else:
            print(f"No contacts found in '{title}'.")
        return

    if RICH_AVAILABLE:
        table = Table(title=f"[bold]{title}[/bold] ({len(contacts)} entries)", header_style="bold blue")
        table.add_column("#", style="dim", width=4, justify="right")
        table.add_column("★", justify="center", width=3)
        table.add_column("Full Name", style="bold green", min_width=18)
        table.add_column("Phone Number", style="cyan", min_width=16)
        table.add_column("Email Address", style="magenta", min_width=22)
        table.add_column("Location (City)", style="blue", min_width=14)
        table.add_column("Category", style="yellow", min_width=10)

        for idx, c in enumerate(contacts, 1):
            fav_icon = "[yellow]★[/yellow]" if c.favorite else "[dim]☆[/dim]"
            loc = f"{c.city} ({c.area})" if c.area and c.city else (c.city or c.area or "[dim]—[/dim]")
            table.add_row(
                str(idx),
                fav_icon,
                c.name,
                c.phone,
                c.email or "[dim]—[/dim]",
                loc,
                c.category
            )
        console.print(table)
    else:
        print(f"\n--- {title} ({len(contacts)} contacts) ---")
        print(f"{'#':<4} {'★':<2} {'Name':<22} {'Phone':<18} {'Category':<10} {'Email':<25}")
        print("-" * 85)
        for idx, c in enumerate(contacts, 1):
            fav = "★" if c.favorite else " "
            email_display = c.email if c.email else "—"
            print(f"{idx:<4} {fav:<2} {c.name[:20]:<22} {c.phone[:16]:<18} {c.category[:9]:<10} {email_display[:24]:<25}")


def display_contact_details(contact: Contact) -> None:
    """Display comprehensive information for a single contact."""
    if RICH_AVAILABLE:
        fav_text = "[bold yellow]★ Favorite[/bold yellow]" if contact.favorite else "[dim]Standard Contact[/dim]"
        body = (
            f"[bold green]Name:[/bold green]     {contact.name}\n"
            f"[bold cyan]Phone:[/bold cyan]    {contact.phone}\n"
            f"[bold magenta]Email:[/bold magenta]    {contact.email or '[dim]Not provided[/dim]'}\n"
            f"[bold yellow]Category:[/bold yellow] {contact.category} ({fav_text})\n"
            f"[bold white]Address:[/bold white]  {contact.address or '[dim]Not provided[/dim]'}\n"
            f"[bold blue]Notes:[/bold blue]    {contact.notes or '[dim]No notes[/dim]'}\n"
            f"[dim]ID: {contact.id}[/dim]\n"
            f"[dim]Created: {contact.created_at} | Updated: {contact.updated_at}[/dim]"
        )
        console.print(Panel(body, title=f"Contact Card - {contact.name}", border_style="green"))
    else:
        print("\n" + "=" * 50)
        print(f"Contact Card: {contact.name} {'[★ Favorite]' if contact.favorite else ''}")
        print("=" * 50)
        print(f"Phone:    {contact.phone}")
        print(f"Email:    {contact.email or '—'}")
        print(f"Category: {contact.category}")
        print(f"Address:  {contact.address or '—'}")
        print(f"Notes:    {contact.notes or '—'}")
        print(f"ID:       {contact.id}")
        print("=" * 50)


def interactive_add_contact(book: ContactBook) -> None:
    """Prompt user to add a new contact with instant input validation."""
    if RICH_AVAILABLE:
        console.print("\n[bold cyan]➕ Add New Contact[/bold cyan]")
    else:
        print("\n--- Add New Contact ---")

    while True:
        name = input("Full Name (required): ").strip()
        if name:
            break
        print("Error: Name cannot be empty.")

    while True:
        phone = input("Phone Number (required, min 7 digits): ").strip()
        if validate_phone(phone):
            break
        print("Error: Invalid phone number. Please enter a valid number (e.g. +1 555-123-4567 or 9876543210).")

    while True:
        email = input("Email Address (optional, press Enter to skip): ").strip()
        if not email or validate_email(email):
            break
        print("Error: Invalid email format. Please enter a valid address (e.g. name@domain.com).")

    address = input("Physical Address (optional, press Enter to skip): ").strip()

    print(f"Available Categories: {', '.join(VALID_CATEGORIES)}")
    category_in = input(f"Category [{VALID_CATEGORIES[0]}]: ").strip().capitalize()
    category = category_in if category_in in VALID_CATEGORIES else "Personal"

    fav_in = input("Mark as Favorite? (y/N): ").strip().lower()
    favorite = fav_in in ("y", "yes", "true", "1")

    notes = input("Notes (optional): ").strip()

    try:
        new_contact = book.add_contact(
            name=name,
            phone=phone,
            email=email,
            address=address,
            category=category,
            favorite=favorite,
            notes=notes,
        )
        if RICH_AVAILABLE:
            console.print(f"[bold green]✔ Contact '{new_contact.name}' added successfully![/bold green]")
        else:
            print(f"✔ Contact '{new_contact.name}' added successfully!")
    except Exception as e:
        print(f"Failed to add contact: {e}")


def interactive_edit_contact(book: ContactBook) -> None:
    """Prompt user to update an existing contact."""
    contacts = book.list_contacts(sort_by="name")
    if not contacts:
        print("No contacts available to edit.")
        return

    display_contacts_table(contacts, "Select Contact to Edit")
    sel = input("\nEnter row number or Contact Name/ID to edit (or 'c' to cancel): ").strip()
    if sel.lower() == "c" or not sel:
        return

    target: Optional[Contact] = None
    if sel.isdigit() and 1 <= int(sel) <= len(contacts):
        target = contacts[int(sel) - 1]
    else:
        # Search by exact or partial match
        matches = book.search_contacts(sel)
        if matches:
            target = matches[0]

    if not target:
        print(f"Contact '{sel}' not found.")
        return

    display_contact_details(target)
    print("\nPress [Enter] to leave a field unchanged:")

    new_name = input(f"Name [{target.name}]: ").strip()
    new_phone = input(f"Phone [{target.phone}]: ").strip()
    new_email = input(f"Email [{target.email}]: ").strip()
    new_address = input(f"Address [{target.address}]: ").strip()
    new_cat = input(f"Category [{target.category}]: ").strip().capitalize()
    new_fav_in = input(f"Favorite ({'Yes' if target.favorite else 'No'}) [y/n/leave]: ").strip().lower()
    new_notes = input(f"Notes [{target.notes}]: ").strip()

    updates = {}
    if new_name:
        updates["name"] = new_name
    if new_phone:
        updates["phone"] = new_phone
    if new_email:
        updates["email"] = new_email
    if new_address:
        updates["address"] = new_address
    if new_cat and new_cat in VALID_CATEGORIES:
        updates["category"] = new_cat
    if new_fav_in in ("y", "yes", "true", "1"):
        updates["favorite"] = True
    elif new_fav_in in ("n", "no", "false", "0"):
        updates["favorite"] = False
    if new_notes:
        updates["notes"] = new_notes

    if not updates:
        print("No changes made.")
        return

    try:
        updated = book.update_contact(target.id, **updates)
        if RICH_AVAILABLE:
            console.print(f"[bold green]✔ Contact '{updated.name}' successfully updated![/bold green]")
        else:
            print(f"✔ Contact '{updated.name}' successfully updated!")
    except Exception as e:
        print(f"Error updating contact: {e}")


def interactive_delete_contact(book: ContactBook) -> None:
    """Prompt user to delete a contact with confirmation."""
    contacts = book.list_contacts(sort_by="name")
    if not contacts:
        print("No contacts to delete.")
        return

    display_contacts_table(contacts, "Select Contact to Delete")
    sel = input("\nEnter row number to delete (or 'c' to cancel): ").strip()
    if sel.lower() == "c" or not sel:
        return

    if not (sel.isdigit() and 1 <= int(sel) <= len(contacts)):
        print("Invalid selection.")
        return

    target = contacts[int(sel) - 1]
    confirm = input(f"Are you sure you want to delete '{target.name}' ({target.phone})? (y/N): ").strip().lower()
    if confirm in ("y", "yes"):
        if book.delete_contact(target.id):
            if RICH_AVAILABLE:
                console.print(f"[bold red]✔ Contact '{target.name}' has been deleted.[/bold red]")
            else:
                print(f"✔ Contact '{target.name}' has been deleted.")
        else:
            print("Failed to delete contact.")
    else:
        print("Deletion cancelled.")


def interactive_search(book: ContactBook) -> None:
    """Prompt user to search contacts by name, phone, or email."""
    query = input("\nEnter search query (Name, Phone number, or Email): ").strip()
    if not query:
        return
    matches = book.search_contacts(query)
    display_contacts_table(matches, f"Search Results for '{query}'")


def interactive_alphabetical_view(book: ContactBook) -> None:
    """Display contacts organized cleanly by alphabet letter groups."""
    grouped = book.group_by_alphabet()
    if not grouped:
        print("No contacts found.")
        return

    for letter in sorted(grouped.keys()):
        contacts_in_letter = grouped[letter]
        display_contacts_table(contacts_in_letter, f"Group [{letter}]")


def interactive_export(book: ContactBook) -> None:
    """Prompt user to export contacts to JSON or CSV file."""
    fmt = input("Export format (json/csv) [json]: ").strip().lower() or "json"
    if fmt not in ("json", "csv"):
        print("Invalid format. Choose json or csv.")
        return

    filename = input(f"Enter target filename [contacts_export.{fmt}]: ").strip() or f"contacts_export.{fmt}"
    data = book.export_data(format_type=fmt)
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(data)
        print(f"✔ Successfully exported {len(book._contacts)} contacts to '{filename}'!")
    except Exception as e:
        print(f"Export error: {e}")


def interactive_import(book: ContactBook) -> None:
    """Prompt user to import contacts from JSON or CSV file."""
    filename = input("Enter path to file to import: ").strip()
    if not os.path.exists(filename):
        print(f"File not found: '{filename}'")
        return

    fmt = "csv" if filename.lower().endswith(".csv") else "json"
    try:
        with open(filename, "r", encoding="utf-8") as f:
            content = f.read()
        count = book.import_data(content, format_type=fmt)
        print(f"✔ Successfully imported {count} contacts from '{filename}'!")
    except Exception as e:
        print(f"Import error: {e}")


def run_interactive_cli(book: Optional[ContactBook] = None) -> None:
    """Run main interactive CLI loop."""
    if book is None:
        book = ContactBook()

    while True:
        print_banner()
        stats = book.get_statistics()
        if RICH_AVAILABLE:
            console.print(
                f"[bold cyan]Total Contacts:[/bold cyan] {stats['total_contacts']}  |  "
                f"[bold yellow]Favorites:[/bold yellow] {stats['favorites_count']}\n"
            )
        else:
            print(f"Total Contacts: {stats['total_contacts']}  |  Favorites: {stats['favorites_count']}\n")

        print("1. 📋 View All Contacts (Alphabetized A-Z)")
        print("2. 🔍 Instant Search (Name or Phone number)")
        print("3. ➕ Add New Contact")
        print("4. ✏️  Edit Contact")
        print("5. ❌ Delete Contact")
        print("6. 🔤 View Grouped by Letter (A-Z)")
        print("7. ⭐ View Favorites Only")
        print("8. 🏷️  Filter by Category")
        print("9. 💾 Export Contacts (JSON/CSV)")
        print("10. 📥 Import Contacts (JSON/CSV)")
        print("11. 🌐 Launch Web Interface")
        print("0. 🚪 Exit")
        print("-" * 50)

        choice = input("Select an option [0-11]: ").strip()

        if choice == "1":
            contacts = book.list_contacts(sort_by="name", sort_order="asc")
            display_contacts_table(contacts, "All Contacts (Alphabetized A-Z)")
            input("\nPress Enter to return to menu...")
        elif choice == "2":
            interactive_search(book)
            input("\nPress Enter to return to menu...")
        elif choice == "3":
            interactive_add_contact(book)
            input("\nPress Enter to return to menu...")
        elif choice == "4":
            interactive_edit_contact(book)
            input("\nPress Enter to return to menu...")
        elif choice == "5":
            interactive_delete_contact(book)
            input("\nPress Enter to return to menu...")
        elif choice == "6":
            interactive_alphabetical_view(book)
            input("\nPress Enter to return to menu...")
        elif choice == "7":
            favs = book.list_contacts(sort_by="name", favorite_only=True)
            display_contacts_table(favs, "Favorites")
            input("\nPress Enter to return to menu...")
        elif choice == "8":
            print(f"Categories: {', '.join(VALID_CATEGORIES)}")
            cat = input("Enter category: ").strip().capitalize()
            cat_contacts = book.list_contacts(sort_by="name", category=cat)
            display_contacts_table(cat_contacts, f"Category: {cat}")
            input("\nPress Enter to return to menu...")
        elif choice == "9":
            interactive_export(book)
            input("\nPress Enter to return to menu...")
        elif choice == "10":
            interactive_import(book)
            input("\nPress Enter to return to menu...")
        elif choice == "11":
            print("\nStarting Web Application...")
            from app import run_web_app
            run_web_app(open_browser=True)
            break
        elif choice == "0":
            print("\nGoodbye! Thank you for using Contact Book.")
            sys.exit(0)
        else:
            print("Invalid option. Please enter a number between 0 and 11.")
            input("\nPress Enter to continue...")
