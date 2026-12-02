
import sqlite3
from pathlib import Path
from contextlib import contextmanager


# Locate the SQLite database in the same folder.
DATABASE_FILE = Path(__file__).resolve().parent / "operations.db"


@contextmanager
def get_connection():
    """
    Open a database connection and close it automatically
    after the operation is complete.
    """

    connection = sqlite3.connect(DATABASE_FILE)

    # Return query results as dictionary-like rows.
    connection.row_factory = sqlite3.Row

    # Enable foreign-key enforcement.
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection
    finally:
        connection.close()


def get_ticket_by_id(ticket_id):
    """
    Retrieve one support ticket using its ticket ID.
    Returns a dictionary if found, otherwise None.
    """

    query = """
        SELECT *
        FROM tickets
        WHERE ticket_id = ?
    """

    with get_connection() as connection:
        result = connection.execute(
            query,
            (ticket_id,)
        ).fetchone()

    return dict(result) if result else None


def get_customer_by_id(customer_id):
    """
    Retrieve one customer using their customer ID.
    Returns a dictionary if found, otherwise None.
    """

    query = """
        SELECT *
        FROM customers
        WHERE customer_id = ?
    """

    with get_connection() as connection:
        result = connection.execute(
            query,
            (customer_id,)
        ).fetchone()

    return dict(result) if result else None


def get_tickets_by_customer(customer_id):
    """
    Retrieve all tickets belonging to a specific customer.
    """

    query = """
        SELECT *
        FROM tickets
        WHERE customer_id = ?
        ORDER BY created_at DESC
    """

    with get_connection() as connection:
        results = connection.execute(
            query,
            (customer_id,)
        ).fetchall()

    return [dict(row) for row in results]


def get_ticket_with_customer(ticket_id):
    """
    Retrieve ticket details along with its customer profile.
    Uses an SQL JOIN.
    """

    query = """
        SELECT
            t.ticket_id,
            t.subject,
            t.description,
            t.category,
            t.priority,
            t.status,
            t.assigned_team,
            t.sla_target_hours,
            t.resolution_time_hours,
            t.sla_status,

            c.customer_id,
            c.company_name,
            c.industry,
            c.subscription_plan,
            c.region,
            c.account_status

        FROM tickets t

        INNER JOIN customers c
            ON t.customer_id = c.customer_id

        WHERE t.ticket_id = ?
    """

    with get_connection() as connection:
        result = connection.execute(
            query,
            (ticket_id,)
        ).fetchone()

    return dict(result) if result else None


def get_open_tickets():
    """
    Retrieve tickets that are currently open or in progress.
    """

    query = """
        SELECT *
        FROM tickets
        WHERE status IN ('Open', 'In Progress')
        ORDER BY
            CASE priority
                WHEN 'Critical' THEN 1
                WHEN 'High' THEN 2
                WHEN 'Medium' THEN 3
                WHEN 'Low' THEN 4
            END,
            created_at ASC
    """

    with get_connection() as connection:
        results = connection.execute(query).fetchall()

    return [dict(row) for row in results]


def get_tickets_by_priority(priority):
    """
    Retrieve tickets matching a given priority.
    """

    query = """
        SELECT *
        FROM tickets
        WHERE LOWER(priority) = LOWER(?)
        ORDER BY created_at DESC
    """

    with get_connection() as connection:
        results = connection.execute(
            query,
            (priority,)
        ).fetchall()

    return [dict(row) for row in results]


def get_overdue_tickets():
    """
    Retrieve unresolved tickets whose SLA is overdue.
    """

    query = """
        SELECT
            t.*,
            c.company_name,
            c.subscription_plan

        FROM tickets t

        INNER JOIN customers c
            ON t.customer_id = c.customer_id

        WHERE t.sla_status = 'Overdue'
          AND t.status IN ('Open', 'In Progress')

        ORDER BY
            CASE t.priority
                WHEN 'Critical' THEN 1
                WHEN 'High' THEN 2
                WHEN 'Medium' THEN 3
                WHEN 'Low' THEN 4
            END,
            t.created_at ASC
    """

    with get_connection() as connection:
        results = connection.execute(query).fetchall()

    return [dict(row) for row in results]


# Basic manual test

if __name__ == "__main__":

    print("\n1. TICKET LOOKUP")
    print("-----------------------------")

    ticket = get_ticket_by_id("TKT-1001")

    if ticket:
        for key, value in ticket.items():
            print(f"{key}: {value}")
    else:
        print("Ticket not found.")

    print("\n2. CUSTOMER TICKET HISTORY")
    print("-----------------------------")

    tickets = get_tickets_by_customer("CUST-1011")

    print("Total tickets:", len(tickets))

    for ticket in tickets:
        print(
            ticket["ticket_id"],
            "|",
            ticket["subject"],
            "|",
            ticket["status"]
        )

    print("\n3. OPEN TICKETS")
    print("-----------------------------")

    open_tickets = get_open_tickets()

    print("Total open/in-progress tickets:", len(open_tickets))

    for ticket in open_tickets[:10]:
        print(
            ticket["ticket_id"],
            "|",
            ticket["priority"],
            "|",
            ticket["status"],
            "|",
            ticket["sla_status"]
        )

    print("\n4. HIGH PRIORITY TICKETS")
    print("-----------------------------")

    high_tickets = get_tickets_by_priority("High")

    print("Total high priority tickets:", len(high_tickets))

    print("\n5. OVERDUE TICKETS")
    print("-----------------------------")

    overdue_tickets = get_overdue_tickets()

    print("Total overdue tickets:", len(overdue_tickets))

    for ticket in overdue_tickets[:10]:
        print(
            ticket["ticket_id"],
            "|",
            ticket["company_name"],
            "|",
            ticket["priority"],
            "|",
            ticket["sla_status"]
        )

    print("\n6. TICKET WITH CUSTOMER DETAILS")
    print("-----------------------------")

    result = get_ticket_with_customer("TKT-1001")

    if result:
        print("Ticket ID:", result["ticket_id"])
        print("Customer:", result["company_name"])
        print("Industry:", result["industry"])
        print("Plan:", result["subscription_plan"])
        print("Priority:", result["priority"])
        print("SLA:", result["sla_status"])
    else:
        print("Ticket not found.")

    print("\n7. CUSTOMER LOOKUP")
    print("-----------------------------")

    customer = get_customer_by_id("CUST-1001")

    if customer:
        for key, value in customer.items():
            print(f"{key}: {value}")
    else:
        print("Customer not found.")
