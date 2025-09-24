import os

DB_FILE = "crm_trieuses.db"

if os.path.exists(DB_FILE):
    confirm = input(f"⚠️ La base '{DB_FILE}' existe déjà. Voulez-vous vraiment la supprimer ? (oui/non) : ")
    if confirm.lower() == 'oui':
        os.remove(DB_FILE)
        print(f"✅ Base de données '{DB_FILE}' supprimée.")
    else:
        print("❌ Suppression annulée.")
else:
    print(f"ℹ️ La base '{DB_FILE}' n'existe pas, rien à supprimer.")
