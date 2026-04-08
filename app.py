from flask import Flask, jsonify, render_template
from flask_cors import CORS
import random
import time
import threading
from datetime import datetime
import yfinance as yf

app = Flask(__name__)
CORS(app)

# --- DATA STORE ---
alerts = []
audit_trail = []
tick_feed = []
agent_log = []

# --- CONFIG ---
TRADERS = [f"T-{str(i).zfill(3)}" for i in range(1, 20)]
ASSETS = ["AAPL", "TSLA", "GOOGL", "MSFT", "AMZN"]
EXCHANGES = ["NYSE", "NASDAQ", "CBOE", "BATS"]
order_id_counter = [1000]
live_prices = {"AAPL": 175.0, "TSLA": 250.0, "GOOGL": 140.0, "MSFT": 380.0, "AMZN": 185.0}

# --- FETCH REAL PRICES ---
def fetch_real_prices():
    while True:
        try:
            for symbol in ASSETS:
                ticker = yf.Ticker(symbol)
                data = ticker.fast_info
                price = round(float(data.last_price), 2)
                if price and price > 0:
                    live_prices[symbol] = price
        except:
            pass
        time.sleep(30)

# --- TICK GENERATOR ---
def generate_tick():
    order_id_counter[0] += 1
    oid = order_id_counter[0]
    trader = random.choice(TRADERS)
    asset = random.choice(ASSETS)
    exchange = random.choice(EXCHANGES)
    order_type = random.choice(["BUY", "SELL"])
    quantity = random.randint(100, 10000)
    base_price = live_prices.get(asset, 100.0)
    price = round(base_price * random.uniform(0.998, 1.002), 2)
    action = random.choice(["PLACE", "CANCEL", "EXECUTE"])
    ts = datetime.utcnow().strftime("%H:%M:%S.%f")[:-3]

    tick = {
        "order_id": oid,
        "trader": trader,
        "asset": asset,
        "exchange": exchange,
        "type": order_type,
        "quantity": quantity,
        "price": price,
        "action": action,
        "timestamp": ts
    }
    tick_feed.append(tick)
    if len(tick_feed) > 50:
        tick_feed.pop(0)
    return tick

# --- MANIPULATION INJECTORS ---
def inject_spoofing():
    trader = random.choice(TRADERS)
    asset = random.choice(ASSETS)
    exchange = random.choice(EXCHANGES)
    base_price = live_prices.get(asset, 100.0)
    price = round(base_price * random.uniform(0.999, 1.001), 2)
    ts = datetime.utcnow().strftime("%H:%M:%S.%f")[:-3]
    quantity = random.randint(8000, 10000)
    order_id_counter[0] += 1
    oid = order_id_counter[0]

    tick = {
        "order_id": oid,
        "trader": trader,
        "asset": asset,
        "exchange": exchange,
        "type": "BUY",
        "quantity": quantity,
        "price": price,
        "action": "PLACE",
        "timestamp": ts,
        "flag": "SPOOFING"
    }
    tick_feed.append(tick)
    if len(tick_feed) > 50:
        tick_feed.pop(0)
    return tick

def inject_wash_trade():
    trader = random.choice(TRADERS)
    asset = random.choice(ASSETS)
    exchange = random.choice(EXCHANGES)
    base_price = live_prices.get(asset, 100.0)
    price = round(base_price * random.uniform(0.999, 1.001), 2)
    ts = datetime.utcnow().strftime("%H:%M:%S.%f")[:-3]
    quantity = random.randint(500, 2000)
    order_id_counter[0] += 1
    oid1 = order_id_counter[0]
    order_id_counter[0] += 1
    oid2 = order_id_counter[0]

    tick = {
        "order_id": f"{oid1}/{oid2}",
        "trader": trader,
        "asset": asset,
        "exchange": exchange,
        "type": "BUY+SELL",
        "quantity": quantity,
        "price": price,
        "action": "EXECUTE",
        "timestamp": ts,
        "flag": "WASH_TRADE"
    }
    tick_feed.append(tick)
    if len(tick_feed) > 50:
        tick_feed.pop(0)
    return tick

def inject_layering():
    trader = random.choice(TRADERS)
    asset = random.choice(ASSETS)
    exchange = random.choice(EXCHANGES)
    base_price = live_prices.get(asset, 100.0)
    price = round(base_price * random.uniform(0.999, 1.001), 2)
    ts = datetime.utcnow().strftime("%H:%M:%S.%f")[:-3]
    quantity = random.randint(5000, 9000)
    order_id_counter[0] += 1
    oid = order_id_counter[0]

    tick = {
        "order_id": oid,
        "trader": trader,
        "asset": asset,
        "exchange": exchange,
        "type": "BUY",
        "quantity": quantity,
        "price": price,
        "action": "PLACE",
        "timestamp": ts,
        "flag": "LAYERING",
        "layers": [round(price - i * 0.10, 2) for i in range(1, 5)]
    }
    tick_feed.append(tick)
    if len(tick_feed) > 50:
        tick_feed.pop(0)
    return tick

