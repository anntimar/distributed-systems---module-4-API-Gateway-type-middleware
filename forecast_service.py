from flask import Flask, request, jsonify

app = Flask(__name__)

def moving_average(series, window):
    if not series or window <= 0:
        return []
    out = []
    for i in range(len(series)):
        w = series[max(0, i-window+1):i+1]
        out.append(sum(w)/len(w))
    return out

@app.post("/predict")
def predict():
    data = request.get_json() or {}
    series = data.get("series", [])
    horizon = int(data.get("horizon", 7))
    base = moving_average(series, 5)
    last = base[-1] if base else 100.0
    forecast = [round(last, 2) for _ in range(horizon)]
    return jsonify({
        "model": "moving_average_5 (demo)",
        "horizon": horizon,
        "forecast": forecast
    })

if __name__ == "__main__":
    app.run(port=5002, host="0.0.0.0")
