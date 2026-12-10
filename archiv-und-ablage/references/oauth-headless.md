# Headless-OAuth für Dropbox (Refresh-Token, PKCE, dbx-Wrapper)

Nur nötig, wenn der Mount fehlt oder hängt und dbxcli neu eingerichtet werden muss.

Stand: 2026-08-24, verifiziert auf Hetzner-AI-Node (headless, kein Browser).

Typischer Fall: Wenn der manuelle OAuth-Exchange via `dbxcli login` auf einem headless Knoten nicht greift (PTY stirbt, Race-Condition mit Browser-Loopback, oder App mit Scoped-Access statt Full-Dropbox): dann den PKCE-Weg unten gehen.

## Refresh-Token-Workflow (EMPFOHLEN, statt App-Tokens)

**Problem:** App-Tokens (`Generate access token`) laufen alle 4 Stunden ab. Manuell neu generieren ist auf Dauer Murks (Hanno explizit: „Wir können nicht einfach alle paar Stunden einen neuen Token erstellen.").

**Lösung: OAuth-Refresh-Token + Auto-Refresh-Wrapper.**

Einmalig auf `https://www.dropbox.com/developers/apps`:
1. App anlegen (Scoped access, **Full Dropbox** wenn Vollzugriff nötig).
2. Tab „Settings" → Redirect URIs: `http://localhost:53682/` eintragen.
3. App Key (Client ID) und App Secret notieren — die brauchen wir für den Refresh-Aufruf.

OAuth-Flow auf der AI-Node durchführen (headless → manueller Code-Exchange). Ergebnis: `~/.config/dbxcli/credentials.json` mit `access_token`, `refresh_token`, `client_id`, `client_secret`, `expires_in`.

### `dbx`-Wrapper (Auto-Refresh)

dbxcli selbst bietet **keinen** Auto-Refresh. Lösung: Wrapper in `~/.local/bin/dbx`, der bei `401`/`expired_access_token`-Fehler automatisch den Token refresht, ihn in `credentials.json` zurückschreibt und den Aufruf mit dem neuen Token wiederholt.

**Beispiel-Wrapper unter `/home/hermes/.local/bin/dbx`** auf der AI-Node, funktioniert seit 2026-08-24. Pattern-Details in dieser Referenz. **Vollständiges, getestetes Template unter `scripts/dbx-wrapper.sh`** in diesem Skill — kann 1:1 kopiert und mit `CLIENT_ID` + `CLIENT_SECRET` aus der Dropbox-Dev-Konsole angepasst werden.

**Wichtige Pitfalls beim Wrapper-Bau:**

- **KEIN `set -e`** im Wrapper. Der erste dbxcli-Aufruf wird bei abgelaufenem Token mit Exit-Code ungleich 0 enden — `set -e` würde das Skript abbrechen, bevor der Refresh-Pfad greift.
- Refresh-Pfad muss `401`, `invalid_access_token`, `expired_access_token` UND `authentication` matchen. dbxcli formuliert den Fehler je nach Version unterschiedlich.
- Beim Schreiben der credentials.json alle Felder erhalten (scope, uid, account_id) — nur `access_token`, `refresh_token` und `last_refresh` überschreiben. Sonst verlierst du Audit-Infos.
- Wenn Dropbox einen neuen `refresh_token` mitschickt (Rotation), übernehmen. Wenn nicht, alten behalten.
- Curl-Output über Python `json.load` parsen, nicht über `jq` — `jq` ist nicht überall installiert.

Refresh-Endpoint (das macht der Wrapper):

```bash
curl -X POST https://api.dropboxapi.com/oauth2/token \
    -d "grant_type=refresh_token" \
    -d "refresh_token=$REFRESH" \
    -d "client_id=$CLIENT_ID" \
    -d "client_secret=$CLIENT_SECRET"
```

Refresh-Token hält ~4 Jahre. Access-Token wird beim Refresh automatisch erneuert (alle 4h).

## PKCE-OAuth-Flow auf Headless-Knoten (Pitfall)

Wenn `dbxcli login` auf einem headless Knoten nicht greift:

- PTY stirbt nach wenigen Sekunden (dbxcli liest stdin für den Auth-Code, der Background-Prozess wird beendet)
- Race-Condition: dbxcli generiert pro Aufruf eine neue `code_challenge`, der vom User manuell eingegebene Code passt nicht
- App-Konfiguration erfordert Scoped Access statt Full Dropbox, dbxcli meckert

Dann: kompletten OAuth-2-Flow mit PKCE selbst in Python fahren, Ergebnis direkt in `~/.config/dbxcli/credentials.json` schreiben.

1. **NIEMALS** den Auth-Code per `echo "<code>" | dbxcli login` pipen. dbxcli generiert bei jedem Aufruf eine neue `code_challenge`, der gepipte Code passt dann nicht zur Challenge → `code has expired (within the last hour)` oder `invalid_grant`.
2. **Stattdessen** den Flow komplett selbst in Python machen:
   - `code_verifier` und `code_challenge` selbst generieren.
   - Authorization-URL bauen, in Browser öffnen lassen, Auth-Code zurückbekommen.
   - Code + Verifier per `requests.post` gegen `https://api.dropboxapi.com/oauth2/token` tauschen.
   - Ergebnis direkt in `~/.config/dbxcli/credentials.json` schreiben.

Begründung: nur so kontrolliert der Assistant die Challenge-Verifier-Paarung selbst, keine Race-Condition.

**Vollständiges Template unter `scripts/dbxcli-oauth-pkce.py`** — Python-Skript, das den kompletten Flow inklusive Authorization-URL-Ausgabe, Code-Eingabe und credentials.json-Schreiben automatisiert. Standardbibliothek reicht (kein `requests` nötig). Bedienung: App Key/Secret im Kopf eintragen, Skript starten, ausgegebene URL im eingeloggten Dropbox-Account öffnen, „Allow", den `code`-Wert aus der Redirect-URL (`http://localhost:53682/?code=...`, alles nach `code=` bis `&`) einfügen.

## Das Muster dahinter (falls es neu gebaut werden muss)

```python
import secrets, hashlib, base64, json, requests, urllib.parse

# 1. PKCE-Paar generieren
code_verifier = base64.urlsafe_b64encode(secrets.token_bytes(32)).rstrip(b'=').decode()
code_challenge = base64.urlsafe_b64encode(
    hashlib.sha256(code_verifier.encode()).digest()
).rstrip(b'=').decode()

# 2. Authorization-URL bauen
client_id = "<APP_KEY>"
params = {
    "client_id": client_id,
    "response_type": "code",
    "code_challenge": code_challenge,
    "code_challenge_method": "S256",
    "token_access_type": "offline",  # WICHTIG für Refresh-Token!
    "redirect_uri": "http://localhost:53682/",
}
auth_url = "https://www.dropbox.com/oauth2/authorize?" + urllib.parse.urlencode(params)

# 3. User öffnet URL im Browser, kopiert Auth-Code zurück
print("Bitte öffnen:", auth_url)
auth_code = input("Code: ").strip()

# 4. Token-Exchange
resp = requests.post(
    "https://api.dropboxapi.com/oauth2/token",
    data={
        "code": auth_code,
        "grant_type": "authorization_code",
        "client_id": client_id,
        "code_verifier": code_verifier,
        "redirect_uri": "http://localhost:53682/",
    },
    timeout=10,
)
resp.raise_for_status()
tokens = resp.json()

# 5. credentials.json schreiben (alle Felder!)
creds = {
    "access_token": tokens["access_token"],
    "refresh_token": tokens.get("refresh_token", ""),
    "expires_in": tokens.get("expires_in", 14400),
    "token_type": tokens.get("token_type", "bearer"),
    "scope": tokens.get("scope", ""),
    "uid": tokens.get("uid", ""),
    "account_id": tokens.get("account_id", ""),
    "client_id": client_id,
    "client_secret": "<APP_SECRET>",  # für Refresh
    "last_refresh": "<ISO-Zeitstempel>",
}
with open("/home/hermes/.config/dbxcli/credentials.json", "w") as f:
    json.dump(creds, f, indent=2)
```

## Kritische Details

- **`token_access_type=offline`** in der Auth-URL → Dropbox schickt einen `refresh_token` zurück. Ohne diesen Parameter gibt's nur den kurzlebigen Access-Token. `token_access_type=offline` ist NICHT default; ohne kommt kein Refresh-Token und alle 4h ist Schluss.
- **`code_verifier`** muss exakt zu der `code_challenge` passen, die beim Auth-Aufruf generiert wurde. Wenn dbxcli oder ein anderer Prozess dazwischenfunkt, ist die Challenge futsch. Jede Skript-Instanz generiert einen neuen Verifier — der zurückgegebene Code gilt NUR für genau diese Challenge.
- **App Secret** mit in credentials.json speichern — der Refresh-Endpoint braucht es zusammen mit dem Refresh-Token. Nicht weglassen.
- **Kompletter Pfad** `~/.config/dbxcli/credentials.json` ist das, was dbxcli selbst liest (für `dbxcli login`). Manuell reingeschriebene Datei wird beim nächsten `dbxcli login` überschrieben.
- **Niemals den Auth-Code per Pipe an `dbxcli login` weitergeben** — dbxcli generiert eine eigene Challenge, der gepipte Code passt nicht → `code has expired (within the last hour)`.
- **Auth-Code hat nur ~5 Min Gültigkeit.** Nach Generate-URL → User-Authorize → Exchange muss alles in einer Session laufen.
- **`token_access_type=offline`** ist NICHT default. Ohne kommt kein Refresh-Token und alle 4h ist Schluss.

## Anschließend: dbx-Wrapper

Nach erfolgreichem OAuth-Flow den `dbx`-Wrapper in `~/.local/bin/dbx` anlegen (siehe oben „`dbx`-Wrapper"). Der Wrapper erkennt abgelaufene Access-Tokens anhand von `expired_access_token`/`401` und refresht automatisch.
