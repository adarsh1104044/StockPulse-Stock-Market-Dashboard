from app.sentiment import analyze

def test_bullish_sentiment():
    label, score, rows = analyze(["Company reports strong growth and record profit"])
    assert label == "Bullish" and score > 0

def test_bearish_sentiment():
    label, score, rows = analyze(["Company reports weak revenue and major loss"])
    assert label == "Bearish" and score < 0
