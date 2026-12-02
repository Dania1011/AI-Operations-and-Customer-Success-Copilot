
from tools.ticket_tools import (
    lookup_ticket,
    get_customer_ticket_history
)

from agents.knowledge_agent import KnowledgeAgent
from agents.operations_agent import OperationsIntelligenceAgent
from agents.response_agent import ResponseAgent


class SupervisorAgent:

    def __init__(self):
        self.knowledge_agent = KnowledgeAgent()
        self.operations_agent = OperationsIntelligenceAgent()
        self.response_agent = ResponseAgent()

    def investigate_ticket(self, ticket_id: str) -> dict:
        """
        Coordinate specialized agents to investigate a support ticket.
        """

        activity_log = []

        # STEP 1: Ticket Analyst
        ticket_result = lookup_ticket(ticket_id)

        activity_log.append({
            "agent": "Ticket Analyst",
            "action": "Retrieve ticket and customer information",
            "status": "Success" if ticket_result["success"] else "Failed"
        })

        if not ticket_result["success"]:
            return {
                "success": False,
                "message": ticket_result.get("message", "Ticket lookup failed."),
                "activity_log": activity_log
            }

        ticket = ticket_result["data"]
        customer_id = ticket["customer_id"]

        # STEP 2: Customer history
        history_result = get_customer_ticket_history(customer_id)

        activity_log.append({
            "agent": "Ticket Analyst",
            "action": "Retrieve customer ticket history",
            "status": "Success" if history_result["success"] else "Failed"
        })

        # STEP 3: Knowledge Agent
        knowledge_query = (
            f"{ticket['subject']} "
            f"{ticket['description']} "
            f"{ticket['category']} "
            "recommended troubleshooting steps"
        )

        knowledge_result = self.knowledge_agent.investigate(
            knowledge_query,
            top_k=5
        )

        activity_log.append({
            "agent": "Knowledge Agent",
            "action": "Retrieve relevant troubleshooting documentation",
            "status": "Success" if knowledge_result["success"] else "Failed"
        })

        # STEP 4: Operations Intelligence Agent
        operations_result = self.operations_agent.analyze_overview()

        activity_log.append({
            "agent": "Operations Intelligence Agent",
            "action": "Calculate operational KPIs and SLA metrics",
            "status": "Success" if operations_result["success"] else "Failed"
        })

        # STEP 5: Response Agent
        response_result = self.response_agent.generate_draft(ticket_id)

        activity_log.append({
            "agent": "Response Agent",
            "action": "Generate evidence-based customer response draft",
            "status": "Success" if response_result["success"] else "Failed"
        })

        # STEP 6: Combine findings
        return {
            "success": True,
            "message": "Ticket investigation completed.",
            "ticket": ticket,
            "customer_history": history_result,
            "knowledge": knowledge_result,
            "operations": operations_result,
            "response": response_result,
            "activity_log": activity_log,
            "human_review_required": True
        }
