---
name: obsidian-vault-pflege
description: "Obsidian-Vault pflegen: Struktur, Stil, sicheres Schreiben."
---

# Obsidian – Vault-Pflege

## Ablage-Vorprüfung (Pflicht, bevor eine Datei entsteht)

Gilt für Archiv und Vault. Drei Zeilen, die drei Korrekturrunden ersetzen:

1. Nachbarn ansehen: `ls -1p ~/Dropbox/Archiv/$(date +%Y) | grep "^$(date +%y%m)" | tail -10` — liegen dort Ordner oder flache Dateien, wie heißt der Namensanfang?
2. Dateizahl bestimmen: **eine Datei → flach** in `Archiv/JJJJ/JJMMDD <Titel>.<ext>`, die gleichnamige `.md` daneben. **Zwei oder mehr Dateien desselben Vorgangs → Ordner** `Archiv/JJJJ/JJMMDD <Titel>/`, die `.md` darin und mit demselben Namensanfang wie der Ordner (`README.md` nur bei Code-Projekten).
3. Nie eine Datei direkt unter `Archiv/` — dort liegen nur Jahresordner und fünf Altbestände. Ein thematischer Sammelordner neben der Jahresstruktur ist derselbe Fehler.

Verbindlich ist `Zuhause/Obsidian/Ressourcen/Server/Dropbox Ordnerstruktur.md`, Abschnitt `Archiv`. Die Prüfung gilt, weil die Ablage das ist, was geprüft wird — nicht die Formulierung im Chat.

Vault-Wurzel: `Dropbox/Zuhause/Obsidian/`. Persönliche Notizen liegen in `Notizen.md`; alles, was
dauerhaft bleiben soll, ist in die PARA-Light-Kategorien einsortiert: `Persönlich/`
(Konstanten + Sammlungen), `Projekte/` (aktive Vorhaben), `Ressourcen/` (reines Nachschlagewerk,
enthält u. a. `Server/`) und `KI Workspace/` (Input/Output für KI-Routinen, nicht für Hanno).
Daneben zwei weitere Top-Level-Ordner mit eigener Semantik: `Tagebuch/` (Chronologie) und
`Rezepte/` (Kochrezepte).

## Harte Regeln

- `Notizen.md` ist ausschließlich Hannos persönliche Notizfläche. Niemals dauerhafte Referenzen, Tool-Doku oder Projektinhalte dort ablegen.
- Neue thematische Inhalte gehören in einen der PARA-Light-Ordner: `Persönlich/` für Konstanten und persönliche Sammlungen, `Projekte/` für laufende Vorhaben mit klarem Ziel, `Ressourcen/` für reines Nachschlagewerk ohne Lebensbezug. Top-Level-Verzeichnisse `Tagebuch/`, `Rezepte/` und `KI Workspace/` haben eigene Semantik (Chronologie, Kochrezepte bzw. Maschinen-Workspace) und bleiben reserviert.
- Niemals Inhalte aus `Notizen.md` automatisch verschieben; Hanno entscheidet.
- Brainstorming-Stände, Tagesdiskussionen oder Notizen, die den Stand eines Moments festhalten, gehören nicht in den Vault. Sie werden mit `YYMMDD <Begriff>.md` ins `Archiv/YYYY/` gelegt und nicht in Obsidian gepflegt. Begründung: nichts ewig Bestehendes, kein Tagebucheintrag, sondern eine Momentaufnahme, die archiviert wird. Beispiel: Vier App-Ideen für den Urlaub (Diskussion mit Papa, 20.08.2026) wurde als `Archiv/2026/260820 App Ideen für den Urlaub.md` abgelegt, nicht in `Obsidian/Projekte/`.
- **Doku bleibt langlebig, Logs gehören ins Archiv.** Eine Obsidian-Notiz beschreibt, wie etwas **jetzt** ist und warum, nicht wie es dazu kam. Datierte Nachträge, Debugging-Chroniken, Vorfallprotokolle, einmalige Prüfungen und abgehakte Aufgaben kommen als `YYMMDD <Begriff>.md` nach `Dropbox/Archiv/YYYY/`. Was daraus dauerhaft gilt (Festlegungen, Stolpersteine, Rezepte), wird thematisch in die Doku geschrieben. Die Notiz verlinkt das Archiv, und das Archiv darf die Notiz verlinken; der Verweis auf eine Archivdatei ist ein Klartext-Pfad, kein Wikilink. Wächst eine Notiz zu einem Logbuch, die ganze alte Fassung unverändert ins Archiv kopieren, dann die Notiz thematisch neu schreiben (so geht nichts verloren). Beispiele: `Archiv/2026/261025 Server-Infrastruktur Logbuch.md`, `Archiv/2026/261025 PHP2Shell Prüfung.md`.
- **Kein `&` in Dateinamen, Titeln, Überschriften und Verweisen, stattdessen „und“.** Über die Nextcloud-Notes-API landet ein `&` im Titel vermutlich als `&amp;` im Dateinamen; Wikilinks mit `&` zeigen dann ins Leere. Ausnahmen sind nur Eigennamen und Shell-Code.
- **Standorte** liegen in `Persönlich/Standorte.md` (seit 2026-09-01). NICHT als Sektion in eine bestehende IT-/Infrastruktur-Notiz einbetten — Standorte sind semantisch persönliche Konstanten, nicht IT-Thema. Verwandte IT-Sicht (Serverschrank-Inventar, HA-Flächen, Tailscale-IPs) bleibt separat in `Ressourcen/Server/Netzwerk und Hardware – Physische Infrastruktur.md` und referenziert `Persönlich/Standorte.md`.

