# Ablage-Konvention im Dropbox-Archiv

Kurzregel: **Jahresordner → Dateizahl entscheidet → nie direkt unter `Archiv/`.**

## Die verbindliche Regel (kanonisch, mit Hanno festgelegt)

> Wurzel ist immer ~/Dropbox/Archiv/JJJJ/. Eine Datei bleibt flach im Jahresordner, die gleichnamige .md liegt daneben. Zwei oder mehr Dateien desselben Vorgangs → Ordner Archiv/JJJJ/JJMMDD <Titel>/, die .md darin und mit demselben Namensanfang wie der Ordner (README.md/AGENTS.md nur bei Code-Projekten). Nie eine Datei direkt unter Archiv/ — dort liegen nur Jahresordner und fünf Altbestände. Wächst der Vorgang nachträglich, zieht die flache Datei samt .md in den Ordner. Vor dem Schreiben Nachbarn ansehen: ls -1p ~/Dropbox/Archiv/$(date +%Y) | grep "^$(date +%y%m)" | tail -10. Struktur-Doku: Zuhause/Obsidian/Ressourcen/Server/Dropbox Ordnerstruktur.md, Abschnitt Archiv.

Diese Fassung ist maßgeblich. Alles Folgende ist Ausführung dazu.

## Entscheidungstabelle

| Fall | Ablage | Beispiel |
|---|---|---|
| Eine Datei, kein weiteres Material | flach im Jahresordner, `.md` daneben | `Archiv/2026/261209 Antrag Verlaengerung Wohndauer.pdf` + `… .md` |
| Zwei oder mehr Dateien zu einem Vorgang | Ordner `YYMMDD <Titel>/`, alles hinein | `Archiv/2026/260803 Bayreuther Festspiele/` (Tickets, Abläufe) |
| Vorgang wächst später | flache Datei in den Ordner ziehen, `.md` mitnehmen | aus `261210 X.pdf` + `.md` wird `261210 X/` |
| Messreihen, Rohdaten, Mitschnitte | Ordner, weil immer mehrere Dateien | `261201 Akustikkoppler Messdaten/` |
| Reines Code-Projekt | Ordner mit `README.md`/`AGENTS.md` | `260727 Car Racing/README.md` |

Namensregeln: Präfix `YYMMDD` bei Datei **und** Ordner; die `.md` trägt denselben Namensanfang wie ihr Gegenstand (`261206 D20 Game Unstaged/261206 D20 Game Unstaged.md`). `README.md` ist die Konvention von Code-Projekten, nicht von Vorgängen.

Die Ordnerform ist der Normalfall, sobald Material zusammenkommt; „flach" ist die Ausnahme für den Einzelbeleg, nicht die Vorgabe. Zu einer Vault-Notiz gehört ein Pfad im passenden Vault-Ordner. Nicht einen Ordner anlegen, nur um ein einzelnes Blatt unterzubringen — und nicht eine flache Datei liegen lassen, wenn Belege dazukommen. Entscheidungstabelle und Prüfbefehle: `references/ablage-konvention.md`.

## Dateizahl entscheidet (Wortlaut aus der Anhang-Ablage)

**Zielort bestimmen: Dateizahl entscheidet über Datei oder Ordner.** Wurzel ist immer `Dropbox/Archiv/<Jahr>/` — **nie direkt unter `Archiv/`** ablegen, dort liegt kein Dokument, nur Jahresordner und fünf Altbestände.

- **Eine Datei → flach in den Jahresordner**, Name `YYMMDD <kurze Beschreibung>.<ext>`, die gleichnamige `.md` liegt **daneben** (`261209 Antrag Verlaengerung Wohndauer.pdf` + `.md`).
- **Zwei oder mehr Dateien desselben Vorgangs → Ordner `Archiv/<Jahr>/YYMMDD <Titel>/`**, die `.md` liegt **darin** und trägt denselben Namensanfang wie der Ordner (`261206 D20 Game Unstaged/261206 D20 Game Unstaged.md`, nicht `README.md` — `README.md`/`AGENTS.md` nur bei echten Code-Projekten).

## Ablage-Vorprüfung (Pflicht)

Drei Zeilen, bevor irgendein Zielpfad entsteht — sie kosten zehn Sekunden und ersetzen drei Korrekturrunden:

1. `ls -1p ~/Dropbox/Archiv/$(date +%Y) | grep "^$(date +%y%m)" | tail -10` — wie sehen die Nachbarn heute aus? (flach vs. Ordner, Namensanfang)
2. Wie viele Dateien gehören zu diesem Vorgang? Eine → flach in den Jahresordner. Mehrere → Ordner `YYMMDD Titel/`.
3. Liegt die Struktur-Doku greifbar? `Zuhause/Obsidian/Ressourcen/Server/Dropbox Ordnerstruktur.md`. Wenn Skill und Dateisystem sich widersprechen, gilt das Dateisystem.

## Prüfbefehle

```bash
# 1. Wie sehen die Nachbarn aus?
ls -1p ~/Dropbox/Archiv/$(date +%Y) | grep "^$(date +%y%m)" | tail -10

# 2. Verteilung im Jahr: Ordner gegen flache Dateien
echo "Ordner: $(ls -1d ~/Dropbox/Archiv/2026/*/ | wc -l)  Dateien: $(ls -1p ~/Dropbox/Archiv/2026 | grep -v / | wc -l)"

# 3. Liegt dieser Vorgang schon (Datei oder Ordner)?
ls -1d ~/Dropbox/Archiv/2026/261210* 2>/dev/null

# 4. Mehrere Dateien zum selben Tag = mehrere Vorgänge oder einer?
ls -1p ~/Dropbox/Archiv/2026 | grep "^261210"
```

