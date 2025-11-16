PythonAnywhere deployment guide
===============================

This guide explains how to run the forex-alert-system on PythonAnywhere.

Notes
- Free PythonAnywhere accounts cannot run long-running always-on processes. Use the Scheduled Tasks feature to run the script periodically (e.g. every 5 minutes) with `--once`.
- For truly 24/7 always-on, use a VPS (Oracle Always Free, AWS Lightsail, DigitalOcean) or a Raspberry Pi.

1) Upload repository to PythonAnywhere

- Use the Files tab to upload the project, or `git clone` into your home directory.

2) Set environment variables

- Web -> Environment Variables (or Bash console):
  - PUSHBULLET_TOKEN = your token
  - TWELVEDATA_API_KEY = your TwelveData API key

3) Install dependencies

- Open a Bash console on PythonAnywhere and create a venv (Python 3.8+ recommended):

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

4) Test locally on PythonAnywhere

```bash
python main.py --test-alert
python main.py --once
```

5) Schedule recurring checks (free)

- Go to the "Tasks" or "Scheduled tasks" page and add a task to run every 5 minutes:

```
/home/youruser/venv/bin/python /home/youruser/yourproject/main.py --once
```

6) Logs and state

- `logs/app.log` and `logs/alerts.log` will contain runtime and alert history. `state.json` stores cooldown timestamps.

7) Notes on 24/7 availability

- If you need real-time alerts (no 5-minute polling gaps), use an always-on VM (see `startup.sh`) and run `main.py` as a systemd service or inside screen/tmux.
