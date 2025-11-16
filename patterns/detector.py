import pandas as pd
import numpy as np
from typing import Tuple


def _json_to_df(json_data: dict) -> pd.DataFrame:
    """Convert TwelveData 'time_series' JSON to a chronological DataFrame (oldest -> newest)."""
    values = json_data.get('values', [])
    if not values:
        return pd.DataFrame()
    df = pd.DataFrame(values)
    if 'datetime' in df.columns:
        df['datetime'] = pd.to_datetime(df['datetime'])
        df = df.sort_values('datetime').reset_index(drop=True)
    else:
        df = df.iloc[::-1].reset_index(drop=True)
    return df


# Helper indicators


def rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    up = delta.clip(lower=0)
    down = -1 * delta.clip(upper=0)
    ma_up = up.ewm(com=period-1, adjust=False).mean()
    ma_down = down.ewm(com=period-1, adjust=False).mean()
    rs = ma_up / ma_down
    return 100 - (100 / (1 + rs))


def ema(series: pd.Series, span: int) -> pd.Series:
    return series.ewm(span=span, adjust=False).mean()


# PATTERN: RSI under 30 (oversold)


def pattern_rsi_under_30(json_data) -> Tuple[bool, str]:
    df = _json_to_df(json_data)
    if df.empty or len(df) < 15:
        return False, ''
    df['close'] = pd.to_numeric(df['close'], errors='coerce')
    rs = rsi(df['close'], period=14)
    if rs.iloc[-1] < 30:
        return True, f"RSI={rs.iloc[-1]:.2f}"
    return False, ''


# PATTERN: EMA 9 crosses EMA 21


def pattern_ema_crossover(json_data) -> Tuple[bool, str]:
    df = _json_to_df(json_data)
    if df.empty or len(df) < 25:
        return False, ''
    df['close'] = pd.to_numeric(df['close'], errors='coerce')
    close = df['close']
    e9 = ema(close, span=9)
    e21 = ema(close, span=21)
    if len(e9) < 2:
        return False, ''
    prev = e9.iloc[-2] - e21.iloc[-2]
    curr = e9.iloc[-1] - e21.iloc[-1]
    if prev <= 0 and curr > 0:
        return True, f"EMA9={e9.iloc[-1]:.5f} EMA21={e21.iloc[-1]:.5f}"
    return False, ''


# PATTERN: Price breaks 20-period high


def pattern_breaks_20_high(json_data) -> Tuple[bool, str]:
    df = _json_to_df(json_data)
    if df.empty or len(df) < 22:
        return False, ''
    df['close'] = pd.to_numeric(df['close'], errors='coerce')
    df['high'] = pd.to_numeric(df['high'], errors='coerce')
    high_roll = df['high'].shift(1).rolling(20).max()
    curr_close = df['close'].iloc[-1]
    prev_high = high_roll.iloc[-1]
    if pd.notna(prev_high) and curr_close > prev_high:
        return True, f"Close={curr_close:.5f} broke {prev_high:.5f}"
    return False, ''


def detect_patterns(json_data):
    matches = []
    ok, desc = pattern_rsi_under_30(json_data)
    if ok:
        matches.append({'name': 'RSI under 30', 'desc': desc})
    ok, desc = pattern_ema_crossover(json_data)
    if ok:
        matches.append({'name': 'EMA9>EMA21', 'desc': desc})
    ok, desc = pattern_breaks_20_high(json_data)
    if ok:
        matches.append({'name': '20-high breakout', 'desc': desc})
    return matches
import pandas as pd
import numpy as np

# Helper indicators

def rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    up = delta.clip(lower=0)
    down = -1 * delta.clip(upper=0)
    ma_up = up.ewm(com=period-1, adjust=False).mean()
    ma_down = down.ewm(com=period-1, adjust=False).mean()
    rs = ma_up / ma_down
    return 100 - (100 / (1 + rs))


def ema(series: pd.Series, span: int) -> pd.Series:
    return series.ewm(span=span, adjust=False).mean()


# PATTERN: RSI under 30 (oversold)

def pattern_rsi_under_30(json_data) -> (bool, str):
    # json_data is from TwelveData time_series endpoint
    values = json_data.get('values', [])
    if len(values) < 15:
        return False, ''
    df = pd.DataFrame(values)
    df['close'] = pd.to_numeric(df['close'], errors='coerce')
    rs = rsi(df['close'], period=14)
    if rs.iloc[-1] < 30:
        return True, f"RSI={rs.iloc[-1]:.2f}"
    return False, ''


# PATTERN: EMA 9 crosses EMA 21

def pattern_ema_crossover(json_data) -> (bool, str):
    values = json_data.get('values', [])
    if len(values) < 25:
        return False, ''
    df = pd.DataFrame(values)
    df['close'] = pd.to_numeric(df['close'], errors='coerce')
    close = df['close']
    e9 = ema(close, span=9)
    e21 = ema(close, span=21)
    if len(e9) < 2:
        return False, ''
    prev = e9.iloc[-2] - e21.iloc[-2]
    curr = e9.iloc[-1] - e21.iloc[-1]
    if prev <= 0 and curr > 0:
        return True, f"EMA9={e9.iloc[-1]:.5f} EMA21={e21.iloc[-1]:.5f}"
    return False, ''


# PATTERN: Price breaks 20-period high

def pattern_breaks_20_high(json_data) -> (bool, str):
    values = json_data.get('values', [])
    if len(values) < 22:
        return False, ''
    df = pd.DataFrame(values)
    df['close'] = pd.to_numeric(df['close'], errors='coerce')
    df['high'] = pd.to_numeric(df['high'], errors='coerce')
    high_roll = df['high'].shift(1).rolling(20).max()
    curr_close = df['close'].iloc[-1]
    prev_high = high_roll.iloc[-1]
    if pd.notna(prev_high) and curr_close > prev_high:
        return True, f"Close={curr_close:.5f} broke {prev_high:.5f}"
    return False, ''


def detect_patterns(json_data):
    matches = []
    ok, desc = pattern_rsi_under_30(json_data)
    if ok:
        matches.append({'name': 'RSI under 30', 'desc': desc})
    ok, desc = pattern_ema_crossover(json_data)
    if ok:
        matches.append({'name': 'EMA9>EMA21', 'desc': desc})
    ok, desc = pattern_breaks_20_high(json_data)
    if ok:
        matches.append({'name': '20-high breakout', 'desc': desc})
    return matches
