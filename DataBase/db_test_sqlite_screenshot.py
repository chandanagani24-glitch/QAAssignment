import sqlite3
from pathlib import Path
import sys
from datetime import datetime
import pyautogui
import time
import os

# === SETUP LOG FILE ===
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
log_filename = f"db_test_log_{timestamp}.txt"
log_file = open(log_filename, "w")
sys.stdout = log_file  # Redirect console prints to log file

# === DATABASE SETUP ===
db_path = Path("shopdb.sqlite")
if db_path.exists():
    os.remove(db_path)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.executescript("""
DROP TABLE IF EXISTS Users;
DROP TABLE IF EXISTS Products;
DROP TABLE IF EXISTS Orders;
DROP TABLE IF EXISTS Payments;

CREATE TABLE Users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT,
    city TEXT
);

CREATE TABLE Products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    category TEXT,
    price REAL
);

CREATE TABLE Orders (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    product_id INTEGER,
    order_date TEXT,
    quantity INTEGER,
    FOREIGN KEY (user_id) REFERENCES Users(user_id),
    FOREIGN KEY (product_id) REFERENCES Products(product_id)
);

CREATE TABLE Payments (
    payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER,
    payment_date TEXT,
    amount REAL,
    status TEXT,
    FOREIGN KEY (order_id) REFERENCES Orders(order_id)
);
""")

cursor.executescript("""
INSERT INTO Users (name, email, city) VALUES
('Alice', 'alice@mail.com', 'Bangalore'),
('Bob', 'bob@mail.com', 'Chennai'),
('Charlie', 'charlie@mail.com', 'Hyderabad');

INSERT INTO Products (name, category, price) VALUES
('Laptop', 'Electronics', 75000),
('Phone', 'Electronics', 30000),
('Chair', 'Furniture', 5000);

INSERT INTO Orders (user_id, product_id, order_date, quantity) VALUES
(1, 1, '2025-11-01', 1),
(2, 2, '2025-11-02', 2),
(3, 3, '2025-11-03', 4);

INSERT INTO Payments (order_id, payment_date, amount, status) VALUES
(1, '2025-11-01', 75000, 'Paid'),
(2, '2025-11-02', 60000, 'Pending'),
(3, '2025-11-03', 20000, 'Paid');
""")

conn.commit()

# === FUNCTION DEFINITIONS ===
def run_query(title, query, expected_count=None):
    print(f"\n--- {title} ---")
    cursor.execute(query)
    rows = cursor.fetchall()
    for row in rows:
        print(row)
    if expected_count is not None:
        assert len(rows) == expected_count, f"Validation failed: expected {expected_count}, got {len(rows)}"
    return rows

def capture_screenshot(title):
    sys.stdout.flush()
    time.sleep(1)
    filename = f"screenshot_{title.replace(' ', '_')}_{datetime.now().strftime('%H%M%S')}.png"
    pyautogui.screenshot(filename)
    print(f"Screenshot saved: {filename}")

# === QUERIES ===
queries = [
    ("Total Users", "SELECT * FROM Users;", 3),
    ("Total Products", "SELECT * FROM Products;", 3),
    ("User Orders (INNER JOIN)", 
     "SELECT U.name, O.order_id, P.amount FROM Users U JOIN Orders O ON U.user_id=O.user_id JOIN Payments P ON O.order_id=P.order_id;", 3),
    ("All Users with Orders (LEFT JOIN)", 
     "SELECT U.name, O.order_id FROM Users U LEFT JOIN Orders O ON U.user_id=O.user_id;", 3),
    ("High Spending Users (Subquery)", 
     "SELECT name FROM Users WHERE user_id IN (SELECT O.user_id FROM Orders O JOIN Payments P ON O.order_id=P.order_id GROUP BY O.user_id HAVING SUM(P.amount) > 50000);", 2),
    ("Total Spent per User (Aggregation)", 
     "SELECT U.name, SUM(P.amount) as total_spent FROM Users U JOIN Orders O ON U.user_id=O.user_id JOIN Payments P ON O.order_id=P.order_id GROUP BY U.name;", 3),
    ("Payment Status Category (CASE WHEN)", 
     "SELECT payment_id, status, CASE WHEN status='Paid' THEN 'Completed' ELSE 'Pending' END AS category FROM Payments;", 3),
    ("Orders in November 2025 (Date Function)", 
     "SELECT * FROM Orders WHERE strftime('%Y-%m', order_date)='2025-11';", 3),
    ("Rank by Payment Amount (Window Function)", 
     "SELECT U.name, SUM(P.amount) as total, RANK() OVER (ORDER BY SUM(P.amount) DESC) as rank FROM Users U JOIN Orders O ON U.user_id=O.user_id JOIN Payments P ON O.order_id=P.order_id GROUP BY U.name;", 3),
    ("Users Who Bought Laptop", 
     "SELECT U.name FROM Users U JOIN Orders O ON U.user_id=O.user_id JOIN Products P ON O.product_id=P.product_id WHERE P.name='Laptop';", 1)
]

# === EXECUTE ===
for title, query, expected in queries:
    run_query(title, query, expected)
    capture_screenshot(title)

cursor.close()
conn.close()

print("\nAll 10 queries executed, validated, and screenshots captured ✅")

# === CLOSE LOG FILE ===
sys.stdout = sys.__stdout__
log_file.close()
print(f"Results saved to {log_filename}")
