CREATE DATABASE IF NOT EXISTS orderflow_dw;
USE orderflow_dw;

-- Staging table
CREATE TABLE IF NOT EXISTS stg_orders (
    order_id VARCHAR(64) NOT NULL,
    customer_id VARCHAR(64) NOT NULL,
    customer_name VARCHAR(120),
    customer_city VARCHAR(80),
    product_id VARCHAR(64) NOT NULL,
    product_name VARCHAR(120),
    category VARCHAR(80),
    quantity INT NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    order_timestamp DATETIME NOT NULL,
    batch_id VARCHAR(64) NOT NULL,
    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Star Schema Dimensions
CREATE TABLE IF NOT EXISTS dim_customer (
    customer_key INT AUTO_INCREMENT PRIMARY KEY,
    customer_id VARCHAR(64) NOT NULL UNIQUE,
    customer_name VARCHAR(120) NOT NULL,
    customer_city VARCHAR(80),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS dim_product (
    product_key INT AUTO_INCREMENT PRIMARY KEY,
    product_id VARCHAR(64) NOT NULL UNIQUE,
    product_name VARCHAR(120) NOT NULL,
    category VARCHAR(80),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS dim_date (
    date_key INT PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    year_num INT NOT NULL,
    month_num INT NOT NULL,
    day_num INT NOT NULL
);

-- Star Schema Fact Table
CREATE TABLE IF NOT EXISTS fact_orders (
    order_id VARCHAR(64) PRIMARY KEY,
    customer_key INT NOT NULL,
    product_key INT NOT NULL,
    date_key INT NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    total_amount DECIMAL(12, 2) NOT NULL,
    batch_id VARCHAR(64) NOT NULL,
    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_key) REFERENCES dim_customer(customer_key),
    FOREIGN KEY (product_key) REFERENCES dim_product(product_key),
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key),
    INDEX idx_fact_date (date_key),
    INDEX idx_fact_customer (customer_key)
);

-- Data Quality Quarantine & Audit Log
CREATE TABLE IF NOT EXISTS quarantine_orders (
    quarantine_id INT AUTO_INCREMENT PRIMARY KEY,
    raw_payload JSON NOT NULL,
    order_id VARCHAR(64),
    failure_reason VARCHAR(255) NOT NULL,
    batch_id VARCHAR(64) NOT NULL,
    quarantined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS dq_audit_log (
    audit_id INT AUTO_INCREMENT PRIMARY KEY,
    batch_id VARCHAR(64) NOT NULL,
    source_count INT NOT NULL,
    valid_count INT NOT NULL,
    quarantined_count INT NOT NULL,
    loaded_count INT NOT NULL,
    reconciliation_status VARCHAR(32) NOT NULL,
    executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
