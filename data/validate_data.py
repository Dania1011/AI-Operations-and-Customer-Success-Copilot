
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# 1. LOAD DATASETS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

customers = pd.read_csv(BASE_DIR / "customers.csv")
tickets = pd.read_csv(BASE_DIR / "tickets.csv")
CURRENT_DATE = pd.Timestamp("2026-11-25 23:59")

print("STARTING DATA VALIDATION")
print("=" * 45)


# --------------------------------------------------
# 2. RECORD COUNT VALIDATION
# --------------------------------------------------

print("\n1. RECORD COUNTS")

print(f"Customer records: {len(customers)}")
print(f"Ticket records: {len(tickets)}")

assert len(customers) == 30, "Incorrect customer count"
assert len(tickets) == 150, "Incorrect ticket count"

print("PASS: Record counts are correct")


# --------------------------------------------------
# 3. DUPLICATE ID VALIDATION
# --------------------------------------------------

print("\n2. DUPLICATE ID CHECK")

assert customers["customer_id"].is_unique, \
    "Duplicate customer IDs found"

assert tickets["ticket_id"].is_unique, \
    "Duplicate ticket IDs found"

print("PASS: No duplicate IDs found")


# --------------------------------------------------
# 4. CUSTOMER RELATIONSHIP VALIDATION
# --------------------------------------------------

print("\n3. CUSTOMER RELATIONSHIP CHECK")

valid_customer_ids = set(customers["customer_id"])

invalid_references = tickets[
    ~tickets["customer_id"].isin(valid_customer_ids)
]

assert len(invalid_references) == 0, \
    "Tickets reference customers that do not exist"

print("PASS: All tickets reference valid customers")


# --------------------------------------------------
# 5. REQUIRED FIELD VALIDATION
# --------------------------------------------------

print("\n4. MISSING VALUE CHECK")

customer_required = [
    "customer_id",
    "company_name",
    "industry",
    "subscription_plan",
    "region",
    "account_status",
    "customer_since"
]

ticket_required = [
    "ticket_id",
    "customer_id",
    "subject",
    "description",
    "category",
    "priority",
    "status",
    "channel",
    "assigned_team",
    "created_at",
    "sla_target_hours"
]

assert customers[customer_required].notna().all().all(), \
    "Missing required customer fields"

assert tickets[ticket_required].notna().all().all(), \
    "Missing required ticket fields"

print("PASS: Required fields contain no missing values")


# --------------------------------------------------
# 6. DATE VALIDATION
# --------------------------------------------------

print("\n5. DATE VALIDATION")

tickets["created_at"] = pd.to_datetime(
    tickets["created_at"], errors="coerce"
)

tickets["resolution_date"] = pd.to_datetime(
    tickets["resolution_date"], errors="coerce"
)

assert tickets["created_at"].notna().all(), \
    "Invalid ticket creation dates found"

resolved_tickets = tickets[
    tickets["status"].isin(["Resolved", "Closed"])
]

unresolved_tickets = tickets[
    tickets["status"].isin(["Open", "In Progress"])
]

assert resolved_tickets["resolution_date"].notna().all(), \
    "Resolved tickets are missing resolution dates"

assert unresolved_tickets["resolution_date"].isna().all(), \
    "Unresolved tickets have resolution dates"

valid_dates = tickets.dropna(subset=["resolution_date"])

assert (
    valid_dates["resolution_date"] >= valid_dates["created_at"]
).all(), "Resolution date occurs before creation date"

print("PASS: Ticket dates are logically valid")


# --------------------------------------------------
# 7. CATEGORY AND PRIORITY VALIDATION
# --------------------------------------------------

print("\n6. CATEGORY AND PRIORITY CHECK")

valid_priorities = ["Low", "Medium", "High", "Critical"]

valid_statuses = ["Open", "In Progress", "Resolved", "Closed"]

valid_categories = [
    "Account Access",
    "Billing",
    "Technical Support",
    "Data Management",
    "Reporting"
]

assert tickets["priority"].isin(valid_priorities).all(), \
    "Invalid priority values found"

