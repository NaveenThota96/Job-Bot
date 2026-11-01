"""Credential manager: env vars, encrypted store, session reuse."""
import os, base64, hashlib, json
from pathlib import Path

SECRET = os.environ.get("JOBOT_SECRET", "change-me")
STORE = Path(os.environ.get("JOBOT_STORE", "credentials.enc"))

def _key():
    return hashlib.sha256(SECRET.encode()).digest()

def _xor(data, key):
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))

def save_creds(portal, username, password):
    store = {}
    if STORE.exists():
        try:
            raw = _xor(base64.b64decode(STORE.read_text()), _key())
            store = json.loads(raw)
        except Exception:
            store = {}
    store[portal] = {"username": username, "password": password}
    raw = json.dumps(store).encode()
    STORE.write_text(base64.b64encode(_xor(raw, _key())).decode())

def load_creds(portal):
    u = os.environ.get(f"{portal.upper()}_USER")
    p = os.environ.get(f"{portal.upper()}_PASS")
    if u and p:
        return u, p
    if STORE.exists():
        try:
            raw = _xor(base64.b64decode(STORE.read_text()), _key())
            store = json.loads(raw)
            c = store.get(portal)
            if c:
                return c["username"], c["password"]
        except Exception:
            pass
    return None, None

def session_path(portal):
    return Path(f"sessions/{portal}.json")
