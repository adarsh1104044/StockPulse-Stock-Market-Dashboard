from pydantic import BaseModel, Field
from typing import Literal

class WatchlistCreate(BaseModel):
    symbol: str = Field(min_length=1, max_length=16)
    name: str = Field(min_length=1, max_length=120)

class HoldingCreate(BaseModel):
    symbol: str = Field(min_length=1, max_length=16)
    quantity: float = Field(gt=0)
    average_price: float = Field(gt=0)

class AlertCreate(BaseModel):
    symbol: str = Field(min_length=1, max_length=16)
    target_price: float = Field(gt=0)
    condition: Literal["above", "below"]

class SentimentResponse(BaseModel):
    symbol: str
    sentiment: str
    score: float
    headlines: list[dict]