## Stil

- Doku knapp, vollständige Sätze, kein Marketing-Sprech.
- Tabellen statt Aufzählungen, wenn Inhalte ohne Beschreibung stehen bleiben.
- Codeblöcke für Befehle und Konfigausschnitte.
- Datum im Header als `## YYYY-MM-DD` oder `# YYYY-MM-DD`.

## Vault-Struktur-Migration

Stand 2026-09-01: das alte Schema (`Referenz/` für Dauer-Notizen, `Bereiche/` als
PARA-Bereichs-Kategorie, `AI Only/` als Top-Level) wurde aufgelöst zugunsten des
PARA-Light-Schemas (Persönlich / Projekte / Ressourcen / KI Workspace). Alle früheren
Wikilinks wurden aktualisiert; falls in einer Notiz noch ein alter Pfad auftaucht,
ist das ein Migrations-Bug und sollte gefixt werden (nicht stillschweigend
hingenommen).

### Migrations-Workflow (wenn Hanno eine Vault-Umstrukturierung anstößt)

Bewährte Reihenfolge — in der Praxis am 2026-09-01 durchgespielt:

1. **Bestandsaufnahme.** Erst alle Top-Level-Ordner auflisten (`ls -1 -d */`), dann in jeden Ordner schauen, was drin ist. Faustregel: ein Ordner mit 0–2 Dateien ist verdächtig — entweder frisch angelegt und leer, oder eine vergessene Nische.
2. **Mapping-Plan als Datei ablegen.** NICHT sofort umziehen. Erst eine `.umbau-mapping.md` im Vault anlegen mit der Tabelle „Von → Nach / Warum". Das ist die Denkpause und macht den Plan sichtbar für Hanno, bevor irgendwas verschoben wird.
3. **Clarify der offenen Fragen.** Wenn mehrere plausible Mappings existieren (z. B. „kommt KI-Agenten nach Persönlich oder als eigener Top-Level?"), mit `clarify` nachfragen. Bei der Migrationsentscheidung sind oft mehrere Wege sinnvoll; die Wahl sollte begründet sein, nicht default.
4. **Atomar umbenennen.** `os.rename(src, dst)` statt `shutil.copy2`+`os.remove`. Reason: `copy2` ruft `copystat` auf, das bei gerade-von-Dropbox-aktualisierten Dateien race-conditiont mit `OSError: [Errno 5] Input/output error`. `os.rename` ist atomar auf demselben Filesystem und umgeht den read+write-Pfad.
5. **Leere Ordner aufräumen.** Wenn ein Quellordner nach allen Moves leer ist, löschen (sonst Geisterordner).
6. **Wikilinks in einem Rutsch updaten.** Grep nach `\.\./<alterOrdner>/`, `\.\./<alterOrdner>/`, `<alterOrdner>/` in allen Wikilinks. Plain-Text-Treffer (Beschreibungen alter Struktur in Doku-Notizen) NICHT vergessen — die muss man mit Sinn ersetzen, nicht stumm durchgehen lassen.
7. **README der migrierten Ordner anpassen.** Header und „Verwandt"-Abschnitt auf neue Pfade. Migrations-Notiz („Pfad seit YYYY-MM-DD: … vorher unter ALT/") bewusst behalten — sie dokumentiert, warum der Ordner mal woanders war.
8. **Vault-Doku updaten.** Wenn es eine Notiz gibt, die die Vault-Struktur selbst dokumentiert (typisch: `Ressourcen/Server/Dropbox Ordnerstruktur.md`), Sektion Vault mit dem neuen Schema überschreiben + Migrations-Hinweis anhängen.
9. **Pre-Commit-Gate.** Wenn das Repo betroffen ist (Skills, Sync-Skripte): Grep über `git diff --cached` nach alten Pfad-Patterns, dann commit + push. Beispiel: dieser Skill musste 2026-10-15 gepatcht werden, weil die Vault-Wurzel-Regel noch auf den alten Pfad ohne `Dropbox/`-Präfix zeigte.
10. **Cloud-Sync triggern.** Vault-Änderungen sind erst sichtbar, wenn die geänderten Notizen per `dbx put` zurück in die Dropbox geschoben werden. Dropbox synct **nicht** automatisch in die andere Richtung (lokal → cloud muss explizit).

### Anti-Patterns (was Hanno explizit nicht will)

