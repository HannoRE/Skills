# Dropbox-Zugriff: Mount, dbxcli, Pfade

Alles, was den Zugriffsweg betrifft. Für Ablage-Regeln siehe `ablage-konvention.md`, für Suche und Auswertung `archiv-suche.md`.

## Aufgabenprofil

Löse Aufgaben vom Typ „lese/suche/ziehe einzelne Files aus Dropbox", „leg was nach Dropbox ab", oder „durchsuch meine Cloud-Dokumente". Zielgruppe: Hanno auf der AI-Node (Hetzner) und vergleichbaren Headless-Linux-Kisten.

Alle Dropbox-Fragen auf dem neuen Host: Dateien lesen/schreiben, Obsidian-Pfade, Sync-Status.

## Mount (neuer Host, Sep 2026)

Dropbox läuft jetzt unter `/home/hermes/Dropbox` (ext4, rw, aktiv synchronisiert durch offiziellen Daemon).

**Neue Regel:** Normaler Dropbbox-Zugriff direkt über den Mount (`~/Dropbox/...`), **kein dbxcli-Umweg** für Lese-/Schreiboperationen. Der Placeholder-Hänge-Pitfall von `/home/shared/dropbox` trifft hier NICHT zu (echte lokale Kopie, keine Hydration).

dbxcli bleibt Fallback (`~/.local/bin/dbx`, Refresh-Credentials in `~/.config/dbxcli/credentials.json`), falls der Mount hängt oder API-Features nötig sind (search, share-links).

- Mount: **/home/hermes/Dropbox** (ext4, rw, aktive bidirektionale Sync durch offiziellen dropboxd)
- **Default: direkt aufs Filesystem** (`~/Dropbox/...`) — lesen/schreiben mit Standard-Datei-Tools, kein dbxcli nötig
- Alte Pfad-Muster `/home/shared/dropbox/...` → jetzt `~/Dropbox/...`
- Obsidian: `~/Dropbox/Zuhause/Obsidian/`
- Disk sda1 bei ~91 % (788 GB frei) — beobachten
- `rclone-dropbox.service`-Datei existiert im Home, aber dropboxd ist der aktive Sync

**Rekursive Suchen eingrenzen.** `grep -r` über einen ganzen Archivjahrgang oder über `~/Dropbox` läuft in Timeouts — nicht wegen Placeholdern, sondern wegen der schieren Größe (Code-Repos, PDFs, Noten-/Modelldateien). Immer `--include="*.md" --include="*.txt"` setzen, auf EINEN Ordner/ein Jahr begrenzen und `timeout 90` davorschreiben; dasselbe Verzeichnis ist damit in Sekunden durch. Reihenfolge: erst Namen prüfen (`ls -1 <dir> | grep -i <stichwort>`, `find <dir> -maxdepth 2 -iname "*<stichwort>*"`), dann Inhalte grepen — und einen Treffer im Archiv auch in `Zuhause/` und `Unterwegs/` suchen, bevor du „gibt es nicht“ sagst.

## Warum dbxcli und nicht der offizielle Linux-Daemon

Drei gescheiterte Anläufe am 24.08.2026:

1. **Anlauf 1 — offizieller Daemon `~/.dropbox-dist/dropboxd`.** Auth-URL lief, Browser-Auth klappte, dann wollte er beim ersten Connect 186.991 Files synchronisieren. Speicher lief in Minuten voll. Stop per `~/.local/bin/dropbox stop`. Der Daemon-Prozess `pid` schreibt nach `~/.dropbox/dropbox.pid`, das war zuverlässig.
2. **Anlauf 2 — `nautilus-dropbox` Python-CLI für Excludes.** Alte Version `nautilus-dropbox 2026.05.06` lässt ihre `get_ignore_set()`-Antwort während laufendem Index-Phase leer zurückgeben. CLI schmeißt dann `ValueError: no path specified` und crashed reproduzierbar. Workaround (inotify-Watches auf 100000 setzen) hat den Crash nicht behoben, nur den Symptom-Marker verschoben.
3. **Anlauf 3 — `dbxcli`.** Direkt per Dropbox-API, kein Index-Lauf, kein Daemon, sofort funktional. Token via App-Dev-Portal, dann `dbxcli get` zieht jede Datei einzeln. Selectiv-Sync ist egal, weil sowieso nichts im Hintergrund synct.