# --- AGENT REASONING ---
def agent_analyze(tick):
    flag = tick.get("flag")
    trader = tick["trader"]
    asset = tick["asset"]
    exchange = tick["exchange"]
    price = tick["price"]
    quantity = tick["quantity"]
    ts = tick["timestamp"]
    real_price = live_prices.get(asset, price)

    if flag == "SPOOFING":
        confidence = random.randint(87, 99)
        reasoning = (
            f"Trader {trader} placed an abnormally large BUY order of {quantity:,} units "
            f"on {asset} at ${price} (live market price: ${real_price}) on {exchange}. "
            f"Order-to-cancel ratio exceeds 91%. Price impact detected within 200ms. "
            f"Pattern consistent with spoofing — large order placed to move market, "
            f"cancellation expected before execution. "
            f"Confidence: {confidence}%. Action: FLAG FOR REGULATORY REVIEW."
        )
        severity = "CRITICAL"
        scheme = "SPOOFING"

    elif flag == "WASH_TRADE":
        confidence = random.randint(82, 96)
        reasoning = (
            f"Trader {trader} executed simultaneous BUY and SELL of {quantity:,} units "
            f"of {asset} at ${price} (live: ${real_price}) on {exchange}. "
            f"Both legs originated from same entity fingerprint. "
            f"No net position change — artificial volume inflation confirmed. "
            f"Matches wash trading under SEC Rule 10b-5. "
            f"Confidence: {confidence}%. Action: ESCALATE TO COMPLIANCE."
        )
        severity = "HIGH"
        scheme = "WASH TRADING"

    elif flag == "LAYERING":
        layers = tick.get("layers", [])
        confidence = random.randint(85, 97)
        reasoning = (
            f"Trader {trader} placed stacked BUY orders on {asset} across 4 price levels "
            f"({', '.join(['$'+str(l) for l in layers])}) on {exchange}. "
            f"Live market price: ${real_price}. Total exposure: {quantity:,} units. "
            f"Orders placed within 50ms — classic layering to fake deep market demand. "
            f"Confidence: {confidence}%. Action: FLAG FOR REGULATORY REVIEW."
        )
        severity = "CRITICAL"
        scheme = "LAYERING"
    else:
        return None

    alert = {
        "id": len(alerts) + 1,
        "timestamp": ts,
        "trader": trader,
        "asset": asset,
        "exchange": exchange,
        "scheme": scheme,
        "severity": severity,
        "confidence": confidence,
        "reasoning": reasoning,
        "order_id": tick["order_id"]
    }

    alerts.append(alert)
    audit_trail.append({
        "alert_id": alert["id"],
        "timestamp": ts,
        "trader": trader,
        "asset": asset,
        "scheme": scheme,
        "order_id": tick["order_id"],
        "price": price,
        "live_price": real_price,
        "quantity": quantity,
        "exchange": exchange,
        "confidence": f"{confidence}%",
        "status": "FLAGGED"
    })
    agent_log.append({
        "timestamp": ts,
        "message": f"[AGENT] Order #{tick['order_id']} → {scheme} detected on {asset} @ ${price} (live: ${real_price}). Confidence: {confidence}%."
    })

    if len(alerts) > 100: alerts.pop(0)
    if len(audit_trail) > 100: audit_trail.pop(0)
    if len(agent_log) > 50: agent_log.pop(0)

    return alert

# --- SIMULATION LOOP ---
def simulation_loop():
    while True:
        for _ in range(random.randint(3, 6)):
            generate_tick()
        roll = random.random()
        if roll < 0.25:
            agent_analyze(inject_spoofing())
        elif roll < 0.45:
            agent_analyze(inject_wash_trade())
        elif roll < 0.55:
            agent_analyze(inject_layering())
        time.sleep(2)

# --- ROUTES ---
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/ticks")
def get_ticks():
    return jsonify(tick_feed[-20:])

@app.route("/api/alerts")
def get_alerts():
    return jsonify(alerts[-20:])

@app.route("/api/audit")
def get_audit():
    return jsonify(audit_trail[-20:])

@app.route("/api/agent-log")
def get_agent_log():
    return jsonify(agent_log[-10:])

@app.route("/api/stats")
def get_stats():
    schemes = {"SPOOFING": 0, "WASH TRADING": 0, "LAYERING": 0}
    for a in alerts:
        if a["scheme"] in schemes:
            schemes[a["scheme"]] += 1
    return jsonify({
        "total_alerts": len(alerts),
        "schemes": schemes,
        "ticks_processed": len(tick_feed),
        "live_prices": live_prices
    })

@app.route("/api/trigger-attack")
def trigger_attack():
    scheme = random.choice(["SPOOFING", "WASH_TRADE", "LAYERING"])
    if scheme == "SPOOFING":
        agent_analyze(inject_spoofing())
    elif scheme == "WASH_TRADE":
        agent_analyze(inject_wash_trade())
    else:
        agent_analyze(inject_layering())
    return jsonify({"status": "attack triggered", "scheme": scheme})

@app.route("/api/export-audit")
def export_audit():
    from flask import Response
    import csv, io
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=[
        "alert_id","timestamp","trader","asset","scheme",
        "order_id","price","live_price","quantity","exchange","confidence","status"
    ])
    writer.writeheader()
    writer.writerows(audit_trail)
    return Response(output.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment;filename=audit_trail.csv"})

# --- START ---
if __name__ == "__main__":
    threading.Thread(target=fetch_real_prices, daemon=True).start()
    threading.Thread(target=simulation_loop, daemon=True).start()
    app.run(debug=False, port=5000)