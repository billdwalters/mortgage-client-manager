import os
import random
import string
import sqlite3
import shutil
from datetime import datetime


DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clients.db")


def init_db():
    """Create the clients table if it doesn't exist."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            loan_number TEXT NOT NULL UNIQUE,
            folder_path TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def generate_loan_number():
    """Generate a 16-digit random loan number."""
    return ''.join(random.choices(string.digits, k=16))


def save_client(first_name, last_name, loan_number, folder_path):
    """Save client record to the database."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO clients (first_name, last_name, loan_number, folder_path, created_at) "
        "VALUES (?, ?, ?, ?, ?)",
        (first_name, last_name, loan_number, folder_path, datetime.now().isoformat())
    )
    conn.commit()
    conn.close()


def list_clients(show_ids=False):
    """Display all clients in the database."""
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        "SELECT id, first_name, last_name, loan_number, created_at FROM clients ORDER BY created_at DESC"
    ).fetchall()
    conn.close()

    if not rows:
        print("\n  No clients found.")
        return rows

    if show_ids:
        print("\n" + "=" * 70)
        print(f"  {'ID':<5} {'Name':<25} {'Loan Number':<20} {'Created':<20}")
        print("=" * 70)
        for row in rows:
            name = f"{row[2]}, {row[1]}"
            print(f"  {row[0]:<5} {name:<25} {row[3]:<20} {row[4][:10]}")
    else:
        print("\n" + "=" * 65)
        print(f"  {'Name':<25} {'Loan Number':<20} {'Created':<20}")
        print("=" * 65)
        for row in rows:
            name = f"{row[2]}, {row[1]}"
            print(f"  {name:<25} {row[3]:<20} {row[4][:10]}")

    print("=" * (70 if show_ids else 65))
    print(f"  Total clients: {len(rows)}")
    return rows


def create_client():
    """Prompt for client info, create folder, and save to database."""
    print("\n" + "=" * 45)
    print("         NEW CLIENT SETUP")
    print("=" * 45)

    first_name = input("\n  First Name: ").strip()
    if not first_name:
        print("  Error: First name is required.")
        return

    last_name = input("  Last Name:  ").strip()
    if not last_name:
        print("  Error: Last name is required.")
        return

    default_root = os.path.expanduser("~/Clients")
    root = input(f"  Root Folder [{default_root}]: ").strip()
    if not root:
        root = default_root

    loan_number = generate_loan_number()
    folder_name = f"{last_name}, {first_name} - {loan_number}"
    folder_path = os.path.join(root, folder_name)

    try:
        os.makedirs(folder_path, exist_ok=True)
        save_client(first_name, last_name, loan_number, folder_path)
        print("\n" + "-" * 45)
        print("  Client folder created & saved to database!")
        print("-" * 45)
        print(f"  Name:    {last_name}, {first_name}")
        print(f"  Loan #:  {loan_number}")
        print(f"  Path:    {folder_path}")
        print("-" * 45)
    except OSError as e:
        print(f"\n  Error: Could not create folder: {e}")


def edit_client():
    """Edit an existing client's name."""
    rows = list_clients(show_ids=True)
    if not rows:
        return

    client_id = input("\n  Enter Client ID to edit: ").strip()
    if not client_id.isdigit():
        print("  Error: Invalid ID.")
        return

    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT id, first_name, last_name, loan_number, folder_path FROM clients WHERE id = ?",
        (client_id,)
    ).fetchone()

    if not row:
        conn.close()
        print("  Error: Client not found.")
        return

    print(f"\n  Current Name: {row[2]}, {row[1]}")
    print(f"  Loan #: {row[3]}")

    new_first = input(f"  New First Name [{row[1]}]: ").strip()
    if not new_first:
        new_first = row[1]

    new_last = input(f"  New Last Name [{row[2]}]: ").strip()
    if not new_last:
        new_last = row[2]

    old_path = row[4]
    root = os.path.dirname(old_path)
    new_folder_name = f"{new_last}, {new_first} - {row[3]}"
    new_path = os.path.join(root, new_folder_name)

    try:
        if os.path.exists(old_path) and old_path != new_path:
            os.rename(old_path, new_path)

        conn.execute(
            "UPDATE clients SET first_name = ?, last_name = ?, folder_path = ? WHERE id = ?",
            (new_first, new_last, new_path, client_id)
        )
        conn.commit()
        conn.close()

        print("\n" + "-" * 45)
        print("  Client updated!")
        print("-" * 45)
        print(f"  Name:    {new_last}, {new_first}")
        print(f"  Loan #:  {row[3]}")
        print(f"  Path:    {new_path}")
        print("-" * 45)
    except OSError as e:
        conn.close()
        print(f"\n  Error: Could not rename folder: {e}")


def delete_client():
    """Delete a client and optionally their folder."""
    rows = list_clients(show_ids=True)
    if not rows:
        return

    client_id = input("\n  Enter Client ID to delete: ").strip()
    if not client_id.isdigit():
        print("  Error: Invalid ID.")
        return

    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT id, first_name, last_name, loan_number, folder_path FROM clients WHERE id = ?",
        (client_id,)
    ).fetchone()

    if not row:
        conn.close()
        print("  Error: Client not found.")
        return

    print(f"\n  Client: {row[2]}, {row[1]}")
    print(f"  Loan #: {row[3]}")
    print(f"  Folder: {row[4]}")

    confirm = input("\n  Are you sure you want to delete this client? (y/n): ").strip().lower()
    if confirm != "y":
        conn.close()
        print("  Cancelled.")
        return

    delete_folder = input("  Also delete the client folder from disk? (y/n): ").strip().lower()

    if delete_folder == "y" and os.path.exists(row[4]):
        shutil.rmtree(row[4])
        print(f"  Folder deleted: {row[4]}")

    conn.execute("DELETE FROM clients WHERE id = ?", (client_id,))
    conn.commit()
    conn.close()

    print("\n" + "-" * 45)
    print("  Client deleted!")
    print("-" * 45)


def main():
    init_db()

    while True:
        print("\n  ===== CLIENT MANAGER =====")
        print("  1. Create New Client")
        print("  2. List All Clients")
        print("  3. Edit Client")
        print("  4. Delete Client")
        print("  5. Exit")
        choice = input("\n  Choose an option: ").strip()

        if choice == "1":
            create_client()
        elif choice == "2":
            list_clients()
        elif choice == "3":
            edit_client()
        elif choice == "4":
            delete_client()
        elif choice == "5":
            print("  Goodbye!")
            break
        else:
            print("  Invalid option. Please enter 1-5.")


if __name__ == "__main__":
    main()
