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
