# Archiv durchsuchen, Dokumente auswerten

## Zweck

Verwende diese Arbeitsweise, wenn Hanno auf einen Ablaufplan, ein Dokument oder eine Datei in seiner Dropbox verweist, insbesondere bei zeitkritischen Fragen wie „Was ist heute der Ablauf?“. Der Kalender kann den Termin liefern, aber nicht notwendigerweise den eigentlichen Plan.

Gilt auch **ohne** ausdrücklichen Dateiverweis: sagt er „sieh dir die Planung für morgen an", „das steht in der Planungsdatei" oder „ich habe da was Konkreteres drin", existiert fast immer ein Veranstaltungsordner im Archiv. Erst dort lesen, dann briefing — der Kalender ist nicht die Planung.

Für alles, was nach dem Ablegen kommt: finden, lesen, wiedergeben.

## Vorgehen

1. Zuerst das aktuelle Datum und die Zeitzone prüfen.
2. Die Obsidian-Dokumentation `Zuhause/Obsidian/Ressourcen/Server/Dropbox Ordnerstruktur.md` konsultieren, um die wahrscheinliche Ablage zu bestimmen.
3. Nicht nur nach dem exakten Dateinamen suchen. Auch nach relevanten Bestandteilen und Varianten suchen, z. B. `DraWo`, `Drawo`, `Ablauf`, `Plan`.
4. Bei zeitbezogenen Veranstaltungen zuerst im aktuellen Jahresordner des Archivs und in thematisch passenden, datierten Unterordnern suchen. Vor dem Öffnen `ls -la` im Veranstaltungsordner: die zuletzt geänderte Datei ist meist die, die Hanno gerade ergänzt hat — darauf zielt sein „das steht schon drin".
5. PDFs nicht nur als Binärdatei behandeln: Text extrahieren, bei textbasierten PDFs bevorzugt `pdftotext` oder PyMuPDF verwenden. Bei gescannten PDFs OCR einsetzen.
6. Bei mehrseitigen Plänen die für den gefragten Wochentag relevante Seite identifizieren und den Ablauf in chronologischer Reihenfolge zusammenfassen.
7. Zwischen gesicherten Angaben und unklaren/fehlenden Angaben unterscheiden. Keine Lücken mit Vermutungen füllen.
8. Im Ergebnis den konkreten Pfad zur verwendeten Datei nennen.

## Typischer Suchpfad

- Kalender: Termin, Ort und Zeitraum bestätigen.
- Dropbox-Dokumentation: Struktur und Naming Scheme nachschlagen.
- `Archiv/YYYY/`: zeitlich abgelegte Dokumente und Veranstaltungen.
- **`Paperless/`: frisch eingescannte Papiere.** Sagt Hanno „ich habe es eingescannt, es liegt im Paperless-Ordner", ist `~/Dropbox/Paperless/` gemeint — flach, ohne Untersordner, Dateiname `YYMMDD Beschreibung.pdf`. Dort direkt das Neueste per mtime nehmen (`ls -la --time-style='+%Y-%m-%d %H:%M'` oder `find … -newermt`), nicht im Archiv suchen.
- Datierten Veranstaltungsordner öffnen.
- Ablaufplan, Anhänge und gegebenenfalls ergänzende Dateien prüfen.

## PDF- und OCR-Auswertung

Die Dropbox-API indexiert keine PDF-Inhalte. Wenn die Frage lautet „was steht in dieser PDF drin" / „finde PDF, die XY erwähnt":

```bash
mkdir -p /tmp/pdf-ocr && cd /tmp/pdf-ocr
pdftoppm -r 200 "<file>.pdf" page -png
for p in page-*.png; do tesseract "$p" - -l deu+eng 2>/dev/null > "${p%.png}.txt"; done
grep -ni "begriff" page-*.txt
```

