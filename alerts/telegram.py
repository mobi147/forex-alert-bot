import requests

def send_alert(message):
    bot_token = "8244550979:AAHWr3a9Ph8yHyHdGgzdHg4fltdZUzLHFqg"
    chat_id = "6591548846"
    
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": f"📱 FOREX ALERT:\n{message}",
        "parse_mode": "HTML"
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        return response.status_code == 200
    except Exception as e:
        print(f"Telegram error: {e}")
        return False
