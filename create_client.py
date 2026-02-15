import os
import random
import string
import tkinter as tk
from tkinter import messagebox, filedialog


def generate_loan_number():
    """Generate a 16-digit random loan number."""
    return ''.join(random.choices(string.digits, k=16))


def create_client_folder():
    first_name = entry_first.get().strip()
    last_name = entry_last.get().strip()

    if not first_name or not last_name:
        messagebox.showerror("Error", "Please enter both first and last name.")
        return

    loan_number = generate_loan_number()
    folder_name = f"{last_name}, {first_name} - {loan_number}"
    folder_path = os.path.join(root_folder.get(), folder_name)

    try:
        os.makedirs(folder_path, exist_ok=True)
        messagebox.showinfo(
            "Success",
            f"Client folder created:\n\n"
            f"Name: {last_name}, {first_name}\n"
            f"Loan #: {loan_number}\n"
            f"Path: {folder_path}"
        )
        # Clear inputs after success
        entry_first.delete(0, tk.END)
        entry_last.delete(0, tk.END)
    except OSError as e:
        messagebox.showerror("Error", f"Could not create folder:\n{e}")


def browse_root_folder():
    folder = filedialog.askdirectory(title="Select Root Folder")
    if folder:
        root_folder.set(folder)


# --- Main Window ---
window = tk.Tk()
window.title("New Client Setup")
window.geometry("450x220")
window.resizable(False, False)

root_folder = tk.StringVar(value=os.path.expanduser("~\\Documents\\Clients"))

# Root folder selection
tk.Label(window, text="Root Folder:").grid(row=0, column=0, padx=10, pady=10, sticky="e")
tk.Entry(window, textvariable=root_folder, width=30).grid(row=0, column=1, pady=10)
tk.Button(window, text="Browse...", command=browse_root_folder).grid(row=0, column=2, padx=5)

# First name
tk.Label(window, text="First Name:").grid(row=1, column=0, padx=10, pady=5, sticky="e")
entry_first = tk.Entry(window, width=30)
entry_first.grid(row=1, column=1, pady=5)

# Last name
tk.Label(window, text="Last Name:").grid(row=2, column=0, padx=10, pady=5, sticky="e")
entry_last = tk.Entry(window, width=30)
entry_last.grid(row=2, column=1, pady=5)

# Create button
tk.Button(
    window, text="Create Client Folder", command=create_client_folder,
    width=25, bg="#4CAF50", fg="white"
).grid(row=3, column=0, columnspan=3, pady=20)

window.mainloop()
