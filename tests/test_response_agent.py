
from agents.response_agent import ResponseAgent


print("\nRESPONSE AGENT TEST")
print("-------------------")

agent = ResponseAgent()


# TEST 1: Generate a response for TKT-1091
response = agent.generate_draft("TKT-1091")

print("\nTEST 1: CUSTOMER RESPONSE")

assert response["success"]

print("Message:", response["message"])
print("Ticket:", response["ticket"]["ticket_id"])
print("Customer:", response["ticket"]["company_name"])

print("\nCUSTOMER RESPONSE DRAFT:")
print(response["draft"])

print("\nINTERNAL NOTES:")
for note in response["internal_notes"]:
    print("-", note)

print("\nKNOWLEDGE SOURCES:")
for source in response["sources"]:
    print("-", source)


# Validate basic response details
assert response["draft"]
assert response["ticket"]["ticket_id"] == "TKT-1091"
assert "account_access.md" in response["sources"]


# TEST 2: Verify inactive-account response safeguard
print("\nTEST 2: INACTIVE ACCOUNT RESPONSE SAFEGUARD")

draft = response["draft"].lower()

assert "verify" in draft
assert "account details" in draft

assert "registered device" not in draft
assert "verification code" not in draft

print("PASS: Account verification is requested.")
print("PASS: Account-specific troubleshooting is restricted.")
print("PASS: Inactive-account response safeguard working.")


# TEST 3: Verify internal risk flags
print("\nTEST 3: INTERNAL RISK FLAGS")

notes = response["internal_notes"]

assert any("SLA" in note for note in notes)
assert any("Critical" in note for note in notes)
assert any("inactive" in note.lower() for note in notes)

print("PASS: Overdue SLA flagged.")
print("PASS: Critical priority flagged.")
print("PASS: Inactive customer account flagged.")


# TEST 4: Verify knowledge evidence
print("\nTEST 4: KNOWLEDGE RETRIEVAL")

assert response["sources"]
assert response["evidence"]

print("PASS: Knowledge sources attached.")
print("PASS: Knowledge evidence retrieved.")


# TEST 5: Invalid ticket
print("\nTEST 5: INVALID TICKET")

invalid_response = agent.generate_draft("TKT-9999")

assert not invalid_response["success"]

print("PASS:", invalid_response["message"])


# FINAL VALIDATION
print("\nVALIDATION")

print("PASS: Customer response draft generated.")
print("PASS: Inactive-account safeguard validated.")
print("PASS: Knowledge sources and evidence attached.")
print("PASS: Internal risks identified.")
print("PASS: Invalid ticket handled.")

print("\nRESPONSE AGENT COMPLETED")
