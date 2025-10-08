import sqlite3, os, json
from dotenv import load_dotenv
load_dotenv()

DB_FILE = os.getenv("DB_FILE", "tokens.db")

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tokens (
            phone TEXT PRIMARY KEY,
            creds TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS states (
            state TEXT PRIMARY KEY,
            phone TEXT
        )
    """)
    conn.commit()
    conn.close()

def normalize_phone(phone: str) -> str:

    phone = phone.replace(" ", "")
    if not phone.startswith("whatsapp:+"):
        # Remove any leading "whatsapp:" and add +
        phone = f"whatsapp:+{phone.split(':')[-1]}"
    return phone

def save_creds_for_user(phone, creds_dict):
    phone = normalize_phone(phone)
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("REPLACE INTO tokens (phone, creds) VALUES (?,?)", (phone, json.dumps(creds_dict)))
    conn.commit()
    conn.close()

def get_creds_for_user(phone):
    phone = normalize_phone(phone)
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT creds FROM tokens WHERE phone=?", (phone,))
    row = cur.fetchone()
    conn.close()
    return json.loads(row[0]) if row else None

def save_state(state, phone):
    phone = normalize_phone(phone)
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("REPLACE INTO states (state, phone) VALUES (?,?)", (state, phone))
    conn.commit()
    conn.close()

def get_phone_for_state(state):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT phone FROM states WHERE state=?", (state,))
    row = cur.fetchone()
    conn.close()
    return row[0] if row else None

init_db()
