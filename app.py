from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from mysql.connector import Error
from decimal import Decimal, InvalidOperation
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'default-secret-key')

DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'expense_tracker'),
    'port': int(os.getenv('DB_PORT', '3306'))
}

def get_db_connection():
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        if connection.is_connected():
            return connection
    except Error as e:
        print(f"Database connection error: {e}")
        return None

def close_db_connection(connection, cursor=None):
    if cursor:
        cursor.close()
    if connection and connection.is_connected():
        connection.close()

def validate_expense_input(title, amount, category):
    if not title or not title.strip():
        return False, "Title cannot be empty"
    
    if not category or not category.strip():
        return False, "Category cannot be empty"
    
    if not amount or not str(amount).strip():
        return False, "Amount cannot be empty"
    
    try:
        amount_decimal = Decimal(str(amount))
        if amount_decimal <= 0:
            return False, "Amount must be greater than zero"
        if amount_decimal > 99999999.99:
            return False, "Amount is too large"
    except (InvalidOperation, ValueError):
        return False, "Amount must be a valid number"
    
    if len(title.strip()) > 255:
        return False, "Title is too long"
    
    if len(category.strip()) > 100:
        return False, "Category is too long"
    
    return True, None

@app.route('/')
def index():
    connection = get_db_connection()
    
    if not connection:
        flash('Database connection error. Please try again later.', 'error')
        return render_template('index.html', expenses=[])
    
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT id, title, amount, category FROM expenses ORDER BY id DESC")
        expenses = cursor.fetchall()
        return render_template('index.html', expenses=expenses)
    
    except Error as e:
        flash(f'Error retrieving expenses: {str(e)}', 'error')
        return render_template('index.html', expenses=[])
    
    finally:
        close_db_connection(connection, cursor)

@app.route('/add', methods=['GET', 'POST'])
def add_expense():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        amount = request.form.get('amount', '').strip()
        category = request.form.get('category', '').strip()
        
        is_valid, error_message = validate_expense_input(title, amount, category)
        if not is_valid:
            flash(error_message, 'error')
            return render_template('add.html', title=title, amount=amount, category=category)
        
        connection = get_db_connection()
        
        if not connection:
            flash('Database connection error. Please try again later.', 'error')
            return render_template('add.html', title=title, amount=amount, category=category)
        
        try:
            cursor = connection.cursor()
            query = "INSERT INTO expenses (title, amount, category) VALUES (%s, %s, %s)"
            cursor.execute(query, (title, Decimal(amount), category))
            connection.commit()
            
            flash('Expense added successfully!', 'success')
            return redirect(url_for('index'))
        
        except Error as e:
            flash(f'Error adding expense: {str(e)}', 'error')
            return render_template('add.html', title=title, amount=amount, category=category)
        
        finally:
            close_db_connection(connection, cursor)
    
    return render_template('add.html')

@app.route('/edit/<int:expense_id>', methods=['GET', 'POST'])
def edit_expense(expense_id):
    connection = get_db_connection()
    
    if not connection:
        flash('Database connection error. Please try again later.', 'error')
        return redirect(url_for('index'))
    
    try:
        cursor = connection.cursor(dictionary=True)
        
        if request.method == 'POST':
            title = request.form.get('title', '').strip()
            amount = request.form.get('amount', '').strip()
            category = request.form.get('category', '').strip()
            
            is_valid, error_message = validate_expense_input(title, amount, category)
            if not is_valid:
                flash(error_message, 'error')
                cursor.execute("SELECT id, title, amount, category FROM expenses WHERE id = %s", (expense_id,))
                expense = cursor.fetchone()
                return render_template('edit.html', expense=expense)
            
            query = "UPDATE expenses SET title = %s, amount = %s, category = %s WHERE id = %s"
            cursor.execute(query, (title, Decimal(amount), category, expense_id))
            connection.commit()
            
            if cursor.rowcount == 0:
                flash('Expense not found.', 'error')
            else:
                flash('Expense updated successfully!', 'success')
            
            return redirect(url_for('index'))
        
        cursor.execute("SELECT id, title, amount, category FROM expenses WHERE id = %s", (expense_id,))
        expense = cursor.fetchone()
        
        if not expense:
            flash('Expense not found.', 'error')
            return redirect(url_for('index'))
        
        return render_template('edit.html', expense=expense)
    
    except Error as e:
        flash(f'Error processing request: {str(e)}', 'error')
        return redirect(url_for('index'))
    
    finally:
        close_db_connection(connection, cursor)

@app.route('/delete/<int:expense_id>', methods=['POST'])
def delete_expense(expense_id):
    connection = get_db_connection()
    
    if not connection:
        flash('Database connection error. Please try again later.', 'error')
        return redirect(url_for('index'))
    
    try:
        cursor = connection.cursor()
        query = "DELETE FROM expenses WHERE id = %s"
        cursor.execute(query, (expense_id,))
        connection.commit()
        
        if cursor.rowcount == 0:
            flash('Expense not found.', 'error')
        else:
            flash('Expense deleted successfully!', 'success')
    
    except Error as e:
        flash(f'Error deleting expense: {str(e)}', 'error')
    
    finally:
        close_db_connection(connection, cursor)
    
    return redirect(url_for('index'))

@app.errorhandler(404)
def page_not_found(e):
    return render_template('index.html', expenses=[]), 404

@app.errorhandler(500)
def internal_server_error(e):
    flash('An internal error occurred. Please try again later.', 'error')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
