import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

# 1. Load variables from your .env file
load_dotenv()

# 2. Initialize the MCP Server with a clear name
mcp = FastMCP("HR-IT-Helpdesk-Database")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://admin:secretpassword@127.0.0.1:5433/helpdesk_db"
)


def get_db_connection():
    """Helper function to open a connection to PostgreSQL."""
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)


# 3. Define MCP Tool #1: Check Leave Balance
@mcp.tool()
def get_employee_leave_balance(emp_id: str) -> str:
    """Look up how many annual, sick, and casual leave days an employee has left.

    Args:
        emp_id: The employee ID, such as 'E101' or 'E102'.
    """
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT e.emp_id, e.name, e.department,
                       l.annual_leave_left, l.sick_leave_left, l.casual_leave_left
                FROM employees e
                JOIN leave_balances l ON e.emp_id = l.emp_id
                WHERE UPPER(e.emp_id) = UPPER(%s);
                """,
                (emp_id.strip(),)
            )
            row = cur.fetchone()

            if not row:
                return f"No employee found with ID '{emp_id}'."

            return (
                f"Employee: {row['name']} ({row['emp_id']}) - {row['department']} Department\n"
                f"- Annual Leave Remaining: {row['annual_leave_left']} days\n"
                f"- Sick Leave Remaining: {row['sick_leave_left']} days\n"
                f"- Casual Leave Remaining: {row['casual_leave_left']} days"
            )
    finally:
        conn.close()


# 4. Define MCP Tool #2: Look Up Employee Profile
@mcp.tool()
def get_employee_profile(emp_id: str) -> str:
    """Retrieve an employee's role, department, manager, email, and phone number.

    Args:
        emp_id: The employee ID, such as 'E101' or 'E102'.
    """
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM employees WHERE UPPER(emp_id) = UPPER(%s);",
                (emp_id.strip(),)
            )
            row = cur.fetchone()

            if not row:
                return f"No employee found with ID '{emp_id}'."

            return (
                f"ID: {row['emp_id']} | Name: {row['name']}\n"
                f"Role: {row['role']} ({row['department']})\n"
                f"Manager ID: {row['manager_id'] or 'None'}\n"
                f"Email: {row['email']} | Phone: {row['phone']}"
            )
    finally:
        conn.close()


# 5. Define MCP Tool #3: Check Assigned IT Hardware
@mcp.tool()
def get_employee_devices(emp_id: str) -> str:
    """Check which company laptop or IT hardware is assigned to an employee.

    Args:
        emp_id: The employee ID, such as 'E101' or 'E102'.
    """
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM it_assets WHERE UPPER(emp_id) = UPPER(%s);",
                (emp_id.strip(),)
            )
            rows = cur.fetchall()

            if not rows:
                return f"No IT devices registered under employee ID '{emp_id}'."

            devices = [
                f"- {r['device_model']} (Asset ID: {r['asset_id']}, Serial: {r['serial_number']}, Warranty until: {r['warranty_expiry']})"
                for r in rows
            ]
            return f"Devices assigned to {emp_id.upper()}:\n" + "\n".join(devices)
    finally:
        conn.close()


# 6. Start the MCP server when this file is run directly
if __name__ == "__main__":
    mcp.run()