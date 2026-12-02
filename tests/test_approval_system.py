
from database.approval_queries import (
    initialize_approval_table,
    create_approval_record,
    get_approval_record,
    get_approval_records,
    review_approval_record
)


print("\nHUMAN APPROVAL SYSTEM TEST")
print("--------------------------")


# TEST 1: Initialize approval table
result = initialize_approval_table()

assert result["success"]
print("\nTEST 1: TABLE INITIALIZATION")
print("PASS:", result["message"])


# TEST 2: Create a pending approval record
sample_draft = """
Subject: Update on Support Ticket TKT-1091

Dear AlphaCore Technologies Team,

Our support team is reviewing your MFA issue.

Best regards,
Customer Success Support Team
"""

result = create_approval_record("TKT-1091", sample_draft)

assert result["success"]

approval_id = result["approval_id"]

print("\nTEST 2: CREATE APPROVAL RECORD")
print("Approval ID:", approval_id)
print("PASS:", result["message"])


# TEST 3: Retrieve the record
record = get_approval_record(approval_id)

assert record["success"]
assert record["data"]["status"] == "Pending"

print("\nTEST 3: RETRIEVE APPROVAL RECORD")
print("Ticket:", record["data"]["ticket_id"])
print("Status:", record["data"]["status"])


# TEST 4: Edit and approve the draft
edited_draft = sample_draft.replace(
    "Our support team is reviewing your MFA issue.",
    "Our support team is investigating the MFA issue."
)

result = review_approval_record(
    approval_id=approval_id,
    decision="Approved",
    reviewer_notes="Reviewed and approved after editing.",
    edited_draft=edited_draft
)

assert result["success"]

print("\nTEST 4: HUMAN APPROVAL")
print("PASS:", result["message"])


# TEST 5: Verify approval and audit information
record = get_approval_record(approval_id)

assert record["data"]["status"] == "Approved"
assert record["data"]["reviewer_notes"]
assert record["data"]["reviewed_at"]
assert "investigating" in record["data"]["draft"]

print("\nTEST 5: AUDIT VERIFICATION")
print("Status:", record["data"]["status"])
print("Reviewer notes:", record["data"]["reviewer_notes"])
print("Reviewed at:", record["data"]["reviewed_at"])


# TEST 6: Prevent a second review
result = review_approval_record(
    approval_id=approval_id,
    decision="Rejected"
)

assert not result["success"]

print("\nTEST 6: PREVENT DUPLICATE REVIEW")
print("PASS:", result["message"])


# TEST 7: Retrieve approved records
result = get_approval_records("Approved")

assert result["success"]
assert result["count"] >= 1

print("\nTEST 7: APPROVED RECORDS")
print("Approved records:", result["count"])


# TEST 8: Reject an invalid ticket
result = create_approval_record(
    "TKT-9999",
    "This is an invalid ticket draft."
)

assert not result["success"]

print("\nTEST 8: INVALID TICKET")
print("PASS:", result["message"])


print("\nVALIDATION")
print("PASS: Approval table initialized.")
print("PASS: Draft saved for review.")
print("PASS: Draft retrieved.")
print("PASS: Edited draft approved.")
print("PASS: Audit details stored.")
print("PASS: Duplicate review prevented.")
print("PASS: Approval records retrieved.")
print("PASS: Invalid ticket handled.")

print("\nHUMAN APPROVAL SYSTEM COMPLETED")
