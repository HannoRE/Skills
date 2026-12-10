#!/bin/bash
# dbx — Auto-Refresh-Wrapper für dbxcli.
#
# Verwendung: wie dbxcli, aber mit automatischer Token-Erneuerung bei 401/expired.
#   dbx account
#   dbx ls /Zuhause/Obsidian
#   dbx get /Pfad/zur/datei.md /tmp/local.md
#   dbx put /tmp/local.md /Pfad/zur/datei.md
#
# Voraussetzungen:
#   - dbxcli installiert unter /home/hermes/.local/bin/dbxcli (oder im PATH)
#   - ~/.config/dbxcli/credentials.json mit refresh_token + client_id + client_secret
#     (Initial-Setup siehe references/oauth-headless.md, Abschnitt Refresh-Token-Workflow)
#
# Wichtige Pitfalls (in diesem Wrapper berücksichtigt, NICHT ändern):
#   - KEIN `set -e`: der erste dbxcli-Call kann bei expired Token mit Exit!=0 enden,
#     das muss den Refresh-Pfad triggern, nicht das Skript abbrechen.
#   - Bei Refresh: ALLE Felder in credentials.json behalten (scope, uid, account_id),
#     nur access_token / refresh_token / last_refresh überschreiben.
#   - Refresh-Token-Rotation: wenn Dropbox einen neuen refresh_token mitschickt,
#     übernehmen. Sonst alten behalten.

CRED_FILE="/home/hermes/.config/dbxcli/credentials.json"
CLIENT_ID="DEINE_APP_KEY_HIER"
CLIENT_SECRET="DEIN_APP_SECRET_HIER"
DBXCLI="/home/hermes/.local/bin/dbxcli"

if [ ! -f "$CRED_FILE" ]; then
    echo "No credentials at $CRED_FILE." >&2
    exit 1
fi

# Tokens lesen — KEIN set -e hier.
ACCESS=$(python3 -c "
import json
with open('$CRED_FILE') as f:
    d = json.load(f)
print(d.get('access_token', ''))
" 2>/dev/null)

REFRESH=$(python3 -c "
import json
with open('$CRED_FILE') as f:
    d = json.load(f)
print(d.get('refresh_token', ''))
" 2>/dev/null)

if [ -z "$REFRESH" ]; then
    echo "No refresh_token in credentials." >&2
    exit 1
fi

# Erster Versuch mit aktuellem Access-Token
DBXCLI_OUTPUT=$(DBXCLI_ACCESS_TOKEN="$ACCESS" "$DBXCLI" "$@" 2>&1)
DBXCLI_EXIT=$?

# Auth-Fehler? Refresh.
NEEDS_REFRESH=0
if [ $DBXCLI_EXIT -ne 0 ] && echo "$DBXCLI_OUTPUT" | grep -qiE "(401|invalid_access_token|expired_access_token|expired.*token|authentication)"; then
    NEEDS_REFRESH=1
fi

if [ $NEEDS_REFRESH -eq 1 ]; then
    echo "[dbx] Access-Token abgelaufen, refreshing..." >&2
    RESP=$(curl -s -X POST "https://api.dropboxapi.com/oauth2/token" \
        -d "grant_type=refresh_token" \
        -d "refresh_token=$REFRESH" \
        -d "client_id=$CLIENT_ID" \
        -d "client_secret=$CLIENT_SECRET")

    NEW_ACCESS=$(echo "$RESP" | python3 -c "import sys, json; d = json.load(sys.stdin); print(d.get('access_token', ''))" 2>/dev/null)
    NEW_REFRESH=$(echo "$RESP" | python3 -c "import sys, json; d = json.load(sys.stdin); print(d.get('refresh_token', ''))" 2>/dev/null)

    if [ -z "$NEW_ACCESS" ]; then
        echo "[dbx] Refresh failed: $RESP" >&2
        exit 1
    fi

    [ -n "$NEW_REFRESH" ] && REFRESH="$NEW_REFRESH"

    # credentials.json aktualisieren — alle Felder behalten.
    python3 << EOF
import json
with open('$CRED_FILE') as f:
    d = json.load(f)
d['access_token'] = '$NEW_ACCESS'
d['refresh_token'] = '$REFRESH'
d['last_refresh'] = '$(date -Iseconds)'
with open('$CRED_FILE', 'w') as f:
    json.dump(d, f, indent=2)
EOF

    # Nochmal versuchen.
    DBXCLI_OUTPUT=$(DBXCLI_ACCESS_TOKEN="$NEW_ACCESS" "$DBXCLI" "$@" 2>&1)
    DBXCLI_EXIT=$?
fi

echo "$DBXCLI_OUTPUT"
exit $DBXCLI_EXIT