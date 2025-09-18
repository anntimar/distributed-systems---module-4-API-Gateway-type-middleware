.PHONY: venv run gateway sales forecast up down logs test

venv:
	python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt

run: sales forecast gateway

gateway:
	FLASK_RUN_PORT=5000 python gateway.py

sales:
	python sales_service.py

forecast:
	python forecast_service.py

up:
	docker compose up --build -d

down:
	docker compose down

logs:
	docker compose logs -f

test:
	bash scripts/test_requests.sh
