
from agents.supervisor_agent import SupervisorAgent


print("\nSUPERVISOR AGENT TEST")
print("---------------------")

supervisor = SupervisorAgent()

# TEST 1: Complete ticket investigation
result = supervisor.investigate_ticket("TKT-1091")

assert result["success"]

print("\nTEST 1: INVESTIGATION SUMMARY")
print("Message:", result["message"])
print("Ticket:", result["ticket"]["ticket_id"])
print("Customer:", result["ticket"]["company_name"])

# TEST 2: Customer history
history = result["customer_history"]

print("\nTEST 2: CUSTOMER HISTORY")
print("Success:", history["success"])

assert history["success"]

# TEST 3: Knowledge retrieval
knowledge = result["knowledge"]

print("\nTEST 3: KNOWLEDGE RETRIEVAL")
print("Success:", knowledge["success"])
print("Sources:", knowledge["sources"])

assert knowledge["success"]
assert knowledge["results"]

# TEST 4: Operations metrics
operations = result["operations"]

print("\nTEST 4: OPERATIONAL INTELLIGENCE")
print("Success:", operations["success"])

assert operations["success"]
assert operations["metrics"]["total_tickets"] == 150

# TEST 5: Response generation
response = result["response"]

print("\nTEST 5: RESPONSE GENERATION")
print("Success:", response["success"])
print("Draft generated:", bool(response["draft"]))

assert response["success"]
assert response["draft"]

# TEST 6: Agent activity
print("\nTEST 6: AGENT ACTIVITY LOG")

for activity in result["activity_log"]:
    print(
        activity["agent"],
        "|",
        activity["action"],
        "|",
        activity["status"]
    )

assert len(result["activity_log"]) == 5
assert all(
    activity["status"] == "Success"
    for activity in result["activity_log"]
)

assert result["human_review_required"] is True

# TEST 7: Invalid ticket
print("\nTEST 7: INVALID TICKET")

invalid_result = supervisor.investigate_ticket("TKT-9999")

assert not invalid_result["success"]

print("PASS:", invalid_result["message"])

print("\nVALIDATION")
print("PASS: Ticket investigation completed.")
print("PASS: Customer history retrieved.")
print("PASS: Knowledge evidence retrieved.")
print("PASS: Operational metrics calculated.")
print("PASS: Customer response generated.")
print("PASS: Agent activity recorded.")
print("PASS: Invalid ticket handled.")

print("\nSUPERVISOR AGENT COMPLETED")
