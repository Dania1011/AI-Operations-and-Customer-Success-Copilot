
import sqlite3
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# 1. DEFINE PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_DIR / "data"
DATABASE_DIR = PROJECT_DIR / "database"

CUSTOMERS_FILE = DATA_DIR / "customers.csv"
TICKETS_FILE = DATA_DIR / "tickets.csv"

DATABASE_FILE = DATABASE_DIR / "operations.db"


# --------------------------------------------------
# 2. CREATE DATABASE CONNECTION
# --------------------------------------------------

def create_connection():

    connection = sqlite3.connect(DATABASE_FILE)

    # Enable foreign key enforcement
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# --------------------------------------------------
# 3. CREATE DATABASE TABLES
# --------------------------------------------------

def create_tables(connection):

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id TEXT PRIMARY KEY,
            company_name TEXT NOT NULL,
            industry TEXT NOT NULL,
            subscription_plan TEXT NOT NULL,
            region TEXT NOT NULL,
            account_status TEXT NOT NULL,
            customer_since TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            ticket_id TEXT PRIMARY KEY,
            customer_id TEXT NOT NULL,
            subject TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            priority TEXT NOT NULL,
            status TEXT NOT NULL,
            channel TEXT NOT NULL,
            assigned_team TEXT NOT NULL,
            created_at TEXT NOT NULL,
            resolution_date TEXT,
            sla_target_hours INTEGER NOT NULL,
            resolution_time_hours REAL,
            sla_status TEXT NOT NULL,

            FOREIGN KEY (customer_id)
                REFERENCES customers(customer_id)
        )
    """)

    connection.commit()

    print("Database tables created successfully.")


# --------------------------------------------------
# 4. LOAD CSV DATASETS
# --------------------------------------------------

def load_datasets():

    customers = pd.read_csv(CUSTOMERS_FILE)

    tickets = pd.read_csv(
        TICKETS_FILE,
        keep_default_na=False
    )

    # Convert empty strings to None for optional fields
    tickets["resolution_date"] = tickets[
        "resolution_date"
    ].replace("", None)

    tickets["resolution_time_hours"] = pd.to_numeric(
        tickets["resolution_time_hours"],
        errors="coerce"
    )

    return customers, tickets


# --------------------------------------------------
# 5. INSERT DATA INTO SQLITE
# --------------------------------------------------

def insert_data(connection, customers, tickets):

    customers.to_sql(
        "customers",
        connection,
        if_exists="append",
        index=False
    )

    tickets.to_sql(
        "tickets",
        connection,
        if_exists="append",
        index=False
    )

    print("Customer and ticket records inserted successfully.")

# --------------------------------------------------
# 6. VERIFY DATABASE RECORDS
# --------------------------------------------------

def verify_database(connection):

    cursor = connection.cursor()

    customer_count = cursor.execute(
        "SELECT COUNT(*) FROM customers"
    ).fetchone()[0]

    ticket_count = cursor.execute(
        "SELECT COUNT(*) FROM tickets"
    ).fetchone()[0]

    print("\nDATABASE VERIFICATION")
    print("-----------------------------")
    print(f"Customers stored: {customer_count}")
    print(f"Tickets stored: {ticket_count}")

    foreign_key_errors = cursor.execute(
        "PRAGMA foreign_key_check"
    ).fetchall()

    assert not foreign_key_errors, (
        f"Foreign key errors: {foreign_key_errors}"
    )

    assert customer_count == 30
    assert ticket_count == 150

    print("PASS: Record counts verified")
    print("PASS: Foreign key relationships verified")


# --------------------------------------------------
# 7. MAIN EXECUTION
# --------------------------------------------------

def main():

    DATABASE_DIR.mkdir(exist_ok=True)

    customers, tickets = load_datasets()

    connection = create_connection()

    try:
        create_tables(connection)
        insert_data(connection, customers, tickets)
        verify_database(connection)

        print("\nDATABASE INITIALIZATION COMPLETED")

    finally:
        connection.close()


if __name__ == "__main__":
    main()
