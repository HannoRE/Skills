#!/usr/bin/env python3
"""
dbxcli-oauth-pkce.py — Headless PKCE-OAuth-Flow für dbxcli.

Verwendet, wenn `dbxcli login` auf einem headless Knoten nicht greift
(PTY stirbt, Race-Condition mit Browser-Loopback, oder App mit Scoped-Access
statt Full-Dropbox). Das Skript kontrolliert selbst code_verifier /
code_challenge — kein Pipen von Codes durch dbxcli.

Verwendung:
    1. Auf https://www.dropbox.com/developers/apps App anlegen
       (Scoped access, Full Dropbox wenn Vollzugriff gewünscht).
       Redirect URI: http://localhost:53682/
    2. App Key + App Secret notieren.
    3. Skript starten:
         python3 dbxcli-oauth-pkce.py
       Browser-URL öffnen (URL wird ausgegeben), 'Allow' klicken.
    4. Den angezeigten Auth-Code aus der Dropbox-URL (?) herauskopieren
       und ins Skript einfügen (es wartet auf Eingabe).
    5. credentials.json liegt danach unter
       ~/.config/dbxcli/credentials.json und kann vom dbx-Wrapper
       (scripts/dbx-wrapper.sh in diesem Skill) verwendet werden.

Wichtig:
    - JEDE Skript-Instanz generiert einen neuen code_verifier.
      Der zurückgegebene Code gilt NUR für genau diese Challenge.
    - Wer den Code falsch eingibt oder die URL im falschen Tab öffnet:
      Skript neu starten, neue URL, neuer Code.
    - Code ist Single-Use und max. ca. 5 Minuten gültig.
"""
import base64
import hashlib
import json
import os
import secrets
import sys
import urllib.parse
import urllib.request

# ANPASSEN:
CLIENT_ID = "DEINE_APP_KEY_HIER"
CLIENT_SECRET = "DEIN_APP_SECRET_HIER"
REDIRECT_URI = "http://localhost:53682/"
CRED_FILE = os.path.expanduser("~/.config/dbxcli/credentials.json")


def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def main() -> None:
    # PKCE code_verifier + code_challenge generieren (S256).
    verifier = b64url(secrets.token_bytes(32))
    challenge = b64url(hashlib.sha256(verifier.encode()).digest())

    # Authorization-URL zusammenbauen und ausgeben.
    params = {
        "client_id": CLIENT_ID,
        "response_type": "code",
        "redirect_uri": REDIRECT_URI,
        "code_challenge": challenge,
        "code_challenge_method": "S256",
        "state": b64url(secrets.token_bytes(16)),
    }
    auth_url = "https://www.dropbox.com/oauth2/authorize?" + urllib.parse.urlencode(params)
    print("\n1) Diese URL im Browser öffnen (im eingeloggten Dropbox-Account):\n")
    print(f"   {auth_url}\n")
    print("2) 'Allow' klicken.")
    print("3) Du wirst auf eine URL redirected, die mit http://localhost:53682/?code=... beginnt.")
    print("4) Den ganzen 'code'-Wert hier reinkopieren (alles nach 'code=' bis '&'):\n")

    code = input("code> ").strip()
    if not code:
        sys.exit("Kein Code eingegeben — Abbruch.")

    # Code gegen Token-Endpoint tauschen.
    data = urllib.parse.urlencode({
        "code": code,
        "grant_type": "authorization_code",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "redirect_uri": REDIRECT_URI,
        "code_verifier": verifier,
    }).encode()

    req = urllib.request.Request(
        "https://api.dropboxapi.com/oauth2/token",
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    with urllib.request.urlopen(req) as resp:
        payload = json.loads(resp.read())

    if "access_token" not in payload:
        sys.exit(f"Token-Exchange fehlgeschlagen: {payload}")

    # credentials.json schreiben (alle Felder behalten, falls vorhanden).
    existing = {}
    if os.path.exists(CRED_FILE):
        with open(CRED_FILE) as f:
            existing = json.load(f)
    existing.update({
        "access_token": payload["access_token"],
        "refresh_token": payload.get("refresh_token", existing.get("refresh_token", "")),
        "token_type": payload.get("token_type", "bearer"),
        "expires_in": payload.get("expires_in", 14400),
        "scope": payload.get("scope", existing.get("scope", "")),
        "uid": payload.get("uid", existing.get("uid", "")),
        "account_id": payload.get("account_id", existing.get("account_id", "")),
    })
    os.makedirs(os.path.dirname(CRED_FILE), exist_ok=True)
    with open(CRED_FILE, "w") as f:
        json.dump(existing, f, indent=2)

    print(f"\nFertig — credentials.json geschrieben: {CRED_FILE}")
    print(f"  access_token läuft in {existing['expires_in']}s ab, wird vom dbx-Wrapper refresht.")


if __name__ == "__main__":
    main()