import os
import time
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
# Em dev, habilita CORS amplo. Em prod, ajuste origins.
CORS(app, resources={r"/api/*": {"origins": "*"}})

API_KEY = os.getenv("API_KEY", "dev-key-123")
SERVICES = {
    "sales": os.getenv("SALES_URL", "http://127.0.0.1:5001"),
    "forecast": os.getenv("FORECAST_URL", "http://127.0.0.1:5002"),
}
TIMEOUT = (2, 5)  # (connect, read) segundos

def require_api_key(func):
    def wrapper(*args, **kwargs):
        api_key = request.headers.get("X-API-Key")
        if api_key != API_KEY:
            return jsonify({"error": "unauthorized"}), 401
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

def hlc_now():
    return f"ts={int(time.time()*1000)}:c=0"

@app.get("/health")
def health():
    return {"status": "ok", "hlc": hlc_now()}

@app.get("/api/sales")
@require_api_key
def proxy_sales():
    store_id = request.args.get("store_id", "A01")
    try:
        r = requests.get(f"{SERVICES['sales']}/sales",
                         params={"store_id": store_id},
                         headers={"X-HLC": hlc_now()},
                         timeout=TIMEOUT)
        r.raise_for_status()
        return r.json(), 200
    except requests.RequestException as e:
        return {"error": "sales_upstream_failed", "detail": str(e)}, 502

@app.post("/api/forecast")
@require_api_key
def proxy_forecast():
    payload = request.get_json(silent=True) or {}
    store_id = payload.get("store_id")
    horizon = payload.get("horizon", 7)
    if not store_id or not isinstance(horizon, int) or horizon <= 0:
        return {"error": "bad_request", "hint": "store_id (str) e horizon (int>0) são obrigatórios"}, 400

    try:
        sales_resp = requests.get(f"{SERVICES['sales']}/sales",
                                  params={"store_id": store_id},
                                  headers={"X-HLC": hlc_now()},
                                  timeout=TIMEOUT)
        sales_resp.raise_for_status()
        sales = sales_resp.json().get("series", [])

        fc_resp = requests.post(f"{SERVICES['forecast']}/predict",
                                json={"store_id": store_id, "horizon": horizon, "series": sales},
                                headers={"X-HLC": hlc_now()},
                                timeout=TIMEOUT)
        fc_resp.raise_for_status()
        return fc_resp.json(), 200
    except requests.RequestException as e:
        return {"error": "forecast_upstream_failed", "detail": str(e)}, 502

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    host = os.getenv("HOST", "0.0.0.0")
    app.run(port=port, host=host)
