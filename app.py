from flask import Flask, jsonify, render_template
from monitor import NetworkMonitor

app = Flask(__name__)

ROUTER_IP = "192.168.1.1"
PING_INTERVAL = 0.5

# Start network monitor
monitor = NetworkMonitor(target_ip=ROUTER_IP, interval=PING_INTERVAL, max_logs=200)
monitor.start()


@app.route("/")
def home():
    return render_template("dashboard.html")


@app.route("/analysis")
def analysis():
    return render_template("analysis.html")


@app.route("/metrics")
def metrics():
    return render_template("metrics.html")


@app.route("/api/data")
def data():
    stats = monitor.get_stats()
    loss = round((monitor.fail / monitor.total) * 100, 2) if monitor.total else 0
    
    return jsonify({
        "log": monitor.get_logs(60),
        "loss": loss,
        "events": monitor.get_events(30),
        "stats": stats,
        "router_ip": ROUTER_IP,
        "is_down": monitor.is_down
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
