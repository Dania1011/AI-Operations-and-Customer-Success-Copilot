
from tools.ticket_tools import (
    lookup_ticket,
    lookup_customer,
    get_customer_ticket_history,
    get_open_tickets_tool,
    get_overdue_tickets_tool,
    get_tickets_by_priority_tool
)


print("\n1. TICKET LOOKUP")
print(lookup_ticket("TKT-1001"))


print("\n2. CUSTOMER LOOKUP")
print(lookup_customer("CUST-1001"))


print("\n3. CUSTOMER TICKET HISTORY")
print(get_customer_ticket_history("CUST-1001"))


print("\n4. OPEN TICKETS")
open_result = get_open_tickets_tool()
print("Success:", open_result["success"])
print("Total open tickets:", open_result["total_tickets"])
print("First 3 tickets:", open_result["tickets"][:3])


print("\n5. OVERDUE TICKETS")
overdue_result = get_overdue_tickets_tool()
print("Success:", overdue_result["success"])
print("Total overdue tickets:", overdue_result["total_tickets"])
print("First 3 tickets:", overdue_result["tickets"][:3])


print("\n6. HIGH PRIORITY TICKETS")
priority_result = get_tickets_by_priority_tool("High")
print("Success:", priority_result["success"])
print("Priority:", priority_result["priority"])
print("Total tickets:", priority_result["total_tickets"])


print("\n7. INVALID PRIORITY")
invalid_priority = get_tickets_by_priority_tool("Urgent")
print(invalid_priority)


print("\n8. INVALID TICKET")
print(lookup_ticket("TKT-9999"))
