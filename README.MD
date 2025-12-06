# Employee Performance Tracker

A simple **CLI-based Employee Performance Tracking System** built with **Python** and **SQLite**.

This project allows HR/Team leads to:
- Add employees
- Track their performance, attendance, and project completion
- Automatically predict a performance rating using a rule-based model
- View detailed performance reports for each employee

---

##  Features

- Add employee details (name, role, department, join date, base salary)
- Record performance metrics:
  - Performance score (0–100)
  - Attendance percentage (0–100)
  - Number of projects completed
  - Manager rating (0–5)
- Simple rule-based **performance prediction**:
  - Outstanding  
  - Exceeds Expectations  
  - Meets Expectations  
  - Needs Improvement  
- View detailed performance history for a selected employee
- Data stored in a local **SQLite** database (`employee_performance.db`)

---

##  Tech Stack

- **Language:** Python 3
- **Database:** SQLite (using Python's built-in `sqlite3` module)
- **Interface:** Command Line (CLI)

No external dependencies are required.

---

##  Setup & Run

###  Clone the Repository

```bash
git clone https://github.com/swapnish26/employee-performance-tracker.git
cd employee-performance-tracker

