---
name: archiv-und-ablage
description: "Archiv ablegen, Chat-Anhänge sichern, Dropbox durchsuchen."
version: 1
author: Mycroft
license: MIT
metadata:
  hermes:
    tags: [archiv, dropbox, anhang, ablage, pdf, ocr, mount, dbxcli]
    related_skills: [obsidian-vault-pflege, ocr-and-documents, audio-transkription]
---

# Archiv und Ablage

Ein Skill für beides: Dateien ins Dropbox-Archiv legen (richtig benannt, am richtigen Ort, mit Notiz daneben) und dort wiederfinden und auswerten. Zugriffsweg (Mount, dbxcli, OAuth) ist mit drin.

## Wann dieser Skill greift

Trigger genau dann, wenn Hanno etwas vom Typ „Datei XY aus Dropbox", „leg das nach Dropbox", „durchsuch meine Cloud", „zeig mir meinen Dropbox-Inhalt" oder Ähnliches sagt. Auch bei allen Aufgaben, in denen `rclone` / `nautilus-dropbox` / der offizielle Dropbox-Linux-Daemon zur Sprache kommen könnte — der Skill lenkt die Auswahl weg von den schlechten Optionen hin zu `dbxcli`. Auf dem neuen Host hat der native Mount dieselbe Rolle. Dazu die Anhang-Fälle:

