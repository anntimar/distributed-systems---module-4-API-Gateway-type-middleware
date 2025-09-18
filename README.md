# SOA Demo — API Gateway (Flask) + Serviços Mock

Pequena demo de arquitetura orientada a serviços com **API Gateway em Flask** que expõe:
- `GET /api/sales?store_id=ID` (proxy para Sales Service)
- `POST /api/forecast` (compõe Sales → Forecast e retorna previsão)

Inclui **docker-compose** com três serviços: `gateway`, `sales`, `forecast`.

## 📦 Rodando local (sem Docker)

```bash
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Terminais separados:
python sales_service.py
python forecast_service.py
API_KEY=dev-key-123 python gateway.py
```

Testes rápidos (necessário o header `X-API-Key: dev-key-123`):

```bash
curl -s http://127.0.0.1:5000/health
curl -s -H "X-API-Key: dev-key-123" "http://127.0.0.1:5000/api/sales?store_id=A01"
curl -s -X POST -H "Content-Type: application/json" -H "X-API-Key: dev-key-123"   -d '{"store_id":"A01","horizon":7}'   http://127.0.0.1:5000/api/forecast
```

## 🐳 Rodando com Docker Compose

```bash
cp .env.example .env   # opcional, para trocar API_KEY
docker compose up --build -d
docker compose logs -f
```

Testes (com serviços no ar):

```bash
bash scripts/test_requests.sh
```

## 🔐 Segurança implementada (demo)
- **API Key** via header `X-API-Key` (veja `.env.example`).
- **Validação de entrada** básica no `/api/forecast`.
- **Timeouts** nas chamadas a serviços (`requests` com `(connect, read)`).
- **CORS** permissivo para desenvolvimento (ajuste origin no código).

> Em produção, troque para **JWT**, limite CORS a origens confiáveis, adicione **rate limiting**, **TLS**, **circuit breaker** e **observability** (OpenTelemetry).

## 📂 Serviços

- **gateway.py** — API Gateway (porta 5000). Lê `API_KEY`, `SALES_URL`, `FORECAST_URL` de variáveis de ambiente (ou defaults).
- **sales_service.py** — mock de vendas (porta 5001).
- **forecast_service.py** — mock de previsão (porta 5002).

## ⚙️ Variáveis de ambiente
- `API_KEY` — chave usada pelo gateway (default `dev-key-123`).
- `SALES_URL` — URL do Sales service (default `http://sales:5001` em Docker, `http://127.0.0.1:5001` local).
- `FORECAST_URL` — URL do Forecast service (default `http://forecast:5002` em Docker, `http://127.0.0.1:5002` local).


## 🧩 VS Code (sem Docker)

1. Abra a pasta no VS Code (`soa-demo/`).
2. **Python: Select Interpreter** → escolha o `.venv` (ou crie com a task *Create venv*).
3. `Terminal → Run Task…` → **Install deps (pip)** para instalar `requirements.txt`.
4. Pressione `F5` e escolha **Run All (Gateway + Services)** (isso sobe `sales`, `forecast` e `gateway` em terminais integrados).
5. Teste com `scripts/test_requests.sh` (ou com o *REST Client* / Thunder Client).

> Dica Windows: ative a venv manualmente se preferir: `.venv\Scripts\activate`.
> Dica Linux/Mac: `source .venv/bin/activate`.

Rotas úteis:
- `GET http://127.0.0.1:5000/health`
- `GET http://127.0.0.1:5000/api/sales?store_id=A01` com header `X-API-Key: dev-key-123`
- `POST http://127.0.0.1:5000/api/forecast` body `{"store_id":"A01","horizon":7}` com header `X-API-Key: dev-key-123`
