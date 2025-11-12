import yfinance as yf, pandas as pd, datetime as dt, pytz

def get_premarket_low_and_vwap(date=dt.date.today()):
    start = dt.datetime.combine(date, dt.time(14, 0))  # 14:00 CEST
    end   = dt.datetime.combine(date, dt.time(14, 29))
    df = yf.download('AMD', start=start, end=end, interval='1m', progress=False)
    if df.empty:
        raise RuntimeError("No pre-market data")
    low  = float(df['Low'].min())
    vwap = float((df['Close'] * df['Volume']).sum() / df['Volume'].sum())
    return low, vwap

def yesterday_close():
    return float(yf.Ticker('AMD').history(period='2d')['Close'][-2])

def get_10y_yield():
    tnx = yf.Ticker('^TNX').history(period='1d', interval="1m")
    return float(tnx['Close'].iloc[-1]) / 100
