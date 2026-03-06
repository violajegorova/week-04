import os, sys

# allow importing storage.py
script_dir = os.path.dirname(os.path.abspath(__file__))
if script_dir not in sys.path:
    sys.path.insert(0, script_dir)

from storage import load_list, save_list
from utils import calc_line_total, calc_grand_total, count_units    

def cmd_add(args):
    if len(args) < 3:
        print("Nederīga ievade! Lūdzu norādiet: <nosaukums> <daudzums> <cena>.")
        return
    name = " ".join(args[:-2])
    try:
        qty = int(args[-2].lstrip('x'))
        price = float(args[-1].replace(",", "."))
    except ValueError:
        print("Nederīga daudzuma vai cenas vērtība.")
        return

    if qty <= 0 or price <= 0:
        print("Daudzumam un cenai jābūt pozitīviem skaitļiem.")
        return

    items = load_list()
    for item in items:
        if item['name'].lower() == name.lower():
            item['quantity'] += qty
            item['price'] = price
            save_list(items)
            line_total = calc_line_total(item)
            print(f"✓ Pievienots: {name} x{item['quantity']} - ({price:.2f} EUR/gab.) - {line_total:.2f} EUR")
            return

    new_item = {"name": name, "quantity": qty, "price": price}
    items.append(new_item)
    save_list(items)
    line_total = calc_line_total(new_item)
    print(f"✓ Pievienots: {name} x{qty} - ({price:.2f} EUR/gab.) - {line_total:.2f} EUR")

def cmd_list(args):
    items = load_list()
    if not items:
        print("Saraksts ir tukšs.")
        return

    for i, item in enumerate(items, start=1):
        line_total = calc_line_total(item)
        print(f"{i}. {item['name']} x{item['quantity']} - {item['price']:.2f} EUR/gab. = {line_total:.2f} EUR")

    grand = calc_grand_total(items)
    units = count_units(items)
    print(f"Kopā: {grand:.2f} EUR ({units} vienības, {len(items)} produkti)")

def cmd_total(args):
    items = load_list()
    grand = calc_grand_total(items)
    units = count_units(items)
    print(f"Kopā: {grand:.2f} EUR ({units} vienības, {len(items)} produkti)")

def cmd_clear(args):
    save_list([])
    print("List cleared.")

def main():
    if len(sys.argv) < 2:
        print("Commands: add, list, total, clear")
        return

    cmd = sys.argv[1].lower()
    args = sys.argv[2:]

    commands = {
        "add": cmd_add,
        "list": cmd_list,
        "total": cmd_total,
        "clear": cmd_clear,
    }

    handler = commands.get(cmd)
    if handler:
        handler(args)
    else:
        print("Unknown command.")

if __name__ == "__main__":
    main()