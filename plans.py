"""
Sitzplatz-Dojo – Text → Plan → Code
===================================

Die meisten Array-Aufgaben lassen sich mit VIER Fragen in einen Plan zerlegen:
    1. Worüber laufe ich?            (alle Plätze? eine Reihe? eine Spalte?)
    2. Was prüfe ich bei jedem Platz? (die if-Bedingung)
    3. Was merke oder zähle ich?     (Zähler, Position, true/false, Bestwert)
    4. Wann darf ich aufhören?       (erst am Ende – oder sofort mit return/break)

Signalwörter im Aufgabentext verraten oft schon die Antwort:
    "wie viele / zähle"        → Zähler
    "den ersten / ob noch"     → früh stoppen
    "die meisten / am größten" → Bestwert merken
    "nebeneinander"            → seats[i][j + 1], j nur bis länge - 1
"""

QUESTIONS = ["1. Worüber laufe ich?", "2. Was prüfe ich bei jedem Platz?",
             "3. Was merke oder zähle ich?", "4. Wann darf ich aufhören?"]

ALL = "Über alle Plätze → zwei Schleifen (i für Reihen, j für Plätze)"
ONE_ROW = "Nur über eine Reihe → eine Schleife über j"
ONE_COL = "Nur über eine Spalte → eine Schleife über i"
FREE = "Ist der Platz frei? → !seats[i][j]"
TAKEN = "Ist der Platz belegt? → seats[i][j]"
COUNTER = "Einen Zähler: zaehler++"
POS = "Die Position (i, j) des Platzes"
END = "Erst nach dem letzten Platz – ich muss alle sehen"
EARLY = "Sofort, wenn ich etwas Passendes gefunden habe (return / break)"


def q(options, correct, why):
    return {"options": options, "correct": correct, "why": why}


