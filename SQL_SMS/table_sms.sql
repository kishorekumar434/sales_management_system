
-- Creating table for the branches
CREATE TABLE branches(
branch_id INT PRIMARY KEY AUTO_INCREMENT,
branch_name VARCHAR(100),
branch_admin_name VARCHAR(100));

-- Creating table for the customer sales
CREATE TABLE customer_sales(
sales_id INT PRIMARY KEY AUTO_INCREMENT,
branch_id INT, FOREIGN KEY(branch_id) REFERENCES branches(branch_id),
sale_date Date,
customer_name VARCHAR(100),
mobile_number VARCHAR(15),
product_name VARCHAR(30),
gross_sales DECIMAL(12,2),
received_amount DECIMAL(12,2),
pending_amount DECIMAL(12,2) GENERATED ALWAYS AS (gross_sales - received_amount) STORED,
status ENUM('Open','Close'));

-- Creating table for the users
CREATE TABLE users(
user_id INT PRIMARY KEY AUTO_INCREMENT,
username VARCHAR(100),
password VARCHAR(255),
branch_id INT, FOREIGN KEY(branch_id) REFERENCES branches(branch_id),
role ENUM('Super Admin', 'Admin'),
email VARCHAR(255) UNIQUE);

-- Create table for payment splits
CREATE TABLE payment_splits(
payment_id INT PRIMARY KEY AUTO_INCREMENT,
sales_id INT, FOREIGN KEY(sales_id) REFERENCES customer_sales(sales_id),
payment_date DATE,
amount_paid DECIMAL(12,2),
payment_method VARCHAR(50));

