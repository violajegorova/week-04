# storage.py
from pathlib import Path
import json
import re

BASE_DIR = Path(__file__).parent

DEFAULT_LIST_FILE = BASE_DIR / "shopping_list.json"
PRICES_FILE = BASE_DIR / "prices.json"
ACTIVE_LIST_FILE = DEFAULT_LIST_FILE

# Vairāki saraksti
def save_list_name(name: str) -> str:
    """Normalizē saraksta nosaukumu drošā failvārdā."""
    save = re.sub(r"[^a-zA-Z0-9_\-]+", "_", name.strip().lower())
    return save or "default"

def set_active_list(list_name: str = "default"):
    """
    Iestata aktīvo sarakstu pēc nosaukuma.
    None vai 'default' -> shopping_list.json
    citādi -> shopping_list_<nosaukums>.json
    """
    global ACTIVE_LIST_FILE
    normalized = save_list_name(list_name)
    if normalized in ("default", "noklusējums"):
        ACTIVE_LIST_FILE = DEFAULT_LIST_FILE
    else:
        ACTIVE_LIST_FILE = BASE_DIR / f"shopping_list_{normalized}.json"
    return ACTIVE_LIST_FILE
    
def get_active_list() -> str:
    """ Atgriež aktīvā saraksta nosaukumu (piem., 'default', 'maja', 'birojs')."""
    f_name = ACTIVE_LIST_FILE.stem  # shopping_list_... vai shopping_list
    if f_name == "shopping_list":
        return "default"
    m = re.match(r"shopping_list_(.+)", f_name)
    return m.group(1) if m else "default"
      
def list_all_lists():
    """Atgriež visus pieejamos sarakstus kā sarakstu ar nosaukumiem (bez 'shopping_list_' un '.json')."""
    names = []
    for p in BASE_DIR.glob("shopping_list*.json"):
        if p.name == "shopping_list.json":
            names.append("default")
        else:
            m = re.match(r"shopping_list_(.+)\.json", p.name)
            if m:
                names.append(m.group(1))
    return sorted(set(names))

# Iepirkumu saraksts
def load_list():
    if not DEFAULT_LIST_FILE.exists():
        return []
    try:
        return json.loads(ACTIVE_LIST_FILE.read_text(encoding="utf-8"))
    except Exception:
        return []

def save_list(items):
    ACTIVE_LIST_FILE.write_text(
        json.dumps(items, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

# Cenu datubāze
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