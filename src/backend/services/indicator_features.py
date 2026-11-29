"""Indicator implementation shared with the original LSTM classifier; no ML imports."""
import numpy as np
import pandas as pd
from config import (RSI_PERIOD, MACD_FAST, MACD_SLOW, MACD_SIGNAL, BB_PERIOD, STOCH_K_PERIOD, STOCH_D_PERIOD, ATR_PERIOD, WILLIAMS_R_PERIOD, EMA_FAST, EMA_MID, EMA_SLOW)

def _rsi(series, period=None):
    if period is None:
        period = RSI_PERIOD
    delta = series.diff()
    gain  = delta.clip(lower=0).rolling(period).mean()
    loss  = (-delta.clip(upper=0)).rolling(period).mean()
    return 100 - (100 / (1 + gain / (loss + 1e-9)))


def _macd(series, fast=None, slow=None, sig=None):
    if fast is None:
        fast = MACD_FAST
    if slow is None:
        slow = MACD_SLOW
    if sig is None:
        sig = MACD_SIGNAL
    ema_f  = series.ewm(span=fast, adjust=False).mean()
    ema_s  = series.ewm(span=slow, adjust=False).mean()
    line   = ema_f - ema_s
    signal = line.ewm(span=sig, adjust=False).mean()
    return line, signal


def _bollinger_pct(series, period=None):
    if period is None:
        period = BB_PERIOD
    sma   = series.rolling(period).mean()
    std   = series.rolling(period).std()
    upper = sma + 2 * std
    lower = sma - 2 * std
    return (series - lower) / ((upper - lower).replace(0, np.nan))


def _stochastic(high, low, close, k=None, d=None):
    """Stochastic Oscillator %K and %D"""
    if k is None:
        k = STOCH_K_PERIOD
    if d is None:
        d = STOCH_D_PERIOD
    lowest_low   = low.rolling(k).min()
    highest_high = high.rolling(k).max()
    k_pct = 100 * (close - lowest_low) / (highest_high - lowest_low + 1e-9)
    d_pct = k_pct.rolling(d).mean()
    return k_pct, d_pct


def _atr(high, low, close, period=None):
    """Average True Range — normalised by close"""
    if period is None:
        period = ATR_PERIOD
    tr = pd.concat([
        high - low,
        (high - close.shift(1)).abs(),
        (low  - close.shift(1)).abs()
    ], axis=1).max(axis=1)
    return tr.rolling(period).mean() / (close + 1e-9)


def _williams_r(high, low, close, period=None):
    """Williams %R"""
    if period is None:
        period = WILLIAMS_R_PERIOD
    hh = high.rolling(period).max()
    ll = low.rolling(period).min()
    return -100 * (hh - close) / (hh - ll + 1e-9)


def _build_features(df):
    """
    Build 18 technical indicators from df with columns [close, high, low].
    KEY: does NOT reset_index — preserves the original integer index so that
    the caller can align labels using the same index positions.
    """
    c = df['close']
    h = df['high']
    l = df['low']

    f = pd.DataFrame(index=df.index)

    # Trend
    f['ema_9']    = c.ewm(span=EMA_FAST,  adjust=False).mean()
    f['ema_21']   = c.ewm(span=EMA_MID, adjust=False).mean()
    f['ema_50']   = c.ewm(span=EMA_SLOW, adjust=False).mean()
    f['ema_diff'] = f['ema_9'] - f['ema_21']            # golden/death cross proxy

    # Momentum
    f['rsi_14']    = _rsi(c, 14)
    macd, macd_sig = _macd(c)
    f['macd']      = macd
    f['macd_sig']  = macd_sig
    f['macd_hist'] = macd - macd_sig

    # Stochastic
    stoch_k, stoch_d = _stochastic(h, l, c)
    f['stoch_k'] = stoch_k
    f['stoch_d'] = stoch_d

    # Williams %R
    f['williams_r'] = _williams_r(h, l, c, 14)

    # Volatility
    f['bb_pct'] = _bollinger_pct(c, 20)
    f['atr']    = _atr(h, l, c, 14)

    # Returns (past only — no look-ahead)
    f['ret_1'] = c.pct_change(1)
    f['ret_3'] = c.pct_change(3)
    f['ret_5'] = c.pct_change(5)

    # Intraday spread
    f['hl_spread'] = (h - l) / (c + 1e-9)

    # Drop NaN warmup rows but KEEP original index — do NOT reset_index
    return f.dropna()


