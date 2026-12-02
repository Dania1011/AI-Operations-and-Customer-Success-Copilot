
import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd


# ============================================================
# 1. CONFIGURATION
# ============================================================

random.seed(42)

BASE_DIR = Path(__file__).resolve().parent

CUSTOMERS_FILE = BASE_DIR / "customers.csv"
TICKETS_FILE = BASE_DIR / "tickets.csv"

CURRENT_DATE = datetime(2026, 11, 25, 23, 59)

NUM_CUSTOMERS = 30
NUM_TICKETS = 150

SLA_HOURS = {
    "Critical": 4,
    "High": 8,
    "Medium": 24,
    "Low": 48
}


# ============================================================
# 2. SYNTHETIC CUSTOMER DATA
# ============================================================

COMPANY_NAMES = [
    "AeroLink Solutions",
    "BlueWave Technologies",
    "CloudBridge Systems",
    "DataSphere Global",
    "Elevate Digital",
    "FinEdge Solutions",
    "GreenPath Analytics",
    "Horizon Tech",
    "Innova Systems",
    "JetStream Technologies",
    "KeyStone Analytics",
    "LumenWorks",
    "MetroCore Solutions",
    "NexaCloud",
    "Orbit Technologies",
    "PrimeLogic Systems",
    "QuantumEdge",
    "RapidScale Technologies",
    "Skyline Digital",
    "TerraNova Systems",
    "Unified Data Solutions",
    "Vertex Innovations",
    "WaveFront Technologies",
    "Xenon Systems",
    "YellowStone Digital",
    "Zenith Analytics",
    "AlphaCore Technologies",
    "BrightPath Systems",
    "CrestPoint Solutions",
    "DeltaBridge Technologies"
]

INDUSTRIES = [
    "Technology",
    "Finance",
    "Healthcare",
    "Retail",
    "Airlines",
    "Manufacturing",
    "Telecommunications"
]

SUBSCRIPTION_PLANS = [
    "Basic",
    "Professional",
    "Enterprise"
]

REGIONS = [
    "North America",
    "Europe",
    "Asia Pacific",
    "Middle East"
]

ACCOUNT_STATUSES = [
    "Active",
    "Active",
    "Active",
    "Inactive"
]


def generate_customers():
    """
    Generate fictional customer records.
    """

    customers = []

    for i in range(NUM_CUSTOMERS):

        customer_id = f"CUST-{1001 + i}"

        company_name = COMPANY_NAMES[i]

        industry = random.choice(INDUSTRIES)

        subscription_plan = random.choice(
            SUBSCRIPTION_PLANS
        )

        region = random.choice(REGIONS)

        account_status = random.choice(
            ACCOUNT_STATUSES
        )

        customer_since = (
            CURRENT_DATE
            - timedelta(days=random.randint(180, 1500))
        )

        customers.append({
            "customer_id": customer_id,
            "company_name": company_name,
            "industry": industry,
            "subscription_plan": subscription_plan,
            "region": region,
            "account_status": account_status,
            "customer_since": customer_since.strftime(
                "%Y-%m-%d"
            )
        })

    customers_df = pd.DataFrame(customers)

    customers_df.to_csv(
        CUSTOMERS_FILE,
        index=False
    )

    return customers_df


# ============================================================
# 3. TICKET DATA DEFINITIONS
# ============================================================

