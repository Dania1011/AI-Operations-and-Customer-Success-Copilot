
import sqlite3
from pathlib import Path


# Use the existing operations database.
DB_PATH = Path(__file__).resolve().parent / "operations.db"


def get_connection():
    """Create a connection to the operations database."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_approval_table():
    """Create the approval records table if it does not exist."""

    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS approval_records (
                approval_id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_id TEXT NOT NULL,
                draft TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending'
                    CHECK (status IN ('Pending', 'Approved', 'Rejected')),
                reviewer_notes TEXT DEFAULT '',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                reviewed_at TEXT,
                FOREIGN KEY (ticket_id)
                    REFERENCES tickets(ticket_id)
            )
        """)

        connection.commit()

        return {
            "success": True,
            "message": "Approval table initialized successfully."
        }

    except sqlite3.Error as error:
        return {
            "success": False,
            "message": str(error)
        }

    finally:
        connection.close()



def create_approval_record(ticket_id: str, draft: str) -> dict:
    """Save a generated customer response as pending approval.

    Reuse an existing pending approval for the same ticket
    instead of creating duplicate records.
    """

    if not ticket_id or not draft or not draft.strip():
        return {
            "success": False,
            "message": "Ticket ID and draft are required."
        }

    connection = get_connection()

    try:
        # Prevent concurrent requests from creating duplicate records.
        connection.execute("BEGIN IMMEDIATE")

        # Check whether this ticket already has a pending draft.
        existing = connection.execute("""
            SELECT approval_id
            FROM approval_records
            WHERE ticket_id = ?
              AND status = 'Pending'
            ORDER BY approval_id DESC
            LIMIT 1
        """, (ticket_id,)).fetchone()

        if existing is not None:
            connection.commit()

            return {
                "success": True,
                "approval_id": existing["approval_id"],
                "message": (
                    "An existing pending draft was found. "
                    "Reusing its approval record."
                )
            }

        # Create a new record only when no pending draft exists.
        cursor = connection.execute("""
            INSERT INTO approval_records (ticket_id, draft)
            VALUES (?, ?)
        """, (ticket_id, draft))

        connection.commit()

        return {
            "success": True,
            "approval_id": cursor.lastrowid,
            "message": "Draft submitted for human review."
        }

    except sqlite3.IntegrityError:
        connection.rollback()

        return {
            "success": False,
            "message": "Ticket does not exist in the database."
        }

    except sqlite3.Error as error:
        connection.rollback()

        return {
            "success": False,
            "message": str(error)
        }

    finally:
        connection.close()



def get_approval_record(approval_id: int) -> dict:
    """Retrieve one approval record."""

    connection = get_connection()

    try:
        row = connection.execute("""
            SELECT *
            FROM approval_records
            WHERE approval_id = ?
        """, (approval_id,)).fetchone()

        if row is None:
            return {
                "success": False,
                "message": "Approval record not found."
            }

        return {
            "success": True,
            "data": dict(row)
        }

    except sqlite3.Error as error:
        return {
            "success": False,
            "message": str(error)
        }

    finally:
        connection.close()


def get_approval_records(status: str = None) -> dict:
    """Retrieve approval records, optionally filtered by status."""

    connection = get_connection()

    try:
        if status:
            if status not in ["Pending", "Approved", "Rejected"]:
                return {
                    "success": False,
                    "message": "Invalid approval status."
                }

            rows = connection.execute("""
                SELECT *
                FROM approval_records
                WHERE status = ?
                ORDER BY created_at DESC, approval_id DESC
            """, (status,)).fetchall()

        else:
            rows = connection.execute("""
                SELECT *
                FROM approval_records
                ORDER BY created_at DESC, approval_id DESC
            """).fetchall()

        return {
            "success": True,
            "data": [dict(row) for row in rows],
            "count": len(rows)
        }

    except sqlite3.Error as error:
        return {
            "success": False,
            "message": str(error)
        }

    finally:
        connection.close()


def review_approval_record(
    approval_id: int,
    decision: str,
    reviewer_notes: str = "",
    edited_draft: str = None
) -> dict:
    """Approve or reject a draft after human review."""

    if decision not in ["Approved", "Rejected"]:
        return {
            "success": False,
            "message": "Decision must be Approved or Rejected."
        }

    if edited_draft is not None and not edited_draft.strip():
        return {
            "success": False,
            "message": "The edited draft cannot be empty."
        }

    connection = get_connection()

    try:
        existing = connection.execute("""
            SELECT status
            FROM approval_records
            WHERE approval_id = ?
        """, (approval_id,)).fetchone()

        if existing is None:
            return {
                "success": False,
                "message": "Approval record not found."
            }

        if existing["status"] != "Pending":
            return {
                "success": False,
                "message": "This record has already been reviewed."
            }

        if edited_draft is not None:
            connection.execute("""
                UPDATE approval_records
                SET draft = ?,
                    status = ?,
                    reviewer_notes = ?,
                    reviewed_at = CURRENT_TIMESTAMP
                WHERE approval_id = ?
            """, (
                edited_draft,
                decision,
                reviewer_notes,
                approval_id
            ))
        else:
            connection.execute("""
                UPDATE approval_records
                SET status = ?,
                    reviewer_notes = ?,
                    reviewed_at = CURRENT_TIMESTAMP
                WHERE approval_id = ?
            """, (
                decision,
                reviewer_notes,
                approval_id
            ))

        connection.commit()

        return {
            "success": True,
            "message": f"Draft {decision.lower()} successfully."
        }

    except sqlite3.Error as error:
        return {
            "success": False,
            "message": str(error)
        }

    finally:
        connection.close()
