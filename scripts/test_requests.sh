#!/usr/bin/env bash
set -euo pipefail

API=${1:-http://127.0.0.1:5000}
KEY=${API_KEY:-dev-key-123}

echo "==> /health"
curl -s "$API/health" | jq . || curl -s "$API/health"

echo
echo "==> /api/sales"
curl -s -H "X-API-Key: $KEY" "$API/api/sales?store_id=A01" | jq . || curl -s -H "X-API-Key: $KEY" "$API/api/sales?store_id=A01"

echo
echo "==> /api/forecast"
curl -s -X POST -H "Content-Type: application/json" -H "X-API-Key: $KEY"   -d '{"store_id":"A01","horizon":7}'   "$API/api/forecast" | jq . || curl -s -X POST -H "Content-Type: application/json" -H "X-API-Key: $KEY"   -d '{"store_id":"A01","horizon":7}'   "$API/api/forecast"

echo
echo "Done."
