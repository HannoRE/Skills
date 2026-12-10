---
name: deutsche-md-patch
description: "Use when patching German markdown files. Verify result."
---

# Patchen deutscher Markdown-Dateien

## When to Use

- Jede `patch`/`write_file`-Änderung an einer Datei mit deutschem Fließtext.

## Anker wählen: kurz und frisch geladen

Ein Patch scheitert nicht am Text, sondern am Anker. Zwei Regeln vor jedem `patch`/`skill_manage(patch)`:

- **`old_string` kurz halten** — ein Satz oder Absatzanfang, nie eine ganze lange Zeile. Deutsche Skill-Absätze sind oft 800+ Zeichen lang; als Anker sind sie unnötig fragil.
- **Nie aus einer abgeschnittenen Werkzeugausgabe rekonstruieren.** Gibt `skill_view`/`read_file` eine lange Zeile gekürzt zurück (`… [truncated]`, `…`), fehlt genau der Teil, den man aus dem Gedächtnis ergänzen würde — und der Patch meldet `Could not find a match for old_string`. In dem Fall die Stelle frisch laden (`skill_view(name, file_path=…)` bzw. `read_file`) und den Anker wörtlich übernehmen, samt der typografischen Zeichen (`„ " – —`).
- **Bei mehreren Operationen in einem Batch ist der Batch atomar:** ein Fehlschlag rollt alle bereits angewandten Änderungen zurück. Keine No-Op-Operationen mitschicken (`old_string` = `new_string` wird als Fehler gewertet und reißt den ganzen Batch mit), und die riskanteste Operation zuletzt.

## Einfügen ist nicht Ersetzen

Bei Listen und chronologischen Büchern (`Veranstaltungen.md`, Aufgabenlisten, Tagebuch-Zeilen) ist der häufigste Fehler nicht der Anker, sondern die Absicht: `patch` ersetzt den `old_string`, es fügt nichts ein. Wer eine neue Zeile über eine bestehende schreibt und dabei deren Text als `new_string` verwendet, löscht den alten Eintrag — und der Diff sieht dabei erfolgreich aus.

- Beim Einfügen **die Nachbarzeile mit in den `old_string`** nehmen: `alte Zeile` → `alte Zeile` + `neue Zeile`. Bei einer Positionsangabe („nach dem 17:30-Termin") zusätzlich die Zeile davor oder danach als Anker mitgeben.
- **Nach jedem Einfügen in eine Liste die ganze Liste zurücklesen** und die Einträge zählen. Ein fehlender Eintrag fällt niemandem auf, der die Quelle nicht kennt — bei einem Programm oder einer Agenda fehlt dann still ein Punkt.

## Nach jedem patch/write_file: Ergebnis zurücklesen

Nach jeder Änderung an deutschem Text (Tagebuch, Archiv-Notizen, Rezepte, Skill-Bodies) sofort den betroffenen Abschnitt zurücklesen und auf drei Defekt-Klassen prüfen:

- Zerschundene Wörter/Fragmente: vertauschte Wortfolge, halbe Sätze, deutsch-englische Wortmischung. Passiert wiederholt pro Session, auch wenn der Diff fachlich gelingt.
- Escape-Reste: Backslash vor Anführungszeichen (`\` im Fließtext), doppel-gescapete Anführungszeichen.
- Grimmige Kombis davon in derselben Zeile — immer ALLER Zeilen des Diffs sehen, nicht nur die letzte.

## Reparatur

Je Defekt ein einzelner, KURZER Patch (nur das Fragment ersetzen), nicht den ganzen Block neu schreiben — die Defekt-Chance steigt mit der Neutext-Länge. Danach erneut zurücklesen.

## Abgrenzung

Dieses Skill deckt die Editier-Hygiene. Inhaltliche Struktur und Publikations-Regeln stehen in skill-pflege (Repo, extern) bzw. obsidian.
