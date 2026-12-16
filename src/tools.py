import os
import psycopg2
from dotenv import load_dotenv
from langchain_core.tools import tool
from src.rag import search_policies

load_dotenv()

# Uses your port 5433 configuration from .env
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://admin:secretpassword@127.0.0.1:5433/helpdesk_db"
)


@tool
def search_hr_it_policies(query: str) -> str:
    """Search company HR and IT policy documents (leave rules, remote work, reimbursements, VPN, passwords, devices).
    Always use this tool when asked about company policies or procedures.
    """
    return search_policies(query)


@tool
def create_ticket(emp_id: str, category: str, summary: str) -> str:
    """Create a new HR or IT support ticket in the helpdesk database.

    Args:
        emp_id: Employee ID raising the ticket (e.g., 'E102'). Use 'UNKNOWN' if not provided.
        category: Either 'HR' or 'IT'.
        summary: Clear 1-sentence description of the issue or request.
    """
    clean_category = category.strip().upper()
    if clean_category not in ("HR", "IT"):
        clean_category = "IT"

    conn = psycopg2.connect(DATABASE_URL)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO tickets (emp_id, category, summary, status)
                VALUES (%s, %s, %s, 'OPEN')
                RETURNING ticket_id;
                """,
                (emp_id.strip().upper(), clean_category, summary.strip())
            )
            ticket_id = cur.fetchone()[0]
            conn.commit()
            return f"Support ticket created successfully! Ticket ID: TKT-{ticket_id:04d} | Category: {clean_category} | Status: OPEN"
    finally:
        conn.close()