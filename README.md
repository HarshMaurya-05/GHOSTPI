# GHOSTPI

A lightweight Flask-based network monitoring dashboard for tracking router connectivity and network quality in real time.

## Features

- Live router connectivity monitoring
- Latency, loss, uptime, and jitter statistics
- Recent connection event history
- Web dashboard with analysis and metrics views

## Project Structure

- `app.py` — Flask application entry point
- `monitor.py` — background network monitor implementation
- `templates/` — HTML dashboard pages
- `requirements.txt` — Python dependencies

## Run Locally

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Start the app:

   ```bash
   python app.py
   ```

3. Open the app in your browser at:

   ```text
   http://localhost:5000
   ```

## Notes

- The app monitors the default router IP configured in `app.py`.
- The dashboard is designed for quick visibility into connection health and disruption history.
