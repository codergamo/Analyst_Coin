import requests
import psycopg2
from datetime import datetime
import time

# =========================
# CONFIG DB
# =========================
DB_CONFIG = {
    "host": "localhost",
    "database": "postgres",
    "user": "postgres",
    "password": "admin"
}

# =========================
# FETCH DATA (có retry)
# =========================
def fetch_data():
    url = "https://api.coingecko.com/api/v3/coins/markets"
    
    params = {
        "vs_currency": "usd",
        "order": "market_cap_desc",
        "per_page": 20,
        "page": 1
    }

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    for i in range(3):  # retry 3 lần
        try:
            res = requests.get(url, params=params, headers=headers, timeout=10)

            if res.status_code == 200:
                return res.json()
            else:
                print(f"API error: {res.status_code}")

        except Exception as e:
            print(f"Retry {i+1}/3 - Error:", e)
            time.sleep(5)

    return None


# =========================
# INSERT DB
# =========================
def insert_to_db(data):
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()

        for coin in data:
            cur.execute("""
                INSERT INTO crypto_prices 
                (coin_name, symbol, price, market_cap, volume, timestamp)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                coin['name'],
                coin['symbol'],
                coin['current_price'],
                coin['market_cap'],
                coin['total_volume'],
                datetime.now()
            ))

        conn.commit()
        cur.close()
        conn.close()

        print("✅ Inserted at:", datetime.now())

    except Exception as e:
        print("❌ DB Error:", e)


# =========================
# MAIN LOOP (REALTIME)
# =========================
def run_pipeline():
    while True:
        print("Fetching data...")

        data = fetch_data()

        if data:
            insert_to_db(data)
        else:
            print("⚠️Lỗi API")

        print("Sleeping 60s...\n")
        time.sleep(60)


# =========================
# RUN
# =========================
if __name__ == "__main__":
    run_pipeline()