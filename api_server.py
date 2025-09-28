from fastapi import FastAPI, Query
import sqlite3

app = FastAPI()
DB_FILE = "crypto_prices.db"

def get_last_rows(coin: str, limit: int = 5):
    """Fetch last N rows for a specific coin."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        SELECT timestamp, price
        FROM prices
        WHERE coin = ?
        ORDER BY timestamp DESC
        LIMIT ?
    """, (coin.upper(), limit))
    rows = c.fetchall()
    conn.close()
    return [{"timestamp": ts, "price": price} for ts, price in rows]

@app.get("/price")
def price_summary(limit: int = Query(5, description="Number of rows per coin")):
    """Return the last N rows (default 5) for each coin."""
    coins = ["USDT", "BTC", "ETH"]
    response = {}

    for coin in coins:
        rows = get_last_rows(coin, limit)
        if rows:
            response[coin.lower()] = rows
        else:
            response[coin.lower()] = []
    return response
