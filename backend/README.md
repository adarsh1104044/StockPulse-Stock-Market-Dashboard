# StockPulse API

## Run locally
```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate | macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```
API docs: http://localhost:8000/docs

SQLite is the zero-configuration default. To use PostgreSQL, create a database named `stockpulse` and set `DATABASE_URL=postgresql+psycopg://USER:PASSWORD@localhost:5432/stockpulse` in `.env`.

Set `FINNHUB_API_KEY` in `.env` for live quotes. Demo quotes and deterministic demo OHLC candles are available without a key. Demo sentiment uses transparent keyword scoring, not a trained model.