- **Standort-Info als Sektion in eine IT-Notiz einbetten.** Hanno hat am 2026-09-01 explizit widersprochen: Standorte sind persönliche Konstanten, nicht IT. Lieber eigene `Persönlich/Standorte.md` mit gegenseitigem Verweis auf die IT-Sicht in `Ressourcen/Server/`.
- **Tags statt Struktur.** User-Meinung: PARA-light-Top-Level-Ordner sind besser als ein Wust von Tags, weil sichtbar beim Öffnen ohne Plugin-Abhängigkeit. Tags nur für Querschnitte (z. B. `#reise`, `#2026`) zusätzlich zur Ordner-Struktur, nicht statt.
- **Zahlen-Präfixe (`0 Persönlich/`, `1 Projekte/`).** User-Präferenz vom 2026-09-01: Ordnernamen ohne Zahlen, weil alphabetische Sortierung in Obsidian ohnehin automatisch passiert und Zahlen visuell stören.

## Operationen

- Vor jedem Schreibvorgang die Zieldatei lesen, damit der aktuelle Stand bekannt ist.
- Niemals vorhandene Inhalte überschreiben oder löschen.
- Bei Aktualisierungen Patch statt Full-Write — Änderung lokal in den vollständig gelesenen Inhalt einfügen, nicht nur den neuen Abschnitt isoliert schreiben.

### Pitfall — WebDAV/Notes-Schreiben ersetzt immer die ganze Datei

**Verifiziert 2026-10-15:** Jeder Zugriffsweg, der über WebDAV schreibt (dazu zählt Claudes Nextcloud-Notes-Zugriff, siehe „Zugriffsweg" unten), ersetzt beim Schreiben die **gesamte Datei** — es gibt kein serverseitiges Append/Patch. Es gibt also keinen "nur den geänderten Abschnitt senden"-Modus.

**Deshalb zwingend, bei jedem Schreibvorgang über diesen Weg:**
1. Datei vollständig lesen, inklusive ETag (falls das Tool ihn liefert).
2. Änderung **lokal** in den vollständigen, gelesenen Inhalt einfügen (nicht nur den neuen Teil im Kopf behalten).
3. Den **kompletten** (geänderten) Inhalt zurückschreiben, mit dem gelesenen ETag, falls das Tool das unterstützt — verhindert ein Lost-Update, wenn sich die Datei zwischen Lesen und Schreiben anderswo geändert hat (z. B. durch Hanno selbst in Obsidian).
4. Ohne Etag-Unterstützung: unmittelbar vor dem Schreiben nochmal lesen, um die Race-Condition-Fenster möglichst klein zu halten.

## Zugriffsweg (agentenabhängig)

Claude und Hermes arbeiten auf denselben Dateien, nur über unterschiedliche Schnittstellen:

- Claude (claude.ai Web, ohne Dateisystem): über die Nextcloud-Notes-Tools (`nc_notes_*`), die intern per WebDAV schreiben (siehe Pitfall oben). Die Nextcloud-Kategorie entspricht dem Obsidian-Ordner, der Notiztitel entspricht dem Dateinamen ohne `.md` (Beispiel: Kategorie „Tagebuch", Notiz „2026" = `Tagebuch/2026.md`).
- Claude Code auf Mercury, Laptop und Desktop: direkter Dateizugriff auf `~/Dropbox/Zuhause/Obsidian/...`, wie Hermes. Auf Mercury ist das ein rclone-FUSE-Mount; der Schritt „Cloud-Sync triggern“ entfällt dort, die Dateien erscheinen selbständig in der Cloud.
- Hermes: direkter Dateizugriff auf den Obsidian-Vault-Pfad (`~/Dropbox/Zuhause/Obsidian/...`).

### Pitfall — Dropbox-Mount: Zeitstempel und I/O-Fehler (beobachtet 2026-10-25)

Auf dem FUSE-Mount verändert Dropbox die Änderungszeit einer Datei auch ohne inhaltliche Änderung. Zwei Folgen:

- Das Schreib-Werkzeug von Claude Code meldet „file modified since read“, obwohl sich der Inhalt nicht geändert hat. Vergleichen (Größe, `cmp` gegen eine Kopie), die Datei kurz neu einlesen und erneut schreiben.
- `sed -i` und ähnliche Werkzeuge, die eine temporäre Datei anlegen und umbenennen, können mit `Input/output error` abbrechen, obwohl die Änderung angekommen ist. Danach immer Größe und Inhalt prüfen, nicht blind wiederholen. Für Umbenennungen `os.rename` verwenden (siehe Migrations-Workflow, Schritt 4), für Inhaltsänderungen das Edit-Werkzeug oder ein Python-Skript, das die Datei einmal komplett schreibt.

### Pfad-Update nach Host-Wechsel (Sep 2026)

Hermes' Vault-Wurzel ist jetzt `/home/hermes/Dropbox` (nativer Daemon-Mount,
bidirektional synchronisiert). Der alte Pfad `/home/shared/dropbox/` existiert
auf dem neuen Host nicht mehr. Schreibvorgänge gehen direkt auf den Mount
(`~/Dropbox/Zuhause/Obsidian/...`); der alte Migrations-Schritt 10
(„Cloud-Sync triggern“ per `dbx put`) entfällt mechanisch — der Daemon
synchronisiert selbständig. Verifikations-Praxis: nach wichtigen Schreibvorgängen
kurz prüfen, dass die Datei in der Cloud auftaucht.
