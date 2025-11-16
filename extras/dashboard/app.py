from flask import Flask, render_template_string, jsonify, request
import threading
import os
import json
import logging
from datetime import datetime

# import the main runner
import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
import main
import os, json
from datetime import datetime

app = Flask(__name__)

TEMPLATE = '''
<!doctype html>
<title>Forex Monitor Dashboard</title>
<h1>Forex Monitor status</h1>
<p>System: {{ status }}</p>
<p>Last run: {{ last_run }}</p>
<p>Pairs checked: {{ pairs }}</p>
<h2>Recent alerts</h2>
<table border="1">
<tr><th>Time</th><th>Pair</th><th>Pattern</th><th>Desc</th><th>Sent</th></tr>
{% for a in alerts %}
<tr><td>{{ a[0] }}</td><td>{{ a[1] }}</td><td>{{ a[2] }}</td><td>{{ a[3] }}</td><td>{{ a[4] }}</td></tr>
{% endfor %}
</table>
'''

@app.route('/')
def index():
    base = os.path.dirname(os.path.dirname(__file__))
    hb_path = os.path.join(base, 'heartbeat.json')
    history_path = os.path.join(base, 'alerts_history.csv')
    status = 'Unknown'
    last_run = 'N/A'
    pairs = 0
    alerts = []
    try:
        if os.path.exists(hb_path):
            with open(hb_path, 'r', encoding='utf-8') as f:
                hb = json.load(f)
                last_run = hb.get('last_run')
                pairs = hb.get('pairs_checked', 0)
                status = 'Online'
        if os.path.exists(history_path):
            with open(history_path, 'r', encoding='utf-8') as hf:
                # read last 20 lines
                rows = hf.read().strip().split('\n')
                # skip header
                for r in rows[-20:]:
                    if not r.strip() or r.startswith('timestamp'):
                        continue
                    alerts.append(r.split(','))
    except Exception:
        status = 'Error'
    return render_template_string(TEMPLATE, status=status, last_run=last_run, pairs=pairs, alerts=alerts)

@app.route('/api/status')
def api_status():
    base = os.path.dirname(os.path.dirname(__file__))
    hb_path = os.path.join(base, 'heartbeat.json')
    if os.path.exists(hb_path):
        with open(hb_path, 'r', encoding='utf-8') as f:
            return jsonify(json.load(f))
    return jsonify({'status': 'no-data'})


@app.route('/run', methods=['POST', 'GET'])
def trigger_run():
    """Webhook endpoint to trigger a single monitoring run.
    Protect with RUN_TRIGGER_TOKEN environment variable. Starts the run in a background thread and returns immediately.
    """
    SECRET = os.environ.get('RUN_TRIGGER_TOKEN')
    token = request.args.get('token') or request.headers.get('X-Run-Token') or request.form.get('token')
    if SECRET:
        if not token or token != SECRET:
            return jsonify({'status': 'forbidden'}), 403

    def _runner():
        try:
            main.run_once()
        except Exception:
            logging.exception('Background run failed')

    t = threading.Thread(target=_runner, daemon=True)
    t.start()
    return jsonify({'status': 'started', 'time': datetime.utcnow().isoformat()})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
