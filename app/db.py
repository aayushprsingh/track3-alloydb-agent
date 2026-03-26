"""
LogiQuery — Database Connection & NL Query Router
=============================================
Manages AlloyDB connection and routes natural language queries
to the appropriate SQL query using keyword matching.

Dataset: Supply Chain / Logistics (NOT the lab default)
Tables: suppliers, warehouses, products, shipments, inventory, tracking_events

Author: Aayush Pratap Singh
"""

import os
import logging
from typing import Any

import psycopg2
from psycopg2 import sql
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("logiquery_db")

# =============================================================================
# DATABASE CONNECTION
# =============================================================================

def get_db_connection():
    """
    Create a connection to AlloyDB.

    Reads from environment variables:
        ALLOYDB_HOST — AlloyDB public IP
        ALLOYDB_PORT — port (default 5432)
        ALLOYDB_USER — username (default postgres)
        ALLOYDB_PASSWORD — password
        ALLOYDB_NAME — database name (default postgres)

    Returns:
        psycopg2 connection object
    """
    return psycopg2.connect(
        host=os.getenv("ALLOYDB_HOST"),
        port=int(os.getenv("ALLOYDB_PORT", "5432")),
        user=os.getenv("ALLOYDB_USER", "postgres"),
        password=os.getenv("ALLOYDB_PASSWORD"),
        database=os.getenv("ALLOYDB_NAME", "postgres"),
        connect_timeout=15,
    )


