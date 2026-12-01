# Sitzplatz-Dojo

Ein Arcade-Trainer für **algorithmisches Denken** mit 2D-Arrays – gebaut für die typischen
Sitzplatz-Aufgaben aus der FIAE-Umschulung (`boolean[][] seats`, Schleifen, if/else, UML).

**Ziel: sehen, was der Code tut.** Jede Aufgabe hat ein „Code-Röntgen“, das den Code Schritt für
Schritt abspielt: welche Zeile gerade läuft, welche Werte `i`, `j` und die Variablen haben, welcher
Platz geprüft wird – und bei UML-Aufgaben, welcher Knoten im Aktivitätsdiagramm aktiv ist.

Technik: **Python + Flask + SQLite**, Oberfläche auf Deutsch, Code in **Java** und **Pseudocode**.

---

## Inhalt

1. [Schnellstart](#schnellstart)
2. [Konvention im Sitz-Array](#konvention-im-sitz-array)
3. [Trainingsmodi](#trainingsmodi)
4. [Alle Übungstypen](#alle-übungstypen)
5. [Punkte, Level und Wiederholung](#punkte-level-und-wiederholung)
6. [Projektstruktur](#projektstruktur)
7. [So funktioniert die App intern](#so-funktioniert-die-app-intern)
8. [API-Übersicht](#api-übersicht)
9. [Datenbank](#datenbank)
10. [Eigene Übungen hinzufügen](#eigene-übungen-hinzufügen)
11. [Häufige Probleme](#häufige-probleme)
12. [Änderungsverlauf](#änderungsverlauf)

Zum Lernen der Konzepte (Index ab 0, `length - 1`, `length - 2`, früh stoppen, UML):
siehe **[docs/LERNHILFE.md](docs/LERNHILFE.md)**.
UML-Diagramme mit Mermaid-Code (Algorithmen als Aktivitätsdiagramme und der Aufbau der App):
siehe **[docs/DIAGRAMME.md](docs/DIAGRAMME.md)**.

---

## Schnellstart

Voraussetzungen: **Python 3.10 oder neuer** und **Git**.
Danach im Browser öffnen: <http://127.0.0.1:5000>

### macOS

**Einmalig einrichten** (im Terminal):

```bash
git clone https://github.com/peaceeagle5/sitzplatz-dojo.git
cd sitzplatz-dojo
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Starten:**

```bash
cd sitzplatz-dojo
source .venv/bin/activate
python app.py
```

Python fehlt? `xcode-select --install` oder von <https://www.python.org/downloads/>.

### Windows

**Einmalig einrichten** (in **PowerShell** oder im Terminal von VS Code):

```powershell
git clone https://github.com/peaceeagle5/sitzplatz-dojo.git
cd sitzplatz-dojo
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Starten:**

```powershell
cd sitzplatz-dojo
.venv\Scripts\Activate.ps1
python app.py
```

Hinweise für Windows:
- Python von <https://www.python.org/downloads/> installieren und beim Setup
  **„Add python.exe to PATH“** anhaken. Git gibt es unter <https://git-scm.com/download/win>.
- Fehlermeldung „Ausführen von Skripts ist deaktiviert“ beim Aktivieren? Einmalig ausführen:
  `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` und mit `J` bestätigen.
- In der klassischen Eingabeaufforderung (cmd) heißt der Aktivieren-Befehl `.venv\Scripts\activate.bat`.
- Funktioniert `py` nicht, nimm `python`.

### Linux (Ubuntu / Debian)

**Einmalig einrichten** (im Terminal):

```bash
sudo apt update && sudo apt install -y python3 python3-venv python3-pip git
git clone https://github.com/peaceeagle5/sitzplatz-dojo.git
cd sitzplatz-dojo
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Starten:**

```bash
cd sitzplatz-dojo
source .venv/bin/activate
python app.py
```

Andere Distributionen: Fedora `sudo dnf install python3 git`, Arch `sudo pacman -S python git`
(dort ist `venv` schon enthalten).

### Für alle Systeme

- **VS Code muss nicht laufen.** VS Code ist nur der Editor zum Ändern des Codes.
- **Das Terminal-Fenster muss offen bleiben**, solange du übst – dort läuft der Flask-Server.
- Beenden mit `Ctrl + C` im Terminal (auch auf dem Mac `Ctrl`, nicht `Cmd`).
- Der Repo ist **privat**: Beim ersten `git clone` fragt Git nach der Anmeldung bei GitHub.
  Am einfachsten über VS Code („Clone Repository“) oder mit der GitHub CLI: `gh auth login`.

### Starten aus VS Code (alle Systeme)

Ordner in VS Code öffnen → `Ctrl + Shift + P` (Mac: `Cmd + Shift + P`) → „Python: Select Interpreter“ →
den Interpreter aus `.venv` wählen → `F5`.
Die Startkonfiguration „Sitzplatz-Dojo starten“ liegt in `.vscode/launch.json`.

### Änderungen sichern (alle Systeme)

```bash
git add -A
git commit -m "Was ich geändert habe"
git push
```

### Befehle im Vergleich

| Schritt | macOS / Linux | Windows (PowerShell) |
|---|---|---|
| Umgebung anlegen | `python3 -m venv .venv` | `py -m venv .venv` |
| Umgebung aktivieren | `source .venv/bin/activate` | `.venv\Scripts\Activate.ps1` |
| Umgebung verlassen | `deactivate` | `deactivate` |
| App starten | `python app.py` | `python app.py` |
| Fortschritt löschen | `rm dojo.db` | `del dojo.db` |
| Neu laden im Browser | `Cmd + Shift + R` (Mac), `Ctrl + Shift + R` (Linux) | `Ctrl + F5` |

---

## Konvention im Sitz-Array

| Ausdruck | Bedeutung |
|---|---|
| `seats[i][j] == true` | Platz ist **belegt** (rosa) |
| `seats[i][j] == false` | Platz ist **frei** (mint) |
| `!seats[i][j]` | „Platz ist frei“ |
| `i` | Zeile (Reihe), von **oben**, beginnt bei **0** |
| `j` | Spalte (Platz in der Reihe), von **links**, beginnt bei **0** |
| `seats.length` | Anzahl Zeilen |
| `seats[i].length` | Anzahl Plätze in Zeile `i` |

Die kleinen grauen Zahlen links und über dem Gitter sind die **Indizes** – daran kannst du
`[i][j]` direkt ablesen, ohne zu zählen.

---

## Trainingsmodi

| Modus | Was passiert |
|---|---|
| **Tagestraining** | 10 gemischte Aufgaben, fällige Wiederholungen kommen zuerst |
| **Gezielt üben** | 10 Aufgaben aus einem Thema: Indizes, Früh stoppen, Code lesen, Zählen, Nachbarn, UML |
| **Text → Plan → Code** | Einen Aufgabentext mit 4 Fragen in einen Plan zerlegen, danach den Java-Code sehen |
| **Muster-Spickzettel** | Die 7 Grundmuster mit Signalwörtern, Code-Gerüst und Animation |
| **Statistik** | Level, XP, Streak, Trefferquote pro Thema, Aktivität der letzten 14 Tage |

### Code-Röntgen (Stepper)

Erscheint nach jeder Antwort (bei falscher Antwort spielt es automatisch ab):

- `◀` / `▶` – ein Schritt zurück / vor (auch mit den Pfeiltasten)
- `⏮` / `⏭` – zum Anfang / zum Ende
- `▶ Abspielen` – automatisch, Tempo langsam / mittel / schnell
- Gelb markiert: aktuelle Codezeile, aktueller Platz, aktiver UML-Knoten
- Gestrichelte Umrandung: die Zeile oder Spalte, die gerade durchlaufen wird
- Gelber Punkt: „Treffer“ (gezählt, markiert, gefunden)
- Abgedunkelt: Plätze, die schon geprüft wurden

**Tipp:** Mach dasselbe auf Papier – eine Tabelle mit den Spalten
`i | j | seats[i][j] | Bedingung | Variable`, eine Zeile pro Durchlauf.

### Text → Plan → Code

Jede Aufgabe wird mit vier Fragen zerlegt:

1. **Worüber laufe ich?** – alle Plätze, eine Reihe, eine Spalte, nur bis zur vorletzten Spalte …
2. **Was prüfe ich bei jedem Platz?** – die if-Bedingung
3. **Was merke oder zähle ich?** – Zähler, Position, true/false, Bestwert, oder ins Array schreiben
4. **Wann darf ich aufhören?** – erst am Ende oder sofort mit `return` / `break`

Danach werden die **Signalwörter** im Aufgabentext markiert (z. B. „wie viele“ → Zähler,
„den ersten“ → früh stoppen, „nebeneinander“ → `j + 1`).

---

## Alle Übungstypen

| Übung | Thema | Ab Level | Antwort | Worum es geht |
|---|---|---|---|---|
| **Index-Treffer** | Indizes | 1 | Platz antippen | Wohin zeigt `seats[2][4]`, `seats[seats.length - 1][0]`, `seats[i + 1][j - 1]` …? |
| **Wie heißt der Platz?** | Indizes | 1 | Auswahl | Welcher Ausdruck zeigt auf den leuchtenden Platz? |
| **Wo stoppt die Schleife?** | Früh stoppen | 1 | Platz antippen | Welchen Platz gibt die Methode mit `return` zurück? |
| **Wie viele Schritte?** | Früh stoppen | 1 | Zahl | Wie oft läuft die if-Prüfung, bis `return` kommt? |
| **Code lesen** | Code lesen | 1 | mehrere Plätze | Welche Plätze markiert eine Bedingung wie `i == j` oder `(i + j) % 2 == 0 && !seats[i][j]`? |
| **Was gibt der Code aus?** | Zählen | 1 | Zahl | Zähler in einer Zeile, Spalte oder an den Fensterplätzen |
| **Die beste Reihe** | Zählen | 2 | Zeile antippen | Maximum-Muster: welche Reihe hat die meisten freien Plätze? |
| **Nachbarn** | Nachbarn | 2 | Platz antippen | Erstes passendes Paar finden |
| **UML: Aktivitätsdiagramm** | UML | 1 | Bausteine einsetzen | Code lesen und das Diagramm vervollständigen |

### Varianten, damit man den Code lesen muss

Einige Übungen ändern sich von Aufgabe zu Aufgabe, damit man sie **nicht durch Hinschauen** lösen kann:

- **Wo stoppt die Schleife? / Wie viele Schritte?**
  - gesucht: erster **freier** (`!seats[i][j]`) oder erster **belegter** (`seats[i][j]`) Platz
  - Laufrichtung: `j` von rechts (`j--`) · ab Level 2 auch `i` von hinten (`i--`) · ab Level 3 Spalte für Spalte
  - Die Lösung ist nie einfach „der erste freie Platz oben links“.
- **Nachbarn**
  - Richtung: daneben (`seats[i][j + 1]`) oder dahinter (`seats[i + 1][j]`)
  - gesucht: beide frei, beide belegt, oder frei + belegt
  - Laufrichtung: von vorne oder von hinten
  - Schleifengrenzen wie `length - 1` und `length - 2` (siehe Lernhilfe)

### UML-Übung im Detail

- Drei Diagrammformen: **Zählen** (Schleife + if), **ersten finden** (Schleife + `return`),
  **if/else** in der Schleife.
- Fehlende Beschriftungen sind mit `?` markiert. Erst auf ein `?` tippen, dann auf einen Baustein.
  Ohne Auswahl landet der Baustein im nächsten freien `?`. Zweimal auf ein gefülltes Feld tippen leert es.
- Einige Bausteine sind Fallen (z. B. `[j <= seats[2].length]`, `i++`).
- Lücken pro Level: Level 1 → 3, Level 2 → 4, Level 3 → 5, ab Level 4 → alle.
- Nach dem Prüfen: grün = richtig, orange = falsch (dort steht dann die richtige Beschriftung).
- Im Code-Röntgen leuchtet der aktive Knoten im Diagramm gelb, parallel zur Codezeile.

---

## Punkte, Level und Wiederholung

- **10 XP** pro richtiger Aufgabe, plus **Combo-Bonus** (+2 pro Treffer in Folge, maximal +10).
- Text → Plan → Code: **5 XP** pro richtiger Frage (max. 20 pro Aufgabe).
- **Level** steigt bei 100, 250, 450, 700, 1000 und 1400 XP (Level 1–7).
  Höheres Level = größeres Gitter und schwierigere Varianten.
- **Streak**: Tage in Folge mit mindestens einer Aufgabe.
- **Wiederholung (Spaced Repetition):** Eine falsche Aufgabe kommt **exakt gleich** wieder –
  nach 1 Tag, dann nach 3 Tagen, dann nach 7 Tagen. Nach drei richtigen Wiederholungen gilt sie als gelernt.

| Level | Gittergröße |
|---|---|
| 1 | 4 × 5 |
| 2 | 5 × 6 |
| 3 | 6 × 7 |
| 4 | 7 × 8 |
| 5 | 8 × 10 |
| 6 | 10 × 10 |
| 7 | 12 × 12 |

Einige Übungen begrenzen die Größe, damit man noch gut tippen kann (z. B. Code lesen max. 6 × 8).

---

## Projektstruktur

```
sitzplatz-dojo/
├── app.py              Flask-Server und API-Routen
├── exercises.py        Übungsgenerator: Gitter, Code, Lösung, Trace (Code-Röntgen)
├── uml.py              UML-Aktivitätsdiagramme: Layout, Lücken, Trace
├── plans.py            Aufgaben für Text → Plan → Code
├── db.py               SQLite: Versuche, XP, Level, Streak, Wiederholungen
├── templates/
│   └── index.html      die eine HTML-Seite (alle Bildschirme)
├── static/
│   ├── app.js          Anzeige und Klicks im Browser – keine Spiellogik
│   └── style.css       Arcade-Look, Handy-Layout
├── docs/
│   ├── LERNHILFE.md    Erklärungen zu den Konzepten
│   └── DIAGRAMME.md    UML-Diagramme als Mermaid-Code
├── .vscode/            Startkonfiguration für F5
├── requirements.txt    Flask
└── dojo.db             entsteht beim ersten Start (steht in .gitignore)
```

---

## So funktioniert die App intern

```
Browser (app.js)                     Flask (app.py)                 Python-Module
──────────────────                   ──────────────                 ─────────────
Tagestraining  ── GET /api/session ──▶ wählt 10 Übungen ──────────▶ exercises.generate()
               ◀─ Übungen OHNE Lösung ─┘                            (template, seed, level)
Antwort        ── POST /api/answer ──▶ erzeugt dieselbe Übung neu
                                       prüft die Antwort ──────────▶ exercises.check()
                                       speichert den Versuch ──────▶ db.record()
               ◀─ Lösung + Trace + XP ─┘
Code-Röntgen spielt den Trace ab
```

Wichtige Ideen:

- **Deterministisch:** Jede Übung entsteht aus `(template, seed, level)`. Gleiche drei Werte →
  exakt gleiche Aufgabe. Darum speichert die Datenbank nur diese drei Werte, nicht die ganze Aufgabe.
- **Lösung bleibt auf dem Server:** Der Browser bekommt die Aufgabe ohne `solution`, `explanation`
  und `trace`. Erst nach der Antwort kommt alles zurück.
- **Der Trace** ist eine Liste von Schritten. Jeder Schritt enthält:
  `line` (Codezeile), `note` (Erklärung), `vars` (Variablen), `cell` / `cell2` (geprüfte Plätze),
  `row` / `col` (hervorgehobene Zeile/Spalte), `mark` (Treffer) und bei UML `node` (aktiver Knoten).
- **Logik in Python, Anzeige in JavaScript:** Wer neue Übungen schreibt, braucht kein JavaScript.

### Aufbau einer Übung (Dict)

```python
{
    "title": "Wo stoppt die Schleife?",
    "prompt": "Welchen Platz gibt die Methode zurück?",
    "grid": [[True, False, ...], ...],          # True = belegt
    "code": {"java": [...], "pseudo": [...]},   # gleich viele Zeilen!
    "answer_type": "cell",                      # cell | cells | row | number | choice | slots
    "solution": [2, 3],
    "explanation": "…",
    "trace": [step(...), ...],
    # optional:
    "highlight": [[r, c]],     # leuchtende Plätze
    "choices": [...],          # bei answer_type "choice"
    "diagram": {...},          # bei UML
    "tiles": [...],            # bei UML
}
```

| answer_type | Antwort aus dem Browser | Lösung |
|---|---|---|
| `cell` | `[i, j]` | `[i, j]` |
| `cells` | `[[i, j], ...]` | Liste von Plätzen (Reihenfolge egal) |
| `row` | Zeilennummer | Zeilennummer |
| `number` | Zahl | Zahl |
| `choice` | Index der Auswahl | Index |
| `slots` | `{lücke: baustein_index}` | `{lücke: text}` |

---

## API-Übersicht

| Methode | Pfad | Zweck |
|---|---|---|
| GET | `/` | die App |
| GET | `/api/stats` | XP, Level, Streak, fällige Wiederholungen, Trefferquote pro Thema, 14-Tage-Verlauf |
| GET | `/api/session?category=…` | 10 Übungen (ohne Lösung); `category` optional |
| POST | `/api/answer` | `{template, seed, level, answer, combo}` → Ergebnis, Lösung, Trace, neue Stats |
| GET | `/api/demo/<template>` | Beispielübung mit Lösung (für den Spickzettel) |
| GET | `/api/plan/session` | 5 Text→Plan-Aufgaben (ohne Lösung) |
| POST | `/api/plan/answer` | `{task, answers}` → Auswertung, Signalwörter, Code |

---

## Datenbank

SQLite-Datei `dojo.db` im Projektordner (Pfad änderbar über die Umgebungsvariable `DOJO_DB`).

**attempts** – jeder Versuch

| Spalte | Inhalt |
|---|---|
| `ts`, `day` | Zeitpunkt und Datum |
| `template`, `seed`, `level` | welche Übung genau |
| `category` | Thema (für die Statistik) |
| `correct` | 1 = richtig, 0 = falsch |
| `points` | erhaltene XP |

**reviews** – Aufgaben, die wiederkommen sollen

| Spalte | Inhalt |
|---|---|
| `template`, `seed`, `level` | welche Übung (Primärschlüssel: template + seed) |
| `category` | Thema |
| `stage` | 0, 1 oder 2 (→ Abstand 1, 3 oder 7 Tage) |
| `due` | Datum, ab dem sie wieder dran ist |

Fortschritt zurücksetzen: App beenden und `dojo.db` löschen.

Später auf **PostgreSQL** umsteigen: Die SQL-Befehle in `db.py` sind fast Standard-SQL.
Anzupassen sind die Platzhalter (`?` → `%s`), `INSERT OR REPLACE` (→ `INSERT … ON CONFLICT`)
und `AUTOINCREMENT` (→ `SERIAL`/`IDENTITY`).

---

## Eigene Übungen hinzufügen

### Neue Gitter-Übung

1. In `exercises.py` eine Funktion schreiben (am einfachsten eine bestehende kopieren):

   ```python
   def t_meine_uebung(rng, level):
       rows, cols = grid_size(level, (6, 8))
       g = make_grid(rng, rows, cols, 0.5)       # 50 % belegt
       java = ["for (int j = 0; j < seats[0].length; j++) {", "    ...", "}"]
       pseudo = ["FÜR j VON 0 BIS spalten-1", "  ...", "ENDE FÜR"]   # gleich viele Zeilen!
       trace = []
       # Code in Python nachspielen und für jeden Schritt step(...) anhängen:
       trace.append(step(1, "Erklärung", cell=[0, 0], vars={"j": 0}))
       return {"mode": "grid", "answer_type": "cell", "title": "…", "prompt": "…",
               "grid": g, "code": {"java": java, "pseudo": pseudo},
               "solution": [0, 0], "explanation": "…", "trace": trace}
   ```

2. Unten in `TEMPLATES` eintragen:

   ```python
   "meine_uebung": (t_meine_uebung, "Zählen", 1, 2),   # Funktion, Kategorie, ab Level, Gewicht
   ```

   Eine neue Kategorie zusätzlich in `CATEGORIES` aufnehmen.

3. Server neu starten – fertig. Die Übung taucht im Training auf.

**Regeln, damit alles funktioniert:**
- Nur `rng` für Zufall benutzen (nie `random.` direkt) – sonst klappt die Wiederholung nicht.
- Java und Pseudocode brauchen **gleich viele Zeilen**, damit die Zeilenmarkierung passt.
- `line` im Trace ist der Index ab 0 (Zeile 1 im Editor = `line=0`).
- Wenn man die Aufgabe durch Hinschauen lösen kann: Varianten einbauen (siehe `t_neighbors`).

### Neue Text→Plan-Aufgabe

In `plans.py` einen Eintrag in `TASKS` ergänzen: `id` (fortlaufend), `text`, `signal`
(Signalwörter), `questions` (4 × `q(optionen, index_richtig, begründung)`), `java`, `pseudo`.

### Neue UML-Diagrammform

In `uml.py` eine Funktion `shape_…(g, r)` schreiben, die `labels`, `nodes`, `edges`, `java`,
`pseudo`, `trace` und die Diagrammhöhe zurückgibt, und sie in `SHAPES` eintragen.
Koordinaten gelten für eine Zeichenfläche von 560 px Breite. Lücken heißen wie die Knoten-IDs
(`a1`, `a2`, …) bzw. `g_loop`, `g_exit`, `g_if`, `g_else` für Bedingungen.

### Tests

Ein schneller Selbsttest, ob alle Übungen erzeugt werden und ihre eigene Lösung als richtig erkennen:

macOS / Linux / Windows-PowerShell (mit aktivierter Umgebung):

```bash
python -c "
import exercises as e
for t in e.TEMPLATES:
    for lvl in range(1, 8):
        for seed in range(50):
            ex = e.generate(t, seed, lvl)
            sol = ex['solution']
            if ex['answer_type'] == 'slots':
                sol = {k: ex['tiles'].index(v) for k, v in sol.items()}
            assert e.check(ex, sol), (t, seed, lvl)
print('alles ok')
"
```

---

## Häufige Probleme

| Problem | Lösung |
|---|---|
| „Server nicht erreichbar“ | Läuft `python app.py` im Terminal? Fenster offen lassen. |
| `ModuleNotFoundError: flask` | Virtuelle Umgebung aktivieren (siehe [Befehle im Vergleich](#befehle-im-vergleich)), dann `pip install -r requirements.txt` |
| `Address already in use` / Port belegt | Läuft der Server schon in einem anderen Fenster? Dort `Ctrl + C`. Auf dem Mac belegt oft der AirPlay-Empfänger Port 5000 → `flask run --port 5001` und <http://127.0.0.1:5001> öffnen |
| Windows: „Ausführen von Skripts ist deaktiviert“ | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| Windows: `python` öffnet den Microsoft Store | Python von python.org installieren (mit „Add to PATH“) oder `py` statt `python` benutzen |
| Linux: `ensurepip is not available` | `sudo apt install python3-venv` und die Umgebung neu anlegen |
| Änderungen am Code wirken nicht | Server neu starten; im Browser hart neu laden (siehe Tabelle oben) |
| Alte Wiederholung sieht anders aus | Nach Änderungen an einer Übung erzeugt derselbe Seed eine neue Variante – das ist normal. |
| Fortschritt löschen | Server stoppen, `dojo.db` löschen, neu starten |

---

## Änderungsverlauf

- **Anleitung für Windows und Linux** – Einrichten, Starten, Befehlsvergleich, typische Fehler
- **UML-Diagramme in der Doku** – 6 Aktivitätsdiagramme der Algorithmen, dazu Komponenten-, Sequenz-,
  Zustands-, ER- und Klassendiagramm der App (alles als Mermaid-Code)
- **Früh stoppen mit Varianten** – frei/belegt, `j--`, `i--`, Spalte für Spalte; nicht mehr durch Hinschauen lösbar
- **UML-Aktivitätsdiagramme** – Code lesen, Diagramm vervollständigen, Knoten im Code-Röntgen
- **Handy-Layout** – Code steht vor dem Gitter; „Weiter“ erscheint erst nach der Antwort
- **Nachbarn mit Varianten** – Richtung, gesuchte Kombination und Laufrichtung wechseln
- **Ruhigere Farben** – weicheres Mint/Rosa, weniger Leuchten
- **Erster Stand** – Tagestraining, 8 Übungstypen, Code-Röntgen, Text → Plan → Code,
  Muster-Spickzettel, Statistik, Spaced Repetition

## Ideen für später

- Gitter bis 20 × 20 (`SIZES` in `exercises.py`)
- Eigenen Java-Code einfügen und visualisieren
- UML-Diagramm für verschachtelte Schleifen (zwei Schleifen ineinander)
- Umstieg auf PostgreSQL
