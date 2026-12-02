
import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "database" / "operations.db"


def get_operations_overview() -> dict:
    """Calculate the main operational KPIs from the ticket database."""

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                COUNT(*) AS total_tickets,

                SUM(
                    CASE
                        WHEN status IN ('Open', 'In Progress')
                        THEN 1 ELSE 0
                    END
                ) AS open_tickets,

                SUM(
                    CASE
                        WHEN status IN ('Resolved', 'Closed')
                        THEN 1 ELSE 0
                    END
                ) AS completed_tickets,

                SUM(
                    CASE
                        WHEN status IN ('Open', 'In Progress')
                        AND sla_status = 'Overdue'
                        THEN 1 ELSE 0
                    END
                ) AS overdue_tickets,

                SUM(
                    CASE
                        WHEN sla_status = 'Met'
                        THEN 1 ELSE 0
                    END
                ) AS sla_met,

                SUM(
                    CASE
                        WHEN sla_status = 'Breached'
                        THEN 1 ELSE 0
                    END
                ) AS sla_breached,

                AVG(
                    CASE
                        WHEN status IN ('Resolved', 'Closed')
                        THEN resolution_time_hours
                        ELSE NULL
                    END
                ) AS average_resolution_hours

            FROM tickets
        """)

        row = cursor.fetchone()

        total_tickets = row["total_tickets"] or 0
        open_tickets = row["open_tickets"] or 0
        completed_tickets = row["completed_tickets"] or 0
        overdue_tickets = row["overdue_tickets"] or 0
        sla_met = row["sla_met"] or 0
        sla_breached = row["sla_breached"] or 0

        completed_with_sla_result = sla_met + sla_breached

        sla_compliance_rate = (
            (sla_met / completed_with_sla_result) * 100
            if completed_with_sla_result > 0
            else 0
        )

        overdue_backlog_rate = (
            (overdue_tickets / open_tickets) * 100
            if open_tickets > 0
            else 0
        )

        average_resolution_hours = row["average_resolution_hours"]

        return {
            "total_tickets": total_tickets,
            "open_tickets": open_tickets,
            "completed_tickets": completed_tickets,
            "overdue_tickets": overdue_tickets,
            "sla_met": sla_met,
            "sla_breached": sla_breached,
            "sla_compliance_rate": round(sla_compliance_rate, 2),
            "overdue_backlog_rate": round(overdue_backlog_rate, 2),
            "average_resolution_hours": (
                round(average_resolution_hours, 2)
                if average_resolution_hours is not None
                else 0
            )
        }

    finally:
        connection.close()


def get_ticket_breakdowns() -> dict:
    """Calculate ticket distributions by priority, status and category."""

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        breakdowns = {}

        queries = {
            "priority": """
                SELECT priority AS label, COUNT(*) AS count
                FROM tickets
                GROUP BY priority
                ORDER BY
                    CASE priority
                        WHEN 'Critical' THEN 1
                        WHEN 'High' THEN 2
                        WHEN 'Medium' THEN 3
                        WHEN 'Low' THEN 4
                    END
            """,

            "status": """
                SELECT status AS label, COUNT(*) AS count
                FROM tickets
                GROUP BY status
                ORDER BY count DESC
            """,

            "category": """
                SELECT category AS label, COUNT(*) AS count
                FROM tickets
                GROUP BY category
                ORDER BY count DESC
            """
        }

        for name, query in queries.items():
            cursor.execute(query)

            breakdowns[name] = [
                {
                    "label": row["label"],
                    "count": row["count"]
                }
                for row in cursor.fetchall()
            ]

        return breakdowns

    finally:
        connection.close()


def get_monthly_ticket_trend() -> list:
    """Count tickets created each month."""

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                substr(created_at, 1, 7) AS month,
                COUNT(*) AS ticket_count
            FROM tickets
            GROUP BY substr(created_at, 1, 7)
            ORDER BY month
        """)

        return [
            {
                "month": row["month"],
                "ticket_count": row["ticket_count"]
            }
            for row in cursor.fetchall()
        ]

    finally:
        connection.close()
