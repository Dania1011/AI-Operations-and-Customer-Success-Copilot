
from agents.operations_agent import OperationsIntelligenceAgent


print("\nOPERATIONS INTELLIGENCE AGENT TEST")
print("----------------------------------")

agent = OperationsIntelligenceAgent()


# TEST 1: Operational overview
overview_response = agent.analyze_overview()

assert overview_response["success"]

metrics = overview_response["metrics"]

print("\nTEST 1: OPERATIONAL OVERVIEW")

for metric, value in metrics.items():
    print(f"{metric}: {value}")

assert metrics["total_tickets"] == 150
assert metrics["open_tickets"] == 84
assert metrics["completed_tickets"] == 66
assert metrics["overdue_tickets"] == 33
assert metrics["sla_met"] == 15
assert metrics["sla_breached"] == 51

expected_sla_rate = round((15 / 66) * 100, 2)
assert metrics["sla_compliance_rate"] == expected_sla_rate

assert metrics["average_resolution_hours"] > 0


# TEST 2: Ticket breakdowns
breakdown_response = agent.analyze_breakdowns()

assert breakdown_response["success"]

breakdowns = breakdown_response["breakdowns"]

print("\nTEST 2: TICKET BREAKDOWNS")

for breakdown_name, records in breakdowns.items():
    print(f"\n{breakdown_name.upper()}")

    for record in records:
        print(record["label"], ":", record["count"])

assert sum(
    item["count"] for item in breakdowns["priority"]
) == 150

assert sum(
    item["count"] for item in breakdowns["status"]
) == 150

assert sum(
    item["count"] for item in breakdowns["category"]
) == 150


# TEST 3: Monthly trend
trend_response = agent.analyze_monthly_trend()

assert trend_response["success"]

trend = trend_response["trend"]

print("\nTEST 3: MONTHLY TICKET TREND")

for item in trend:
    print(item["month"], ":", item["ticket_count"])

assert sum(
    item["ticket_count"] for item in trend
) == 150


# FINAL VALIDATION
print("\nVALIDATION")
print("PASS: Operational KPIs calculated.")
print("PASS: SLA compliance calculated from completed tickets.")
print("PASS: Ticket breakdowns total 150 records.")
print("PASS: Monthly trend totals 150 records.")

print("\nOPERATIONS INTELLIGENCE AGENT COMPLETED")
