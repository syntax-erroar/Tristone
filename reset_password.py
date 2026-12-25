#!/usr/bin/env python3
"""Set a new password for an existing user of the Streamlit app.

The admin seed in app.py only runs when that admin doesn't exist yet, so changing
ADMIN_PASSWORD never replaces a password that is already stored. Use this instead:

    python reset_password.py admin@example.com

The new password is typed at the prompt (not shown), so it stays out of shell history.
"""
import getpass
import os
import sqlite3
import sys

import bcrypt

DB_PATH = os.environ.get("TRISTONE_DB_PATH") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "tristone_auth.db")


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python reset_password.py <email>")
        return 1
    email = sys.argv[1].strip().lower()
    if not os.path.exists(DB_PATH):
        print(f"No database at {DB_PATH}. Nothing changed.")
        return 1
    password = getpass.getpass("New password: ")
    if password != getpass.getpass("Repeat password: "):
        print("Passwords don't match. Nothing changed.")
        return 1
    if len(password) < 12:
        print("Use at least 12 characters. Nothing changed.")
        return 1
    pw_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute("UPDATE users SET password_hash = ? WHERE lower(email) = ?", (pw_hash, email))
        if cur.rowcount == 0:
            print(f"No user with email {email}. Nothing changed.")
            return 1
    print(f"Password updated for {email}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