Verteilung, die als normal gilt: deutlich mehr flache Dateien als Ordner (Einzelbelege überwiegen), Ordner mit nur einer Datei sind die Ausnahme und ein Hinweis darauf, dass jemand einen Ordner angelegt hat, ohne dass Material da war.

```bash
# 5. Audit: Ordner, die nur eine Datei enthalten (Ausnahmen finden)
for d in ~/Dropbox/Archiv/$(date +%Y)/*/; do c=$(find "$d" -type f | wc -l); [ "$c" -le 1 ] && echo "$c  $d"; done
```

Ein solcher Ordner ist kein Fehler, den man umräumt (eine Aufnahme oder ein Einzelbeleg darf einen Ordner haben) — er ist der Maßstab dafür, dass Ordner die Ausnahme bleiben und nicht die Vorgabe werden.

Wer die Regel prüfen oder eine bestehende Ablage auditieren will: Entscheidungstabelle, Zählbefehle und Verteilung stehen hier; das Dateisystem ist die zweite Instanz.

## Rangfolge der Quellen

1. **Die Struktur-Doku** `Zuhause/Obsidian/Ressourcen/Server/Dropbox Ordnerstruktur.md`, Abschnitt `Archiv` — sie ist die Regel.
2. **Das Dateisystem** — es zeigt die gelebte Praxis samt Ausnahmen; bei Streit zwischen Doku und Praxis wird gezählt und die Doku nachgezogen, nicht die Praxis ignoriert.
3. **Dieser Skill und seine Referenz** — verdichtete Fassung; sie folgt den beiden oberen und wird bei jeder Regeländerung im selben Zug mitgezogen.

## Wurzel — was direkt unter `Archiv/` liegen darf

Nur Jahresordner (`2003/`, `2009/` … `2026/`) und die fünf Altbestände `Aufnahmen/`, `Backup/`, `Bücher/`, `Musik/`, `Programme/`. **Keine Datei, kein thematischer Ordner.** Ein thematischer Sammelordner neben der Jahresstruktur ist der Fehler, der alle Pfade in den Notizen brechen lässt.

## Wenn Skill und Dateisystem sich widersprechen

Das Dateisystem gilt. Dann den echten Nachbarordner suchen, dort ablegen und die Abweichung im Chat melden, statt den im Skill genannten Pfad anzulegen. Struktur-Doku: `Zuhause/Obsidian/Ressourcen/Server/Dropbox Ordnerstruktur.md`.

## Pitfalls zur Regel selbst

- **Eine Korrektur nicht in die Gegenregel kippen.** Beanstandet Hanno eine Ablage, erst das Dateisystem auszählen (`ls -1p ~/Dropbox/Archiv/<Jahr>` und die Ordner daneben), dann die Regel daraus formulieren — nie aus dem Wortlaut der Beschwerde. „Das Flache ist nur, weil nur eine Datei da ist" heißt: ab zwei Dateien ein Ordner. Wer daraus „Ordner sind die Ausnahme" macht und das in vier Skills schreibt, hat den Fehler verdoppelt statt behoben.
- **Eine Regeländerung ist ein Durchlauf über Doku und Skills, nicht ein Einzeledit.** Maßgeblich ist `Zuhause/Obsidian/Ressourcen/Server/Dropbox Ordnerstruktur.md`, Abschnitt `Archiv` — sie wird **zuerst** korrigiert, dann werden alle Skills nachgezogen: `grep -rln "Archiv/" ~/.hermes/skills --include='*.md'` und jede Fundstelle gegen die neue Fassung lesen. Widersprüchliche Doppelfassungen im selben Skill zusammenführen statt danebenstellen. Am Ende die Verteilung im Dateisystem nennen (Ordner- und Dateizahl des laufenden Jahres) — damit ist die Regel belegt und nicht behauptet.
- **Nie einen neuen Stammordner unter `Archiv/` erfinden** und **nie eine flache Datei direkt unter `Archiv/` legen.** Beides ist schon passiert. Vor dem ersten Schreiben `ls -d ~/Dropbox/Archiv/2026/26* | tail` als Muster ansehen: alles liegt in `Archiv/<Jahr>/`, Name mit `YYMMDD`-Präfix, Ordner nur bei mehreren Dateien desselben Vorgangs. Thematische Sammelordner neben der Jahresstruktur sind derselbe Fehler, den Hanno schon von Hand umhängen musste. Nennt ein Skill einen Pfad, den es nicht gibt, gilt das Dateisystem — dann den richtigen Ordner suchen und die Abweichung melden, statt den Skill-Pfad anzulegen.  Die Struktur steht in `Zuhause/Obsidian/Ressourcen/Server/Dropbox Ordnerstruktur.md` (Abschnitt `Archiv`: „Innerhalb der Jahresordner: Dateien und Ordner mit `YYMMDD` Prefix") — sie beschreibt beide Formen, Datei und Ordner, und überlässt die Wahl der Dateizahl.
- **Eine einzelne Datei bekommt keinen Ordner, liegt aber im Jahresordner** (`Archiv/2026/261209 Titel.pdf`) — nie direkt unter `Archiv/`. Selbst erzeugte Dateien (Antrag, Brief, Ausdruck, Scan) folgen derselben Ablage, mit gleichnamiger `.md` daneben (Frist, Einreichungsweg, Inhalt, offene Punkte). Ein Chat-Satz wie „einfach ins Archiv, ohne Ordner reicht" entscheidet **nur den Ein-Datei-Fall** (eine Datei braucht keinen eigenen Ordner) — er heißt nicht „irgendwo flach unter `Archiv/`" und hebt die Jahresordner-Ebene nie auf. Im Zweifel nach der Dateizahl ablegen, den Pfad nennen und korrigieren lassen.
