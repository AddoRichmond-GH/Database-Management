"""
database.py

This module handles all MySQL database connections and setup for the app.

It connects to an EXISTING MySQL database (Addo_Mart_db) - it does NOT
create a new one. It also makes sure a "login" table exists so users can
authenticate to use the GUI.

Adjust the DB_CONFIG dictionary below to match your own MySQL setup.
"""

import os

import mysql.connector
from werkzeug.security import generate_password_hash
from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------------------------
# DATABASE CONNECTION CONFIGURATION
# Change these values to match your local MySQL server.
# ---------------------------------------------------------------------------
DB_CONFIG = {
    "host": os.getenv("MYSQL_HOST"),
    "user": os.getenv("MYSQL_USER"),
    "password": os.getenv("MYSQL_PASSWORD"),
    "database": os.getenv("MYSQL_DATABASE", "Addo_Mart_db"),
}


def get_db():
    """
    Create and return a new MySQL connection.

    Returns a mysql.connector.connection object that the caller must close.
    Each request creates a fresh connection so we avoid threading issues.
    """
    missing = [key for key, value in DB_CONFIG.items() if not value]
    if missing:
        raise RuntimeError("Set the following database environment variables: " + ", ".join(missing))
    return mysql.connector.connect(**DB_CONFIG)


def init_database():
    """
    Prepare the database for the GUI.

    1. Make sure the 'login' users table exists (for authentication).
    2. Make sure the 'role' column exists (admin / customer).
    3. Ensure the Customer_information table has a 'login_id' column used to
       link a customer account to their customer record.
    4. Hash legacy plaintext passwords and provision the admin from environment configuration.

    This function is called once when the Flask app starts.
    """
    db = get_db()
    cursor = db.cursor()

    # Create the login table if it does not already exist.
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS login (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) NOT NULL UNIQUE,
            password VARCHAR(255) NOT NULL,
            role VARCHAR(20) NOT NULL DEFAULT 'customer'
        )
        """
    )

    # Add the 'role' column if it does not exist (for existing databases).
    cursor.execute(
        """
        SELECT COUNT(*) FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE()
          AND TABLE_NAME = 'login'
          AND COLUMN_NAME = 'role'
        """
    )
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            "ALTER TABLE login ADD COLUMN role VARCHAR(20) NOT NULL DEFAULT 'customer'"
        )

    # Ensure Customer_information has a login_id column to link accounts.
    cursor.execute(
        """
        SELECT COUNT(*) FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE()
          AND TABLE_NAME = 'Customer_information'
          AND COLUMN_NAME = 'login_id'
        """
    )
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            "ALTER TABLE Customer_information ADD COLUMN login_id INT NULL"
        )

    # Upgrade any legacy plaintext passwords to Werkzeug password hashes.
    cursor.execute("SELECT id, password FROM login")
    for user_id, stored_password in cursor.fetchall():
        if not str(stored_password).startswith(("scrypt:", "pbkdf2:")):
            cursor.execute(
                "UPDATE login SET password = %s WHERE id = %s",
                (generate_password_hash(str(stored_password)), user_id),
            )

    # Bootstrap/reset the administrator from a local environment variable.
    # There is deliberately no built-in/default administrator password.
    initial_admin_password = os.getenv("INITIAL_ADMIN_PASSWORD")
    if not initial_admin_password or len(initial_admin_password) < 12:
        raise RuntimeError("Set INITIAL_ADMIN_PASSWORD to a unique password of at least 12 characters in your local environment.")
    cursor.execute(
        """
        INSERT INTO login (username, password, role)
        VALUES (%s, %s, %s)
        ON DUPLICATE KEY UPDATE password = VALUES(password), role = 'admin'
        """,
        ("admin", generate_password_hash(initial_admin_password), "admin"),
    )

    db.commit()
    cursor.close()
    db.close()


def get_table_list():
    """
    Return a list of all table names in the connected database.

    This uses information_schema to fetch the real tables present in the
    existing database (excluding the 'login' table used by the app itself).
    """
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT TABLE_NAME
        FROM information_schema.TABLES
        WHERE TABLE_SCHEMA = %s
          AND TABLE_NAME != 'login'
        ORDER BY TABLE_NAME
        """,
        (DB_CONFIG["database"],),
    )
    tables = [row["TABLE_NAME"] for row in cursor.fetchall()]
    cursor.close()
    db.close()
    return tables
