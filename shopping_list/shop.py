import os, sys

# allow importing storage.py
script_dir = os.path.dirname(os.path.abspath(__file__))
if script_dir not in sys.path:
    sys.path.insert(0, script_dir)

from storage import load_list, save_list, load_prices, save_prices, get_price, set_price    
from utils import calc_line_total, calc_grand_total, count_units    

def _prompt_price_from_user(name: str, prompt_text: str = None) -> float:
    """
    Palūdz lietotājam ievadīt cenu. Ja default nav None, piedāvā to iekavās.
    Atgriež float vai paceļ ValueError, ja ievade neatbilstoša.
    """
    if prompt_text is None:
        prompt_text = f"Lūdzu ievadiet cenu par vienību priekš '{name}': "

    while True:
        user_input = input(prompt_text).strip()
        try:
            price = float(user_input.replace(",", "."))
            if price > 0:
                return price
            else:
                print("Cena jābūt pozitīvam skaitlim.")
        except ValueError:
            print("Nederīga cena. Lūdzu ievadiet skaitli.")

def cmd_add(args):
    """Sintakse:
      add <nosaukums> <daudzums> <cena>
      add <nosaukums> <daudzums>           # cenu ņem no DB vai jautā interaktīvi
      add "Zaļais ābols" x2 0.89           # atbalsts x<qty> formātam
    """
    if len(args) < 2:
        print("Kļūda: jānorāda <nosaukums> un <daudzums> (un, ja vēlies, <cena>).")
        return
        
    # nosaukums = visi argi, izņemot pēdējos 1 vai 2 (qty [+ price])
    # noskaidro, vai pēdējais ir cena vai nē
    maybe_qty = args[-1]
    maybe_price = None
    name_parts = args[:-1]

    # Ja ir vismaz 2 pēdējie — mēģinām interpretēt, vai pēdējais ir cena
    if len(args) >= 3:
        maybe_price = args[-1]
        maybe_qty = args[-2]
        name_parts = args[:-2]

    name = " ".join(name_parts)

    # Daudzums
    try:
        qty = int(maybe_qty.lstrip('x'))
        if qty <= 0:
            print("Daudzumam jābūt pozitīvam skaitlim.")
            return
    except ValueError:
        print("Nederīga daudzuma vai cenas vērtība.")
        return

    # Cena
    price = None
    if maybe_price is not None:
        try:
            price = float(maybe_price.replace(",", "."))
            if price <= 0:
                print("Cena jābūt pozitīvam skaitlim.")
                return
        except ValueError:
            print("Nederīga cena. Lūdzu ievadiet skaitli.")
            return

    db_price = get_price(name)
    price_updated = False
    if db_price is not None:
        ans = input(f"Atrasta cena '{name}':{db_price:.2f} EUR. [A]kceptēt/[M]ainīt?").strip().lower()
        if ans == "a":
            price = float(db_price)
        else:
            try:
                price = _prompt_price_from_user(
                    name,
                    f"Lūdzu ievadiet jauno cenu par vienību priekš '{name}': "
                )
            except ValueError:
                print("Nederīga cena. Lūdzu ievadiet skaitli.")
                return
            price_updated = True
        if price_updated:
            set_price(name, price)
    if db_price is None:
        ans = input("Cena datubāzē netika atrasta. Lūdzu ievadi cenu, lai to saglabātu: ").strip().lower()
        try:
            price = float(ans.replace(",", "."))
            if price <= 0:
                print("Cena jābūt pozitīvam skaitlim.")
                return
        except ValueError:
            print("Nederīga cena. Lūdzu ievadiet skaitli.")
            return
   
    items = load_list()
    for item in items:
        if item['name'].strip().lower() == name.lower():
            item['quantity'] += qty
            item['price'] = price
            save_list(items)

            line_total = calc_line_total(item)
            if price_updated:
                print(f"✓ Cena atjaunināta: {name} - {price:.2f} EUR/gab.")
            print(f"✓ Pievienots: {name} x{item['quantity']} - ({price:.2f} EUR/gab.) - {line_total:.2f} EUR")
            return
        
    new_item = {"name": name, "quantity": qty, "price": price}
    items.append(new_item)
    save_list(items)
    set_price(name, price)
    line_total = calc_line_total(new_item)
    if price_updated:
        print(f"✓ Cena atjaunināta: {name} - {price:.2f} EUR/gab.")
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