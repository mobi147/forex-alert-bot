import time
import yaml
import logging
import os
import json
import time
from datetime import datetime, timezone, timedelta
from alerts.pushbullet import send_pushbullet_alert, send_test_alert
from data.forex import get_forex_data
from patterns.detector import detect_patterns
from utils.cooldown import CooldownManager
from utils.logger import setup_logging
import csv

# Load config
with open('config.yaml', 'r') as f:
    cfg = yaml.safe_load(f)

# setup logging (after cfg available)
setup_logging(cfg.get('logging', {}).get('level', 'INFO'))
alerts_logger = logging.getLogger('alerts')

# load pattern config
try:
    with open('pattern_config.yaml', 'r') as fpc:
        import yaml as _yaml
        PATTERN_CFG = _yaml.safe_load(fpc)
except Exception:
    PATTERN_CFG = None

PAIRS = cfg.get('forex', {}).get('pairs', ['EUR/USD', 'GBP/USD', 'USD/JPY'])
INTERVAL = cfg.get('forex', {}).get('interval', '5min')
CHECK_INTERVAL = cfg.get('check_interval_seconds', 60)
PUSH_TOKEN = os.getenv('PUSHBULLET_TOKEN') or cfg.get('pushbullet', {}).get('access_token')
API_KEY = cfg.get('forex', {}).get('api_key', 'demo')
COOLDOWN_MINUTES = cfg.get('alerts', {}).get('cooldown_minutes', 180)

logging.basicConfig(level=getattr(logging, cfg.get('logging', {}).get('level', 'INFO')))
logger = logging.getLogger('forex-alert-system')

# PROVEN FOREX DATA (DON'T CHANGE)
def get_forex_data_proven(symbol, interval='5min'):
    from data.forex import get_forex_data as proven_get
    return proven_get(symbol, interval=interval, api_key=API_KEY)


def run_once():
    """Run a single monitoring iteration for all pairs (safe to call from webhook).
    Sends alerts, records history and updates heartbeat. Returns a summary dict.
    """
    summary = {'checked': 0, 'alerts_sent': 0, 'errors': []}
    pairs = PAIRS
    for pair in pairs:
        try:
            data = get_forex_data_proven(pair, interval=INTERVAL)
            patterns = detect_patterns(data)
            summary['checked'] += 1
            for p in patterns:
                try:
                    # check pattern_config
                    if PATTERN_CFG:
                        enabled = False
                        for item in PATTERN_CFG.get('patterns', []):
                            if item.get('name') == p.get('name'):
                                enabled = item.get('enabled', True)
                                break
                        if not enabled:
                            continue

                    if not cool.can_alert(pair, p['name']):
                        continue
                    now = datetime.now(timezone.utc)
                    message = f"🚨 PATTERN: {pair} {INTERVAL} - {p['name']} | {p.get('desc','')}\nPrice: {data.get('values',[{}])[0].get('close','N/A')}\nTime: {now.isoformat()}"
                    token = PUSH_TOKEN
                    if not token:
                        raise RuntimeError('Pushbullet token not configured')
                    ok = send_pushbullet_alert(message, token)
                    # record history
                    try:
                        with open(HISTORY_FILE, 'a', newline='', encoding='utf-8') as hf:
                            w = csv.writer(hf)
                            w.writerow([now.isoformat(), pair, p.get('name'), p.get('desc',''), ok])
                    except Exception:
                        logger.exception('Failed to write history')

                    if ok:
                        alerts_logger.info('%s | %s | %s', pair, p.get('name'), p.get('desc',''))
                        cool.record_alert(pair, p['name'])
                        summary['alerts_sent'] += 1
                except Exception as e:
                    logger.exception('Error handling pattern %s for %s: %s', p.get('name'), pair, e)
                    summary['errors'].append(str(e))
        except Exception as e:
            logger.exception('Error processing pair %s: %s', pair, e)
            summary['errors'].append(str(e))

    # write heartbeat
    try:
        hb = {
            'last_run': datetime.now(timezone.utc).isoformat(),
            'last_success': datetime.now(timezone.utc).isoformat(),
            'pairs_checked': len(pairs)
        }
        with open(os.path.join(os.path.dirname(__file__), 'heartbeat.json'), 'w', encoding='utf-8') as hf:
            json.dump(hb, hf)
    except Exception:
        logger.exception('Failed to write heartbeat')

    return summary


