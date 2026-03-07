import os, sys
from pathlib import Path

# allow importing storage.py
script_dir = Path(__file__).parent
if script_dir not in sys.path:
    sys.path.insert(0, script_dir)

from storage import load_list, save_list, set_active_list, get_active_list, list_all_lists, get_price, set_price    
from utils import calc_line_total, calc_grand_total, count_units    

USAGE = """

Lietošana:
  python shop.py [--list <saraksts>] <komanda> [argumenti]

Globālie parametri:
  --list, -l <saraksts>   Izvēlas konkrētu sarakstu (piem., 'maja', 'birojs').
                          'default' izmanto shopping_list.json.
    --<saraksts>            Īsā forma saraksta izvēlei (piem., --majas).

Komandas:
  add <nosaukums> <daudzums|x<daudzums>> [cena]
      Ja cena nav norādīta, to ņem no datubāzes vai palūdz interaktīvi.

  list
      Parāda aktīvā saraksta preces, rindas kopsummas un kopējo summu.

  total
      Parāda kopējo summu un vienību skaitu aktīvajā sarakstā.

  clear
      Notīra aktīvo sarakstu.

  lists
      Parāda pieejamo sarakstu nosaukumus (default, ...).

  select
      Interaktīvi izvēlas sarakstu (vai izveido jaunu šai palaišanai).

  export
      Eksportē aktīvo sarakstu uz teksta failu 'export_<saraksts>.txt'
      SMS/WhatsApp formātā ar kopējo summu.

Piemēri:
  python shop.py --list maja add Piens 2 1.50
  python shop.py -l birojs list
  python shop.py select
  python shop.py --list maja export
"""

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

def _choose_list_interactively():
    lists = list_all_lists()
    if lists:
        print("Pieejamie saraksti:")
        for i, name in enumerate(lists, start=1):
            print(f"{i}. {name}")
    else:
        print("Nav pieejamu sarakstu. Tiks izveidots jauns saraksts")
    ans = input("Ievadiet numuru vai jaunu nosaukumu (Enter = default): ").strip()
    if ans == "":
        return "default"
    if ans.isdigit():
        idx = int(ans)
        if 1 <= idx <= len(lists):
            return lists[idx-1]
        else:
            print("Nederīgs numurs. Tiks izveidots jauns saraksts.")
    return ans
    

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

def cmd_lists(args):
    active = get_active_list()
    lists = list_all_lists()
    if lists:
        print("Pieejamie saraksti:")
        for name in lists:
            print(f"- {name}")
        return lists
    else:
        print("Nav pieejamu sarakstu.")   

def cmd_select(args):
    chosen = _choose_list_interactively()
    set_active_list(chosen)
    print(f"✓ Aktīvais saraksts: {get_active_list()}")

def cmd_export(args):
    items = load_list()
    if not items:
        print("Saraksts ir tukšs. Nav ko eksportēt.")
        return

    active_name = get_active_list()
    filename = f"export_{active_name}.txt"
    with open(filename, "w", encoding="utf-8") as f:
        for item in items:
            line_total = calc_line_total(item)
            f.write(f"{item['name']} x{item['quantity']} - {item['price']:.2f} EUR/gab. = {line_total:.2f} EUR\n")
        grand = calc_grand_total(items)
        units = count_units(items)
        f.write(f"\nKopā: {grand:.2f} EUR ({units} vienības, {len(items)} produkti)\n")
    
    print(f"✓ Saraksts eksportēts uz '{filename}'")

def main():
    if len(sys.argv) < 2:
        print(USAGE)
        return

    selected_list = None
    i = 1
    if sys.argv[1] in ("--list", "-l"):
        if len(sys.argv) < 4:
            print("Kļūda: jānorāda saraksta nosaukums pēc --list/-l.")
            print(USAGE)
            return
        selected_list = sys.argv[2]
        i = 3  # komanda būs šeit
    elif sys.argv[1] == "--" and len(sys.argv) >= 4 and sys.argv[2] == "list":
        # Tolerējam arī atstarpoto formu: -- list <saraksts> <komanda>
        selected_list = sys.argv[3]
        i = 4
    elif sys.argv[1].startswith("--") and len(sys.argv[1]) > 2:
        # Īsā forma: --majas export == --list majas export
        selected_list = sys.argv[1][2:]
        i = 2
    if selected_list is not None:
        set_active_list(selected_list)
    
    if i >= len(sys.argv):
        print("Kļūda: jānorāda komanda pēc saraksta nosaukuma.")
        print(USAGE)
        return
    
    cmd = sys.argv[i].lower()
    args = sys.argv[i+1:]

    commands = {
        "add": cmd_add,
        "list": cmd_list,
        "total": cmd_total,
        "clear": cmd_clear,
        "lists": cmd_lists,
        "select": cmd_select,
        "export": cmd_export
    }

    handler = commands.get(cmd)
    if handler:
        handler(args)
    else:
        print("Unknown command.")

if __name__ == "__main__":
    main()