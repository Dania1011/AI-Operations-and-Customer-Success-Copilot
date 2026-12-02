
from services.operations_analytics import (
    get_operations_overview,
    get_ticket_breakdowns,
    get_monthly_ticket_trend
)


class OperationsIntelligenceAgent:

    def analyze_overview(self) -> dict:
        """Return the main operational performance metrics."""

        try:
            metrics = get_operations_overview()

            return {
                "success": True,
                "message": "Operational metrics calculated successfully.",
                "metrics": metrics
            }

        except Exception as error:
            return {
                "success": False,
                "message": f"Unable to calculate operational metrics: {str(error)}",
                "metrics": {}
            }

    def analyze_breakdowns(self) -> dict:
        """Return ticket distributions by priority, status and category."""

        try:
            breakdowns = get_ticket_breakdowns()

            return {
                "success": True,
                "message": "Ticket breakdowns calculated successfully.",
                "breakdowns": breakdowns
            }

        except Exception as error:
            return {
                "success": False,
                "message": f"Unable to calculate ticket breakdowns: {str(error)}",
                "breakdowns": {}
            }

    def analyze_monthly_trend(self) -> dict:
        """Return the monthly ticket creation trend."""

        try:
            trend = get_monthly_ticket_trend()

            return {
                "success": True,
                "message": "Monthly ticket trend calculated successfully.",
                "trend": trend
            }

        except Exception as error:
            return {
                "success": False,
                "message": f"Unable to calculate monthly trend: {str(error)}",
                "trend": []
            }
