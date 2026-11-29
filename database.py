import configparser
import os
from pathlib import Path

import pymysql


def connect_database():
    config = configparser.ConfigParser()
    config.read(Path(__file__).with_name("database.local.ini"))
    local_settings = config["mysql"] if config.has_section("mysql") else {}
    password = os.environ.get(
        "BOOK_DB_PASSWORD", local_settings.get("password", "")
    )
    if not password:
        raise RuntimeError(
            "Set BOOK_DB_PASSWORD or add a local database.local.ini "
            "with [mysql] password configuration."
        )

    return pymysql.connect(
        host=os.environ.get(
            "BOOK_DB_HOST", local_settings.get("host", "localhost")
        ),
        user=os.environ.get("BOOK_DB_USER", local_settings.get("user", "root")),
        password=password,
        database=os.environ.get(
            "BOOK_DB_NAME", local_settings.get("database", "mydb")
        ),
    )


def initialize_database():
    connection = connect_database()
    try:
        with connection.cursor() as cursor:
            cursor.execute("SHOW COLUMNS FROM books LIKE 'category'")
            if cursor.fetchone() is None:
                cursor.execute(
                    "ALTER TABLE books ADD COLUMN category VARCHAR(50) "
                    "NOT NULL DEFAULT 'Uncategorized'"
                )

            cursor.execute("SHOW COLUMNS FROM issued_books LIKE 'issued_at'")
            if cursor.fetchone() is None:
                cursor.execute(
                    "ALTER TABLE issued_books ADD COLUMN issued_at DATETIME NULL"
                )

            cursor.execute("SHOW COLUMNS FROM issued_books LIKE 'due_at'")
            if cursor.fetchone() is None:
                cursor.execute(
                    "ALTER TABLE issued_books ADD COLUMN due_at DATE NULL"
                )

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS members (
                    member_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(255) NOT NULL UNIQUE,
                    contact VARCHAR(50) NOT NULL,
                    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS circulation_history (
                    history_id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
                    bid VARCHAR(20) NOT NULL,
                    title VARCHAR(150) NULL,
                    member_name VARCHAR(100) NULL,
                    email VARCHAR(255) NULL,
                    issued_at DATETIME NULL,
                    due_at DATE NULL,
                    returned_at DATETIME NULL,
                    INDEX circulation_history_recent (issued_at),
                    INDEX circulation_history_active (bid, returned_at)
                )
                """
            )
            cursor.execute(
                "SHOW COLUMNS FROM circulation_history LIKE 'removed_at'"
            )
            if cursor.fetchone() is None:
                cursor.execute(
                    "ALTER TABLE circulation_history ADD COLUMN removed_at DATETIME NULL"
                )
            cursor.execute(
                """
                INSERT IGNORE INTO members (name, email, contact)
                SELECT DISTINCT issueto, email, contact_no
                FROM issued_books
                WHERE issueto IS NOT NULL AND email IS NOT NULL
                  AND email <> '' AND contact_no IS NOT NULL
                """
            )
            cursor.execute(
                """
                INSERT INTO circulation_history
                    (bid, title, member_name, email, issued_at, due_at)
                SELECT ib.bid, b.title, ib.issueto, ib.email, ib.issued_at, ib.due_at
                FROM issued_books ib
                LEFT JOIN books b ON b.bid = ib.bid
                WHERE NOT EXISTS (
                    SELECT 1
                    FROM circulation_history ch
                    WHERE ch.bid = ib.bid AND ch.returned_at IS NULL
                )
                """
            )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
