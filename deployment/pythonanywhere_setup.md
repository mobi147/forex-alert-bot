PythonAnywhere detailed setup (step-by-step)

1) Create account
- Sign up at https://www.pythonanywhere.com/

2) Upload project files
- Methods:
  - Use the Files tab to upload the zip of this project, then extract
  - Or use Bash console and `git clone` if you store code in a repo

3) Create virtualenv and install deps
- Open a Bash console on PythonAnywhere

```bash
cd ~/yourprojectdir
python3.8 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

4) Configure environment variables
- In the Web or Consoles -> Environment variables set:
  - PUSHBULLET_TOKEN
  - TWELVEDATA_API_KEY

5) Test locally in Bash console

```bash
source venv/bin/activate
python main.py --test-alert
python main.py --once
```

6) Schedule recurring task (free accounts)
- Go to the "Tasks" -> "Add a new scheduled task"
- Command:

```
/home/yourusername/venv/bin/python /home/yourusername/yourproject/main.py --once
```
- Set it to run every 5 minutes to simulate continuous monitoring.

7) Optional: Configure web app for dashboard
- Go to Web -> Add a new web app
- Choose Manual configuration -> Python 3.8
- Set Working directory to your project folder
- WSGI configuration file: edit and point to `deployment/wsgi.py`
- Ensure virtualenv path is set to your `venv` created above
- Reload web app; open the provided URL to view the dashboard

8) Logs and health
- Check `logs/app.log` and `logs/alerts.log` for runtime and alert history
- `state.json` stores cooldown timestamps and `alerts_history.csv` stores alert records
- `heartbeat.json` used by the dashboard to show last run

9) Auto-recovery
- For free PythonAnywhere: scheduled tasks ensure the script is run every 5 minutes even if it crashed
- For true always-on: deploy to VPS or Raspberry Pi and use `deployment/startup.sh` or a `systemd` unit (examples provided on request)

*** End of guide
