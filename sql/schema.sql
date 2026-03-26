-- Track 3: Supply Chain Visibility Agent
-- Dataset: Logistics & Shipment Tracking
-- This is NOT the default lab dataset (Neighbor Loop)
-- Custom schema created for supply chain NL querying

-- ============================================================
-- STEP 1: Enable AI extensions
-- ============================================================
CREATE EXTENSION IF NOT EXISTS google_ml_integration CASCADE;
CREATE EXTENSION IF NOT EXISTS vector;

-- ============================================================
-- STEP 2: Register Gemini model for in-DB AI
-- ============================================================
-- Replace <<YOUR_PROJECT_ID>> with your GCP project ID
CALL google_ml.create_model(
    model_id => 'gemini-3-flash-preview',
    model_request_url => 'https://aiplatform.googleapis.com/v1/projects/<<YOUR_PROJECT_ID>>/locations/global/publishers/google/models/gemini-3-flash-preview:generateContent',
    model_qualified_name => 'gemini-3-flash-preview',
    model_provider => 'google',
    model_type => 'llm',
    model_auth_type => 'alloydb_service_agent_iam'
);

-- ============================================================
-- STEP 3: Grant permissions
-- ============================================================
GRANT EXECUTE ON FUNCTION embedding TO postgres;
GRANT EXECUTE ON FUNCTION google_ml.inference TO postgres;

-- ============================================================
-- STEP 4: Create tables
-- ============================================================

-- Suppliers table
CREATE TABLE IF NOT EXISTS suppliers (
    supplier_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    country TEXT NOT NULL,
    contact_email TEXT,
    contact_phone TEXT,
    category TEXT,  -- e.g., 'Electronics', 'Raw Materials', 'Packaging'
    created_at TIMESTAMP DEFAULT NOW()
);

-- Warehouses table
CREATE TABLE IF NOT EXISTS warehouses (
    warehouse_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    location TEXT NOT NULL,  -- city, country
    region TEXT NOT NULL,   -- 'APAC', 'EMEA', 'AMERICAS'
    capacity_units INT,
    current_occupancy INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Products/SKUs table
CREATE TABLE IF NOT EXISTS products (
    product_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sku TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    unit_price DECIMAL(10, 2),
    weight_kg DECIMAL(8, 3),
    supplier_id UUID REFERENCES suppliers(supplier_id),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Shipments table (main tracking table)
CREATE TABLE IF NOT EXISTS shipments (
    shipment_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tracking_number TEXT UNIQUE NOT NULL,
    product_id UUID REFERENCES products(product_id),
    supplier_id UUID REFERENCES suppliers(supplier_id),
    warehouse_id UUID REFERENCES warehouses(warehouse_id),
    quantity INT NOT NULL,
    shipment_status TEXT DEFAULT 'pending' CHECK (shipment_status IN (
        'pending', 'in_transit', 'at_customs', 'delivered', 'delayed', 'cancelled'
    )),
    origin TEXT NOT NULL,
    destination TEXT NOT NULL,
    shipment_date DATE,
    expected_delivery DATE,
    actual_delivery DATE,
    total_value DECIMAL(12, 2),
    notes TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Tracking events (audit log for shipments)
CREATE TABLE IF NOT EXISTS tracking_events (
    event_id SERIAL PRIMARY KEY,
    shipment_id UUID REFERENCES shipments(shipment_id),
    event_type TEXT NOT NULL,  -- 'status_change', 'location_update', 'customs', 'delivery'
    location TEXT,
    description TEXT,
    event_timestamp TIMESTAMP DEFAULT NOW()
);

-- Inventory levels per warehouse
CREATE TABLE IF NOT EXISTS inventory (
    inventory_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id UUID REFERENCES products(product_id),
    warehouse_id UUID REFERENCES warehouses(warehouse_id),
    quantity_on_hand INT DEFAULT 0,
    reorder_level INT DEFAULT 10,
    last_restocked DATE,
    UNIQUE(product_id, warehouse_id)
);

-- ============================================================
-- STEP 5: Create text search index (for NL-to-SQL enhancement)
-- ============================================================
CREATE INDEX IF NOT EXISTS idx_shipment_status ON shipments(shipment_status);
CREATE INDEX IF NOT EXISTS idx_shipment_date ON shipments(shipment_date);
CREATE INDEX IF NOT EXISTS idx_inventory_product ON inventory(product_id);
CREATE INDEX IF NOT EXISTS idx_tracking_shipment ON tracking_events(shipment_id);

-- ============================================================
-- VERIFY
-- ============================================================
SELECT 'Schema created successfully' AS status;
SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';
