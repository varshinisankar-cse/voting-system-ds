# Voting Management System Using Data Structures

## Project Overview

The Voting Management System is a Python-based application integrated with MySQL that manages an electronic voting process. It demonstrates the practical implementation of fundamental data structures to ensure efficient voter management, vote recording, candidate tracking, and audit logging.

## Key Features

- Voter registration and voter verification
- Prevention of duplicate voting
- Candidate management
- Vote recording and counting
- Real-time candidate leaderboard
- Audit logging of voting activities
- Graphical dashboard for monitoring election statistics
- MySQL database integration for persistent storage

## Data Structures Implemented

| Data Structure | Application |
|---|---|
| Hash Table | Efficient voter lookup and duplicate prevention |
| Linked List | Candidate management |
| Queue | FIFO voter verification |
| Stack | Audit log management and undo operations |
| Max Heap | Candidate leaderboard based on votes |
| JSON Persistence | Saving and loading application state |

## Technologies Used

- Python
- MySQL
- Tkinter
- MySQL Connector/Python
- JSON

## Project Structure

```text
voting_system_ds/
│
├── main.py
├── data_structures.py
├── db_manager.py
├── dashboard.py
├── database.sql
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Execution

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd voting-system-ds
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure MySQL

- Start your MySQL server.
- Execute the `database.sql` file.
- Configure your MySQL username and password using environment variables.

For Windows PowerShell:

```powershell
$env:VOTING_DB_PASSWORD="your_mysql_password"
```

### 4. Run the application

```bash
python main.py
```

To launch the dashboard:

```bash
python dashboard.py
```

## Learning Outcomes

- Understanding and implementing fundamental data structures.
- Applying data structures to a real-world voting scenario.
- Integrating Python applications with MySQL.
- Managing persistent data and database operations.
- Developing a graphical dashboard using Tkinter.

## Note

This project is developed for academic and educational purposes. It is a demonstration of data structures and database integration, not a certified election platform.
