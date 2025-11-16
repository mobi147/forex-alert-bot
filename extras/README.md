Forex Alert System

Structure:
- main.py: Runner (keeps the proven loop structure)
- config.yaml: Settings
- alerts/telegram.py: Proven Telegram alert function (unchanged)
- data/forex.py: Proven TwelveData fetcher (unchanged)
- patterns/detector.py: Implemented RSI/EMA/Breakout patterns

Usage:
1. Install dependencies:

```bash
python -m venv venv
source venv/Scripts/activate
pip install -r requirements.txt
```

2. Edit `config.yaml` and set your Pushbullet token (or set env var `PUSHBULLET_TOKEN`).
	Example `config.yaml` includes `pushbullet.access_token` placeholder. For security prefer environment variables on cloud hosts.
3. Run:

```bash
python main.py
```

Test Pushbullet alert (set `PUSHBULLET_TOKEN` env or put token in `config.yaml` pushbullet.access_token):

```bash
python main.py --test-alert
```

Deployment notes:
- PythonAnywhere: put `PUSHBULLET_TOKEN` and `TWELVEDATA_API_KEY` in Web -> Environment variables. Use the scheduler to run `python main.py --once` every 5 minutes (free) or use an always-on task for continuous running.
- For a VPS/Raspberry Pi: run as a systemd service or inside a screen/tmux session. Ensure the working directory is the project root and `PUSHBULLET_TOKEN` is exported in the service environment.

State and durability:
- The system stores alert cooldown timestamps in `state.json` in the project folder to avoid duplicate alerts across restarts.

Notes:
- The pattern detection code was kept unchanged and still reads raw TwelveData JSON. The alert system was replaced with Pushbullet and includes cooldown, state persistence, error handling, and a test-alert command.

Deployment notes:
- PythonAnywhere: run `python main.py --once` via scheduled tasks (free). For continuous 24/7 you need an always-on plan or a VPS.
- Set the `PUSHBULLET_TOKEN` environment variable in your cloud host (or paste into `config.yaml`, not recommended).
- Replace TwelveData API key in `config.yaml` with your key.
