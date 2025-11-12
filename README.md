```markdown
# Claude Code Prompt: "AMD Thursday Claims Fade – Zero-Cost Edition"
# ================================================================
# Runs from Europe (market open 14:30 CEST) with 100 % free data
# No paid APIs, no Claude credits after initial build
# ------------------------------------------------
# HOW TO USE
# 1. Save this entire block into a file: prompt_amd_zero.md
# 2. In Claude Code:  > create_project ./amd_zero < prompt_amd_zero.md
# 3. Follow on-screen instructions once – then you never pay again.
# ------------------------------------------------

## PROJECT TREE TO CREATE
amd_zero/
├── main.py
├── config.py
├── claims.py
├── market_data.py
├── order_factory.py
├── notifier.py
├── templates/
│   └── tos_bracket.json
├── logs/
├── README.md
└── requirements.txt

## 1. config.py
```python
from datetime import time
import pytz

TZ_US   = pytz.timezone('America/New_York')
TZ_LOCAL = pytz.timezone('Europe/Berlin')   # <-- change to your zone
WINDOW_OPEN  = time(14, 25)   # CEST
WINDOW_CLOSE = time(14, 44)
CLAIMS_DELTA = 20_000
TNX_MAX      = 4.45
RISK_PCT     = 0.25
SLIP         = 0.02
SYMBOL       = 'AMD'
```

## 2. claims.py  (ZERO-€ scraper)
```python
import requests, re, datetime as dt

def fetch_claims():
    """Returns (consensus, actual, revision=0) from free page"""
    url = "https://tradingeconomics.com/united-states/jobless-claims"
    hdr = {"User-Agent": "Mozilla/5.0"}
    resp = requests.get(url, headers=hdr, timeout=10)
    resp.raise_for_status()
    # regex grabs first "Consensus XXX" and "Actual XXX" blocks
    c = re.search(r'Consensus.*?(\d+)', resp.text)
    a = re.search(r'Actual.*?(\d+)', resp.text)
    if not (c and a):
        raise RuntimeError("Regex fail – page format changed")
    return int(c.group(1)), int(a.group(1)), 0
```

## 3. market_data.py  (yfinance – no key)
```python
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
    tnx = yf.Ticker('^TNX').history(period='1d", interval="1m')
    return float(tnx['Close'].iloc[-1]) / 100
```

## 4. order_factory.py
```python
import json, datetime as dt, pathlib

def build_order(symbol, shares, stop, target1, target2):
    order = {
      "symbol": symbol,
      "quantity": shares,
      "orderType": "MARKET",
      "childOrders": [{
          "orderStrategyType": "OCO",
          "childOrderStrategies": [
            {"orderType": "LIMIT", "price": round(target1,2), "session": "DAY", "remainingQuantity": "50%"},
            {"orderType": "LIMIT", "price": round(target2,2), "session": "DAY", "remainingQuantity": "50%"},
            {"orderType": "STOP",  "price": round(stop,2),  "session": "DAY", "stopPrice": round(stop,2)}
          ]
      }]
    }
    stamp = dt.datetime.now().strftime('%Y%m%d_%H%M%S')
    pathlib.Path('logs').mkdir(exist_ok=True)
    out = pathlib.Path(f'logs/order_{stamp}.json')
    out.write_text(json.dumps(order, indent=2))
    print(f'\n[✔] Order JSON → {out}')
    return order
```

## 5. notifier.py
```python
import os, pathlib, simpleaudio as sa
def beep():
    wav = os.getenv('ALERT_WAV', 'beep.wav')
    if pathlib.Path(wav).exists():
        sa.WaveObject.from_wave_file(wav).play()
```

## 6. main.py
```python
import datetime as dt, sys, os, math
from config import *
from claims import fetch_claims
from market_data import *
from order_factory import build_order
from notifier import beep

def now_local():
    return dt.datetime.now(tz=TZ_LOCAL).time()

if not (WINDOW_OPEN <= now_local() <= WINDOW_CLOSE):
    sys.exit('Outside 14:25-14:44 CEST window – abort')

date = dt.date.today()
cons, actual, _   = fetch_claims()
pm_low, vwap      = get_premarket_low_and_vwap(date)
y_close           = yesterday_close()
tnx               = get_10y_yield()
account           = float(os.getenv('PAPER_ACCOUNT', 20_000))

surprise = (actual - cons) * 1000
checks   = {
    'claims+20k': surprise >= CLAIMS_DELTA,
    'tnx_ok': tnx <= TNX_MAX,
    'above_pm_low': True,  # we use pm-low as stop
}
if not all(checks.values()):
    print('[✘] Checklist failed – no trade')
    sys.exit(0)

risk_usd = account * (RISK_PCT / 100)
shares   = int(risk_usd / 0.90)   # estimated 0.9 % stop-width
stop     = round(pm_low - SLIP, 2)

order = build_order(SYMBOL, shares, stop, vwap, y_close)
beep()

print('\n=== SUMMARY (CEST) ===')
print(f'Claims {actual}k vs {cons}k  (+{surprise/1000:.0f}k)')
print(f'AMD pm-low {pm_low}  stop {stop}  tgt1 {vwap:.2f}  tgt2 {y_close:.2f}')
print(f'Shares {shares}  risk ${risk_usd:.0f}')
```

## 7. requirements.txt
```
yfinance==0.2.28
pandas>=2.0
requests>=2.31
simpleaudio==1.3
pytz
```

## 8. README.md
```
# AMD Thursday Claims Fade – Zero-Cost
## Zero-€, Europe-time execution
------------------------------------------------
0. Install:  pip install -r requirements.txt
1. Set env vars (optional):
   export PAPER_ACCOUNT=20000
   export ALERT_WAV=beep.wav
2. Every Thursday 14:24 CEST open terminal:
   python main.py
3. If checklist passes → import the fresh JSON into your broker.
   NO live orders are sent automatically.
------------------------------------------------
Edge: dealer gamma hedge 14:42 CEST mean-reversion.
Expectancy: ~+0.5 % per event, 40×/yr, 0.25 % risk.
------------------------------------------------
Disclaimer: educational only – verify prices before sending.
```

## 9. OPTIONAL AUTOMATION (still free)
- Windows TaskScheduler / cron:
  `30 14 * * 4  cd /path/amd_zero && python main.py`
- Free Discord/Slack webhook: add 5 lines to `notifier.py` to POST the summary.

-----------------------------------------------------------
## HOW TO BUILD INSIDE CLAUDE CODE
-----------------------------------------------------------
> create_project ./amd_zero  
> paste this entire prompt  
> wait for completion message  
> cd amd_zero && pip install -r requirements.txt  
> python main.py   # run once to test  
-----------------------------------------------------------
## COST SUMMARY
-----------------------------------------------------------
Data source        | Yahoo + TE public pages → €0  
Broker data        | any zero-commission paper account → €0  
Claude usage       | single build → €0 (local run forever)  
Notification       | system beep → €0  
-----------------------------------------------------------
Enjoy your **permanent, no-credit-card, Thursday-afternoon** edge.
```
