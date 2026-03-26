-- Track 3: Supply Chain Agent — Sample Data
-- Insert realistic logistics data for NL querying demos

-- Clear existing data (for re-runs)
-- ORDER MATTERS due to foreign keys

DELETE FROM tracking_events;
DELETE FROM inventory;
DELETE FROM shipments;
DELETE FROM products;
DELETE FROM warehouses;
DELETE FROM suppliers;

-- ============================================================
-- SUPPLIERS
-- ============================================================
INSERT INTO suppliers (name, country, contact_email, contact_phone, category) VALUES
('Shenzhen Electronics Co', 'China', 'orders@szelectronics.cn', '+86-755-12340001', 'Electronics'),
('Mumbai Textile Mills', 'India', 'sales@mumbait textiles.in', '+91-22-23450001', 'Raw Materials'),
('Vietnam Packaging Solutions', 'Vietnam', 'info@vietpack.vn', '+84-28-8100001', 'Packaging'),
('Seoul Semiconductor', 'South Korea', 'export@seoulsemi.kr', '+82-2-12340001', 'Electronics'),
('Bangkok Agro Exports', 'Thailand', 'trade@bkagro.th', '+66-2-7890001', 'Raw Materials'),
('Jakarta Component Hub', 'Indonesia', 'supply@jakartacomponent.id', '+62-21-2340001', 'Electronics'),
('Chennai Auto Parts', 'India', 'orders@chennaiautoparts.in', '+91-44-23450001', 'Auto Components'),
('KL Electronics Assembly', 'Malaysia', 'sales@klelecassembly.my', '+60-3-2340001', 'Electronics');

-- ============================================================
-- WAREHOUSES
-- ============================================================
INSERT INTO warehouses (name, location, region, capacity_units, current_occupancy) VALUES
('APAC Central Hub', 'Singapore', 'APAC', 50000, 32000),
('APAC East', 'Tokyo, Japan', 'APAC', 30000, 18000),
('APAC South', 'Mumbai, India', 'APAC', 40000, 25000),
('EMEA North', 'Rotterdam, Netherlands', 'EMEA', 45000, 28000),
('EMEA South', 'Dubai, UAE', 'EMEA', 35000, 15000),
('Americas West', 'Los Angeles, USA', 'AMERICAS', 60000, 42000),
('Americas East', 'New York, USA', 'AMERICAS', 55000, 38000);

-- ============================================================
-- PRODUCTS
-- ============================================================
INSERT INTO products (sku, name, category, unit_price, weight_kg, supplier_id) VALUES
-- Electronics
('ELEC-001', 'USB-C Cable 1m', 'Electronics', 3.50, 0.05, (SELECT supplier_id FROM suppliers WHERE name = 'Shenzhen Electronics Co')),
('ELEC-002', 'Wireless Earbuds', 'Electronics', 45.00, 0.12, (SELECT supplier_id FROM suppliers WHERE name = 'Seoul Semiconductor')),
('ELEC-003', '65W GaN Charger', 'Electronics', 38.00, 0.18, (SELECT supplier_id FROM suppliers WHERE name = 'KL Electronics Assembly')),
('ELEC-004', 'Smart Watch Band', 'Electronics', 12.00, 0.03, (SELECT supplier_id FROM suppliers WHERE name = 'Jakarta Component Hub')),
-- Raw Materials
('RAWM-001', 'Organic Cotton 50kg', 'Raw Materials', 180.00, 50.0, (SELECT supplier_id FROM suppliers WHERE name = 'Mumbai Textile Mills')),
('RAWM-002', 'Recycled Cardboard Rolls', 'Raw Materials', 95.00, 30.0, (SELECT supplier_id FROM suppliers WHERE name = 'Vietnam Packaging Solutions')),
('RAWM-003', 'Palm Oil 200L Barrel', 'Raw Materials', 320.00, 210.0, (SELECT supplier_id FROM suppliers WHERE name = 'Bangkok Agro Exports')),
-- Auto
('AUTO-001', 'Brake Pad Set', 'Auto Components', 85.00, 2.50, (SELECT supplier_id FROM suppliers WHERE name = 'Chennai Auto Parts')),
('AUTO-002', 'LED Headlight Pair', 'Auto Components', 120.00, 0.80, (SELECT supplier_id FROM suppliers WHERE name = 'Chennai Auto Parts'));

