
-- DRESSUP OUTFIT RENTAL SYSTEM
-- Database creation

CREATE DATABASE IF NOT EXISTS dress;

USE dress;

-- 1. USERS TABLE

CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    phone VARCHAR(15)
);

-- 2. OUTFITS TABLE

CREATE TABLE IF NOT EXISTS outfits (
    outfit_id INT AUTO_INCREMENT PRIMARY KEY,
    outfit_name VARCHAR(100) NOT NULL,
    category VARCHAR(50),
    size VARCHAR(20),
    price_per_day DECIMAL(10,2),
    availability VARCHAR(20) DEFAULT 'Available'
);

-- 3. RENTALS TABLE

CREATE TABLE IF NOT EXISTS rentals (
    rental_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    outfit_id INT,
    rental_date DATE,
    return_date DATE,
    total_amount DECIMAL(10,2),
    status VARCHAR(30) DEFAULT 'Booked',

    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (outfit_id) REFERENCES outfits(outfit_id)
);

-- 4. PAYMENTS TABLE

CREATE TABLE IF NOT EXISTS payments (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    rental_id INT,
    amount DECIMAL(10,2),
    payment_method VARCHAR(50),
    payment_status VARCHAR(30) DEFAULT 'Pending',
    payment_date DATE,

    FOREIGN KEY (rental_id) REFERENCES rentals(rental_id)
);

-- INSERT OUTFIT DETAILS

INSERT INTO outfits
(outfit_name, category, size, price_per_day, availability)
VALUES
('Traditional Saree', 'Traditional', 'Free Size', 500, 'Available'),
('Party Wear Gown', 'Party Wear', 'M', 700, 'Available'),
('Designer Lehenga', 'Wedding', 'L', 900, 'Available'),
('Casual Dress', 'Casual', 'M', 400, 'Available'),
('Wedding Outfit', 'Wedding', 'Free Size', 1000, 'Available'),
('Designer Dress', 'Party Wear', 'S', 800, 'Available');

-- CHECK DATABASE TABLES

SHOW TABLES;

-- CHECK TABLE STRUCTURES

DESCRIBE users;
DESCRIBE outfits;
DESCRIBE rentals;
DESCRIBE payments;

-- DISPLAY OUTFIT DETAILS

SELECT * FROM outfits;
