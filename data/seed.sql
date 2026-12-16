-- 1. Create the Employees table
CREATE TABLE employees (
    emp_id VARCHAR(10) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    department VARCHAR(50) NOT NULL,
    role VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    manager_id VARCHAR(10)
);

-- 2. Create the Leave Balances table
CREATE TABLE leave_balances (
    emp_id VARCHAR(10) PRIMARY KEY REFERENCES employees(emp_id),
    annual_leave_left INT NOT NULL,
    sick_leave_left INT NOT NULL,
    casual_leave_left INT NOT NULL
);

-- 3. Create the IT Assets (Laptops) table
CREATE TABLE it_assets (
    asset_id VARCHAR(20) PRIMARY KEY,
    emp_id VARCHAR(10) REFERENCES employees(emp_id),
    device_model VARCHAR(100) NOT NULL,
    serial_number VARCHAR(50) NOT NULL,
    warranty_expiry DATE NOT NULL
);

-- 4. Create the Helpdesk Tickets table (for the bonus ticket tool later)
CREATE TABLE tickets (
    ticket_id SERIAL PRIMARY KEY,
    emp_id VARCHAR(10) NOT NULL,
    category VARCHAR(20) NOT NULL,
    summary TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'OPEN',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert sample employees (including E102 from the assignment prompt!)
INSERT INTO employees (emp_id, name, department, role, email, phone, manager_id) VALUES
('E101', 'Aarav Sharma', 'Engineering', 'Engineering Manager', 'aarav.sharma@company.com', '+91-9876543210', NULL),
('E102', 'Priya Nair', 'Product', 'Product Analyst', 'priya.nair@company.com', '+91-9123456789', 'E101'),
('E103', 'Rohan Verma', 'IT Support', 'Systems Administrator', 'rohan.verma@company.com', '+91-9988776655', 'E101');

-- Insert leave balances
INSERT INTO leave_balances (emp_id, annual_leave_left, sick_leave_left, casual_leave_left) VALUES
('E101', 18, 10, 5),
('E102', 12, 8, 4),
('E103', 15, 10, 6);

-- Insert assigned laptops
INSERT INTO it_assets (asset_id, emp_id, device_model, serial_number, warranty_expiry) VALUES
('AST-501', 'E101', 'MacBook Pro 16"', 'SN-MBP-9981', '2027-06-30'),
('AST-502', 'E102', 'ThinkPad X1 Carbon', 'SN-TPX-4420', '2026-11-15'),
('AST-503', 'E103', 'MacBook Air M3', 'SN-MBA-7731', '2028-01-20');