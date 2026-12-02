
from agents.knowledge_agent import KnowledgeAgent


print("\nKNOWLEDGE AGENT TEST")
print("--------------------")

agent = KnowledgeAgent()

# Test 1: MFA troubleshooting
mfa_response = agent.investigate(
    "Customer cannot receive MFA verification code"
)

print("\nTEST 1: MFA TROUBLESHOOTING")
print("Success:", mfa_response["success"])
print("Message:", mfa_response["message"])
print("Sources:", mfa_response["sources"])

assert mfa_response["success"]
assert mfa_response["results"]
assert "account_access.md" in mfa_response["sources"]
assert mfa_response["context"]

# Test 2: Billing investigation
billing_response = agent.investigate(
    "Customer reports an incorrect invoice amount"
)

print("\nTEST 2: BILLING INVESTIGATION")
print("Success:", billing_response["success"])
print("Sources:", billing_response["sources"])

assert billing_response["success"]
assert "billing_support.md" in billing_response["sources"]

# Test 3: Unknown topic
unknown_response = agent.investigate(
    "How do I repair a physical printer?"
)

print("\nTEST 3: UNKNOWN TOPIC")
print("Success:", unknown_response["success"])
print("Message:", unknown_response["message"])

assert unknown_response["success"]
assert len(unknown_response["results"]) == 0

# Test 4: Empty question
empty_response = agent.investigate("")

print("\nTEST 4: EMPTY QUESTION")
print("Success:", empty_response["success"])
print("Message:", empty_response["message"])

assert not empty_response["success"]

print("\nVALIDATION")
print("PASS: MFA information retrieved.")
print("PASS: Billing information retrieved.")
print("PASS: Unknown topics handled without inventing information.")
print("PASS: Empty questions handled correctly.")

print("\nKNOWLEDGE AGENT COMPLETED")