TASKS = [
    {
        "id": 1,
        "text": "Ein Kinosaal hat 8 Reihen mit je 10 Plätzen. Zähle, wie viele Plätze noch frei sind.",
        "signal": ["Zähle", "wie viele", "frei"],
        "questions": [
            q([ALL, ONE_ROW, ONE_COL], 0, "„Im Saal“ ohne Einschränkung → alle Reihen und alle Plätze."),
            q([FREE, TAKEN, "Ist i == j?"], 0, "Gesucht sind freie Plätze, frei heißt seats[i][j] == false."),
            q([COUNTER, POS, "Die beste Reihe"], 0, "„Wie viele“ ist das Signalwort für einen Zähler."),
            q([END, EARLY], 0, "Um alle freien Plätze zu zählen, muss ich jeden Platz gesehen haben."),
        ],
        "java": ["int zaehler = 0;",
                 "for (int i = 0; i < seats.length; i++) {",
                 "    for (int j = 0; j < seats[i].length; j++) {",
                 "        if (!seats[i][j]) {",
                 "            zaehler++;",
                 "        }",
                 "    }",
                 "}",
                 "System.out.println(\"Freie Plätze: \" + zaehler);"],
        "pseudo": ["zaehler ← 0",
                   "FÜR i VON 0 BIS zeilen-1",
                   "  FÜR j VON 0 BIS spalten-1",
                   "    WENN plaetze[i][j] IST frei DANN",
                   "      zaehler ← zaehler + 1",
                   "    ENDE WENN",
                   "  ENDE FÜR",
                   "ENDE FÜR",
                   "AUSGABE \"Freie Plätze: \" + zaehler"],
    },
    {
        "id": 2,
        "text": "Ein Gast kommt an die Kasse. Finde den ersten freien Platz (von vorne links) und gib Reihe und Platznummer aus.",
        "signal": ["den ersten", "freien", "Reihe und Platznummer"],
        "questions": [
            q([ALL, ONE_ROW, ONE_COL], 0, "Der Platz kann überall im Saal sein → zwei Schleifen."),
            q([FREE, TAKEN, "Ist j die letzte Spalte?"], 0, "Gesucht ist ein freier Platz."),
            q([COUNTER, POS, "Nichts"], 1, "„Gib Reihe und Platznummer aus“ → ich brauche i und j."),
            q([END, EARLY], 1, "„Den ersten“ = Signal für früh stoppen. Alles danach ist unnötige Arbeit."),
        ],
        "java": ["for (int i = 0; i < seats.length; i++) {",
                 "    for (int j = 0; j < seats[i].length; j++) {",
                 "        if (!seats[i][j]) {",
                 "            System.out.println(\"Reihe \" + i + \", Platz \" + j);",
                 "            return;  // fertig!",
                 "        }",
                 "    }",
                 "}",
                 "System.out.println(\"Ausverkauft\");"],
        "pseudo": ["FÜR i VON 0 BIS zeilen-1",
                   "  FÜR j VON 0 BIS spalten-1",
                   "    WENN plaetze[i][j] IST frei DANN",
                   "      AUSGABE \"Reihe \" + i + \", Platz \" + j",
                   "      ENDE   // fertig!",
                   "    ENDE WENN",
                   "  ENDE FÜR",
                   "ENDE FÜR",
                   "AUSGABE \"Ausverkauft\""],
    },
    {
        "id": 3,
        "text": "Prüfe, ob in Reihe 3 noch mindestens ein Platz frei ist.",
        "signal": ["ob", "Reihe 3", "mindestens ein"],
        "questions": [
            q([ALL, ONE_ROW, ONE_COL], 1, "Nur Reihe 3 → i ist fest 3, nur j läuft."),
            q([FREE, TAKEN, "Ist i == 3?"], 0, "Ich suche einen freien Platz in dieser Reihe."),
            q([COUNTER, "Ein boolean: gefunden ja/nein", "Die beste Reihe"], 1,
              "„Prüfe, ob“ → Antwort ist ja oder nein → boolean."),
            q([END, EARLY], 1, "„Mindestens ein“ → der erste freie Platz reicht als Beweis."),
        ],
        "java": ["boolean nochFrei = false;",
                 "for (int j = 0; j < seats[3].length; j++) {",
                 "    if (!seats[3][j]) {",
                 "        nochFrei = true;",
                 "        break;  // einer reicht!",
                 "    }",
                 "}",
                 "System.out.println(nochFrei);"],
        "pseudo": ["nochFrei ← falsch",
                   "FÜR j VON 0 BIS spalten-1",
                   "  WENN plaetze[3][j] IST frei DANN",
                   "    nochFrei ← wahr",
                   "    ABBRECHEN   // einer reicht!",
                   "  ENDE WENN",
                   "ENDE FÜR",
                   "AUSGABE nochFrei"],
    },
    {
        "id": 4,
        "text": "Eine Schulklasse will möglichst zusammen sitzen. Finde die Reihe mit den meisten freien Plätzen.",
        "signal": ["die Reihe", "den meisten", "freien"],
        "questions": [
            q(["Alle Plätze, Reihe für Reihe (i außen, j innen)", "Nur über Reihe 0", ONE_COL], 0,
              "Ich muss jede Reihe vollständig zählen, um sie vergleichen zu können."),
            q([FREE, TAKEN, "Ist j gerade?"], 0, "Gezählt werden freie Plätze."),
            q(["Pro Reihe einen Zähler + die bisher beste Reihe und ihren Wert",
               "Nur einen Gesamtzähler", POS], 0,
              "„Die meisten“ → Bestwert-Muster: aktuellen Wert mit dem bisher besten vergleichen."),
            q([END, EARLY], 0, "Die letzte Reihe könnte die beste sein → alle anschauen."),
        ],
        "java": ["int besteReihe = -1, maxFrei = -1;",
                 "for (int i = 0; i < seats.length; i++) {",
                 "    int frei = 0;  // Zähler pro Reihe",
                 "    for (int j = 0; j < seats[i].length; j++) {",
                 "        if (!seats[i][j]) frei++;",
                 "    }",
                 "    if (frei > maxFrei) {",
                 "        maxFrei = frei;",
                 "        besteReihe = i;",
                 "    }",
                 "}"],
        "pseudo": ["besteReihe ← -1, maxFrei ← -1",
                   "FÜR i VON 0 BIS zeilen-1",
                   "  frei ← 0   // Zähler pro Reihe",
                   "  FÜR j VON 0 BIS spalten-1",
                   "    WENN plaetze[i][j] IST frei DANN frei ← frei + 1",
                   "  ENDE FÜR",
                   "  WENN frei > maxFrei DANN",
                   "    maxFrei ← frei",
                   "    besteReihe ← i",
                   "  ENDE WENN",
                   "ENDE FÜR"],
    },
    {
        "id": 5,
        "text": "Ein Paar möchte zwei Plätze direkt nebeneinander. Finde das erste freie Paar.",
        "signal": ["nebeneinander", "das erste", "freie Paar"],
        "questions": [
            q(["Alle Plätze, aber j nur bis zur vorletzten Spalte (j < länge - 1)",
               "Alle Plätze bis zur letzten Spalte", ONE_COL], 0,
              "Ich schaue auch auf seats[i][j + 1]. Beim letzten Platz gäbe es den nicht → Absturz."),
            q(["seats[i][j] frei UND seats[i][j + 1] frei",
               "seats[i][j] frei ODER seats[i][j + 1] frei",
               "seats[i][j] frei UND seats[i + 1][j] frei"], 0,
              "Nebeneinander = gleiche Reihe, Spalte +1. [i + 1][j] wäre der Platz dahinter!"),
            q([COUNTER, POS, "Nichts"], 1, "Ich will wissen, WO das Paar ist."),
            q([END, EARLY], 1, "„Das erste“ → sofort zurückgeben."),
        ],
        "java": ["for (int i = 0; i < seats.length; i++) {",
                 "    for (int j = 0; j < seats[i].length - 1; j++) {",
                 "        if (!seats[i][j] && !seats[i][j + 1]) {",
                 "            return new int[]{i, j};",
                 "        }",
                 "    }",
                 "}",
                 "return null;"],
        "pseudo": ["FÜR i VON 0 BIS zeilen-1",
                   "  FÜR j VON 0 BIS spalten-2",
                   "    WENN plaetze[i][j] frei UND plaetze[i][j+1] frei DANN",
                   "      GIB (i, j) ZURÜCK",
                   "    ENDE WENN",
                   "  ENDE FÜR",
                   "ENDE FÜR",
                   "GIB 'nichts' ZURÜCK"],
    },
    {
        "id": 6,
        "text": "Buche in den Reihen 0 bis 4 alle freien Fensterplätze (erster und letzter Platz jeder Reihe).",
        "signal": ["Reihen 0 bis 4", "Buche", "erster und letzter Platz"],
        "questions": [
            q(["Reihen 0 bis 4 (i), und nur j = 0 und j = letzte Spalte", "Alle Plätze im Saal",
               "Nur über Reihe 4"], 0,
              "Nur 5 Reihen und nur 2 Plätze pro Reihe → keine innere Schleife nötig."),
            q([FREE, TAKEN, "Ist i == 4?"], 0, "Nur freie Plätze können gebucht werden."),
            q(["Nichts merken – ich verändere den Platz: seats[i][j] = true", COUNTER, "Die beste Reihe"], 0,
              "„Buche“ heißt: in das Array schreiben, nicht nur lesen."),
            q([END, EARLY], 0, "Es sollen ALLE Fensterplätze gebucht werden."),
        ],
        "java": ["int letzte = seats[0].length - 1;",
                 "for (int i = 0; i <= 4; i++) {",
                 "    if (!seats[i][0]) {",
                 "        seats[i][0] = true;       // buchen",
                 "    }",
                 "    if (!seats[i][letzte]) {",
                 "        seats[i][letzte] = true;  // buchen",
                 "    }",
                 "}"],
        "pseudo": ["letzte ← spalten - 1",
                   "FÜR i VON 0 BIS 4",
                   "  WENN plaetze[i][0] IST frei DANN",
                   "    plaetze[i][0] ← belegt",
                   "  ENDE WENN",
                   "  WENN plaetze[i][letzte] IST frei DANN",
                   "    plaetze[i][letzte] ← belegt",
                   "  ENDE WENN",
                   "ENDE FÜR"],
    },
    {
        "id": 7,
        "text": "Schreibe eine Methode, die prüft, ob der Saal komplett ausgebucht ist.",
        "signal": ["prüft, ob", "komplett", "ausgebucht"],
        "questions": [
            q([ALL, ONE_ROW, ONE_COL], 0, "„Komplett“ → der ganze Saal."),
            q(["Ist der Platz frei? Ein freier Platz widerlegt „ausgebucht“", TAKEN,
               "Ist j die letzte Spalte?"], 0,
              "Trick: Ich suche den Gegenbeweis. Ein einziger freier Platz → nicht ausgebucht."),
            q(["Nichts – das Ergebnis steht in return true/false", COUNTER, POS], 0,
              "Die Antwort ist ja/nein, das gibt die Methode direkt zurück."),
            q([END, EARLY], 1, "Sobald ein freier Platz auftaucht, steht die Antwort fest: false."),
        ],
        "java": ["boolean istAusgebucht(boolean[][] seats) {",
                 "    for (int i = 0; i < seats.length; i++) {",
                 "        for (int j = 0; j < seats[i].length; j++) {",
                 "            if (!seats[i][j]) {",
                 "                return false;  // Gegenbeweis!",
                 "            }",
                 "        }",
                 "    }",
                 "    return true;",
                 "}"],
        "pseudo": ["FUNKTION istAusgebucht(plaetze)",
                   "  FÜR i VON 0 BIS zeilen-1",
                   "    FÜR j VON 0 BIS spalten-1",
                   "      WENN plaetze[i][j] IST frei DANN",
                   "        GIB falsch ZURÜCK   // Gegenbeweis!",
                   "      ENDE WENN",
                   "    ENDE FÜR",
                   "  ENDE FÜR",
                   "  GIB wahr ZURÜCK",
                   "ENDE FUNKTION"],
    },
    {
        "id": 8,
        "text": "Zähle, wie viele Gangplätze (erste Spalte, Spalte 0) bereits belegt sind.",
        "signal": ["Zähle", "wie viele", "Spalte 0", "belegt"],
        "questions": [
            q([ALL, ONE_ROW, ONE_COL], 2, "Spalte fest (j = 0), nur die Reihen i laufen."),
            q(["Ist seats[i][0] belegt?", "Ist seats[0][j] belegt?", "Ist seats[i][0] frei?"], 0,
              "Spalte 0 heißt zweite Klammer = 0. seats[0][j] wäre Reihe 0!"),
            q([COUNTER, POS, "Die beste Reihe"], 0, "„Wie viele“ → Zähler."),
            q([END, EARLY], 0, "Zum Zählen muss ich jede Reihe anschauen."),
        ],
        "java": ["int belegt = 0;",
                 "for (int i = 0; i < seats.length; i++) {",
                 "    if (seats[i][0]) {",
                 "        belegt++;",
                 "    }",
                 "}",
                 "System.out.println(belegt);"],
        "pseudo": ["belegt ← 0",
                   "FÜR i VON 0 BIS zeilen-1",
                   "  WENN plaetze[i][0] IST belegt DANN",
                   "    belegt ← belegt + 1",
                   "  ENDE WENN",
                   "ENDE FÜR",
                   "AUSGABE belegt"],
    },
]

BY_ID = {t["id"]: t for t in TASKS}


def public(task):
    """Aufgabe ohne Lösungen für den Browser."""
    return {
        "id": task["id"], "text": task["text"],
        "questions": [{"q": QUESTIONS[k], "options": qq["options"]} for k, qq in enumerate(task["questions"])],
    }


def evaluate(task, answers):
    results = []
    for k, qq in enumerate(task["questions"]):
        try:
            chosen = int(answers[k])
        except (TypeError, ValueError, IndexError):
            chosen = -1
        results.append({
            "q": QUESTIONS[k],
            "chosen": qq["options"][chosen] if 0 <= chosen < len(qq["options"]) else "–",
            "right": qq["options"][qq["correct"]],
            "correct": chosen == qq["correct"],
            "why": qq["why"],
        })
    return results