-- ============================================================
-- SHIPMENTS
-- ============================================================
INSERT INTO shipments (tracking_number, product_id, supplier_id, warehouse_id, quantity, shipment_status, origin, destination, shipment_date, expected_delivery, total_value) VALUES
-- In transit shipments
('SHP-SG-001', (SELECT product_id FROM products WHERE sku = 'ELEC-001'), (SELECT supplier_id FROM suppliers WHERE name = 'Shenzhen Electronics Co'), (SELECT warehouse_id FROM warehouses WHERE name = 'APAC Central Hub'), 5000, 'in_transit', 'Shenzhen, China', 'Singapore', '2026-03-10', '2026-03-28', 17500.00),
('SHP-SG-002', (SELECT product_id FROM products WHERE sku = 'ELEC-002'), (SELECT supplier_id FROM suppliers WHERE name = 'Seoul Semiconductor'), (SELECT warehouse_id FROM warehouses WHERE name = 'APAC Central Hub'), 800, 'in_transit', 'Seoul, South Korea', 'Singapore', '2026-03-12', '2026-03-27', 36000.00),
('SHP-TK-001', (SELECT product_id FROM products WHERE sku = 'ELEC-003'), (SELECT supplier_id FROM suppliers WHERE name = 'KL Electronics Assembly'), (SELECT warehouse_id FROM warehouses WHERE name = 'APAC East'), 1200, 'in_transit', 'Kuala Lumpur, Malaysia', 'Tokyo, Japan', '2026-03-14', '2026-03-29', 45600.00),
-- Pending shipments
('SHP-MU-001', (SELECT product_id FROM products WHERE sku = 'RAWM-001'), (SELECT supplier_id FROM suppliers WHERE name = 'Mumbai Textile Mills'), (SELECT warehouse_id FROM warehouses WHERE name = 'APAC South'), 200, 'pending', 'Mumbai, India', 'Mumbai, India', '2026-03-20', '2026-04-05', 36000.00),
('SHP-DU-001', (SELECT product_id FROM products WHERE sku = 'RAWM-002'), (SELECT supplier_id FROM suppliers WHERE name = 'Vietnam Packaging Solutions'), (SELECT warehouse_id FROM warehouses WHERE name = 'EMEA South'), 1500, 'pending', 'Ho Chi Minh, Vietnam', 'Dubai, UAE', '2026-03-22', '2026-04-10', 142500.00),
-- Delayed shipments
('SHP-LA-001', (SELECT product_id FROM products WHERE sku = 'AUTO-001'), (SELECT supplier_id FROM suppliers WHERE name = 'Chennai Auto Parts'), (SELECT warehouse_id FROM warehouses WHERE name = 'Americas West'), 300, 'delayed', 'Chennai, India', 'Los Angeles, USA', '2026-02-25', '2026-03-20', 25500.00),
('SHP-NY-001', (SELECT product_id FROM products WHERE sku = 'AUTO-002'), (SELECT supplier_id FROM suppliers WHERE name = 'Chennai Auto Parts'), (SELECT warehouse_id FROM warehouses WHERE name = 'Americas East'), 450, 'delayed', 'Chennai, India', 'New York, USA', '2026-02-28', '2026-03-22', 54000.00),
-- At customs
('SHP-RO-001', (SELECT product_id FROM products WHERE sku = 'ELEC-004'), (SELECT supplier_id FROM suppliers WHERE name = 'Jakarta Component Hub'), (SELECT warehouse_id FROM warehouses WHERE name = 'EMEA North'), 2000, 'at_customs', 'Jakarta, Indonesia', 'Rotterdam, Netherlands', '2026-03-08', '2026-03-25', 24000.00),
-- Delivered
('SHP-SG-003', (SELECT product_id FROM products WHERE sku = 'RAWM-003'), (SELECT supplier_id FROM suppliers WHERE name = 'Bangkok Agro Exports'), (SELECT warehouse_id FROM warehouses WHERE name = 'APAC Central Hub'), 100, 'delivered', 'Bangkok, Thailand', 'Singapore', '2026-03-01', '2026-03-15', 32000.00);