def execute_query(query: str, params: dict | None = None) -> dict[str, Any]:
    """
    Execute a SQL query and return results as a dict.

    Args:
        query: SQL query string
        params: Optional query parameters for parameterized queries

    Returns:
        dict with columns, rows, row_count on success
        dict with error on failure
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(query, params or {})

        if cursor.description:
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()
            result = {
                "columns": columns,
                "rows": [dict(zip(columns, row)) for row in rows],
                "row_count": len(rows),
            }
        else:
            conn.commit()
            result = {
                "rows_affected": cursor.rowcount,
                "status": "success",
                "message": "Query executed successfully",
            }

        cursor.close()
        conn.close()
        logger.info(f"Query OK — {cursor.rowcount if cursor.description else cursor.rowcount} rows")
        return result

    except psycopg2.OperationalError as e:
        logger.error(f"Database connection error: {e}")
        return {
            "error": f"Could not connect to database. Check ALLOYDB_HOST and network access. Details: {e}",
            "hint": "Ensure AlloyDB public IP is enabled and 0.0.0.0/0 is in authorized networks",
        }

    except psycopg2.Error as e:
        logger.error(f"Database query error: {e}")
        return {"error": f"SQL error: {e}"}

    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return {"error": str(e)}


# =============================================================================
# QUERY TEMPLATES
# Each maps to a natural language query pattern
# =============================================================================

QUERY_TEMPLATES = {

    "delayed_shipments": {
        "sql": """
            SELECT
                s.tracking_number,
                s.shipment_status,
                s.origin,
                s.destination,
                s.shipment_date,
                s.expected_delivery,
                s.total_value,
                p.name AS product_name,
                p.sku,
                w.name AS warehouse_name
            FROM shipments s
            JOIN products p ON s.product_id = p.product_id
            JOIN warehouses w ON s.warehouse_id = w.warehouse_id
            WHERE s.shipment_status = 'delayed'
            ORDER BY s.expected_delivery ASC;
        """,
        "description": "Find all delayed shipments",
    },

    "shipments_by_status": {
        "sql": """
            SELECT
                shipment_status,
                COUNT(*) AS count,
                SUM(total_value) AS total_value
            FROM shipments
            GROUP BY shipment_status
            ORDER BY count DESC;
        """,
        "description": "Count and value of shipments by status",
    },

    "in_transit_now": {
        "sql": """
            SELECT
                s.tracking_number,
                s.origin,
                s.destination,
                s.shipment_date,
                s.expected_delivery,
                s.quantity,
                s.total_value,
                p.name AS product,
                sup.name AS supplier
            FROM shipments s
            JOIN products p ON s.product_id = p.product_id
            JOIN suppliers sup ON s.supplier_id = sup.supplier_id
            WHERE s.shipment_status = 'in_transit'
            ORDER BY s.expected_delivery ASC;
        """,
        "description": "All currently in-transit shipments",
    },

    "low_inventory": {
        "sql": """
            SELECT
                p.name AS product,
                p.sku,
                p.category,
                w.name AS warehouse,
                w.location,
                i.quantity_on_hand,
                i.reorder_level,
                CASE
                    WHEN i.quantity_on_hand < i.reorder_level THEN '🔴 LOW STOCK'
                    WHEN i.quantity_on_hand < i.reorder_level * 2 THEN '🟡 WATCH'
                    ELSE '🟢 OK'
                END AS status
            FROM inventory i
            JOIN products p ON i.product_id = p.product_id
            JOIN warehouses w ON i.warehouse_id = w.warehouse_id
            ORDER BY (CASE WHEN i.reorder_level = 0 THEN 0 ELSE i.quantity_on_hand::float / i.reorder_level END) ASC;
        """,
        "description": "Products with low inventory levels",
    },

    "shipments_to_dubai": {
        "sql": """
            SELECT
                s.tracking_number,
                s.shipment_status,
                s.origin,
                s.destination,
                s.shipment_date,
                s.expected_delivery,
                s.total_value,
                p.name AS product,
                p.category
            FROM shipments s
            JOIN products p ON s.product_id = p.product_id
            WHERE s.destination ILIKE '%Dubai%'
               OR s.destination ILIKE '%UAE%'
               OR s.destination ILIKE '%Abu Dhabi%'
            ORDER BY s.expected_delivery ASC;
        """,
        "description": "Shipments going to UAE / Dubai region",
    },

    "supplier_performance": {
        "sql": """
            SELECT
                sup.name AS supplier,
                sup.country,
                sup.category,
                COUNT(s.shipment_id) AS total_shipments,
                SUM(CASE WHEN s.shipment_status = 'delivered' THEN 1 ELSE 0 END) AS delivered,
                SUM(CASE WHEN s.shipment_status = 'delayed' THEN 1 ELSE 0 END) AS delayed,
                ROUND(
                    SUM(CASE WHEN s.shipment_status = 'delivered' THEN 1 ELSE 0 END)::float
                    / NULLIF(COUNT(s.shipment_id), 0) * 100,
                1) AS on_time_rate_pct,
                SUM(s.total_value) AS total_shipment_value
            FROM suppliers sup
            LEFT JOIN shipments s ON sup.supplier_id = s.supplier_id
            GROUP BY sup.supplier_id, sup.name, sup.country, sup.category
            ORDER BY total_shipments DESC NULLS LAST;
        """,
        "description": "Supplier performance — on-time delivery rate",
    },

    "upcoming_deliveries": {
        "sql": """
            SELECT
                s.tracking_number,
                s.expected_delivery,
                s.shipment_status,
                s.origin,
                s.destination,
                s.quantity,
                s.total_value,
                p.name AS product,
                p.category,
                w.name AS destination_warehouse
            FROM shipments s
            JOIN products p ON s.product_id = p.product_id
            JOIN warehouses w ON s.warehouse_id = w.warehouse_id
            WHERE s.expected_delivery >= CURRENT_DATE
              AND s.shipment_status NOT IN ('delivered', 'cancelled')
            ORDER BY s.expected_delivery ASC
            LIMIT 20;
        """,
        "description": "Upcoming deliveries in the next few weeks",
    },

    "at_customs": {
        "sql": """
            SELECT
                s.tracking_number,
                s.origin,
                s.destination,
                s.shipment_date,
                s.expected_delivery,
                s.total_value,
                p.name AS product,
                p.category,
                sup.name AS supplier,
                sup.country,
                w.name AS destination_warehouse
            FROM shipments s
            JOIN products p ON s.product_id = p.product_id
            JOIN suppliers sup ON s.supplier_id = sup.supplier_id
            JOIN warehouses w ON s.warehouse_id = w.warehouse_id
            WHERE s.shipment_status = 'at_customs';
        """,
        "description": "Shipments currently held at customs",
    },

    "warehouse_utilization": {
        "sql": """
            SELECT
                name,
                location,
                region,
                capacity_units,
                current_occupancy,
                ROUND(
                    (current_occupancy::float / NULLIF(capacity_units, 0)) * 100,
                1) AS utilization_pct,
                (capacity_units - current_occupancy) AS available_units,
                CASE
                    WHEN current_occupancy::float / NULLIF(capacity_units, 0) > 0.9 THEN '🔴 Critical'
                    WHEN current_occupancy::float / NULLIF(capacity_units, 0) > 0.75 THEN '🟡 High'
                    ELSE '🟢 Normal'
                END AS alert_level
            FROM warehouses
            ORDER BY utilization_pct DESC;
        """,
        "description": "Warehouse capacity utilization",
    },

    "value_by_category": {
        "sql": """
            SELECT
                p.category,
                COUNT(DISTINCT s.shipment_id) AS shipment_count,
                SUM(s.quantity) AS total_units,
                SUM(s.total_value) AS total_value,
                ROUND(AVG(s.total_value), 2) AS avg_shipment_value
            FROM shipments s
            JOIN products p ON s.product_id = p.product_id
            WHERE s.shipment_status != 'cancelled'
            GROUP BY p.category
            ORDER BY total_value DESC;
        """,
        "description": "Shipment value breakdown by product category",
    },

    "all_shipments": {
        "sql": """
            SELECT
                s.tracking_number,
                s.shipment_status,
                s.origin,
                s.destination,
                s.shipment_date,
                s.expected_delivery,
                s.total_value,
                p.name AS product,
                p.category
            FROM shipments s
            JOIN products p ON s.product_id = p.product_id
            ORDER BY s.shipment_date DESC
            LIMIT 50;
        """,
        "description": "All recent shipments",
    },
}


# =============================================================================
# NL QUERY ROUTER
# Maps natural language → query template key using keyword matching
# =============================================================================

def route_nl_query(nl_question: str) -> dict[str, Any]:
    """
    Route a natural language question to the appropriate SQL query.

    Uses simple keyword matching to determine which query template to use.
    Falls back to all_shipments if no match is found.

    Args:
        nl_question: Natural language question from user

    Returns:
        dict with query results + metadata
    """
    nl = nl_question.lower().strip()

    # Routing rules — check keywords in priority order
    if any(k in nl for k in ["delayed", "late", "overdue", "stuck"]):
        query_key = "delayed_shipments"

    elif any(k in nl for k in ["status", "how many", "count of", "breakdown"]):
        query_key = "shipments_by_status"

    elif any(k in nl for k in ["in transit", "shipped", "en route", "on the way"]):
        query_key = "in_transit_now"

    elif any(k in nl for k in ["inventory", "stock", "low", "reorder", "warehouse", "on hand"]):
        query_key = "low_inventory"

    elif any(k in nl for k in ["dubai", "uae", "middle east", "abu dhabi"]):
        query_key = "shipments_to_dubai"

    elif any(k in nl for k in ["supplier", "vendor", "performance"]):
        query_key = "supplier_performance"

    elif any(k in nl for k in ["upcoming", "next week", "arriving", "expected delivery"]):
        query_key = "upcoming_deliveries"

    elif any(k in nl for k in ["customs", "held", "clearance", "held at"]):
        query_key = "at_customs"

    elif any(k in nl for k in ["capacity", "utilization", "space", "full", "occupancy"]):
        query_key = "warehouse_utilization"

    elif any(k in nl for k in ["category", "product type", "value by"]):
        query_key = "value_by_category"

    else:
        # Default: show recent shipments
        query_key = "all_shipments"

    # Execute the query
    template = QUERY_TEMPLATES[query_key]
    result = execute_query(template["sql"])

    # Attach metadata
    result["query_key"] = query_key
    result["query_description"] = template["description"]
    result["nl_question"] = nl_question
    result["route_hint"] = f"Matched: {query_key}"

    return result
