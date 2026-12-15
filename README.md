# StockPulse — Stock Market Dashboard

A full-stack stock market monitoring demo built for the Quantiphi Vibe Coding brief. It includes an interactive OHLC candlestick chart, persistent watchlist, portfolio holdings, price-alert rules, and a toggleable keyword-based sentiment demo.

## Features
- **Market overview:** quote cards, daily movement, OHLC metrics and volume.
- **Candlestick chart:** Lightweight Charts with pan, zoom and crosshair interactions.
- **Watchlist:** add/remove tickers; persisted in the database.
- **Portfolio:** record quantity and average entry price; calculate current market value and unrealized P&L on the server.
- **Price alerts:** create above/below targets, check active alerts against the current quote, and persist triggered state.
- **Sentiment demo:** transparent positive/negative keyword scoring on sample headlines; toggle changes the stock-card/banner presentation.
- **Market data:** Finnhub quote integration when an API key is configured, with deterministic fallback demo quotes and OHLC data.
- **API docs:** FastAPI Swagger at `/docs`.

## Run locally
Prerequisites: Python 3.10+ and Node.js 18+.

Terminal 1 — backend:
```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
# Windows: copy .env.example .env
# macOS/Linux: cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

Terminal 2 — frontend:
```bash
cd frontend
npm install
# Windows: copy .env.example .env
# macOS/Linux: cp .env.example .env
npm run dev
```
Open http://localhost:5173. Backend docs: http://localhost:8000/docs.

## Optional live market data
Get a Finnhub API key and set `FINNHUB_API_KEY` in `backend/.env`. Restart the backend. If the key is missing, invalid, rate-limited or the provider is unavailable, the app falls back to demo quotes. The demo candles/headlines are illustrative, not live data.

## PostgreSQL
SQLite is the default for a quick local launch. To use PostgreSQL, create a database named `stockpulse`, install dependencies from `requirements.txt`, then set this in `backend/.env`:
```
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/stockpulse
```
The SQLAlchemy models create the required tables on startup. For a production deployment, replace automatic table creation with Alembic migrations and add authentication/user ownership.

## API overview
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Health check |
| GET | `/api/stocks` | Supported demo ticker catalogue |
| GET | `/api/quote/{symbol}` | Latest quote (provider or fallback) |
| GET | `/api/candles/{symbol}?days=90` | OHLC candles |
| GET/POST | `/api/watchlist` | List/add watchlist items |
| DELETE | `/api/watchlist/{symbol}` | Remove watchlist item |
| GET/POST | `/api/holdings` | List/add holdings |
| DELETE | `/api/holdings/{id}` | Remove holding |
| GET/POST | `/api/alerts` | List/create alerts |
| DELETE | `/api/alerts/{id}` | Delete alert |
| POST | `/api/alerts/check` | Evaluate active alert conditions |
| GET | `/api/sentiment/{symbol}` | Analyze sample headlines |

## Architecture
- React handles presentation and user interaction.
- FastAPI exposes REST endpoints and validates incoming payloads with Pydantic.
- SQLAlchemy persists watchlist items, holdings, alerts and news records.
- Quote retrieval, portfolio P&L calculations, alert evaluation and sentiment scoring are performed in the backend.
- Finnhub is an optional external quote provider. Demo mode makes the app usable without credentials.

## Limitations / honest demo notes
- Demo quote and candle data are synthetic. Do not use them for trading decisions.
- Finnhub's quote endpoint is integrated; historical candle endpoint is represented by demo OHLC candles in this starter build.
- The sentiment module is a simple keyword baseline on sample headlines, not a trained NLP model or genuine news feed.
- Alert evaluation is initiated by the user through the “Check price alerts now” action; this demo does not run a background scheduler or push notifications.
- This assessment build has no login or multi-user isolation. Add authentication and per-user database ownership before production use.

## Tests
```bash
cd backend
pip install pytest
pytest -q
```

## Suggested Git milestones
```bash
git init
git add README.md backend/requirements.txt backend/app
git commit -m "feat: add FastAPI market data and persistence layer"
git add frontend/package.json frontend/src
 git commit -m "feat: build StockPulse dashboard and interactive chart"
git add .
git commit -m "docs: add setup guide and assessment notes"
```
Do not amend timestamps or create misleading commits. Only submit work completed during the assessment and follow the proctoring rules.
