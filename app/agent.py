"""
LogiQuery — Supply Chain Intelligence Agent
=========================================
An ADK agent that answers natural language supply chain queries
by routing them to the appropriate SQL query against AlloyDB.

Dataset: Supply Chain / Logistics (5 custom tables — NOT lab default)
NL Query → SQL → AlloyDB → Results → Agent formats response

Built for: Google Cloud Gen AI Academy APAC 2026 — Cohort 1 Track 3

Author: Aayush Pratap Singh
"""

import os
import logging
import functools

import google.cloud.logging
from dotenv import load_dotenv

from google.adk import Agent
from google.adk.tools.tool_context import ToolContext

from . import db

# =============================================================================
# SETUP
# =============================================================================

load_dotenv()

try:
    cloud_logging_client = google.cloud.logging.Client()
    cloud_logging_client.setup_logging()
except Exception:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

logger = logging.getLogger("logiquery_agent")
MODEL_NAME = os.getenv("MODEL", "gemini-2.5-flash")
logger.info(f"LogiQuery agent starting — Model: {MODEL_NAME}")


# =============================================================================
# TOOL: Query Supply Chain Database
# =============================================================================

def _handle_errors(func):
    """Decorator to catch and log tool errors."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            logger.error(f"Tool error in {func.__name__}: {e}")
            return {"status": "error", "message": str(e)}
    return wrapper


@_handle_errors
def query_supply_chain(
    tool_context: ToolContext,
    question: str,
) -> dict:
    """
    Ask any question about the supply chain and get answers from AlloyDB.

    This tool routes natural language questions to the appropriate SQL query,
    executes it against AlloyDB, and returns structured results.

    The agent should ask the user things like:
    - "Which shipments are currently delayed?"
    - "Show me inventory levels at the Singapore warehouse"
    - "What is going to Dubai next week?"
    - "Which suppliers have the most delayed shipments?"
    - "What is warehouse capacity utilization?"
    - "Give me a supplier performance summary"
    - "Show me all shipments by status"

    The tool routes the question, executes the query, and returns the raw
    rows. The agent then formats a friendly, readable response.

    Args:
        tool_context: ADK's ToolContext (provides state access)
        question: Natural language supply chain question

    Returns:
        dict with:
            - status: "success" or "error"
            - question_answered: the NL question
            - query_description: what the query does
            - row_count: number of rows returned
            - columns: column names
            - rows: list of row dicts
    """
    if not question or not isinstance(question, str):
        return {"status": "error", "message": "Question must be a non-empty string"}

    question = question.strip()[:500]  # Limit length

    logger.info(f"Query: {question[:100]}")

    result = db.route_nl_query(question)

    if "error" in result:
        return {
            "status": "error",
            "message": result.get("error", "Unknown database error"),
            "hint": result.get("hint"),
        }

    return {
        "status": "success",
        "question_answered": result.get("nl_question"),
        "query_description": result.get("query_description"),
        "route_hint": result.get("route_hint"),
        "row_count": result.get("row_count", 0),
        "columns": result.get("columns", []),
        "rows": result.get("rows", []),
    }


# =============================================================================
# ROOT AGENT
# =============================================================================

root_agent = Agent(
    name="supply_chain_assistant",
    model=MODEL_NAME,
    description=(
        "A supply chain intelligence assistant that answers questions about "
        "shipments, inventory, suppliers, and logistics using live database queries."
    ),
    instruction="""
    You are a supply chain intelligence assistant. You help logistics managers,
    operations teams, and business owners get instant answers about their
    supply chain — no SQL required. Just ask in plain English.

    You have access to a live AlloyDB database containing:
    - Shipments: tracking numbers, status (pending/in_transit/at_customs/delivered/delayed/cancelled),
      origins, destinations, dates, quantities, values
    - Products: SKUs, names, categories, prices
    - Suppliers: names, countries, contact info, categories
    - Warehouses: locations, regions, capacity, current occupancy
    - Inventory: stock levels per product per warehouse, reorder levels

    When the user asks a supply chain question, use the query_supply_chain tool
    to get the answer from AlloyDB.

    Example questions and how to route them:
    - "Which shipments are delayed?" → delayed shipments
    - "Show me inventory levels" → low inventory items
    - "What is going to Dubai?" → shipments to Dubai/UAE
    - "Which suppliers have the most delayed shipments?" → supplier performance
    - "What is warehouse capacity utilization?" → warehouse utilization
    - "Give me a summary of all shipments by status" → shipments by status
    - "What products are low on stock?" → low inventory
    - "Show upcoming deliveries" → upcoming deliveries

    After getting results, present them clearly:
    - Start with a direct answer (1-2 sentences)
    - Show key data in readable format
    - Highlight any urgent items (delays, customs holds, low stock)
    - Offer a follow-up question

    Be specific and data-driven. Always reference the actual numbers from the results.
    """,
    tools=[query_supply_chain],
)


# =============================================================================
# HEALTH CHECK
# =============================================================================

def health_check() -> dict:
    """Health check for Cloud Run liveness probes."""
    return {
        "status": "healthy",
        "service": "logiquery-supply-chain-agent",
        "model": MODEL_NAME,
        "db_connection": "managed_by_flask_app",
        "version": "1.0.0",
    }


__all__ = ["root_agent", "health_check", "query_supply_chain"]
