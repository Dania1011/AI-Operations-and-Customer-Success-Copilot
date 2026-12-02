
import sqlite3
from pathlib import Path

DATABASE_FILE = Path(__file__).resolve().parent / "operations.db"

connection = sqlite3.connect(DATABASE_FILE)
cursor = connection.cursor()

# Enable foreign-key enforcement for this connection.
cursor.execute("PRAGMA foreign_keys = ON")

print("\n1. PRIMARY KEY CHECK")
print("-----------------------------")

customer_info = cursor.execute(
    "PRAGMA table_info(customers)"
).fetchall()

ticket_info = cursor.execute(
    "PRAGMA table_info(tickets)"
).fetchall()

customer_pk = [
    row[1] for row in customer_info if row[5] == 1
]

ticket_pk = [
    row[1] for row in ticket_info if row[5] == 1
]

print("Customers primary key:", customer_pk)
print("Tickets primary key:", ticket_pk)

assert customer_pk == ["customer_id"]
assert ticket_pk == ["ticket_id"]

print("PASS: Both primary keys exist.")

print("\n2. FOREIGN KEY CHECK")
print("-----------------------------")

foreign_keys = cursor.execute(
    "PRAGMA foreign_key_list(tickets)"
).fetchall()

print("Ticket foreign keys:", foreign_keys)

assert any(
    row[2] == "customers"
    and row[3] == "customer_id"
    and row[4] == "customer_id"
    for row in foreign_keys
)

print("PASS: Tickets reference customers correctly.")

print("\n3. RECORD COUNT CHECK")
print("-----------------------------")

customer_count = cursor.execute(
    "SELECT COUNT(*) FROM customers"
).fetchone()[0]

ticket_count = cursor.execute(
    "SELECT COUNT(*) FROM tickets"
).fetchone()[0]

print("Customers:", customer_count)
print("Tickets:", ticket_count)

assert customer_count == 30
assert ticket_count == 150

print("PASS: Record counts are correct.")

print("\n4. JOIN CHECK")
print("-----------------------------")

join_count = cursor.execute("""
    SELECT COUNT(*)
    FROM tickets t
    INNER JOIN customers c
        ON t.customer_id = c.customer_id
""").fetchone()[0]

print("Tickets successfully linked to customers:", join_count)

assert join_count == 150

print("PASS: All tickets are linked to customers.")

print("\n5. FOREIGN KEY ENFORCEMENT CHECK")
print("-----------------------------")

try:
    cursor.execute("""
        INSERT INTO tickets (
            ticket_id,
            customer_id,
            subject,
            description,
            category,
            priority,
            status,
            channel,
            assigned_team,
            created_at,
            sla_target_hours,
            sla_status
        )
        VALUES (
            'TEST-INVALID',
            'INVALID-CUSTOMER',
            'Test',
            'Test',
            'Technical',
            'Low',
            'Open',
            'Email',
            'Support',
            '2026-11-26 10:00:00',
            48,
            'On Track'
        )
    """)

    connection.rollback()
    raise AssertionError("Foreign key enforcement failed.")

except sqlite3.IntegrityError:
    connection.rollback()
    print("PASS: Invalid customer references are rejected.")

print("\n6. DATABASE INTEGRITY CHECK")
print("-----------------------------")

integrity = cursor.execute(
    "PRAGMA integrity_check"
).fetchone()[0]

print("Integrity result:", integrity)

assert integrity == "ok"

print("\nALL DATABASE CHECKS PASSED.")

connection.close()
