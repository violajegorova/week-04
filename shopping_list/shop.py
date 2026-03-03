import os, sys

# allow importing storage.py
script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, script_dir)

from storage import load_list, save_list

def cmd_add(args):
    if len(args) < 2:
        print("Usage: add <name> <price>")
        return
    name = " ".join(args[:-1])
    try:
        price = float(args[-1].replace(",", "."))
    except ValueError:
        print("Invalid price.")
        return

    items = load_list()
    items.append({"name": name, "price": price})
    save_list(items)
    print(f"✓ Pievienots: {name} ({price:.2f} EUR)")

def cmd_list(args):
    items = load_list()
    if not items:
        print("Saraksts ir tukšs.")
        return
    total = sum(item["price"] for item in items)
    for i, item in enumerate(items, start=1):
        print(f"{i}. {item['name']} - {item['price']:.2f} EUR")
    print(f"Kopā: {total:.2f} EUR")

def cmd_total(args):
    items = load_list()
    total = sum(item["price"] for item in items)
    print(f"Kopā: {total:.2f} EUR ({len(items)} produkti)")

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