TICKET_TEMPLATES = {
    "Account Access": [
        (
            "Unable to reset password",
            "Customer is unable to reset their account password."
        ),
        (
            "Account login failure",
            "Customer reports repeated login failures."
        ),
        (
            "Multi-factor authentication issue",
            "Customer cannot complete multi-factor authentication."
        ),
        (
            "Account locked unexpectedly",
            "Customer account appears to be locked."
        )
    ],

    "Billing": [
        (
            "Incorrect invoice amount",
            "Customer reports an incorrect amount on their invoice."
        ),
        (
            "Payment status not updated",
            "Customer payment was completed but the status remains pending."
        ),
        (
            "Duplicate billing transaction",
            "Customer reports being charged more than once."
        ),
        (
            "Subscription renewal issue",
            "Customer is experiencing an issue with subscription renewal."
        )
    ],

    "Technical Support": [
        (
            "Application loading slowly",
            "Customer reports slow application loading times."
        ),
        (
            "Unexpected application error",
            "Customer encounters an unexpected application error."
        ),
        (
            "System connection failure",
            "Customer cannot establish a connection to the system."
        ),
        (
            "Application unavailable",
            "Customer reports that the application is unavailable."
        )
    ],

    "Data Management": [
        (
            "Data import unsuccessful",
            "Customer reports that a data import operation failed."
        ),
        (
            "Data synchronization delay",
            "Customer reports delays in data synchronization."
        ),
        (
            "Missing records in dashboard",
            "Customer reports missing records in the dashboard."
        ),
        (
            "Data export failure",
            "Customer cannot export the requested data."
        )
    ],

    "Reporting": [
        (
            "Report generation delay",
            "Customer reports that reports are taking too long to generate."
        ),
        (
            "Incorrect report values",
            "Customer reports discrepancies in generated report values."
        ),
        (
            "Dashboard not updating",
            "Customer dashboard does not display the latest information."
        ),
        (
            "Request for export functionality",
            "Customer requests an additional report export option."
        )
    ]
}


CATEGORIES = list(TICKET_TEMPLATES.keys())

PRIORITIES = [
    "Critical",
    "High",
    "Medium",
    "Low"
]

STATUSES = [
    "Open",
    "In Progress",
    "Resolved",
    "Closed"
]

STATUS_WEIGHTS = [
    25,
    25,
    35,
    15
]

CHANNELS = [
    "Email",
    "Phone",
    "Live Chat",
    "Web Portal"
]

ASSIGNED_TEAMS = [
    "Technical Support",
    "Customer Success",
    "Billing Operations",
    "Data Operations",
    "Product Support"
]


# ============================================================
# 4. GENERATE REALISTIC TICKET CREATION DATES
# ============================================================

def generate_created_at(status, priority):
    """
    Generate ticket creation dates.

    Unresolved tickets receive a mixture of ages so that
    some are within their SLA target and others are overdue.

    Resolved and closed tickets can have older creation dates.
    """

    if status in ["Open", "In Progress"]:

        sla_target = SLA_HOURS[priority]

        age_hours = random.choices(
            population=[
                random.uniform(
                    0.25,
                    sla_target * 0.5
                ),
                random.uniform(
                    sla_target * 0.5,
                    sla_target * 0.9
                ),
                random.uniform(
                    sla_target * 0.9,
                    sla_target * 1.1
                ),
                random.uniform(
                    sla_target * 1.1,
                    sla_target * 3
                ),
                random.uniform(
                    sla_target * 3,
                    sla_target * 8
                )
            ],
            weights=[
                30,
                25,
                15,
                20,
                10
            ],
            k=1
        )[0]

        created_at = CURRENT_DATE - timedelta(
            hours=age_hours
        )

    else:

        created_at = CURRENT_DATE - timedelta(
            days=random.randint(5, 300),
            hours=random.randint(0, 23)
        )

    return created_at


# ============================================================
# 5. GENERATE TICKET RECORDS
# ============================================================

