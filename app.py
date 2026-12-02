
import streamlit as st

from agents.supervisor_agent import SupervisorAgent
from agents.operations_agent import OperationsIntelligenceAgent

from database.approval_queries import (
    initialize_approval_table,
    create_approval_record,
    get_approval_records,
    get_approval_record,
    review_approval_record
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Operations & Customer Success Copilot",
    page_icon="🤖",
    layout="wide"
)

st.title("AI Operations & Customer Success Copilot")
st.caption(
    "An intelligent assistant for ticket investigation, "
    "operational insights and human-reviewed customer responses."
)


# --------------------------------------------------
# INITIALIZE APPLICATION
# --------------------------------------------------

table_result = initialize_approval_table()

if not table_result["success"]:
    st.error(table_result["message"])
    st.stop()


@st.cache_resource
def get_supervisor():
    return SupervisorAgent()


@st.cache_resource
def get_operations_agent():
    return OperationsIntelligenceAgent()


supervisor = get_supervisor()
operations_agent = get_operations_agent()


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select a section",
    [
        "Operations Overview",
        "AI Copilot",
        "Approval Center"
    ]
)

st.sidebar.divider()

st.sidebar.caption("AI Operations Copilot")
st.sidebar.caption("Human review is required before a draft is approved.")


# ==================================================
# PAGE 1: OPERATIONS OVERVIEW
# ==================================================

if page == "Operations Overview":

    st.header("Operations Overview")

    result = operations_agent.analyze_overview()

    if not result["success"]:
        st.error(result["message"])

    else:
        metrics = result["metrics"]

        st.write(
            "A summary of support operations based on the "
            "project's fictional ticket dataset."
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Tickets",
            metrics["total_tickets"]
        )

        col2.metric(
            "Open Tickets",
            metrics["open_tickets"]
        )

        col3.metric(
            "Overdue Tickets",
            metrics["overdue_tickets"]
        )

        col4.metric(
            "Completed Tickets",
            metrics["completed_tickets"]
        )

        st.divider()

        col5, col6, col7 = st.columns(3)

        col5.metric(
            "SLA Compliance",
            f'{metrics["sla_compliance_rate"]:.2f}%'
        )

        col6.metric(
            "Overdue Backlog Rate",
            f'{metrics["overdue_backlog_rate"]:.2f}%'
        )

        col7.metric(
            "Average Resolution Time",
            f'{metrics["average_resolution_hours"]:.2f} hours'
        )

        st.divider()

        st.subheader("Dataset Information")

        st.info(
            "This application currently uses 150 fictional support "
            "tickets and 30 fictional customer records. SLA targets "
            "are illustrative project values."
        )


# ==================================================
# PAGE 2: AI COPILOT
# ==================================================

elif page == "AI Copilot":

    st.header("AI Ticket Investigation")

    st.write(
        "Enter a ticket ID to investigate its customer history, "
        "retrieve troubleshooting knowledge, calculate operational "
        "metrics and prepare a customer response."
    )

    ticket_id = st.text_input(
        "Ticket ID",
        value="TKT-1091",
        placeholder="Example: TKT-1091"
    ).strip().upper()

    if st.button(
        "Investigate Ticket",
        type="primary",
        disabled=not ticket_id
    ):

        with st.spinner(
            "Coordinating agents and investigating the ticket..."
        ):

            investigation = supervisor.investigate_ticket(ticket_id)

            st.session_state["investigation"] = investigation
            st.session_state.pop("current_approval_id", None)

            if investigation["success"]:

                response = investigation["response"]
                draft = response.get("draft", "")

                if response.get("success") and draft.strip():

                    approval_result = create_approval_record(
                        ticket_id=ticket_id,
                        draft=draft
                    )

                    if approval_result["success"]:
                        st.session_state["current_approval_id"] = (
                            approval_result["approval_id"]
                        )
                    else:
                        st.session_state["approval_error"] = (
                            approval_result["message"]
                        )

    # Display investigation results after the button is clicked.

    investigation = st.session_state.get("investigation")

    if investigation:

        if not investigation["success"]:
            st.error(investigation["message"])

        else:
            st.success(investigation["message"])

            # TICKET DETAILS
            st.subheader("1. Ticket and Customer Details")

            ticket = investigation["ticket"]

            col1, col2, col3 = st.columns(3)

            col1.write("**Ticket ID**")
            col1.write(ticket["ticket_id"])

            col2.write("**Customer**")
            col2.write(ticket["company_name"])

            col3.write("**Priority**")
            col3.write(ticket["priority"])

            col1, col2, col3 = st.columns(3)

            col1.write("**Status**")
            col1.write(ticket["status"])

            col2.write("**SLA Status**")
            col2.write(ticket["sla_status"])

            col3.write("**Category**")
            col3.write(ticket["category"])

            st.write("**Issue:**", ticket["subject"])

            # CUSTOMER HISTORY
            st.divider()
            st.subheader("2. Customer History")

            history = investigation["customer_history"]

            if history["success"]:
                st.write("**Customer ID:**", history["customer_id"])
                st.write("**Total Previous Tickets:**", history["total_tickets"])
                if history["tickets"]:
                    st.json(history["tickets"])
                else:
                    st.info("No previous tickets found for this customer.")

            else:
                st.warning(history["message"])

            # KNOWLEDGE RETRIEVAL
            st.divider()
            st.subheader("3. Knowledge Base Findings")

            knowledge = investigation["knowledge"]

            if knowledge["success"]:

                st.write("**Retrieved sources:**")

                for source in knowledge["sources"]:
                    st.write(f"- {source}")

                for index, item in enumerate(
                    knowledge["results"], start=1
                ):
                    with st.expander(
                        f"Evidence {index}: {item['section']}"
                    ):
                        st.write(item["text"])
                        st.caption(
                            f"Source: {item['source']} | "
                            f"Relevance: {item['relevance_score']:.3f}"
                        )

            # OPERATIONS INTELLIGENCE
            st.divider()
            st.subheader("4. Operations Intelligence")

            operations = investigation["operations"]

            if operations["success"]:

                metrics = operations["metrics"]

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Total Tickets",
                    metrics["total_tickets"]
                )

                col2.metric(
                    "SLA Compliance",
                    f'{metrics["sla_compliance_rate"]:.2f}%'
                )

                col3.metric(
                    "Overdue Tickets",
                    metrics["overdue_tickets"]
                )

            # INTERNAL NOTES
            st.divider()
            st.subheader("5. Internal Risk Notes")

            internal_notes = investigation["response"].get(
                "internal_notes", []
            )

            if internal_notes:
                for note in internal_notes:
                    st.warning(note)
            else:
                st.success("No internal risk notes identified.")

            # RESPONSE DRAFT
            st.divider()
            st.subheader("6. Customer Response Draft")

            response = investigation["response"]

            if response["success"] and response.get("draft"):

                st.text_area(
                    "Generated response",
                    value=response["draft"],
                    height=300,
                    disabled=True
                )

                approval_id = st.session_state.get(
                    "current_approval_id"
                )

                if approval_id:
                    st.success(
                        f"Draft saved for human review. "
                        f"Approval ID: {approval_id}"
                    )

                elif st.session_state.get("approval_error"):
                    st.error(st.session_state["approval_error"])

            else:
                st.warning(
                    response.get(
                        "message",
                        "No customer response draft was generated."
                    )
                )

            # AGENT ACTIVITY
            st.divider()
            st.subheader("7. Agent Activity Log")

            for activity in investigation["activity_log"]:

                st.write(
                    f"**{activity['agent']}** — "
                    f"{activity['action']}"
                )

                if activity["status"] == "Success":
                    st.success(activity["status"])
                else:
                    st.error(activity["status"])

            st.info(
                "Human review is required. The application does not "
                "automatically send customer communications."
            )


