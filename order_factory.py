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
