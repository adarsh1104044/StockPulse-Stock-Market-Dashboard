POSITIVE = {"beat", "growth", "surge", "record", "strong", "profit", "upgrade", "bullish", "partnership", "innovation", "rally", "revenue", "expands", "positive"}
NEGATIVE = {"miss", "drop", "fall", "decline", "loss", "weak", "downgrade", "bearish", "lawsuit", "investigation", "warning", "cuts", "negative", "crash"}

def analyze(headlines: list[str]):
    results=[]; total=0
    for headline in headlines:
        words=set(headline.lower().replace(",", " ").replace(".", " ").split())
        score=len(words & POSITIVE)-len(words & NEGATIVE); total += score
        label="Bullish" if score>0 else "Bearish" if score<0 else "Neutral"
        results.append({"headline":headline,"sentiment":label,"score":score})
    avg=total/max(len(headlines),1)
    overall="Bullish" if avg>.15 else "Bearish" if avg<-.15 else "Neutral"
    normalized=max(-1,min(1,avg/3))
    return overall, round(normalized,2), results
