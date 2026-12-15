# StockPulse — Viva preparation

## 60-second project explanation
“I built StockPulse, a full-stack stock monitoring dashboard. The frontend is React and uses Lightweight Charts to render OHLC candlesticks. A FastAPI backend exposes REST endpoints, validates inputs with Pydantic, and uses SQLAlchemy to persist watchlist entries, portfolio holdings and price alerts. Portfolio value and unrealized P&L are calculated by the backend using current quotes and stored entry prices. Alerts have above/below conditions and are evaluated by a server endpoint. The sentiment feature is a transparent keyword-scoring demo on sample headlines. Finnhub quote integration is optional; the app has deterministic fallback data so the demo remains usable without an API key.”

## Architecture and request flow
1. React component sends an HTTP request using Axios.
2. FastAPI routes validate request payloads with Pydantic schemas.
3. Route handlers call market/sentiment logic and/or SQLAlchemy models.
4. SQLAlchemy reads/writes SQLite by default (PostgreSQL supported via `DATABASE_URL`).
5. JSON response updates React state and the UI rerenders.

## Likely questions and answers

**Why React?** Component-based UI, reusable modules, state-driven rendering and a mature ecosystem.

**Why FastAPI?** Python-native type hints, request validation, async support and automatically generated OpenAPI/Swagger docs.

**What is an OHLC candle?** Open is the first traded price in the interval, high is the maximum, low is the minimum, and close is the final price. The candle body represents open-to-close movement and wicks show the high/low range.

**How does a price alert work?** The backend stores ticker, target, condition and state. On `/api/alerts/check`, it retrieves the quote, evaluates `price >= target` for above or `price <= target` for below, then marks matching alerts triggered and inactive.

**How is P&L calculated?** Market value = current price × quantity. Cost basis = average entry price × quantity. Unrealized P&L = market value − cost basis. P&L percentage = P&L ÷ cost basis × 100.

**How does sentiment work?** The demo tokenizes each headline into words, counts matches against positive and negative keyword sets, and assigns Bullish, Bearish or Neutral. The aggregate score is normalized to a bounded range. This is a baseline demonstration, not a robust NLP model.

**What happens if Finnhub is down?** The quote function catches provider failures and returns a deterministic fallback quote. This keeps the interface demoable but must be labelled as demo data.

**Why server-side business logic?** It centralizes calculations and validation, prevents clients from being the source of truth, and makes the same rules reusable across clients.

**How would you improve production readiness?** Add authentication and per-user ownership, Alembic migrations, caching, rate limiting, structured logging, retries/circuit breakers, background alert workers, real historical candles and news provider integration, push/email notifications, monitoring and deployment automation.

**How would you scale?** Run stateless API replicas behind a load balancer, use managed PostgreSQL with indexes, Redis for quote caching and task queues/workers for alert evaluation, and use WebSockets or server-sent events for streaming updates.

## Be transparent in the viva
- Candles and fallback prices are synthetic demo data.
- Finnhub integration currently covers quote retrieval; historical candle data uses demo OHLC values.
- Sentiment uses sample headlines and keyword scoring, not a trained model.
- Alert checks are user-triggered, not scheduled automatically.
- The starter has no authentication/multi-tenant access control.
