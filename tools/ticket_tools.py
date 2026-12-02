
from database.queries import (
    get_ticket_with_customer,
    get_customer_by_id,
    get_tickets_by_customer,
    get_open_tickets,
    get_overdue_tickets,
    get_tickets_by_priority
)


def lookup_ticket(ticket_id: str) -> dict:
    """
    Retrieve a ticket along with its associated customer details.

    Args:
        ticket_id: Unique ticket identifier.

    Returns:
        Dictionary containing ticket and customer information,
        or an error message if the ticket does not exist.
    """

    ticket = get_ticket_with_customer(ticket_id)

    if ticket is None:
        return {
            "success": False,
            "message": f"No ticket found with ID {ticket_id}"
        }

    return {
        "success": True,
        "data": ticket
    }


def lookup_customer(customer_id: str) -> dict:
    """
    Retrieve customer account information.

    Args:
        customer_id: Unique customer identifier.

    Returns:
        Dictionary containing customer information.
    """

    customer = get_customer_by_id(customer_id)

    if customer is None:
        return {
            "success": False,
            "message": f"No customer found with ID {customer_id}"
        }

    return {
        "success": True,
        "data": customer
    }


def get_customer_ticket_history(customer_id: str) -> dict:
    """
    Retrieve all tickets associated with a customer.

    Args:
        customer_id: Unique customer identifier.

    Returns:
        Dictionary containing the customer's ticket history.
    """

    customer = get_customer_by_id(customer_id)

    if customer is None:
        return {
            "success": False,
            "message": f"No customer found with ID {customer_id}"
        }

    tickets = get_tickets_by_customer(customer_id)

    return {
        "success": True,
        "customer_id": customer_id,
        "total_tickets": len(tickets),
        "tickets": tickets
    }

def get_open_tickets_tool() -> dict:
    """
    Retrieve all currently open and in-progress tickets.
    """

    tickets = get_open_tickets()

    return {
        "success": True,
        "total_tickets": len(tickets),
        "tickets": tickets
    }


def get_overdue_tickets_tool() -> dict:
    """
    Retrieve all unresolved tickets that have exceeded their SLA.
    """

    tickets = get_overdue_tickets()

    return {
        "success": True,
        "total_tickets": len(tickets),
        "tickets": tickets
    }


def get_tickets_by_priority_tool(priority: str) -> dict:
    """
    Retrieve tickets matching a specified priority.

    Args:
        priority: Critical, High, Medium, or Low.
    """

    valid_priorities = ["Critical", "High", "Medium", "Low"]

    normalized_priority = priority.strip().capitalize()

    if normalized_priority not in valid_priorities:
        return {
            "success": False,
            "message": (
                f"Invalid priority: {priority}. "
                f"Choose one of: {', '.join(valid_priorities)}"
            )
        }

    tickets = get_tickets_by_priority(normalized_priority)

    return {
        "success": True,
        "priority": normalized_priority,
        "total_tickets": len(tickets),
        "tickets": tickets
    }