-- ============================================================
-- TRACKING EVENTS
-- ============================================================
INSERT INTO tracking_events (shipment_id, event_type, location, description) VALUES
-- SHP-LA-001 delayed events
((SELECT shipment_id FROM shipments WHERE tracking_number = 'SHP-LA-001'), 'status_change', 'Chennai Port, India', 'Shipment departed port'),
((SELECT shipment_id FROM shipments WHERE tracking_number = 'SHP-LA-001'), 'location_update', 'Middle of Pacific Ocean', 'Vessel en route, delay reported due to weather'),
((SELECT shipment_id FROM shipments WHERE tracking_number = 'SHP-LA-001'), 'status_change', 'Los Angeles Port, USA', 'Arrived at destination port, held at customs'),
((SELECT shipment_id FROM shipments WHERE tracking_number = 'SHP-LA-001'), 'customs', 'Los Angeles, USA', 'Clearing customs - documentation review'),
-- SHP-NY-001 delayed
((SELECT shipment_id FROM shipments WHERE tracking_number = 'SHP-NY-001'), 'status_change', 'Chennai, India', 'Shipment picked up'),
((SELECT shipment_id FROM shipments WHERE tracking_number = 'SHP-NY-001'), 'customs', 'Colombo, Sri Lanka', 'Transit stop - refueling'),
((SELECT shipment_id FROM shipments WHERE tracking_number = 'SHP-NY-001'), 'status_change', 'New York, USA', 'Customs clearance pending - import duty unpaid'),
-- In transit events
((SELECT shipment_id FROM shipments WHERE tracking_number = 'SHP-SG-001'), 'status_change', 'Shenzhen, China', 'Shipment dispatched'),
((SELECT shipment_id FROM shipments WHERE tracking_number = 'SHP-SG-001'), 'location_update', 'South China Sea', 'Vessel on schedule');

-- ============================================================
-- INVENTORY
-- ============================================================
INSERT INTO inventory (product_id, warehouse_id, quantity_on_hand, reorder_level, last_restocked) VALUES
((SELECT product_id FROM products WHERE sku = 'ELEC-001'), (SELECT warehouse_id FROM warehouses WHERE name = 'APAC Central Hub'), 8500, 2000, '2026-03-01'),
((SELECT product_id FROM products WHERE sku = 'ELEC-001'), (SELECT warehouse_id FROM warehouses WHERE name = 'APAC East'), 3200, 1500, '2026-02-28'),
((SELECT product_id FROM products WHERE sku = 'ELEC-002'), (SELECT warehouse_id FROM warehouses WHERE name = 'APAC Central Hub'), 450, 200, '2026-03-05'),
((SELECT product_id FROM products WHERE sku = 'ELEC-003'), (SELECT warehouse_id FROM warehouses WHERE name = 'APAC East'), 0, 300, NULL),
((SELECT product_id FROM products WHERE sku = 'RAWM-001'), (SELECT warehouse_id FROM warehouses WHERE name = 'APAC South'), 1200, 500, '2026-03-10'),
((SELECT product_id FROM products WHERE sku = 'RAWM-002'), (SELECT warehouse_id FROM warehouses WHERE name = 'EMEA South'), 800, 400, '2026-03-08'),
((SELECT product_id FROM products WHERE sku = 'AUTO-001'), (SELECT warehouse_id FROM warehouses WHERE name = 'Americas West'), 50, 100, '2026-02-15'),
((SELECT product_id FROM products WHERE sku = 'AUTO-002'), (SELECT warehouse_id FROM warehouses WHERE name = 'Americas East'), 120, 80, '2026-02-20');

-- ============================================================
-- VERIFY DATA
-- ============================================================
SELECT 'Suppliers:' AS table_name, COUNT(*) AS count FROM suppliers
UNION ALL
SELECT 'Warehouses:', COUNT(*) FROM warehouses
UNION ALL
SELECT 'Products:', COUNT(*) FROM products
UNION ALL
SELECT 'Shipments:', COUNT(*) FROM shipments
UNION ALL
SELECT 'Inventory:', COUNT(*) FROM inventory
UNION ALL
SELECT 'Tracking Events:', COUNT(*) FROM tracking_events;