- Textbasierte PDFs zuerst mit `pdftotext` oder PyMuPDF (`fitz`) — schneller und exakter als OCR.
- Scans ohne Textlayer: Seiten mit pymupdf als PNG rendern und per `vision_analyze` lesen (Skill `ocr-and-documents`, Abschnitt „Scanned PDF, no local OCR binary").
- OCR-Zwischenstände in `/tmp/ocr-<stichwort>/` legen und nach der Sitzung wegräumen (Datenschutz + Speicher).

## Persönliche Dokumente (Urkunden, Sprüche, Zeugnisse)

Fragt Hanno nach einem persönlichen Dokument („Was ist mein Tauf- und Konfirmationsspruch?", Zeugnis, Urkunde, Stammbucheintrag), liegen diese Stücke **im Archiv des jeweiligen Lebensjahres, nicht im Obsidian-Vault** — dort sind sie bewusst nicht gespiegelt, eine frühere Vault-Kopie wurde wieder entfernt. Typische Ablage:

- `Archiv/2003/031123 Taufspruch.txt` (Geburts-/Taufjahrgang)
- `Archiv/2017/Eigene Konfirmation/Konfirmationsspruch.txt` (Ereignisordner, nicht flach)
- `Archiv/2026/260821 Familienstammbuch Reents.PDF` (Sekundärquelle, nennt z. B. „Taufspruch: Joh. 15, 12")

- **Ausweis- und Führerschein-Scans liegen in `~/Dropbox/Unterwegs/Ausweise/`** — flach, je Dokument eine PDF mit Datumspräfix (`211105 Führerschein.pdf`, `250626 Personalausweis.pdf`, dazu Krankenkassenkarte, Reisepass, Impfausweis, Kreditkarte). Wird ein Scan angefordert (Autovermietung, Behörde, Konferenz-Anmeldung), liegt er dort schon: Pfad nennen und nicht nach einem neuen Scan fragen. Diese Dateien nur auf Hannos Anweisung verschicken oder hochladen, nie unaufgefordert an Dritte.

Ablauf: Jahresordner des Ereignisses per `ls -la` ansehen (das Datum steht im Dateinamen), Datei lesen, den Text **wörtlich mit Stelle** zurückgeben (Bibelstelle, Paragraf, Datum) und die Quelle als Pfad plus Seite nennen. Bei Scans die Seite mit `vision_analyze` lesen. Widersprechen sich die Dateien, gilt das Originaldokument (Stammbuch/Urkunde) vor der Abschrift, und der Widerspruch wird berichtet, nicht geglättet.

## Archivregeln für die Suche

- Archiv liegt unter `~/Dropbox/Archiv/` (nativer Mount, kein dbxcli).
- **Jahresordner ist die Wurzel, die Dateizahl entscheidet über Datei oder Ordner:** eine Datei bleibt flach in `Archiv/YYYY/` (die gleichnamige `.md` daneben), ab zwei Dateien desselben Vorgangs ein Ordner `Archiv/YYYY/YYMMDD <Titel>/` mit der `.md` darin. Nie direkt unter `Archiv/`. Verbindlich dokumentiert in `Zuhause/Obsidian/Ressourcen/Server/Dropbox Ordnerstruktur.md` (Abschnitt `Archiv`); Entscheidungstabelle und Prüfbefehle in `references/ablage-konvention.md`.
- **Datierten Namen folgen `YYMMDD Beschreibung`, Ordner wie Dateien** (`261031 Vernetzungstag Buntes Haus/`). Bei Veranstaltungen nach dem Datum suchen, nicht nach dem Thema allein.
- Große Veranstaltungen haben einen Ordner mit **numerierten Planeinträgen**: `00 Ueberblick.md`, `01 … Konzept.md`, `02 …`, `03 …`, `04 …`. In dieser Reihenfolge lesen — 00 enthält den bestätigten Ablauf und den Projektrahmen, die höheren Nummern Rollen, Moderation, Logistik. Daneben liegen die Rohmaterialien (Handzettel, Folien, Ablauftabellen).
- Ein passender Ordner kann weitere beschreibende Dateien enthalten; nicht beim Ordnernamen stehenbleiben.

## Programmhefte und Kulturprogramme

Fragt Hanno zu einem eingescannten Programm „Was sagst du dazu?", ist die bloße Liste nicht die Antwort: er war bei der Aufführung und will eine Einordnung.

1. **Fakten zuerst, knapp.** Anzahl der Stücke und ihre Verteilung auf die Hälften, Pause, Besetzung, Leitung, beteiligte Instrumente.
2. **Dann die Einordnung.** Repertoire-Schwerpunkt (z. B. Gospel-Pop-Crossover statt Klassik), Dramaturgie (was trägt die erste Hälfte, womit endet der Abend, passt der Schluss zum Applaus), und ob überhaupt Literatur im engeren Sinn dabei ist.
3. **Ein Detail mit Substanz.** Ein Werk oder eine Besonderheit, die über den Programmzettel hinausgeht (Herkunft, Originalfassung, Bearbeiter, Rezeptionsgeschichte). Nur Belegtes — Kennermiene ohne Substanz ist schlimmer als keine.
4. **Ein ehrlicher Einwand.** Was am Programm schwach ist (Homogenität, fehlender Kontrast, fehlende a-cappella-Passagen). Reine Bewunderung liest sich als Gefälligkeit.
5. **Quellenpfad** der Datei am Ende, plus Hinweis, wenn der Scan keinen Textlayer hatte und OCR nötig war.
6. Steht Hanno selbst mit auf der Bühne, taucht er in der Besetzungsliste auf. Fehlt sein Name, ist er Zuhörer — das darf die Antwort nebenbei feststellen, statt ihn fälschlich als Mitwirkenden anzusprechen.

Ablegen: inhaltliche Themen gehören in `Zuhause/Obsidian/Kultur/<Anlass>/`, nicht in die Tool-Doku. Anlegen auf Wunsch oder als Angebot am Ende, nicht ungefragt während der Aufführung.

## Fallstricke

- **`grep -r` über den ganzen `~/Dropbox`-Baum läuft in den Timeout** (nativer Mount plus riesige Binärdateien) — und ein abgebrochener Lauf darf nicht als „nichts gefunden" berichtet werden. Suchgebiet eingrenzen: `Zuhause/Obsidian` und `Archiv` getrennt durchsuchen, `timeout 90 grep -ril --include='*.md' -e <Begriff> -e <Variante>` und Worthälften mitgeben (Taufe/Taufspruch/Konfirmation). Hilft das nicht, ist der **Zweitweg `session_search`** schneller als jede weitere Dateisuche: frühere Sitzungen haben die Pfade bereits ermittelt und nennen sie im Klartext („Taufspruch liegt unter `Archiv/2003/…`") — dort zuerst suchen, bevor der Baum ein zweites Mal durchlaufen wird.
- **„Wo wohnt wer" steht in `Zuhause/Obsidian/Persönlich/Standorte.md`** (Verwandte, Großeltern, Geschwister). Orte nicht aus Nachbardokumenten ableiten, die einen Ort bloß erwähnen (Fährplan, Heizungshandbuch, Reiseplan) — das ergibt eine plausibel klingende, falsch begründete Angabe. Ein Ortsteil, der einmal zu einer anderen Gemeinde gehörte, ist ein Detail, das nur Ortskundige kennen — vor der Verwendung in einer Nachricht an Dritte aus dieser Datei belegen.
- **Planungsdateien enthalten Annahmen, keine Fakten.** Formulierungen wie „vermutlich", „geschätzt", „ungeprüft" sind Markierungen von Hanno oder von früheren Sitzungen — beim Weitergeben den Vorbehalt mitnehmen oder verifizieren, nie in den Indikativ verwandeln. Ein aus einer solchen Annahme abgeleiteter Zeitplan („dann bleiben nur 40 Min") wird sonst als Behauptung über seine Veranstaltung zurückgewiesen. Im Zweifel fragen statt rechnen.
- **Kalenderbeschreibung ≠ Planung.** Im Termin steht ein Abriss (wer, wann, Kontakt); die inhaltliche Konzeption, Moderationspläne und offenen Punkte stehen im Archivordner. Beides lesen, aber den Ordner als maßgeblich behandeln.
- **Korrigiert Hanno eine Angabe aus einer Planungsdatei, die Datei selbst richtigstellen.** Nicht nur im Chat zustimmen: die falsche Annahme im Dokument ersetzen (nicht daneben stellen), die Klarstellung mit Datum und Quelle eintragen („von Hanno klargestellt (TT.MM.): …") und die Stelle per `read_file` gegenlesen. Sonst trägt die nächste Sitzung den alten Stand weiter, und die Korrektur ist nach dem nächsten Kontextwechsel weg.
- **Diskrepanzen zwischen Kalender und Planungsdatei benennen, nicht stillschweigend angleichen.** Ort, Uhrzeit und Rollen können auseinanderlaufen (z. B. Kirche im Haus vs. Pfarrkirche, oder ein Termin, der mit UTC-Offset gespeichert eine Stunde verschoben ist). Beim Briefing als offenen Punkt auflisten und fragen, welche Quelle gilt.
- **„Ich habe die Dateien nochmal geändert und korrigiert" heißt: alles neu lesen.** Nach einem solchen Satz nicht aus dem Gedächtnis antworten und nicht nur die eine Datei öffnen, über die zuletzt gesprochen wurde. `ls -la --time-style='+%Y-%m-%d %H:%M:%S'` im Veranstaltungsordner, die zuletzt geänderten Dateien komplett lesen — auch die, die scheinbar abgeschlossen waren (Überblick, Koordination, Rahmenprogramm) — und dann nur das **Delta** berichten: was sich je Datei geändert hat und was das für den Ablauf bedeutet. Nicht das ganze Briefing erneut durchbeten; Hanno hat selbst gerade editiert und will die Bestätigung, dass die Änderung angekommen ist. mtime auf dem Dropbox-Mount kann in einer anderen Zeitzone liegen als `TZ=Europe/Berlin date` — aus dem absoluten Zeitstempel nie auf „unverändert" schließen, im Zweifel neu lesen.
- **„Hast du das jetzt auch alles?" wird mit Beleg beantwortet, nicht mit Beteuerung.** Fragt Hanno nach, ob seine Stichpunkte angekommen sind, nenne die Datei(en) mit Zeilenzahl und die Gliederung, die du darin gelesen hast (z. B. „sieben Blöcke mit 4/5/5/5/7/3/3 Minuten, dazu Reserve und Lenkungsregeln") und die darin selbst als offen markierten Punkte. Vorher die EINE Datei lesen, die du noch nicht neu geladen hast — nach einer Änderungsrunde ist fast immer genau eine übrig, und ausgerechnet die enthält oft die Stichpunkte. Zusätzlich zwei bis drei offene Punkte aus der Datei zurückgeben: das zeigt, dass du den aktuellen Stand und nicht die Zusammenfassung hast.
- **Weicht die Planungsdatei vom Kalendereintrag ab, den Kalender nachziehen.** Korrigiert der Ordner eine Angabe, die im Termin anders steht (Ort, offizieller Titel, Dauer), den Eintrag per `edit_event` auf derselben uid angleichen und die Korrektur in der Antwort nennen („Ort im Kalender war X, laut Planungsdateien Y"). Sonst plant Hanno nach dem falschen Eintrag, während die Datei längst richtig ist.

## Berichtformat

Kurz antworten, sofern nicht um Details gebeten wurde:

- Überschrift mit Datum/Tag
- Uhrzeit – Programmpunkt
- relevante Hinweise (Ort, Verantwortliche, Ausflug)
- Quellenpfad am Ende

Keine allgemeine Kalenderantwort geben, wenn der Nutzer ausdrücklich auf einen Dropbox-Ablaufplan verweist.

## Verwandte Dokumentation

- `Zuhause/Obsidian/Ressourcen/Server/Dropbox Ordnerstruktur.md`
- `references/auftritts-briefing.md` — wie aus dem Planungsordner ein kompaktes Briefing für Hannos eigenen Auftritt wird (Minutenraster, Redepunkte, Fragenblöcke, Lenkungsregeln).
- PDF-Extraktion: Skill `ocr-and-documents` — bei Scans ohne Textlayer Seiten mit pymupdf als PNG rendern und per `vision_analyze` lesen (Abschnitt „Scanned PDF, no local OCR binary").
- Zugriffsweg (Mount, dbxcli, Fehlerbilder): `references/dropbox-zugriff.md`.
