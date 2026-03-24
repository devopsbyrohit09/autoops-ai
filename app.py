from flask import Flask, render_template, jsonify, request
import logging
import os
import requests
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

app = Flask(__name__)

# ----------------------------
# Logging setup
# ----------------------------
logging.basicConfig(
    filename="app.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# ----------------------------
# OpenAI setup
# ----------------------------
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


# ----------------------------
# Shared state
# ----------------------------
logs_data = [
    "INFO: Service running normally",
    "INFO: CPU usage at 40%",
    "INFO: Memory usage stable"
]

latest_external_logs = []
latest_analysis = "No analysis yet."

# ----------------------------
# Helper function
# ----------------------------
def run_analysis(logs):
    global latest_analysis

    logging.info(f"Analyzing logs: {logs}")
    print("Received logs:", logs)

    if not logs:
        latest_analysis = "No logs provided for analysis."
        return latest_analysis

    # Fallback if API key is missing
    if not client:
        result = (
            "AI client not configured.\n"
            "Root Cause: Unable to analyze because OPENAI_API_KEY is missing.\n"
            "Severity: Unknown\n"
            "Suggested Fix: Add a valid API key in the .env file."
        )
        latest_analysis = result
        return result

    prompt = f"""
You are an expert DevOps AI assistant.

Analyze the following logs and provide:
1. Root Cause
2. Severity (Low/Medium/High)
3. Suggested Fix

Logs:
{logs}
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert DevOps engineer."},
                {"role": "user", "content": prompt}
            ]
        )
        result = response.choices[0].message.content
        logging.info("AI analysis completed successfully.")
    except Exception as e:
        result = f"Error analyzing logs: {str(e)}"
        logging.error(result)

    latest_analysis = result
    return result

# ----------------------------
# Routes
# ----------------------------
@app.route("/")
def home():
    logging.info("Homepage accessed")
    return render_template("index.html")


@app.route("/logs")
def get_logs():
    logging.info("Logs requested from dashboard")
    return jsonify({"logs": logs_data})


@app.route("/latest-logs")
def get_latest_logs():
    return jsonify({"logs": latest_external_logs})


@app.route("/latest-analysis")
def get_latest_analysis():
    return jsonify({"analysis": latest_analysis})


@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json(silent=True) or {}
    logs = data.get("logs", [])

    result = run_analysis(logs)
    return jsonify({"analysis": result})


@app.route("/test-analyze")
def test_analyze():
    test_logs = [
        "ERROR: Dummy app crashed",
        "ERROR: Database connection timeout"
    ]
    result = run_analysis(test_logs)
    return jsonify({"analysis": result})


@app.route("/ingest-logs", methods=["POST"])
def ingest_logs():
    global latest_external_logs, logs_data

    data = request.get_json(silent=True) or {}
    logs = data.get("logs", [])

    if not logs:
        return jsonify({"status": "No logs received"}), 400

    latest_external_logs = logs
    logs_data = logs  # show external logs in dashboard too

    logging.info(f"External logs ingested: {logs}")
    print("Received logs from dummy app:", logs)

    result = run_analysis(logs)

    return jsonify({
        "status": "Logs received successfully",
        "analysis": result
    })


@app.route("/simulate", methods=["POST"])
def simulate():
    global logs_data

    logs_data = [
        "ERROR: Service crashed",
        "ERROR: Database connection timeout",
        "WARNING: Memory leak detected"
    ]

    logging.error("System crash simulated")
    return jsonify({"status": "System crash simulated!"})


@app.route("/fix", methods=["POST"])
def fix():
    global logs_data

    logging.info("Auto-fix triggered")

    recovery_result = {}
    try:
        response = requests.post("http://127.0.0.1:5001/recover", timeout=10)
        recovery_result = response.json()
        logging.info("Dummy app recovery triggered successfully")
    except Exception as e:
        recovery_result = {"error": str(e)}
        logging.error(f"Recovery failed: {str(e)}")

    logs_data = [
        "INFO: Recovery action triggered",
        "INFO: Dummy app recovery endpoint called",
        "INFO: System returned to healthy state"
    ]

    return jsonify({
        "status": "System auto-recovery attempted",
        "recovery_result": recovery_result
    })

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)