# ==================================================
# PAGE 3: APPROVAL CENTER
# ==================================================

elif page == "Approval Center":

    st.header("Human Approval Center")

    st.write(
        "Review generated customer responses, make edits and "
        "record an approval or rejection decision."
    )

    pending_result = get_approval_records("Pending")

    if not pending_result["success"]:
        st.error(pending_result["message"])

    elif pending_result["count"] == 0:

        st.info("There are currently no pending drafts for review.")

    else:

        records = pending_result["data"]

        st.metric(
            "Pending Drafts",
            pending_result["count"]
        )

        selected_id = st.selectbox(
            "Select a draft to review",
            options=[record["approval_id"] for record in records],
            format_func=lambda approval_id: next(
                (
                    f"Approval #{record['approval_id']} — "
                    f"{record['ticket_id']}"
                    for record in records
                    if record["approval_id"] == approval_id
                ),
                str(approval_id)
            )
        )

        record_result = get_approval_record(selected_id)

        if record_result["success"]:

            record = record_result["data"]

            st.divider()

            st.write("**Ticket ID:**", record["ticket_id"])
            st.write("**Current status:**", record["status"])
            st.write("**Created at:**", record["created_at"])

            edited_draft = st.text_area(
                "Review and edit the customer response",
                value=record["draft"],
                height=350,
                key=f"draft_editor_{selected_id}"
            )

            reviewer_notes = st.text_area(
                "Reviewer notes",
                placeholder="Enter your review comments...",
                key=f"review_notes_{selected_id}"
            )

            col1, col2 = st.columns(2)

            with col1:
                if st.button(
                    "Approve Draft",
                    type="primary",
                    use_container_width=True
                ):

                    result = review_approval_record(
                        approval_id=selected_id,
                        decision="Approved",
                        reviewer_notes=reviewer_notes,
                        edited_draft=edited_draft
                    )

                    if result["success"]:
                        st.success(result["message"])
                        st.rerun()
                    else:
                        st.error(result["message"])

            with col2:
                if st.button(
                    "Reject Draft",
                    use_container_width=True
                ):

                    result = review_approval_record(
                        approval_id=selected_id,
                        decision="Rejected",
                        reviewer_notes=reviewer_notes,
                        edited_draft=edited_draft
                    )

                    if result["success"]:
                        st.success(result["message"])
                        st.rerun()
                    else:
                        st.error(result["message"])

    # HISTORICAL APPROVAL RECORDS
    st.divider()
    st.subheader("Approval History")

    history_result = get_approval_records()

    if history_result["success"]:

        if history_result["data"]:

            history_rows = [
                {
                    "Approval ID": record["approval_id"],
                    "Ticket ID": record["ticket_id"],
                    "Status": record["status"],
                    "Created At": record["created_at"],
                    "Reviewed At": record["reviewed_at"]
                }
                for record in history_result["data"]
            ]

            st.dataframe(
                history_rows,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No approval records have been created yet.")