def generate_tickets(customers_df):
    """
    Generate fictional support ticket records.

    Each ticket is linked to an existing customer.
    SLA status is calculated using actual elapsed time.
    """

    tickets = []

    customer_ids = customers_df[
        "customer_id"
    ].tolist()

    for i in range(NUM_TICKETS):

        ticket_id = f"TKT-{1001 + i}"

        customer_id = random.choice(
            customer_ids
        )

        category = random.choice(
            CATEGORIES
        )

        priority = random.choices(
            population=PRIORITIES,
            weights=[10, 25, 40, 25],
            k=1
        )[0]

        status = random.choices(
            population=STATUSES,
            weights=STATUS_WEIGHTS,
            k=1
        )[0]

        subject, description = random.choice(
            TICKET_TEMPLATES[category]
        )

        channel = random.choice(CHANNELS)

        assigned_team = random.choice(
            ASSIGNED_TEAMS
        )

        sla_target_hours = SLA_HOURS[priority]

        # Generate ticket creation date.
        created_at = generate_created_at(
            status,
            priority
        )

        resolution_date = None
        resolution_time_hours = None

        # ----------------------------------------------------
        # RESOLVED AND CLOSED TICKETS
        # ----------------------------------------------------

        if status in ["Resolved", "Closed"]:

            resolution_hours = random.uniform(
                1,
                120
            )

            resolution_datetime = (
                created_at
                + timedelta(hours=resolution_hours)
            )

            # Prevent resolution dates from exceeding
            # the configured current date.
            if resolution_datetime > CURRENT_DATE:

                resolution_datetime = CURRENT_DATE

            resolution_date = resolution_datetime

            # Calculate actual resolution time.
            resolution_time_hours = round(
                (
                    resolution_datetime - created_at
                ).total_seconds() / 3600,
                2
            )

            # Determine whether the ticket met its SLA.
            if resolution_time_hours <= sla_target_hours:

                sla_status = "Met"

            else:

                sla_status = "Breached"

        # ----------------------------------------------------
        # OPEN AND IN-PROGRESS TICKETS
        # ----------------------------------------------------

        else:

            elapsed_hours = (
                CURRENT_DATE - created_at
            ).total_seconds() / 3600

            if elapsed_hours <= sla_target_hours:

                sla_status = "On Track"

            else:

                sla_status = "Overdue"

        # ----------------------------------------------------
        # ADD TICKET RECORD
        # ----------------------------------------------------

        tickets.append({

            "ticket_id": ticket_id,

            "customer_id": customer_id,

            "subject": subject,

            "description": description,

            "category": category,

            "priority": priority,

            "status": status,

            "channel": channel,

            "assigned_team": assigned_team,

            "created_at": created_at.strftime(
                "%Y-%m-%d %H:%M:%S"
            ),

            "resolution_date": (
                resolution_date.strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
                if resolution_date is not None
                else None
            ),

            "sla_target_hours": sla_target_hours,

            "resolution_time_hours": resolution_time_hours,

            "sla_status": sla_status

        })

    tickets_df = pd.DataFrame(tickets)

    tickets_df.to_csv(
        TICKETS_FILE,
        index=False
    )

    return tickets_df


# ============================================================
# 6. GENERATE DATASET SUMMARY
# ============================================================

def display_summary(customers_df, tickets_df):

    print("\nDATA GENERATION COMPLETED")
    print("--------------------------------")

    print(
        f"Customers generated: {len(customers_df)}"
    )

    print(
        f"Tickets generated: {len(tickets_df)}"
    )

    print("\nCUSTOMER DATASET")
    print("--------------------------------")

    print(
        customers_df.head()
    )

    print("\nTICKET DATASET")
    print("--------------------------------")

    print(
        tickets_df.head()
    )

    print("\nTICKET STATUS DISTRIBUTION")
    print("--------------------------------")

    print(
        tickets_df["status"].value_counts()
    )

    print("\nPRIORITY DISTRIBUTION")
    print("--------------------------------")

    print(
        tickets_df["priority"].value_counts()
    )

    print("\nSLA STATUS DISTRIBUTION")
    print("--------------------------------")

    print(
        tickets_df["sla_status"].value_counts()
    )

    print("\nUNRESOLVED TICKET SLA SUMMARY")
    print("--------------------------------")

    unresolved_tickets = tickets_df[
        tickets_df["status"].isin(
            ["Open", "In Progress"]
        )
    ]

    print(
        unresolved_tickets["sla_status"].value_counts()
    )

    print("\nOUTPUT FILES")
    print("--------------------------------")

    print(f"Customers: {CUSTOMERS_FILE}")

    print(f"Tickets: {TICKETS_FILE}")


# ============================================================
# 7. MAIN EXECUTION
# ============================================================

def main():

    print(
        "Generating synthetic customer and ticket data...\n"
    )

    customers_df = generate_customers()

    tickets_df = generate_tickets(
        customers_df
    )

    display_summary(
        customers_df,
        tickets_df
    )


if __name__ == "__main__":

    main()
