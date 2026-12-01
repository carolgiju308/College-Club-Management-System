# College Club Management System

A Python Tkinter application for tracking college events, sponsors, expenses and event budgets using MySQL.

## Requirements

- Python 3
- MySQL Server
- MySQL Connector/Python: `pip install mysql-connector-python`
- A MySQL database named `Club_budget` with the `Events`, `Sponsors` and `Expenses` tables.

The application expects the database tables to be created before it is started.

## Database configuration

The application reads its connection settings from environment variables. Do not put database passwords in source code.

PowerShell (Windows):

```powershell
$env:CLUB_DB_HOST = "localhost"
$env:CLUB_DB_USER = "root"
$env:CLUB_DB_NAME = "Club_budget"
$env:CLUB_DB_PASSWORD = "YOUR_NEW_MYSQL_PASSWORD"
python "Club Budget.py"
```

Use the new password after rotating any password that was previously committed to a public repository.

## Run

```bash
pip install mysql-connector-python
python "Club Budget.py"
``

## Features

- Add and view events
- Add sponsors and contributions
- Record event expenses
- View budget summaries and expense totals by category
- Delete an event and its related sponsor and expense records in one transaction

This is a student project. Review the database schema, validation and access controls before using it with real financial records.
