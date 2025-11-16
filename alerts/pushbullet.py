import requests
import logging

logger = logging.getLogger(__name__)

# PROVEN Pushbullet alert - keep logic but add error handling

def send_pushbullet_alert(message: str, token: str) -> bool:
    url = "https://api.pushbullet.com/v2/pushes"
    data = {"type": "note", "title": "📱 Forex Alert", "body": message}
    headers = {"Access-Token": token, "Content-Type": "application/json"}
    try:
        r = requests.post(url, json=data, headers=headers, timeout=10)
        r.raise_for_status()
        logger.info('Pushbullet alert sent')
        return True
    except requests.exceptions.HTTPError as e:
        logger.warning('Pushbullet HTTP error: %s %s', r.status_code if 'r' in locals() else None, e)
    except Exception as e:
        logger.exception('Pushbullet send failed: %s', e)
    return False

# Convenience test function
def send_test_alert(token: str) -> bool:
    return send_pushbullet_alert('✅ System Test Alert', token)
