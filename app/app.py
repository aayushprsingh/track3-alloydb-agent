"""
LogiQuery — Supply Chain Agent Web Application
==========================================
Flask web app that serves the ADK Supply Chain Agent as a web API.

Routes:
    GET  /         → Web UI (HTML form)
    POST /query    → Web form query
    POST /api/query → JSON API
    GET  /health   → Health check for Cloud Run

Built for: Google Cloud Gen AI Academy APAC 2026 — Cohort 1 Track 3

Author: Aayush Pratap Singh
"""

import os
import logging
from typing import AsyncGenerator

from flask import Flask, request, jsonify, render_template_string
from dotenv import load_dotenv

from google.adk.runners import InMemoryRunner
from google.adk.sessions import InMemorySessionService
from google.genai import types as genai_types

from . import agent as supply_chain_agent

# =============================================================================
# APP SETUP
# =============================================================================

load_dotenv()

app = Flask(__name__)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("logiquery_app")

# Session and runner — one runner manages all conversations in-memory
_session_service: InMemorySessionService | None = None
_runner: InMemoryRunner | None = None


def get_runner() -> InMemoryRunner:
    """Get or create the ADK runner singleton."""
    global _runner, _session_service
    if _runner is None:
        _session_service = InMemorySessionService()
        _runner = InMemoryRunner(
            agent=supply_chain_agent.root_agent,
            session_service=_session_service,
        )
        logger.info("ADK Runner initialized")
    return _runner


def get_session_service() -> InMemorySessionService:
    """Get or create the session service singleton."""
    runner = get_runner()
    # Session service is stored on the runner
    return runner._session_service  # type: ignore — internal access needed


