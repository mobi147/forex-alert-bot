import os
import json
from datetime import datetime, timezone

STATE_FILE = os.path.join(os.path.dirname(__file__), 'state.json')

def load_state():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, 'r') as f:
                raw = json.load(f)
                return {k: datetime.fromisoformat(v) for k, v in raw.items()}
        except Exception:
            return {}
    return {}

def status():
    state = load_state()
    now = datetime.now(timezone.utc)
    # compute last alert age
    entries = []
    for k, v in state.items():
        age = (now - v).total_seconds()
        entries.append({'key': k, 'last_alert_age_seconds': age})
    return {'now': now.isoformat(), 'alerts': entries}

if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('--json', action='store_true')
    args = p.parse_args()
    s = status()
    if args.json:
        print(json.dumps(s, indent=2))
    else:
        print('Now:', s['now'])
        for e in s['alerts']:
            print(e['key'], 'age_sec=', int(e['last_alert_age_seconds']))
