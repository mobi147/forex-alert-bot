import requests

# PROVEN FOREX DATA (DON'T CHANGE)

def get_forex_data(symbol, interval='5min', api_key='demo'):
    url = f"https://api.twelvedata.com/time_series?symbol={symbol}&interval={interval}&apikey={api_key}"
    r = requests.get(url, timeout=10)
    return r.json()
