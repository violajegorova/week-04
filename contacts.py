import json
import sys
import os

CONTACTS_FILE = "contacts.json"

def load_contacts():
    """Nolasa kontaktus no JSON faila. Ja fails neeksistē, atgriež []."""
    if not os.path.exists(CONTACTS_FILE):
        return []
    with open(CONTACTS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_contacts(contacts):
    """Saglabā kontaktu sarakstu JSON failā."""
    with open(CONTACTS_FILE, "w", encoding="utf-8") as f:
        json.dump(contacts, f, indent=2, ensure_ascii=False)

def add_contact(name, phone, ok=True):
    """Pievieno jaunu kontaktu.

    "ok" ir logiskais laukums, kas norāda vai kontakts ir "ok" (noklusējums True).
    """
    if os.path.exists(CONTACTS_FILE):
        with open(CONTACTS_FILE, "r", encoding="utf-8") as f:
            contacts = json.load(f)
    else:
        contacts = []
    contacts.append({"name": name, "phone": phone, "ok": ok})
    with open(CONTACTS_FILE, "w", encoding="utf-8") as f:
        json.dump(contacts, f, indent=2, ensure_ascii=False)
    print(f"✓ Pievienots:'{name}'- {phone}.")


def list_contacts():
    """Izvada visus kontaktus, iekļaujot statusu."""
    if not os.path.exists(CONTACTS_FILE):
        print("Nav neviena kontakta.")
        return
    with open(CONTACTS_FILE, "r", encoding="utf-8") as f:
        contacts = json.load(f)
    if not contacts:
        print("Nav neviena kontakta.")
        return
    print("Kontakti:")
    for idx, contact in enumerate(contacts, start=1):
        status = "ok" if contact.get("ok") else "not ok"
        print(f"{idx}. {contact['name']} - {contact['phone']} ({status})")

def search_contacts(query):
    """Meklē kontaktus pēc vārda vai telefona numura.

    Papildus izvada atrasto ierakstu skaitu un to, cik no tiem ir
    "ok" (kad lauks "ok" ir patiesi).
    """
    if not os.path.exists(CONTACTS_FILE):
        print("Nav atrasts neviens kontakts.")
        return
    with open(CONTACTS_FILE, "r", encoding="utf-8") as f:
        contacts = json.load(f)
    results = [c for c in contacts if query.lower() in c['name'].lower() or query in c['phone']]
    if not results:
        print("Nav atrasts neviens kontakts.")
        return
    ok_count = sum(1 for c in results if c.get("ok"))
    print(f"Atrasti {len(results)} kontakti:")
    for idx, contact in enumerate(results, start=1):
        status = "ok" if contact.get("ok") else "not ok"
        print(f"{idx}. {contact['name']} - {contact['phone']} ({status})")

def main():
    # This is a placeholder for the main function of the contacts module.
    if len(sys.argv) < 2:
        print("Lietojums: python contacts.py [add|list|search] [arguments]")
        print("  add <name> <phone> [ok]")
        print("  list")
        print("  search <query>")
        return
    command = sys.argv[1]
    if command == "add" and len(sys.argv) in (4, 5):
        name = sys.argv[2]
        phone = sys.argv[3]
        ok_val = True
        if len(sys.argv) == 5:
            ok_val = sys.argv[4].lower() in ("true", "1", "yes", "ok")
        add_contact(name, phone, ok_val)
    elif command == "list":
        list_contacts()
    elif command == "search" and len(sys.argv) == 3:
        search_contacts(sys.argv[2])
    else:
        print("Nederīga komanda vai argumentu skaits.")

if __name__ == "__main__":   
    main()