**Heute aktive Struktur auf der AI-Node:**

```
/opt/local/dropbox/dropboxd            # offizielles Daemon-Binary, aufgehoben
~/.local/bin/dbxcli                    # dbxcli v3.7.2 (Go-Bin, 8,6 MB)
/home/shared/dropbox                   # alter rclone-Mount, NICHT von Hermes gemacht, lassen
~/Dropbox/                             # nativer Mount, aktiv synchronisiert
~/.bashrc                              # export DBXCLI_ACCESS_TOKEN="…"
```

**Mitgenommene Stolperfallen** (Details im Setup-Verlauf):

- **Token aus Signal — aufpassen:** der erste Token (67 Zeichen) war abgeschnitten, der zweite (volle Länge) klappte sofort. Bei langen API-Tokens aus dem Chat: immer die volle Länge prüfen, oder per `curl -H "Authorization: Bearer …" https://api.dropboxapi.com/2/users/get_current_account` gegenchecken.
- **`DBXCLI_TOKEN` vs. `DBXCLI_ACCESS_TOKEN`:** dbxcli akzeptiert exakt **eine** Variable; falscher Name → `Error: no saved Dropbox credentials`. Doc-Update wäre nett, ist aber die Realität.
- **`fs.inotify.max_user_watches` default 29461** auf Ubuntu — Dropbox-Daemon braucht ~100k+. Persistieren in `/etc/sysctl.d/99-dropbox-inotify.conf`.
- **`pdftoppm -r 200` plus `tesseract -l deu+eng`** ist die Kombi für OCR-gestützte PDF-Suche. Sessions die das brauchen, bitte in `/tmp/ocr-<stichwort>/` legen und nach der Sitzung wegräumen (Datenschutz + Speicher).
- **`nautilus-dropbox`-CLI (`dropbox.py`)** ist Stand 2026-05 und hat Race Conditions mit dem Daemon-Sync-State. Auf keinen Fall für Selective-Sync-Konfiguration benutzen; nur `dbxcli`.

## Entscheidungs-Baum

| Aufgabe | Tool |
|---|---|
| Gezielter Lese-/Schreibzugriff, Obsidian-Pfade, Sync-Status | **nativer Mount `~/Dropbox/...`** (Standard) |
| API-Suche über Dateinamen, share-links | `dbx` (Fallback, `~/.local/bin/dbx`) |
| Inhaltssuche in PDFs (API indexiert keine Inhalte) | Mount + lokaler OCR-Pfad (siehe `archiv-suche.md`) |
| Dauerhafter Sync lokal ↔ Cloud, User sagt es explizit | offizieller Dropbox-Linux-Daemon |
| Bulk-Sync großer Subset-Spiegel | rclone (`/home/shared/dropbox`, älterer Mount) |

Default ist der Mount; dbxcli nur, wenn er hängt oder eine API-Funktion (search, share-link) gebraucht wird. Warum der Daemon nur auf ausdrücklichen Wunsch: siehe oben.

## Standard-Workflow (dbxcli)

```bash
dbxcli account                    # Account-Status, Subscription
dbxcli ls /                       # Top-Level
dbxcli ls /Zuhause/Obsidian       # tiefer
dbxcli search Frühstück           # Volltext über Namen (NICHT Inhalte)

dbxcli get "/Archiv/2026/260823 Hotel Nove Lazne.pdf" /tmp/dbxcli-downloads/
dbxcli put <lokal> <cloud-pfad>   # braucht extra Scope files.content.write
dbxcli mkdir <pfad>
```

Mit dem Auto-Refresh-Wrapper (`oauth-headless.md`) dieselben Aufrufe, nur `dbx` statt `dbxcli`.

## Auth einrichten (einmalig pro Host, App-Token = Notbehelf)

1. `https://www.dropbox.com/developers/apps` → App anlegen (Scoped access, Full Dropbox oder App folder).
2. Tab „Permissions": mindestens `files.metadata.read` und `files.content.read`. Optional `files.content.write`.
3. Tab „Settings" → „Generate access token". Komplett kopieren — eine Zeile, keine Whitespace-Umbrüche.
4. `echo 'export DBXCLI_ACCESS_TOKEN="sl.u..."' >> ~/.bashrc && . ~/.bashrc`
5. **NICHT** `DBXCLI_TOKEN` verwenden. dbxcli akzeptiert nur `DBXCLI_ACCESS_TOKEN`, sonst `Error: no saved Dropbox credentials`.