- Er schickt ein Bild/einen Screenshot zu einem laufenden Vorgang („und das Bild mit Parkplatz und Eingang").
- Ein Anhang gehört zu einer Archivnotiz oder einem Termin und soll später wiederfindbar sein.
- Er fragt nachträglich „hast du das Bild auch abgelegt?" — dann ist das der Nachweis, dass dieser Skill nicht angewendet wurde.

NICHT triggern bei: OneDrive, Google Drive, iCloud, OwnCloud, Nextcloud (anderes Ökosystem), oder bei reiner Inhaltsfrage zu einer Datei, die anderswo vorliegt.

Hanno schickt Skizzen, Screenshots, Fotos und PDFs im Chat und erwartet, dass sie **dort landen, wo die zugehörige Notiz liegt** — nicht als Textbeschreibung, nicht "nur im Chat".

## Die Ablage-Regel (verbindlich)

> Wurzel ist immer ~/Dropbox/Archiv/JJJJ/. Eine Datei bleibt flach im Jahresordner, die gleichnamige .md liegt daneben. Zwei oder mehr Dateien desselben Vorgangs → Ordner Archiv/JJJJ/JJMMDD <Titel>/, die .md darin und mit demselben Namensanfang wie der Ordner (README.md/AGENTS.md nur bei Code-Projekten). Nie eine Datei direkt unter Archiv/ — dort liegen nur Jahresordner und fünf Altbestände. Wächst der Vorgang nachträglich, zieht die flache Datei samt .md in den Ordner. Vor dem Schreiben Nachbarn ansehen: ls -1p ~/Dropbox/Archiv/$(date +%Y) | grep "^$(date +%y%m)" | tail -10. Struktur-Doku: Zuhause/Obsidian/Ressourcen/Server/Dropbox Ordnerstruktur.md, Abschnitt Archiv.

Kurz: Jahresordner, `YYMMDD` als Namensanfang, `.md` neben der Datei bzw. im Vorgangsordner — und **nie eine flache Datei direkt unter `Archiv/`**. Wurzel unter `Archiv/` sind nur die Jahresordner und die fünf Altbestände `Aufnahmen/`, `Backup/`, `Bücher/`, `Musik/`, `Programme/`.

Entscheidungstabelle, Vorprüfung, Zähl- und Auditbefehle, Rangfolge der Quellen: `references/ablage-konvention.md`.

Wer die Regel prüfen oder eine bestehende Ablage auditieren will: `references/ablage-konvention.md` (Entscheidungstabelle, Zählbefehle, was gut aussieht).

Und: diese Skill **vor** dem Ablegen lesen, nicht danach. Die Ablage ist der Teil, an dem Hanno die Arbeit prüft. Widersprechen sich Skill und Dateisystem, gilt das Dateisystem — dann den richtigen Ordner suchen und die Abweichung melden.

## Anhang aus dem Chat ablegen (der häufigste Fall)

1. **Datei im Hermes-Cache finden.** Anhänge liegen unter
   `~/.hermes/cache/documents/native-inputs/<hash>/` (Originalnamen `img_*`, `audio_*`, `doc_*`), Bilder zusätzlich unter `~/.hermes/cache/images/`.
   Ohne Hash: `ls -lt ~/.hermes/cache/documents/native-inputs | head` oder `find ~/.hermes/cache -name "*.jpg" -newermt <gestern>`.
   **Der in der Chat-Nachricht genannte Pfad (`/opt/data/cache/documents/native-inputs/...`) ist der Pfad auf dem Hermes-Host und im Terminal-Backend nicht vorhanden** — siehe Pitfalls.
2. **Zielort bestimmen: Dateizahl entscheidet über Datei oder Ordner.** Wurzel ist immer `Dropbox/Archiv/<Jahr>/` — **nie direkt unter `Archiv/`** ablegen, dort liegt kein Dokument, nur Jahresordner und fünf Altbestände. Eine Datei bleibt flach (`.md` daneben), zwei oder mehr Dateien eines Vorgangs kommen in `YYMMDD <Titel>/` (`.md` darin, gleicher Namensanfang wie der Ordner). Vor dem ersten Schreiben die Nachbarn ansehen: `ls -1p ~/Dropbox/Archiv/$(date +%Y) | grep "^$(date +%y%m)" | tail -10`.
3. **Kopieren und verifizieren** (nicht verschieben — der Cache ist die Quelle des Chats):

       cp "<cache-pfad>" "<zielpfad>" && ls -l "<zielpfad>" && file "<zielpfad>"

4. **In der Notiz referenzieren.** Archivdateien als **Klartext-Pfad** (kein Wikilink, Archiv liegt außerhalb des Vaults), Vault-Dateien als Wikilink/Einbettung.
5. **Inhalt zusätzlich als Text festhalten** — Wegbeschreibung, Nummern, Ablauf, Beträge aus dem Bild. Die Information muss ohne Bild lesbar sein; der Bildverweis ist die Zugabe, nicht der Ersatz.
6. **Der Quell-Link gehört in dieselbe Ablage.** Gehört der Anhang zu einer Veranstaltung oder einem Dokument, das online liegt (Programmheft, Flipbook, Eventseite, Ticket-PDF), dann neben die Bilddatei eine `.md` mit gleichem Namensanfang: **Link als Klartext-URL**, was dahinter liegt, die aus dem Bild gelesenen Fakten, und ein Verweis auf die Bilddatei. Die Bilddatei allein reicht nicht — Hanno fragt nach („Hast du auch den Link dort abgelegt?“), weil er den Link später selbst wiederfinden will und nicht im Chatverlauf suchen möchte. Liegt der Termin auch im Kalender, denselben Link zusätzlich in die Terminbeschreibung.
7. **Erwähnen, wo es liegt**, mit Dateipfad — Hanno prüft nach. Bei einem Vorgang beide Dateien nennen (Bild und `.md`), nicht nur eine.

**Vollständig ist die Ablage, wenn:** Datei liegt am Zielpfad · `ls -l` und `file` sind geprüft · die Notiz verweist mit Pfad · der Inhalt steht zusätzlich als Text · der Quell-Link liegt in der `.md` · Hanno kennt den Pfad.

## Dokument finden und auswerten

Kurzform; die ausführliche Arbeitsweise steht in `references/archiv-suche.md`.

- Datum und Zeitzone prüfen, dann `Zuhause/Obsidian/Ressourcen/Server/Dropbox Ordnerstruktur.md` für die wahrscheinliche Ablage.
- Suchgebiet eingrenzen statt Baumlauf: `timeout 90 grep -ril --include='*.md' -e <Begriff> -e <Variante> <ordner>`. `grep -r` über ganz `~/Dropbox` läuft in den Timeout.
- Namensvarianten mitdenken (`DraWo`/`Drawo`/`Plan`), einen Archivtreffer auch in `Zuhause/` und `Unterwegs/` suchen, bevor du „gibt es nicht" sagst.
- Im Veranstaltungsordner `ls -la`: die zuletzt geänderte Datei ist meist die, die Hanno gerade ergänzt hat.
- PDFs: textbasiert per `pdftotext`/PyMuPDF, Scans per OCR (`pdftoppm -r 200` + `tesseract -l deu+eng`) oder pymupdf-Render + `vision_analyze`.
- Immer den Quellenpfad nennen; keine Lücken mit Vermutungen füllen.

## Zugriff auf Dropbox

- **Standard: nativer Mount** `~/Dropbox/...` (ext4, rw, echte lokale Kopie) — lesen und schreiben mit normalen Datei-Tools.
- **Fallback: `dbx`** (`~/.local/bin/dbx`, Wrapper um dbxcli) für API-Suche über Dateinamen, share-links, oder wenn der Mount hängt.
- Alter rclone-Mount `/home/shared/dropbox` nicht mehr verwenden; Placeholder-Regeln von dort gelten für `~/Dropbox` nicht.
- Entscheidungsbaum, Fehlerbilder, Sync-Cleanup-Regeln, Setup-Historie: `references/dropbox-zugriff.md`; OAuth/Refresh-Token: `references/oauth-headless.md`.

## Pitfalls

- **Der in der Chat-Nachricht genannte Pfad (`/opt/data/cache/documents/native-inputs/...`) ist der Pfad auf dem Hermes-Host und im Terminal-Backend nicht vorhanden.** Dort nicht suchen und daraus **nicht** schließen, die Datei existiere nicht — erst unter `~/.hermes/cache/` nachsehen. Ein "das Bild liegt nicht auf diesem Rechner" ist fast immer dieser Fehlschluss. **Erst nach dieser Suche eine Aussage über Erreichbarkeit treffen.** Ein `No such file` auf dem publizierten Pfad belegt, dass der falsche Baum geprüft wurde — nicht, dass der Anhang fehlt. „Das Bild kann ich nicht holen“ wurde schon als Fehlaussage zurückgenommen. Eine vorherige Fehlaussage im Chat ausdrücklich zurücknehmen („ich hatte am falschen Pfad gesucht: die Datei war da"), nicht stillschweigend nachliefern.
- **Bildinhalt mit eigenen Augen lesen, nicht annehmen.** `vision_analyze` auf den Originalpfad; das Modell sieht die Pixel, Beschreibungen aus dem Chattext sind unzuverlässig.
- **Keine Behauptung ohne `ls -l`/`file`.** „abgelegt" heißt: Pfad existiert, Größe plausibel, Dateityp stimmt.
- **Online-Viewer nicht nachbauen — die URL archivieren.** Digitalisate in Flipbook-/Viewer-Diensten (anyflip u. ä.) liefern ihre Seiten als Bilder hinter einem CDN-Schutz; der Versuch, die Seiten einzeln zu laden, kostet Zeit und endet ohne Ergebnis. Ein Screenshot der Titelseite plus **die URL in der Textnotiz** ist die belastbare Ablage; Titel und Inhalt der ersten Seiten aus dem Browser (`document.title`, Screenshot) genügen, um den Vorgang später zu identifizieren.
- **Binäre Mail-Anhänge sind ein anderer Weg:** `get_attachment` / `save_attachment_to_nextcloud` (Mail-Tools), nicht der Chat-Cache. Schlägt der WebDAV-Upload fehl, ist das ein Transportfehler — erst die Route wiederholen. **Geht sie weiter nicht durch, das Original an der Quelle neu laden statt aufzugeben:** Veranstaltungs-/Dokumentseiten verlinken ihre PDFs und Plakate direkt (`curl -sL -o <ziel> <url>`), und `file` zeigt, was wirklich kam — ContentBlob-Endpunkte liefern PDFs, auch wenn die Endung `.jpg` heißt; danach passend umbenennen. Bleibt auch das erfolglos, Hanno den Anhang selbst ablegen lassen und das offen sagen statt „abgelegt“ zu behaupten.
- **Eine Korrektur nicht in die Gegenregel kippen** und **eine Regeländerung als Durchlauf über Doku und Skills** behandeln — Details in `references/ablage-konvention.md`, Abschnitt „Pitfalls zur Regel selbst".

## Dateien in diesem Skill

- `references/ablage-konvention.md` — kanonische Ablage-Regel, Entscheidungstabelle, Vorprüfung, Audit, Regelpflege.
- `references/archiv-suche.md` — Dokumente finden, PDF/OCR, persönliche Dokumente, Programmhefte, Briefing-Fallstricke, Berichtformat.
- `references/dropbox-zugriff.md` — Mount, dbxcli-Fallback, Pfade, Fehlerbilder, Sync-Cleanup, Setup-Historie.
- `references/oauth-headless.md` — Refresh-Token, PKCE-Flow, dbx-Wrapper.
- `references/auftritts-briefing.md` — aus dem Planungsordner ein kompaktes Briefing für Hannos eigenen Auftritt.
- `scripts/dbx-wrapper.sh` — getestetes Auto-Refresh-Template für `~/.local/bin/dbx`.
- `scripts/dbxcli-oauth-pkce.py` — Headless-PKCE-Flow, schreibt `~/.config/dbxcli/credentials.json`.
