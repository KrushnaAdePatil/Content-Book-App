"""
Flask Web Application and REST API for Contact Book.
Serves the modern, professional single-page web user interface and REST endpoints.
"""

from __future__ import annotations
import io
import os
from pathlib import Path
import sys
import threading
import webbrowser

from flask import (
    Flask,
    jsonify,
    render_template,
    request,
    Response,
    send_from_directory,
)
from contact_manager import ContactBook, VALID_CATEGORIES

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["SECRET_KEY"] = "contact-book-secure-local-key"

book = ContactBook()


# ==========================================
# Frontend Routes
# ==========================================

@app.route("/")
def index():
    """Render the primary single-page application."""
    cities = book.get_cities()
    return render_template("index.html", categories=VALID_CATEGORIES, cities=cities)


# ==========================================
# REST API Endpoints
# ==========================================

@app.route("/api/contacts", methods=["GET"])
def get_contacts():
    """Retrieve contacts with optional search, category, city, favorite, and sort filters."""
    query = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    city = request.args.get("city", "").strip()
    favorite = request.args.get("favorite", "").lower() in ("true", "1", "yes")
    sort_by = request.args.get("sort_by", "name")
    sort_order = request.args.get("sort_order", "asc")

    if query:
        # Multi-attribute instant search
        contacts = book.search_contacts(query)
        if category and category.lower() != "all":
            contacts = [c for c in contacts if c.category.lower() == category.lower()]
        if city and city.lower() != "all":
            contacts = [c for c in contacts if c.city.lower() == city.lower()]
        if favorite:
            contacts = [c for c in contacts if c.favorite]
        if sort_order.lower() == "desc":
            contacts.reverse()
    else:
        contacts = book.list_contacts(
            sort_by=sort_by,
            sort_order=sort_order,
            category=category,
            city=city,
            favorite_only=favorite
        )

    return jsonify({
        "success": True,
        "count": len(contacts),
        "contacts": [c.to_dict() for c in contacts]
    })


@app.route("/api/contacts/<contact_id>", methods=["GET"])
def get_single_contact(contact_id: str):
    """Retrieve a single contact by ID."""
    contact = book.get_contact(contact_id)
    if not contact:
        return jsonify({"success": False, "error": "Contact not found"}), 404
    return jsonify({"success": True, "contact": contact.to_dict()})


@app.route("/api/contacts", methods=["POST"])
def create_contact():
    """Create a new contact."""
    data = request.get_json(silent=True) or {}
    first_name = data.get("first_name", "").strip()
    last_name = data.get("last_name", "").strip()
    name = data.get("name", "").strip() or f"{first_name} {last_name}".strip()
    phone = data.get("phone", "").strip()
    email = data.get("email", "").strip()
    address = data.get("address", "").strip()
    area = data.get("area", "").strip()
    city = data.get("city", "").strip()
    state = data.get("state", "").strip()
    pincode = data.get("pincode", "").strip()
    country = data.get("country", "India").strip()
    category = data.get("category", "Personal")
    favorite = bool(data.get("favorite", False))
    notes = data.get("notes", "").strip()

    try:
        contact = book.add_contact(
            name=name,
            phone=phone,
            email=email,
            address=address,
            area=area,
            city=city,
            state=state,
            pincode=pincode,
            country=country,
            category=category,
            favorite=favorite,
            notes=notes,
            first_name=first_name,
            last_name=last_name,
        )
        return jsonify({"success": True, "contact": contact.to_dict()}), 201
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"success": False, "error": f"Internal server error: {e}"}), 500


@app.route("/api/contacts/<contact_id>", methods=["PUT"])
def update_contact_endpoint(contact_id: str):
    """Update an existing contact."""
    data = request.get_json(silent=True) or {}
    try:
        updated = book.update_contact(contact_id, **data)
        return jsonify({"success": True, "contact": updated.to_dict()})
    except KeyError:
        return jsonify({"success": False, "error": "Contact not found"}), 404
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"success": False, "error": f"Internal error: {e}"}), 500


@app.route("/api/contacts/<contact_id>", methods=["DELETE"])
def delete_contact_endpoint(contact_id: str):
    """Delete a contact by ID."""
    deleted = book.delete_contact(contact_id)
    if not deleted:
        return jsonify({"success": False, "error": "Contact not found"}), 404
    return jsonify({"success": True, "message": "Contact deleted successfully"})


@app.route("/api/contacts/<contact_id>/favorite", methods=["POST"])
def toggle_favorite(contact_id: str):
    """Toggle favorite status of a contact."""
    contact = book.get_contact(contact_id)
    if not contact:
        return jsonify({"success": False, "error": "Contact not found"}), 404
    updated = book.update_contact(contact_id, favorite=not contact.favorite)
    return jsonify({"success": True, "contact": updated.to_dict()})


@app.route("/api/stats", methods=["GET"])
def get_stats():
    """Retrieve overview metrics."""
    return jsonify({
        "success": True,
        "stats": book.get_statistics(),
        "cities": book.get_cities(),
    })


@app.route("/api/export", methods=["GET"])
def export_contacts_endpoint():
    """Export contacts as downloadable JSON or CSV."""
    fmt = request.args.get("format", "json").lower()
    if fmt == "csv":
        data = book.export_data("csv")
        return Response(
            data,
            mimetype="text/csv",
            headers={"Content-Disposition": "attachment;filename=contacts_export.csv"}
        )
    else:
        data = book.export_data("json")
        return Response(
            data,
            mimetype="application/json",
            headers={"Content-Disposition": "attachment;filename=contacts_export.json"}
        )


@app.route("/api/import", methods=["POST"])
def import_contacts_endpoint():
    """Import contacts from JSON or CSV file payload."""
    if "file" in request.files:
        file = request.files["file"]
        filename = file.filename or ""
        fmt = "csv" if filename.lower().endswith(".csv") else "json"
        content = file.read().decode("utf-8", errors="replace")
    else:
        data = request.get_json(silent=True) or {}
        content = data.get("content", "")
        fmt = data.get("format", "json")

    try:
        count = book.import_data(content, format_type=fmt)
        return jsonify({"success": True, "imported_count": count})
    except Exception as e:
        return jsonify({"success": False, "error": f"Import failed: {str(e)}"}), 400


def run_web_app(host: str = "127.0.0.1", port: int = 5000, open_browser: bool = True):
    """Launch the Flask web server with optional automatic browser opening."""
    url = f"http://{host}:{port}"
    print(f"\n========================================================")
    print(f"🚀 Contact Book App is live at: {url}")
    print(f"========================================================\n")

    if open_browser:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()

    app.run(host=host, port=port, debug=False)


if __name__ == "__main__":
    run_web_app()