assert tickets["status"].isin(valid_statuses).all(), \
    "Invalid status values found"

assert tickets["category"].isin(valid_categories).all(), \
    "Invalid ticket categories found"

print("PASS: Categories, priorities and statuses are valid")


# --------------------------------------------------
# 8. SLA TARGET VALIDATION
# --------------------------------------------------

print("\n7. SLA TARGET CHECK")

expected_sla = {
    "Critical": 4,
    "High": 8,
    "Medium": 24,
    "Low": 48
}

expected_values = tickets["priority"].map(expected_sla)

assert (
    tickets["sla_target_hours"] == expected_values
).all(), "Incorrect SLA targets found"

print("PASS: SLA targets match ticket priorities")


# --------------------------------------------------
# 9. INDEPENDENT SLA CALCULATION VALIDATION
# --------------------------------------------------

print("\n9. INDEPENDENT SLA CALCULATION CHECK")

# Recalculate actual resolution time independently
resolved_mask = tickets["status"].isin(["Resolved", "Closed"])

expected_resolution_hours = (
    tickets.loc[resolved_mask, "resolution_date"]
    - tickets.loc[resolved_mask, "created_at"]
).dt.total_seconds() / 3600

actual_resolution_hours = pd.to_numeric(
    tickets.loc[resolved_mask, "resolution_time_hours"]
)

assert (
    (actual_resolution_hours - expected_resolution_hours).abs() <= 0.01
).all(), "Incorrect resolution time calculations"


# Independently recalculate every SLA status
def calculate_expected_sla(row):

    if row["status"] in ["Resolved", "Closed"]:
        elapsed_hours = (
            row["resolution_date"] - row["created_at"]
        ).total_seconds() / 3600

        return (
            "Met"
            if elapsed_hours <= row["sla_target_hours"]
            else "Breached"
        )

    elapsed_hours = (
        CURRENT_DATE - row["created_at"]
    ).total_seconds() / 3600

    return (
        "On Track"
        if elapsed_hours <= row["sla_target_hours"]
        else "Overdue"
    )


expected_statuses = tickets.apply(
    calculate_expected_sla, axis=1
)

assert (
    expected_statuses.tolist() == tickets["sla_status"].tolist()
), "SLA status calculations do not match expected results"

print("PASS: Resolution times are mathematically correct")
print("PASS: All SLA statuses match independent calculations")

# --------------------------------------------------
# 8. SLA STATUS VALIDATION
# --------------------------------------------------

print("\n8. SLA STATUS CHECK")

valid_sla_statuses = [
    "Met",
    "Breached",
    "On Track",
    "Overdue"
]

assert tickets["sla_status"].isin(valid_sla_statuses).all(), \
    "Invalid SLA status found"

# Resolved tickets must have resolution time
assert tickets.loc[
    tickets["status"].isin(["Resolved", "Closed"]),
    "resolution_time_hours"
].notna().all(), "Resolved tickets missing resolution time"

# Unresolved tickets must not have resolution time
assert tickets.loc[
    tickets["status"].isin(["Open", "In Progress"]),
    "resolution_time_hours"
].isna().all(), "Unresolved tickets have resolution time"

# Resolved tickets must have a completed SLA outcome
assert tickets.loc[
    tickets["status"].isin(["Resolved", "Closed"]),
    "sla_status"
].isin(["Met", "Breached"]).all()

# Unresolved tickets must have a pending SLA outcome
assert tickets.loc[
    tickets["status"].isin(["Open", "In Progress"]),
    "sla_status"
].isin(["On Track", "Overdue"]).all()

print("PASS: SLA statuses and resolution times are valid")

# --------------------------------------------------
# 9. FINAL SUMMARY
# --------------------------------------------------

print("\n" + "=" * 45)
print("DATA VALIDATION COMPLETED SUCCESSFULLY")
print("=" * 45)

print(f"Customers validated: {len(customers)}")
print(f"Tickets validated: {len(tickets)}")

print("\nAll validation checks passed!")
