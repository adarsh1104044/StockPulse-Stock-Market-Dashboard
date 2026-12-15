from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import select
from .database import Base, engine, get_db, SessionLocal
from . import models, schemas
from .config import settings
from .market import STOCKS, quote, candles
from .sentiment import analyze

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        if db.query(models.WatchlistItem).count() == 0:
            for sym, info in list(STOCKS.items())[:6]: db.add(models.WatchlistItem(symbol=sym, name=info['name']))
            db.commit()
    yield

Base.metadata.create_all(bind=engine)
app = FastAPI(title="StockPulse API", version="1.0.0", description="Stock market dashboard API", lifespan=lifespan)
origins=[x.strip() for x in settings.cors_origins.split(",")]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/api/health")
def health(): return {"status":"ok", "service":"StockPulse API"}

@app.get("/api/stocks")
def stocks(): return [{"symbol":s,"name":v['name'],"sector":v['sector']} for s,v in STOCKS.items()]

@app.get("/api/quote/{symbol}")
async def get_quote(symbol: str): return await quote(symbol)

@app.get("/api/candles/{symbol}")
def get_candles(symbol: str, days: int = 90):
    if not 10 <= days <= 365: raise HTTPException(400, "days must be between 10 and 365")
    return candles(symbol, days)

@app.get("/api/watchlist")
async def get_watchlist(db: Session=Depends(get_db)):
    items=db.scalars(select(models.WatchlistItem).order_by(models.WatchlistItem.added_at.desc())).all()
    return [{**(await quote(x.symbol)), "id":x.id} for x in items]

@app.post("/api/watchlist", status_code=201)
def add_watchlist(payload: schemas.WatchlistCreate, db: Session=Depends(get_db)):
    symbol=payload.symbol.upper().strip()
    if db.scalar(select(models.WatchlistItem).where(models.WatchlistItem.symbol==symbol)): raise HTTPException(409,"Stock already in watchlist")
    item=models.WatchlistItem(symbol=symbol,name=payload.name); db.add(item); db.commit(); db.refresh(item)
    return {"id":item.id,"symbol":item.symbol,"name":item.name}

@app.delete("/api/watchlist/{symbol}")
def remove_watchlist(symbol: str, db: Session=Depends(get_db)):
    item=db.scalar(select(models.WatchlistItem).where(models.WatchlistItem.symbol==symbol.upper()))
    if not item: raise HTTPException(404,"Stock not found in watchlist")
    db.delete(item); db.commit(); return {"deleted":symbol.upper()}

@app.get("/api/holdings")
async def get_holdings(db: Session=Depends(get_db)):
    items=db.scalars(select(models.Holding).order_by(models.Holding.created_at.desc())).all(); out=[]
    for x in items:
        q=await quote(x.symbol); value=q['price']*x.quantity; cost=x.average_price*x.quantity
        out.append({"id":x.id,"symbol":x.symbol,"quantity":x.quantity,"average_price":x.average_price,"current_price":q['price'],"market_value":round(value,2),"gain_loss":round(value-cost,2),"gain_loss_percent":round((value-cost)/cost*100,2)})
    return out

@app.post("/api/holdings", status_code=201)
def add_holding(payload: schemas.HoldingCreate, db: Session=Depends(get_db)):
    item=models.Holding(symbol=payload.symbol.upper(),quantity=payload.quantity,average_price=payload.average_price); db.add(item); db.commit(); db.refresh(item)
    return {"id":item.id,"symbol":item.symbol,"quantity":item.quantity,"average_price":item.average_price}

@app.delete("/api/holdings/{holding_id}")
def delete_holding(holding_id: int, db: Session=Depends(get_db)):
    item=db.get(models.Holding,holding_id)
    if not item: raise HTTPException(404,"Holding not found")
    db.delete(item); db.commit(); return {"deleted":holding_id}

@app.get("/api/alerts")
def get_alerts(db: Session=Depends(get_db)):
    return [{"id":x.id,"symbol":x.symbol,"target_price":x.target_price,"condition":x.condition,"active":x.active,"triggered":x.triggered,"created_at":x.created_at.isoformat()} for x in db.scalars(select(models.PriceAlert).order_by(models.PriceAlert.created_at.desc())).all()]

@app.post("/api/alerts", status_code=201)
async def add_alert(payload: schemas.AlertCreate, db: Session=Depends(get_db)):
    symbol=payload.symbol.upper(); q=await quote(symbol)
    triggered=(q['price']>=payload.target_price) if payload.condition=='above' else (q['price']<=payload.target_price)
    item=models.PriceAlert(symbol=symbol,target_price=payload.target_price,condition=payload.condition,triggered=triggered,active=not triggered)
    db.add(item); db.commit(); db.refresh(item)
    return {"id":item.id,"symbol":item.symbol,"target_price":item.target_price,"condition":item.condition,"active":item.active,"triggered":item.triggered}

@app.delete("/api/alerts/{alert_id}")
def delete_alert(alert_id: int, db: Session=Depends(get_db)):
    item=db.get(models.PriceAlert,alert_id)
    if not item: raise HTTPException(404,"Alert not found")
    db.delete(item); db.commit(); return {"deleted":alert_id}

@app.post("/api/alerts/check")
async def check_alerts(db: Session=Depends(get_db)):
    alerts=db.scalars(select(models.PriceAlert).where(models.PriceAlert.active==True)).all(); triggered=[]
    for a in alerts:
        price=(await quote(a.symbol))['price']; hit=price>=a.target_price if a.condition=='above' else price<=a.target_price
        if hit: a.triggered=True; a.active=False; triggered.append({"id":a.id,"symbol":a.symbol,"price":price,"target_price":a.target_price,"condition":a.condition})
    db.commit(); return {"triggered":triggered}

@app.get("/api/sentiment/{symbol}")
def sentiment(symbol: str):
    s=symbol.upper(); company=STOCKS.get(s,{"name":s})['name']
    headlines=[f"{company} reports strong growth and revenue beat",f"Analysts debate {company} outlook after market volatility",f"{company} announces innovation and expansion plans"]
    overall,score,details=analyze(headlines)
    return {"symbol":s,"sentiment":overall,"score":score,"headlines":details,"method":"Keyword-based demo sentiment; not investment advice"}
