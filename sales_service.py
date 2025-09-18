from flask import Flask, request, jsonify

app = Flask(__name__)

MOCK_SALES = {
    "A01": [100, 102, 98, 95, 110, 123, 120, 119, 130, 128, 132, 127, 129, 131],
    "B02": [80, 85, 90, 88, 92, 95, 97, 94, 100, 101, 103, 104, 99, 98],
}

@app.get("/sales")
def get_sales():
    store_id = request.args.get("store_id", "A01")
    series = MOCK_SALES.get(store_id, MOCK_SALES["A01"])
    return jsonify({"store_id": store_id, "series": series})

if __name__ == "__main__":
    app.run(port=5001, host="0.0.0.0")
