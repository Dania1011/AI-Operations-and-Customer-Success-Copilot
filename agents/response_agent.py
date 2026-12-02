
from tools.ticket_tools import lookup_ticket
from agents.knowledge_agent import KnowledgeAgent


class ResponseAgent:

    def __init__(self):
        self.knowledge_agent = KnowledgeAgent()

    def generate_draft(self, ticket_id: str) -> dict:
        """Generate an evidence-based customer response draft."""

        # STEP 1: Retrieve ticket information
        ticket_response = lookup_ticket(ticket_id)

        if not ticket_response["success"]:
            return {
                "success": False,
                "message": ticket_response.get(
                    "message", "Ticket lookup failed."
                ),
                "draft": "",
                "internal_notes": [],
                "sources": [],
                "evidence": []
            }

        ticket = ticket_response["data"]

        # STEP 2: Retrieve relevant knowledge-base information
        knowledge_query = (
            f"{ticket['subject']} "
            f"{ticket['description']} "
            "authentication verification code "
            "recommended troubleshooting steps"
        )

        knowledge_response = self.knowledge_agent.investigate(
            knowledge_query,
            top_k=10
        )

        if not knowledge_response["success"]:
            return {
                "success": False,
                "message": knowledge_response["message"],
                "draft": "",
                "internal_notes": [],
                "sources": [],
                "evidence": []
            }

        # STEP 3: Identify internal risks
        internal_notes = []

        if ticket["sla_status"] == "Overdue":
            internal_notes.append(
                "URGENT: This ticket has exceeded its SLA target."
            )

        if ticket["priority"] == "Critical":
            internal_notes.append(
                "Critical-priority ticket. Prompt support-team attention is required."
            )

        account_status = ticket.get("account_status", "Unknown")

        if account_status != "Active":
            internal_notes.append(
                "Customer account is marked inactive or its status "
                "could not be confirmed. Verify account status and "
                "eligibility before recommending account-specific actions."
            )

        # STEP 4: Check whether relevant evidence was retrieved
        if not knowledge_response["results"]:
            return {
                "success": True,
                "message": (
                    "Ticket retrieved, but no relevant knowledge was found."
                ),
                "ticket": ticket,
                "draft": "",
                "internal_notes": internal_notes,
                "sources": [],
                "evidence": []
            }

        evidence = knowledge_response["results"]

        # STEP 5: Prepare customer-specific troubleshooting guidance
        customer_name = ticket["company_name"]
        subject = ticket["subject"]

        if account_status != "Active":

            # Inactive or unknown accounts require verification first.
            guidance = (
                "Our support team is reviewing your request and will "
                "verify the relevant account details before proceeding "
                "with the appropriate troubleshooting steps. We will "
                "provide an update once this verification is completed."
            )

            # STEP 6A: Generate verification-first response
            draft = f"""Subject: Update on Support Ticket {ticket_id}

Dear {customer_name} Team,

Thank you for bringing this issue to our attention.

We understand that you are experiencing the following issue:
{subject}.

Our support team is reviewing your request and will verify the
relevant account details before proceeding with troubleshooting.

Your ticket reference is {ticket_id}. We will review the available
information and follow up with the appropriate next steps.

Thank you for your patience.

Best regards,
Customer Success Support Team
"""

        else:

            # Active accounts can receive knowledge-based guidance.
            troubleshooting_steps = [
                result["text"]
                for result in evidence
                if (
                    "recommended troubleshooting steps"
                    in result["section"].lower()
                    and result["source"] == "account_access.md"
                )
            ]

            if troubleshooting_steps:
                guidance = troubleshooting_steps[0]
            else:
                guidance = (
                    "Our support team will review the issue and "
                    "determine the appropriate next steps."
                )

            # STEP 6B: Generate knowledge-based response
            draft = f"""Subject: Update on Support Ticket {ticket_id}

Dear {customer_name} Team,

Thank you for bringing this issue to our attention.

We understand that you are experiencing the following issue:
{subject}.

Our support team is reviewing the issue. Based on our troubleshooting
documentation, the following checks may help investigate the problem:

{guidance}

Your ticket reference is {ticket_id}. We will review the available
information and follow up with the appropriate next steps.

Thank you for your patience.

Best regards,
Customer Success Support Team
"""

        # STEP 7: Return draft, evidence and internal findings
        return {
            "success": True,
            "message": "Customer response draft generated successfully.",
            "ticket": ticket,
            "draft": draft,
            "internal_notes": internal_notes,
            "sources": knowledge_response["sources"],
            "evidence": evidence
        }