# =============================================================================
# HTML TEMPLATE
# =============================================================================

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>📦 LogiQuery — Supply Chain Agent</title>
    <style>
        * { box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Arial, sans-serif;
            max-width: 900px;
            margin: 40px auto;
            padding: 20px;
            background: #f8f9fa;
            color: #202124;
        }
        .container {
            background: white;
            border-radius: 12px;
            padding: 30px;
            box-shadow: 0 1px 6px rgba(32,33,36,0.28);
        }
        h1 {
            color: #1a73e8;
            margin-bottom: 8px;
        }
        .subtitle {
            color: #5f6368;
            margin-bottom: 24px;
        }
        label {
            font-weight: 600;
            display: block;
            margin-bottom: 8px;
        }
        textarea {
            width: 100%;
            padding: 12px;
            border: 1px solid #dadce0;
            border-radius: 8px;
            font-size: 15px;
            resize: vertical;
            min-height: 80px;
            font-family: inherit;
        }
        textarea:focus {
            outline: none;
            border-color: #1a73e8;
            box-shadow: 0 0 0 2px #e8f0fe;
        }
        button {
            background: #1a73e8;
            color: white;
            border: none;
            padding: 12px 28px;
            border-radius: 8px;
            font-size: 15px;
            font-weight: 500;
            cursor: pointer;
            margin-top: 12px;
        }
        button:hover { background: #1557b0; }
        .examples {
            margin-top: 20px;
            padding: 16px;
            background: #f1f3f4;
            border-radius: 8px;
        }
        .examples h3 {
            font-size: 13px;
            color: #5f6368;
            margin: 0 0 8px 0;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        .example-btn {
            background: white;
            border: 1px solid #dadce0;
            padding: 6px 12px;
            border-radius: 16px;
            font-size: 13px;
            cursor: pointer;
            margin: 4px 4px 4px 0;
            color: #1a73e8;
        }
        .example-btn:hover { background: #e8f0fe; }
        pre {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            overflow-x: auto;
            font-size: 14px;
            line-height: 1.6;
            border: 1px solid #dadce0;
        }
        .result-section {
            margin-top: 24px;
        }
        .result-label {
            font-weight: 600;
            color: #5f6368;
            font-size: 13px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 8px;
        }
        .result-box {
            background: white;
            border: 1px solid #dadce0;
            border-radius: 8px;
            padding: 16px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            font-size: 14px;
        }
        th {
            background: #f1f3f4;
            text-align: left;
            padding: 8px 12px;
            border-bottom: 2px solid #dadce0;
            font-weight: 600;
            color: #5f6368;
        }
        td {
            padding: 8px 12px;
            border-bottom: 1px solid #f1f3f4;
        }
        tr:hover td { background: #f8f9fa; }
        .error {
            color: #d93025;
            background: #fce8e6;
            border: 1px solid #f5c6cb;
            padding: 12px;
            border-radius: 8px;
        }
        .stats {
            font-size: 12px;
            color: #5f6368;
            margin-top: 4px;
        }
        .back-link {
            display: inline-block;
            margin-top: 20px;
            color: #1a73e8;
            text-decoration: none;
            font-size: 14px;
        }
        .back-link:hover { text-decoration: underline; }
    </style>
</head>
<body>
    <div class="container">
        <h1>📦 LogiQuery</h1>
        <p class="subtitle">Supply Chain Intelligence — Natural Language Query Engine</p>

        <form method="POST" action="/query">
            <label for="question">Ask about your supply chain:</label>
            <textarea name="question" id="question" placeholder="e.g. Which shipments are delayed?">{{ question or '' }}</textarea>
            <button type="submit">Ask</button>
        </form>

        <div class="examples">
            <h3>Try these examples</h3>
            <button class="example-btn" onclick="document.getElementById('question').value='Which shipments are currently delayed?'; this.form.submit()">Which shipments are delayed?</button>
            <button class="example-btn" onclick="document.getElementById('question').value='Show me all in-transit shipments'; this.form.submit()">In-transit shipments</button>
            <button class="example-btn" onclick="document.getElementById('question').value='What is going to Dubai?'; this.form.submit()">What's going to Dubai?</button>
            <button class="example-btn" onclick="document.getElementById('question').value='Which products are low on stock?'; this.form.submit()">Low stock items</button>
            <button class="example-btn" onclick="document.getElementById('question').value='Show warehouse capacity utilization'; this.form.submit()">Warehouse capacity</button>
        </div>

        {% if answer %}
        <div class="result-section">
            <div class="result-label">Answer</div>
            <div class="result-box">
                <pre>{{ answer }}</pre>
                {% if row_count is not none %}
                <div class="stats">{{ row_count }} row(s) returned</div>
                {% endif %}
            </div>
            <a href="/" class="back-link">← Ask another question</a>
        </div>
        {% endif %}

        {% if error %}
        <div class="result-section">
            <div class="error">{{ error }}</div>
            <a href="/" class="back-link">← Try again</a>
        </div>
        {% endif %}
    </div>
</body>
</html>
"""


# =============================================================================
# ROUTES
# =============================================================================

@app.route("/")
def index():
    """Main web UI."""
    return render_template_string(HTML_TEMPLATE)


@app.route("/query", methods=["POST"])
def query():
    """Process a natural language supply chain query (web form)."""
    question = request.form.get("question", "").strip()

    if not question:
        return render_template_string(HTML_TEMPLATE, error="Please enter a question.")

    runner = get_runner()
    session_id = "web-session"

    try:
        # Build user message
        user_content = genai_types.Content(
            role="user",
            parts=[genai_types.Part(text=question)],
        )

        # Run the agent
        answer_text = ""
        row_count = None

        for event in runner.run(
            user_id="web-user",
            session_id=session_id,
            new_message=user_content,
        ):
            if event.content and hasattr(event.content, "text") and event.content.text:
                answer_text = event.content.text

        return render_template_string(
            HTML_TEMPLATE,
            question=question,
            answer=answer_text,
            row_count=row_count,
        )

    except Exception as e:
        logger.error(f"Query error: {e}")
        import traceback
        traceback.print_exc()
        return render_template_string(
            HTML_TEMPLATE,
            question=question,
            error=f"Error: {str(e)}",
        )


@app.route("/api/query", methods=["POST"])
def api_query():
    """
    JSON API endpoint for programmatic access.

    Request body:
        {"question": "Which shipments are delayed?"}

    Response:
        {"answer": "...", "question": "...", "status": "ok"}
    """
    data = request.get_json() or {}
    question = data.get("question", "").strip()

    if not question:
        return jsonify({"error": "No question provided"}), 400

    runner = get_runner()
    session_id = f"api-session"

    try:
        user_content = genai_types.Content(
            role="user",
            parts=[genai_types.Part(text=question)],
        )

        answer_text = ""
        for event in runner.run(
            user_id="api-user",
            session_id=session_id,
            new_message=user_content,
        ):
            if event.content and hasattr(event.content, "text") and event.content.text:
                answer_text = event.content.text

        return jsonify({
            "question": question,
            "answer": answer_text,
            "status": "ok",
        })

    except Exception as e:
        logger.error(f"API error: {e}")
        return jsonify({"error": str(e), "status": "error"}), 500


@app.route("/health")
def health():
    """
    Health check endpoint for Cloud Run liveness/readiness probes.

    Returns 200 if the service and ADK runner are healthy.
    Does NOT check database connectivity (that's a separate concern).
    """
    try:
        # Try to get runner to verify it initializes
        _ = get_runner()
        return jsonify({
            "status": "healthy",
            "service": "logiquery-supply-chain",
            "version": "1.0.0",
        }), 200
    except Exception as e:
        return jsonify({
            "status": "unhealthy",
            "error": str(e),
        }), 500


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8080"))
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)