cool = CooldownManager(cooldown_minutes=COOLDOWN_MINUTES)

# alert history file
HISTORY_FILE = os.path.join(os.path.dirname(__file__), 'alerts_history.csv')
if not os.path.exists(HISTORY_FILE):
    with open(HISTORY_FILE, 'w', newline='', encoding='utf-8') as hf:
        w = csv.writer(hf)
        w.writerow(['timestamp_iso', 'pair', 'pattern', 'desc', 'sent'])


# PROVEN MAIN LOOP (KEEP STRUCTURE)
def monitor_forex():
    pairs = PAIRS
    last_alert = {}  # kept by CooldownManager
    while True:
        for pair in pairs:
            try:
                data = get_forex_data_proven(pair, interval=INTERVAL)
                patterns = detect_patterns(data)
                for p in patterns:
                    key = f"{pair}:{p['name']}"
                    now = datetime.now(timezone.utc)
                    # check pattern_config to see if enabled
                    if PATTERN_CFG:
                        enabled = False
                        for item in PATTERN_CFG.get('patterns', []):
                            if item.get('name') == p.get('name'):
                                enabled = item.get('enabled', True)
                                break
                        if not enabled:
                            logger.info('Pattern %s disabled in pattern_config.yaml', p.get('name'))
                            continue

                    if not cool.can_alert(pair, p['name']):
                        logger.info('Skipping alert for %s %s due to cooldown', pair, p['name'])
                        continue
                    message = f"🚨 PATTERN: {pair} {INTERVAL} - {p['name']} | {p.get('desc','')}\nPrice: {data.get('values',[{}])[0].get('close','N/A')}\nTime: {now.isoformat()}"
                    token = PUSH_TOKEN
                    if not token:
                        logger.error('Pushbullet token not configured; set PUSHBULLET_TOKEN env or config')
                        continue
                    ok = send_pushbullet_alert(message, token)
                    # record history
                    try:
                        with open(HISTORY_FILE, 'a', newline='', encoding='utf-8') as hf:
                            w = csv.writer(hf)
                            w.writerow([now.isoformat(), pair, p.get('name'), p.get('desc',''), ok])
                    except Exception:
                        logger.exception('Failed to write history')

                    if ok:
                        logger.info('Sent alert for %s %s', pair, p['name'])
                        alerts_logger.info('%s | %s | %s', pair, p.get('name'), p.get('desc',''))
                        cool.record_alert(pair, p['name'])
                    else:
                        logger.warning('Failed to send alert for %s %s', pair, p['name'])
            except Exception as e:
                logger.exception('Error processing pair %s: %s', pair, e)
        # update heartbeat
        try:
            hb = {
                'last_run': datetime.now(timezone.utc).isoformat(),
                'last_success': datetime.now(timezone.utc).isoformat(),
                'pairs_checked': len(pairs)
            }
            with open(os.path.join(os.path.dirname(__file__), 'heartbeat.json'), 'w', encoding='utf-8') as hf:
                json.dump(hb, hf)
        except Exception:
            logger.exception('Failed to write heartbeat')
        time.sleep(CHECK_INTERVAL)

def send_system_test():
    token = PUSH_TOKEN
    if not token:
        logger.error('Pushbullet token not configured; set PUSHBULLET_TOKEN env or config')
        return
    ok = send_test_alert(token)
    if ok:
        logger.info('System test alert sent')
    else:
        logger.error('System test alert failed')

if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('--test-alert', action='store_true', help='Send a test Pushbullet alert and exit')
    p.add_argument('--once', action='store_true', help='Run one iteration and exit')
    args = p.parse_args()

    if args.test_alert:
        send_system_test()
        exit(0)

    if args.once:
        # single run for all pairs
        for pair in PAIRS:
            try:
                data = get_forex_data_proven(pair, interval=INTERVAL)
                patterns = detect_patterns(data)
                print('Patterns for', pair, patterns)
            except Exception as e:
                logger.exception('Once-run failed for %s: %s', pair, e)
        exit(0)

    monitor_forex()
