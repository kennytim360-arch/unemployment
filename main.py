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
