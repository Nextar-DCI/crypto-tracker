import logging
import requests
import sqlite3
import time
from apscheduler.schedulers.background import BackgroundScheduler

# Logging setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("reku")

# Config
DB_FILE = "crypto_prices.db"   # DB file
POLL_INTERVAL = 30            # seconds
COINS_TO_TRACK = ("USDT", "BTC", "ETH")

# --- Database setup ---
def create_db():
    """Create SQLite DB and table if not exist."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS prices (
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            coin TEXT,
            price REAL
        )
    """)
    conn.commit()
    conn.close()

# --- API fetch ---
def get_prices(coins=COINS_TO_TRACK):
    """Fetch current prices for selected coins from Reku API."""
    url = "https://api.reku.id/v2/price"
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    prices = {}
    for coin in data:
        code = coin.get("cd")
        if code in coins:
            prices[code] = float(coin.get("c"))  # "c" = close price
    return prices

# --- Store price ---
def store_price(coin, price):
    """Insert a coin price record into the DB."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT INTO prices (coin, price) VALUES (?, ?)", (coin, price))
    conn.commit()
    conn.close()
    logger.info(f"Saved {coin} price {price} into {DB_FILE}")

# --- Monitor ---
def monitor_prices():
    """Fetch and store multiple coin prices, with error handling."""
    try:
        prices = get_prices()
        for code, price in prices.items():
            logger.info(f"{code} price (IDR): {price}")
            store_price(code, price)
    except Exception as e:
        logger.error(f"Error fetching prices: {e}")

# --- Main ---
if __name__ == "__main__":
    create_db()

    # Run once immediately so DB is not empty
    monitor_prices()

    # Then schedule periodic monitoring
    scheduler = BackgroundScheduler()
    scheduler.add_job(monitor_prices, "interval", seconds=POLL_INTERVAL)
    scheduler.start()

    logger.info(f"Started Reku monitor for {COINS_TO_TRACK}, polling every {POLL_INTERVAL} seconds")

    # Keep scrip
if __name__ == "__main__":
    create_db()

    # Run once immediately so DB is not empty
    monitor_prices()

    # Then schedule periodic monitoring
    scheduler = BackgroundScheduler()
    scheduler.add_job(monitor_prices, "interval", seconds=POLL_INTERVAL)
    scheduler.start()

    logger.info(f"Started Reku monitor for {COINS_TO_TRACK}, polling every {POLL_INTERVAL} seconds")

    # 👇 THIS PART IS CRITICAL
    # Keep script alive forever
    while True:
        time.sleep(1)
