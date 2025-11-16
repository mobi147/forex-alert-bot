import os
import json
from datetime import datetime, timedelta, timezone

STATE_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'state.json')


class CooldownManager:
    def __init__(self, cooldown_minutes: int = 180):
        self.cooldown = timedelta(minutes=cooldown_minutes)
        self.state = self._load_state()

    def _load_state(self):
        if os.path.exists(STATE_FILE):
            try:
                with open(STATE_FILE, 'r') as f:
                    raw = json.load(f)
                    return {k: datetime.fromisoformat(v) for k, v in raw.items()}
            except Exception:
                return {}
        return {}

    def _save_state(self):
        try:
            serial = {k: v.isoformat() for k, v in self.state.items()}
            with open(STATE_FILE, 'w') as f:
                json.dump(serial, f)
        except Exception:
            pass

    def can_alert(self, pair: str, pattern_name: str) -> bool:
        key = f"{pair}:{pattern_name}"
        ts = self.state.get(key)
        if not ts:
            return True
        return datetime.now(timezone.utc) - ts >= self.cooldown

    def record_alert(self, pair: str, pattern_name: str):
        key = f"{pair}:{pattern_name}"
        self.state[key] = datetime.now(timezone.utc)
        self._save_state()
