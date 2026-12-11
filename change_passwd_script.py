import getpass
import hashlib
import secrets
import sqlite3
from pathlib import Path

email = "abcd@gmail.com"
password = getpass.getpass("New password: ")
confirm = getpass.getpass("Confirm new password: ")

if password != confirm:
    raise SystemExit("Passwords do not match")
if len(password) < 8:
    raise SystemExit("Password must be at least 8 characters")

iterations = 600_000
salt = secrets.token_bytes(16)
digest = hashlib.pbkdf2_hmac(
    "sha256",
    password.encode("utf-8"),
    salt,
    iterations,
)
password_hash = (
    f"pbkdf2_sha256${iterations}${salt.hex()}${digest.hex()}"
)

db_path = Path("backend/data/auth.db")
with sqlite3.connect(db_path) as conn:
    result = conn.execute(
        "UPDATE users SET password_hash = ? WHERE email = ?",
        (password_hash, email.strip().lower()),
    )
    if result.rowcount != 1:
        raise SystemExit(f"Account not found: {email}")

print(f"Password updated for {email}")
