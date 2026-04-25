USE service_agent;

-- Customers
INSERT INTO customers (email, full_name, phone, loyalty_tier) VALUES
('alice@example.com', 'Alice Johnson', '555-0101', 'gold'),
('bob@example.com',   'Bob Martinez',  '555-0102', 'standard'),
('carol@example.com', 'Carol White',   NULL,        'platinum');

-- Products
INSERT INTO products (sku, name, unit_price, stock_quantity, category) VALUES
('ELEC-BT-001',  'Wireless Headphones Pro',   89.99, 150, 'Electronics'),
('ELEC-KB-002',  'Mechanical Keyboard RGB',  129.99,  80, 'Electronics'),
('HOME-LMP-003', 'LED Desk Lamp Adjustable',  34.99, 300, 'Home Office'),
('ELEC-CAM-004', 'Webcam 1080p HD',           59.99, 200, 'Electronics');

-- Orders
INSERT INTO orders (customer_id, order_number, status, total_amount,
                    shipping_address, tracking_number, carrier,
                    estimated_delivery, shipped_at) VALUES
(1, 'ORD-20240310-0001', 'shipped',  89.99,
 '123 Maple St, Springfield IL 62701',
 'UPS1234567890', 'UPS', '2024-03-18', '2024-03-12 14:00:00'),
(2, 'ORD-20240311-0002', 'delivered', 164.98,
 '456 Oak Ave, Portland OR 97201',
 'FEDEX9876543210', 'FedEx', '2024-03-17', '2024-03-13 09:00:00'),
(3, 'ORD-20240312-0003', 'refund_requested', 59.99,
 '789 Pine Rd, Austin TX 78701',
 NULL, NULL, NULL, NULL);

-- Order Items
INSERT INTO order_items (order_id, product_id, quantity, unit_price, line_total) VALUES
(1, 1, 1,  89.99,  89.99),
(2, 2, 1, 129.99, 129.99),
(2, 3, 1,  34.99,  34.99),
(3, 4, 1,  59.99,  59.99);

-- Support Interactions
INSERT INTO support_interactions (customer_id, order_id, channel, issue_type, summary, resolved) VALUES
(2, 2, 'email', 'late_delivery',
 'Customer reported order arrived 2 days late.', 1),
(3, 3, 'email', 'wrong_item',
 'Customer received wrong product; requested refund.', 0);
