Expense Tracker – Flask CRUD App

A simple expense tracking web application built using Flask and MySQL.
The app supports basic CRUD operations to add, view, update, and delete expenses with proper validation and error handling.

Features

Add, edit, delete, and view expenses
Input validation for all fields
Uses parameterized queries to prevent SQL injection
Flash messages for user feedback
Clean and easy-to-understand code structure

Tech Stack

Backend: Python, Flask
Database: MySQL
Frontend: HTML (Jinja templates)

Project Structure

Expence_Tracker/
├── app.py
├── requirements.txt
├── init_db.sql
├── .env
├── .gitignore
├── README.md
└── templates/
    ├── index.html
    ├── add.html
    └── edit.html

Database

Database: expense_tracker
Table: expenses
Fields: id, title, amount, category, created_at

Setup Instructions

1. Install dependencies

pip install -r requirements.txt

2. Create .env file in the root directory with the following content:

DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=expense_tracker
SECRET_KEY=your_secret_key

3. Create database and table

mysql -u root -p < init_db.sql

4. Run the application

python app.py

5. Open in browser

http://localhost:5000

Routes

/ – View all expenses
/add – Add new expense
/edit/<id> – Edit expense
/delete/<id> – Delete expense

Notes

Server-side validation is implemented
All database connections are properly handled
Environment variables are used for sensitive data

Delete operations use POST requests for safety

Future Improvements

User authentication

Expense filters and reports

Better UI styling

Charts and analytics

Author

Sanchay Sood
January 2026