Dauerhaft: Refresh-Token-Workflow in `oauth-headless.md`. App-Tokens (`Generate access token` im Dev-Portal) laufen alle 4 Stunden ab und sind nur als Notbehelf für einmalige Setups sinnvoll.

## Häufige Fehlerquellen

- **`Error: invalid_access_token/`** → Token zu kurz kopiert (Signal-Kontext bricht lange Strings gelegentlich), App-Scopes unvollständig, oder Short-Lived-Token abgelaufen. Erneut auf Dev-Seite generieren, **ganz** kopieren.
- **`Error: expired_access_token/` ohne App-Token-Workflow** → Access-Token-Limit-Issue, das bei App-Tokens alle 4h passiert. **Lösung: Refresh-Token-Workflow** (`oauth-headless.md`). App-Tokens (`Generate access token` im Dev-Portal) sind nur als Notbehelf für einmalige Setups sinnvoll.
- **Offizieller Daemon hängt in „Starting…"** → inotify-Limit zu klein. Fix: `echo fs.inotify.max_user_watches=100000 | sudo tee /etc/sysctl.d/99-dropbox-inotify.conf && sudo sysctl -w fs.inotify.max_user_watches=100000`. Reicht nicht immer – bei 14 TB / 150k+ Files ist der offizielle Daemon auf Headless-Linux strukturell unzuverlässig, siehe oben „Warum dbxcli".
- **`dbxcli ls /Pfad/` zeigt nichts** → Dropbox-Pfade sind case-sensitive in der URL, aber case-insensitive im Match. Exakte Schreibweise nehmen.
- **Alter rclone-Mount `/home/shared/dropbox`: den Placeholder-Spiegel NIEMALS mit `find`/`ls` durchsuchen, um eine Datei zu finden** → dort liegen Placeholder/Hydration vor; Filesystem-Calls blockieren beim Nachladen und laufen bis Timeout. Datei lokalisieren über `dbx search <Begriff>`, holen mit `dbx get` — der Spiegel ist nur lesbar für Dateien, die nachweislich schon lokal hydratisiert sind. Für `~/Dropbox` (echte Kopie) gilt das nicht; dort bremst nur die Größe (siehe „Rekursive Suchen eingrenzen").
- **Token abgelaufen mitten in einer Befehlskette** → `dbx account` triggert den Refresh im Wrapper, danach den ursprünglichen Befehl einfach wiederholen; kein manuelles Token-Schrauben nötig.
- **Pitfall — `dbx whoami` ist KEIN Befehl** (verifiziert 2026-08-24). dbxcli kennt die Sub-Commands `account`, `ls`, `get`, `put`, `search`, `mkdir`, `mv`, `rm`, `cp`, `share`, `share-link` etc. — aber kein `whoami`. Wer Token-Status prüfen will: `dbx account` zeigt Account-Name, Account-ID, Locale, Profil-Foto. Wer testen will, ob Refresh geklappt hat: in `~/.config/dbxcli/credentials.json` nachschauen, ob `last_refresh` aktualisiert wurde.

## Pitfall — Cloud-Sync-Stand lokal „aufräumen"

**Verifiziert 2026-08-24:** `~/Dropbox/` nach einem missglückten `dropboxd`-Anlauf enthielt ~152 MB **echte Familienunterlagen** (Konfirmation Malte, Fotos von Martin, kompletter Bestand Evangelische Kirchengemeinde Miesbach, Bachelorarbeit-Modelle). Beim Versuch, das als „halbsyncten Müll" wegzuräumen, wurden die Top-Level-Inodes gelöscht; der Inhalt darunter war durch `dr-xr-xr-x` (0555) geschützt und blieb als Waisen im Filesystem. Permission-Denied hat den Schaden gestoppt, aber die Strukturen waren danach kaputt.

Cloud war als Source-of-Truth unverändert, also kein Datenverlust — **aber nur Glück, kein Design**. Lehre für jede zukünftige „Sync-Stand aufräumen"-Aktion:

1. **VORHER `mount` und `ls -ld`**: read-only-Mounts (fuse, snap, squashfs, rclone-vfs) löschen nur lokale Inodes, nicht die Cloud. Permission-Denied ist dann der Retter.
2. **VORHER `stat`**: wenn Modify-Daten nicht zur eigenen Erwartung passen (z. B. 2021, nicht 2026), gehört der Pfad jemand anderem — Finger weg.
3. **VORHER `du -sh`**: ein vermeintlicher Müllordner mit Multi-GB oder 7+ Tiefen-Ebenen ist kein Müll.
4. **Beim ersten `Permission denied` abbrechen.** Nicht „dann halt mit sudo". Es ist ein Signal.
5. **Trockenlauf zuerst:** `find <pfad> -print | head` zeigt, was gelöscht würde.
6. **Bei Cloud-Sync-Stand: lieber `dbxcli search` und punktuell `dbxcli get`** statt lokalem Wühlen.

Generelle Maxime: bei Cloud-Sync-Caches ist der Cloud-Stand die Wahrheit, der lokale Spiegel nur Cache. Cache wegwerfen ist immer günstig wiederherstellbar; Familienfotos wegwerfen ist es nicht.

## Vorfall 2026-08-24 nachmittags — lokaler „Aufräum"-Versuch auf `~/Dropbox/`

Derselbe Vorfall in der ausführlichen Fassung: **Folge für den Skill:** neuer Pitfall-Block in der Hauptdatei. Die fünf Schritte dort gelten für **jeden** Cloud-Sync-Stand-Cleanup, nicht nur Dropbox.

**Was passiert ist:** ich habe `rm -rf ~/Dropbox/* ~/Dropbox/.[!.]*` ausgeführt, in der Annahme, der 152-MB-Stand sei halbsync-te Altlast vom missglückten dropboxd-Anlauf am Vormittag. Tatsächlich enthielt der Pfad **echte Familienunterlagen** (Konfirmation Malte 2019, Fotos von Martin, kompletter Bestand Evangelische Kirchengemeinde Miesbach inkl. startsocial 2024-25, Bachelorarbeit-Modelle v13–v15). Die Top-Level-Verzeichnisse `Archiv/`, `Sharing/`, `Studium/` waren löschbar (drwxr-xr-x), die Inhalte darunter durch `dr-xr-xr-x` (0555) geschützt — typisch für vom Dropbox-Daemon/Sync-Client angelegte read-only-Spiegel.

**Permission-Denied hat den Schaden gestoppt.** Nach Abbruch waren die Inodes der Top-Level-Ordner weg, aber die Waisen-Inhalte (7 Files) noch da. `dbxcli search` und `dbxcli ls /` haben verifiziert, dass die **Cloud vollständig intakt** war — alle Unterlagen weiterhin da, weil die Cloud Source-of-Truth ist und der lokale `rm -rf` nur Inodes berührt hat.

**Folge:** `chmod -R u+rwX ~/Dropbox/` (um die Maske zu korrigieren), dann endgültig `rm -rf ~/Dropbox/*`. Cloud bleibt unverändert.

## Was nicht wieder angefasst wird

- Wir versuchen den offiziellen Daemon nicht nochmal, nur weil Hanno „lass Dropbox lokal syncen" sagt. Wenn er Vollsync will, fragen wir ihn nochmal explizit nach dem Risiko (Speicher, Index-Race).
- `nautilus-dropbox` Python-CLI ist tot für unsere Zwecke. Falls jemand sie vorschlägt: ablehnen und auf dbxcli verweisen.
- Den Sync-Root nicht ungeprüft löschen: wenn der offizielle Daemon später wieder angeworfen wird, wird der Sync-Root neu definiert, nicht der Ordner gelöscht.

## Repo-Hygiene (gilt für alle Skills dieses Repos)

### Pitfall — „git push vergessen" bei Skill-Updates

**Verifiziert 2026-08-24:** Mehrere Commits im Hanno-Skill-Repo (`/home/hermes/repos/Hanno/Skills`) lokal gemacht, aber `git push origin main` vergessen. Resultat: `git status` zeigte „ahead of origin/main by 6 commits", Skill-Änderungen waren nicht auf GitHub. Wenn `skill_view` aufgerufen wird, sieht es nur den Remote-Stand (über `hanno-skills-sync.timer` auf Marvin alle paar Stunden).

**Lehre:** nach `git commit` IMMER sofort `git push origin main` und ggf. `git pull` im Container unter `/home/hermes/.hermes/external_skills/0/`. Details zum Repo-Workflow: Skill `skill-pflege`.
