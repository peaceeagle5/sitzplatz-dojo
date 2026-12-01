# Sitzplatz-Dojo

Ein Arcade-Trainer für **algorithmisches Denken** mit 2D-Arrays – gebaut für die typischen
Sitzplatz-Aufgaben aus der FIAE-Umschulung (`boolean[][] seats`, Schleifen, if/else).

Ziel: **sehen, was der Code tut.** Jede Aufgabe hat ein „Code-Röntgen“, das den Code Schritt für
Schritt abspielt – welche Zeile läuft, welche Werte `i`, `j` und die Variablen haben, welcher Platz
gerade geprüft wird.

## Konvention

| Ausdruck | Bedeutung |
|---|---|
| `seats[i][j] == true` | Platz ist **belegt** |
| `seats[i][j] == false` | Platz ist **frei** |
| `i` | Zeile (Reihe), von oben, ab 0 |
| `j` | Spalte (Platz in der Reihe), von links, ab 0 |

## Trainingsmodi

- **Tagestraining** – 10 gemischte Aufgaben, fällige Wiederholungen zuerst
- **Gezielt üben** – nur ein Thema: Indizes, Früh stoppen, Code lesen, Zählen, Nachbarn, UML
- **UML** – Java-Code lesen und das Aktivitätsdiagramm vervollständigen (Schleife, Verzweigung, if/else)
- **Text → Plan → Code** – einen Aufgabentext mit 4 Fragen in einen Plan zerlegen:
  1. Worüber laufe ich? 2. Was prüfe ich? 3. Was merke/zähle ich? 4. Wann darf ich aufhören?
- **Muster-Spickzettel** – die 6 Grundmuster mit Signalwörtern und Animation
- **Statistik** – Trefferquote pro Thema, Streak, Aktivität

Falsch beantwortete Aufgaben kommen nach **1, 3 und 7 Tagen** exakt so wieder (Spaced Repetition).
Code gibt es immer in **Java** und **Pseudocode** (umschaltbar).

## Starten (macOS)

```bash
git clone https://github.com/peaceeagle5/sitzplatz-dojo.git
cd sitzplatz-dojo
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Dann im Browser öffnen: <http://127.0.0.1:5000>

In VS Code: Ordner öffnen → `F5` drücken (Startkonfiguration „Sitzplatz-Dojo starten“ ist dabei).
Vorher einmal unten rechts den Python-Interpreter aus `.venv` auswählen.

## Projektstruktur

```
app.py             Flask-Server und API-Routen
exercises.py       Übungsgenerator inkl. Trace (das „Code-Röntgen“)
plans.py           Aufgaben für Text → Plan → Code
uml.py             UML-Aktivitätsdiagramme (Layout + Trace)
db.py              SQLite: Versuche, XP, Streak, Wiederholungen
templates/         HTML-Seite
static/app.js      Anzeige im Browser (keine Spiellogik – die steckt in Python)
static/style.css   Arcade-Look
dojo.db            wird beim ersten Start angelegt (nicht im Git)
```

## Eigene Übung hinzufügen

1. In `exercises.py` eine Funktion `t_meine_uebung(rng, level)` schreiben, die ein Dict mit
   `grid`, `code`, `answer_type`, `solution`, `explanation` und `trace` zurückgibt
   (am einfachsten eine bestehende Funktion kopieren).
2. In `TEMPLATES` eintragen.
3. Fertig – sie taucht automatisch im Training auf.

Neue Text→Plan-Aufgaben kommen einfach als weiterer Eintrag in `TASKS` in `plans.py`.

## Ideen für später

- Gittergröße bis 20×20 (siehe `SIZES` in `exercises.py`)
- Eigenen Java-Code einfügen und visualisieren
- Umstieg auf PostgreSQL (siehe Hinweis in `db.py`)
