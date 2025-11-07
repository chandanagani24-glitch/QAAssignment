import sqlite3
from pathlib import Path

# === ARRANGE ===
# Create local DB file
db_path = Path("shopdb.sqlite")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Create schema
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

# Insert sample data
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

# === ACT ===
# Run test query
cursor.execute("SELECT COUNT(*) FROM Users;")
user_count = cursor.fetchone()[0]

# === ASSERT ===
print(f"Connected to SQLite successfully. Users count = {user_count}")

# Example complex query
print("\nTop-spending users:")
query = """
SELECT U.name, SUM(P.amount) AS total_spent
FROM Users U
JOIN Orders O ON U.user_id = O.user_id
JOIN Payments P ON O.order_id = P.order_id
GROUP BY U.name
ORDER BY total_spent DESC;
"""
for row in cursor.execute(query):
    print(row)

conn.commit()
cursor.close()
conn.close()