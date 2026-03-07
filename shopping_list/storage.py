# storage.py
from pathlib import Path
import json

DATA_FILE = Path(__file__).with_name("shopping_list.json")
PRICES_FILE = Path(__file__).with_name("prices.json")

def load_list():
    if not DATA_FILE.exists():
        return []
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except Exception:
        return []

def save_list(items):
    DATA_FILE.write_text(
        json.dumps(items, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

def load_prices():
    if not PRICES_FILE.exists():
        return {}
    try:
        items = json.loads(PRICES_FILE.read_text(encoding="utf-8"))
        return {item['name'].lower(): item['price'] for item in items}
    except Exception:
        return {}

def save_prices(prices):
    items = [{"name": name, "price": price} for name, price in prices.items()]
    PRICES_FILE.write_text(
        json.dumps(items, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

def get_price(name):
    prices = load_prices()
    key = name.lower()
    return prices.get(key)

def set_price(name: str, price: float):
    prices = load_prices()
    key = name.lower()
    prices[key] = float(price)
    save_prices(prices)    