import tkinter as tk
from tkinter import ttk, messagebox
import imaplib
import email
from datetime import datetime
import re

# -----------------------------
# YOUR YAHOO LOGIN DETAILS
# -----------------------------
YAHOO_EMAIL = "muthuswamy23@yahoo.in"
APP_PASSWORD = "oeuvcfzkvrlfjvul"    # Use Yahoo App Password
# -----------------------------

def extract_emails_from_text(text):
    """Extract all email addresses from text using regex"""
    return re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)

def fetch_cv_requests(date_str):
    """Fetch emails on a given IMAP date string"""
    try:
        imap = imaplib.IMAP4_SSL("imap.mail.yahoo.com")
        imap.login(YAHOO_EMAIL, APP_PASSWORD)
        imap.select("INBOX")

        # Search emails for the given date
        status, messages = imap.search(None, '(ON "{}")'.format(date_str))
        email_ids = messages[0].split()
        matching_emails = []

        for e_id in email_ids:
            status, msg_data = imap.fetch(e_id, "(RFC822)")
            if status != "OK":
                continue

            msg = email.message_from_bytes(msg_data[0][1])
            sender = msg.get("From")

            # Get email body
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == "text/plain":
                        charset = part.get_content_charset()
                        body += part.get_payload(decode=True).decode(
                            charset if charset else "utf-8", errors="ignore"
                        )
            else:
                charset = msg.get_content_charset()
                body = msg.get_payload(decode=True).decode(
                    charset if charset else "utf-8", errors="ignore"
                )

            # Check for CV/resume request
            if re.search(r"please send (CV|resume)", body, re.IGNORECASE):
                extracted_emails = extract_emails_from_text(body)
                if extracted_emails:
                    for e in extracted_emails:
                        matching_emails.append((sender, e))

        imap.logout()
        return matching_emails

    except Exception as e:
        messagebox.showerror("Error", f"Failed to fetch emails:\n{e}")
        return []

# -------------------- GUI --------------------
def check_mail():
    date_input = date_entry.get()
    try:
        # Convert DD-MM-YYYY -> IMAP format DD-MMM-YYYY
        dt = datetime.strptime(date_input, "%d-%m-%Y")
        date_str = dt.strftime("%d-%b-%Y")
    except ValueError:
        messagebox.showerror("Error", "Invalid date format! Use DD-MM-YYYY.")
        return

    # Clear previous results
    for i in tree.get_children():
        tree.delete(i)

    emails = fetch_cv_requests(date_str)

    if emails:
        for sender, body_email in emails:
            tree.insert("", tk.END, values=(sender, body_email))
    else:
        messagebox.showinfo("Info", f"No CV/Resume request emails found on {date_input}.")

# -------------------- Tkinter UI --------------------
root = tk.Tk()
root.title("CV/Resume Email Extractor")
root.geometry("700x450")

title = tk.Label(root, text="CV/Resume Email Extractor", font=("Arial", 16, "bold"))
title.pack(pady=10)

# Date selector frame
frame = tk.Frame(root)
frame.pack(pady=5)
tk.Label(frame, text="Enter date (DD-MM-YYYY):", font=("Arial", 12)).pack(side=tk.LEFT, padx=5)
date_entry = tk.Entry(frame, font=("Arial", 12), width=12)
date_entry.pack(side=tk.LEFT)
date_entry.insert(0, datetime.today().strftime("%d-%m-%Y"))  # default today

check_button = tk.Button(root, text="Check Emails", font=("Arial", 12, "bold"), command=check_mail)
check_button.pack(pady=5)

# Treeview for table
columns = ("Sender", "Email in Body")
tree = ttk.Treeview(root, columns=columns, show="headings")
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=320)

tree.pack(expand=True, fill=tk.BOTH, pady=10)

root.mainloop()
