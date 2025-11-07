-- Create database
CREATE DATABASE shopdb;
USE shopdb;

-- Users table
CREATE TABLE Users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50),
    email VARCHAR(50),
    created_at DATE
);

-- Products table
CREATE TABLE Products (
    product_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50),
    brand VARCHAR(50),
    price DECIMAL(10,2),
    stock INT
);

-- Orders table
CREATE TABLE Orders (
    order_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    order_date DATE,
    total_amount DECIMAL(10,2),
    FOREIGN KEY (user_id) REFERENCES Users(user_id)
);

-- Payments table
CREATE TABLE Payments (
    payment_id INT PRIMARY KEY AUTO_INCREMENT,
    order_id INT,
    payment_date DATE,
    payment_method VARCHAR(20),
    amount DECIMAL(10,2),
    FOREIGN KEY (order_id) REFERENCES Orders(order_id)
);

-- Users
INSERT INTO Users (name, email, created_at) VALUES
('Alice', 'alice@gmail.com', '2025-01-01'),
('Bob', 'bob@gmail.com', '2025-02-10'),
('Charlie', 'charlie@gmail.com', '2025-03-15');

-- Products
INSERT INTO Products (name, brand, price, stock) VALUES
('Wireless Headphones', 'Sony', 2500, 10),
('Smartphone', 'Samsung', 15000, 5),
('Laptop', 'Dell', 55000, 3);

-- Orders
INSERT INTO Orders (user_id, order_date, total_amount) VALUES
(1, '2025-05-01', 2500),
(2, '2025-06-10', 15000),
(3, '2025-07-15', 55000);

-- Payments
INSERT INTO Payments (order_id, payment_date, payment_method, amount) VALUES
(1, '2025-05-01', 'Credit Card', 2500),
(2, '2025-06-10', 'Debit Card', 15000),
(3, '2025-07-15', 'UPI', 55000);


-- Write 10 Complex SQL Queries

-- 1. INNER JOIN: Users and their orders
SELECT u.name, o.order_id, o.total_amount
FROM Users u
INNER JOIN Orders o ON u.user_id = o.user_id;

-- 2. LEFT JOIN: All users and orders
SELECT u.name, o.order_id
FROM Users u
LEFT JOIN Orders o ON u.user_id = o.user_id;

-- 3. RIGHT JOIN: All orders and users
SELECT u.name, o.order_id
FROM Users u
RIGHT JOIN Orders o ON u.user_id = o.user_id;

-- 4. Subquery: Users with orders > 10000
SELECT name FROM Users
WHERE user_id IN (
    SELECT user_id FROM Orders WHERE total_amount > 10000
);

-- 5. Window Function: Rank users by total order amount
SELECT user_id, total_amount,
RANK() OVER (ORDER BY total_amount DESC) AS rank
FROM Orders;

-- 6. Aggregation: Total spent per user
SELECT user_id, SUM(total_amount) AS total_spent
FROM Orders
GROUP BY user_id
HAVING SUM(total_amount) > 2000;

-- 7. CASE WHEN: Categorize products
SELECT name, price,
CASE 
    WHEN price < 10000 THEN 'Budget'
    WHEN price BETWEEN 10000 AND 50000 THEN 'Mid-range'
    ELSE 'Premium'
END AS category
FROM Products;

-- 8. Date function: Orders in 2025
SELECT * FROM Orders
WHERE YEAR(order_date) = 2025;

-- 9. Count orders per user
SELECT user_id, COUNT(order_id) AS order_count
FROM Orders
GROUP BY user_id;

-- 10. Users who bought 'Wireless Headphones'
SELECT u.name
FROM Users u
INNER JOIN Orders o ON u.user_id = o.user_id
WHERE o.order_id IN (
    SELECT order_id FROM Orders o2
    INNER JOIN Payments p ON o2.order_id = p.order_id
    INNER JOIN Products pr ON pr.product_id = 1
    WHERE pr.name = 'Wireless Headphones'
);