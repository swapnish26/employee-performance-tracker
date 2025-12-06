"""
Employee Performance Tracker
Author: Your Name
Description:
A simple CLI-based Employee Performance Tracking system built with Python and SQLite.
It allows you to:
- Add employees
- Record their performance & attendance
- Auto-predict performance rating using a simple rule-based model
- View detailed performance reports for each employee
"""

import sqlite3
from datetime import date

DB_NAME = "employee_performance.db"


# ---------------------- DATABASE SETUP ---------------------- #

def get_connection():
    """Create and return a connection to the SQLite database."""
    conn = sqlite3.connect(DB_NAME)
    return conn


def init_db():
    """Initialize the database and create tables if they do not exist."""
    conn = get_connection()
    cur = conn.cursor()

    # Employees table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS employees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        role TEXT,
        department TEXT,
        join_date TEXT,
        base_salary REAL
    )
    """)

    # Performance table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS performance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id INTEGER,
        review_period TEXT,
        performance_score REAL,
        attendance_pct REAL,
        projects_completed INTEGER,
        manager_rating REAL,
        predicted_rating TEXT,
        FOREIGN KEY (employee_id) REFERENCES employees(id)
    )
    """)

    conn.commit()
    conn.close()


# ---------------------- EMPLOYEE FUNCTIONS ---------------------- #

def add_employee():
    """Add a new employee to the system."""
    print("\n--- Add New Employee ---")
    name = input("Enter employee name: ").strip()
    role = input("Enter role: ").strip()
    dept = input("Enter department: ").strip()
    join_date = input("Enter join date (YYYY-MM-DD), leave blank for today: ").strip()

    if not join_date:
        join_date = date.today().isoformat()

    try:
        base_salary = float(input("Enter base salary: ").strip())
    except ValueError:
        print("Invalid salary. Setting to 0.")
        base_salary = 0.0

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO employees (name, role, department, join_date, base_salary) VALUES (?, ?, ?, ?, ?)",
        (name, role, dept, join_date, base_salary),
    )
    conn.commit()
    conn.close()
    print("✅ Employee added successfully!\n")


def list_employees():
    """List all employees."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name, role, department FROM employees")
    rows = cur.fetchall()
    conn.close()

    if not rows:
        print("\nNo employees found.\n")
        return

    print("\n--- Employees ---")
    print("-" * 40)
    for r in rows:
        print(f"ID: {r[0]} | Name: {r[1]} | Role: {r[2]} | Dept: {r[3]}")
    print()


# ---------------------- PREDICTION LOGIC ---------------------- #

def simple_predict_rating(performance_score, attendance_pct, projects_completed, manager_rating):
    """
    Simple rule-based prediction for employee rating.
    Combines multiple metrics into a final score and maps it to rating labels.
    """
    perf = performance_score if performance_score is not None else 0
    att = attendance_pct if attendance_pct is not None else 0
    proj = projects_completed if projects_completed is not None else 0
    man = manager_rating if manager_rating is not None else 0

    # Normalize projects: assume 0–10 projects typical
    proj_norm = min(proj * 10, 100)

    # Manager rating is 0–5, scale to 0–100
    manager_norm = man * 20

    # Weighted final score out of 100
    final_score = 0.35 * perf + 0.25 * att + 0.20 * proj_norm + 0.20 * manager_norm

    if final_score >= 85:
        return "Outstanding"
    elif final_score >= 70:
        return "Exceeds Expectations"
    elif final_score >= 55:
        return "Meets Expectations"
    else:
        return "Needs Improvement"


# ---------------------- PERFORMANCE FUNCTIONS ---------------------- #

def add_performance_record():
    """Add a performance record for an existing employee."""
    print("\n--- Add Performance Record ---")
    list_employees()

    try:
        emp_id = int(input("Enter employee ID to add performance for: ").strip())
    except ValueError:
        print("❌ Invalid employee ID.\n")
        return

    review_period = input("Enter review period (e.g., 2025-Q1): ").strip()

    try:
        performance_score = float(input("Enter performance score (0-100): ").strip())
    except ValueError:
        performance_score = 0.0

    try:
        attendance_pct = float(input("Enter attendance percentage (0-100): ").strip())
    except ValueError:
        attendance_pct = 0.0

    try:
        projects_completed = int(input("Enter number of projects completed: ").strip())
    except ValueError:
        projects_completed = 0

    try:
        manager_rating = float(input("Enter manager rating (0-5): ").strip())
    except ValueError:
        manager_rating = 0.0

    predicted_rating = simple_predict_rating(
        performance_score,
        attendance_pct,
        projects_completed,
        manager_rating,
    )

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO performance
        (employee_id, review_period, performance_score, attendance_pct, projects_completed, manager_rating, predicted_rating)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (emp_id, review_period, performance_score, attendance_pct, projects_completed, manager_rating, predicted_rating))
    conn.commit()
    conn.close()

    print(f"✅ Performance record added. Predicted Rating: {predicted_rating}\n")


def view_employee_report():
    """View detailed performance report for a specific employee."""
    print("\n--- Employee Performance Report ---")
    list_employees()

    try:
        emp_id = int(input("Enter employee ID to view report: ").strip())
    except ValueError:
        print("❌ Invalid employee ID.\n")
        return

    conn = get_connection()
    cur = conn.cursor()

    # Fetch employee details
    cur.execute("SELECT name, role, department, join_date FROM employees WHERE id = ?", (emp_id,))
    emp = cur.fetchone()

    if not emp:
        print("❌ Employee not found.\n")
        conn.close()
        return

    print(f"\nReport for: {emp[0]}")
    print(f"Role       : {emp[1]}")
    print(f"Department : {emp[2]}")
    print(f"Join Date  : {emp[3]}")
    print("-" * 60)

    # Fetch performance records
    cur.execute("""
        SELECT review_period, performance_score, attendance_pct, projects_completed, manager_rating, predicted_rating
        FROM performance
        WHERE employee_id = ?
        ORDER BY id DESC
    """, (emp_id,))
    rows = cur.fetchall()
    conn.close()

    if not rows:
        print("No performance records found.\n")
        return

    for r in rows:
        print(f"Review Period       : {r[0]}")
        print(f"  Performance Score : {r[1]}")
        print(f"  Attendance %      : {r[2]}")
        print(f"  Projects Completed: {r[3]}")
        print(f"  Manager Rating    : {r[4]}")
        print(f"  Predicted Rating  : {r[5]}")
        print("-" * 40)
    print()


# ---------------------- MAIN MENU ---------------------- #

def main_menu():
    """Main menu loop for the CLI application."""
    init_db()
    while True:
        print("=== Employee Performance Tracker ===")
        print("1. Add Employee")
        print("2. List Employees")
        print("3. Add Performance Record")
        print("4. View Employee Report")
        print("5. Exit")
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_employee()
        elif choice == "2":
            list_employees()
        elif choice == "3":
            add_performance_record()
        elif choice == "4":
            view_employee_report()
        elif choice == "5":
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please try again.\n")


if __name__ == "__main__":
    main_menu()
