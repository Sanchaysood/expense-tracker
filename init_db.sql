CREATE DATABASE IF NOT EXISTS expense_tracker;

USE expense_tracker;

CREATE TABLE IF NOT EXISTS expenses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    category VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO expenses (title, amount, category) VALUES
    ('Grocery Shopping', 1250.50, 'Food'),
    ('Petrol', 450.00, 'Transport'),
    ('Netflix Subscription', 199.00, 'Entertainment'),
    ('Electric Bill', 897.50, 'Utilities'),
    ('Restaurant Dinner', 673.00, 'Food');

SELECT 'Database and table created successfully!' AS message;
