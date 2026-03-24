from flask import Flask, jsonify, request
import requests
import time

app = Flask(__name__)

AUTOOPS_INGEST_URL = "http://127.0.0.1:5000/ingest-logs"

app_state = {
    "status": "healthy",
    "last_error": None
}

def send_logs_to_autoops(logs):
    try:
        response = requests.post(
            AUTOOPS_INGEST_URL,
            json={"logs": logs},
            timeout=15
        )
        return response.json()
    except Exception as e:
        return {"error": f"Could not connect to AutoOps AI: {str(e)}"}


@app.route("/")
def home():
    return """
    <h1>Dummy Application</h1>
    <p>Sample app connected to AutoOps AI.</p>
    <ul>
        <li><a href="/health">/health</a></li>
        <li><a href="/crash">/crash</a></li>
        <li><a href="/db-error">/db-error</a></li>
        <li><a href="/slow">/slow</a></li>
        <li><a href="/memory-leak">/memory-leak</a></li>
        <li><a href="/recover">/recover</a></li>
    </ul>
    """


@app.route("/health")
def health():
    return jsonify({
        "status": app_state["status"],
        "last_error": app_state["last_error"]
    })


@app.route("/crash")
def crash():
    app_state["status"] = "crashed"
    app_state["last_error"] = "Application crash"

    logs = [
        "ERROR: Application crashed in /crash endpoint",
        "ERROR: ZeroDivisionError occurred",
        "CRITICAL: Service unavailable"
    ]

    autoops_response = send_logs_to_autoops(logs)

    return jsonify({
        "status": "crash simulated",
        "dummy_app_state": app_state,
        "logs_sent": logs,
        "autoops_response": autoops_response
    })


@app.route("/db-error")
def db_error():
    app_state["status"] = "db_error"
    app_state["last_error"] = "Database connection timeout"

    logs = [
        "ERROR: Database connection timeout",
        "ERROR: Could not connect to PostgreSQL",
        "WARNING: Retry limit reached"
    ]

    autoops_response = send_logs_to_autoops(logs)

    return jsonify({
        "status": "database error simulated",
        "dummy_app_state": app_state,
        "logs_sent": logs,
        "autoops_response": autoops_response
    })


@app.route("/slow")
def slow():
    app_state["status"] = "slow"
    app_state["last_error"] = "High response time"

    time.sleep(5)

    logs = [
        "WARNING: API response time exceeded threshold",
        "WARNING: Response took more than 5 seconds",
        "INFO: Performance degradation detected"
    ]

    autoops_response = send_logs_to_autoops(logs)

    return jsonify({
        "status": "slow response simulated",
        "dummy_app_state": app_state,
        "logs_sent": logs,
        "autoops_response": autoops_response
    })


@app.route("/memory-leak")
def memory_leak():
    app_state["status"] = "memory_leak"
    app_state["last_error"] = "Memory usage exceeded 90%"

    logs = [
        "WARNING: Memory usage exceeded 90%",
        "ERROR: Possible memory leak detected",
        "CRITICAL: Container may become unstable"
    ]

    autoops_response = send_logs_to_autoops(logs)

    return jsonify({
        "status": "memory leak simulated",
        "dummy_app_state": app_state,
        "logs_sent": logs,
        "autoops_response": autoops_response
    })


@app.route("/recover", methods=["GET", "POST"])
def recover():
    app_state["status"] = "healthy"
    app_state["last_error"] = None

    return jsonify({
        "status": "recovered",
        "dummy_app_state": app_state
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)