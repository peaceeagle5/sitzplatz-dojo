# Lernhilfe: Algorithmisches Denken mit dem Sitz-Array

Diese Seite erklärt die Ideen hinter den Übungen. Lies sie, wenn dich etwas verwirrt –
danach direkt im Dojo üben.

---

## 1. Zählen ab 0

Arrays beginnen bei **0**. Darum ist die Position im Array immer **eins kleiner** als
„wie ein Mensch zählt“.

| Wie ein Mensch zählt | 1. | 2. | 3. | 4. | 5. |
|---|---|---|---|---|---|
| Index im Array | 0 | 1 | 2 | 3 | 4 |

> **Index = Position − 1**

Beispiel: Der Platz in der **3. Reihe** und auf dem **5. Platz** ist `seats[2][4]`.

`seats[3][5]` wäre eine Reihe weiter unten und einen Platz weiter rechts.

**Merksatz für `seats[i][j]`:** erste Klammer = **runter** (Zeile `i`), zweite Klammer = **rüber** (Spalte `j`).

---

## 2. `length`, `length - 1` und `length - 2`

Eine Reihe mit 5 Plätzen: `seats[i].length` ist **5**, die Indizes gehen von **0 bis 4**.

```
Index:   0   1   2   3   4
        [ ] [ ] [ ] [ ] [ ]
                         ↑
                 length - 1 = 4  → der LETZTE Platz
```

| Ausdruck | Wert bei 5 Plätzen | Bedeutung |
|---|---|---|
| `length` | 5 | Anzahl der Plätze – **kein** gültiger Index! |
| `length - 1` | 4 | der letzte Platz |
| `length - 2` | 3 | der vorletzte Platz = Start des letzten **Paares** |

### Warum `j < length` und nicht `j <= length`?

`j < 5` lässt `j` die Werte 0, 1, 2, 3, 4 annehmen – genau alle Plätze.
`j <= 5` würde auch `seats[i][5]` versuchen → den gibt es nicht →
**ArrayIndexOutOfBoundsException**.

### Warum bei Nachbarn `j < length - 1`?

Wenn der Code `seats[i][j]` **und** `seats[i][j + 1]` anschaut, muss auch `j + 1` noch gültig sein.

```
Index:   0   1   2   3   4
        [ ] [ ] [ ] [ ] [ ]
                     └───┘
                  letztes Paar: j = 3, j + 1 = 4
```

Das letzte Paar beginnt bei `j = 3`, also `length - 2`.
Darum läuft die Schleife nur, solange `j < length - 1` (also bis 3).

Eine Schleife **rückwärts** über Paare startet deshalb bei `length - 2`:

```java
for (int j = seats[i].length - 2; j >= 0; j--)   // startet beim letzten Paar
```

**Fingertest:** Leg den Finger auf den Startplatz und frag dich: „Kann der Code von hier noch
einen Platz weiter schauen?“ Wenn nein, ist die Grenze falsch.

Dasselbe gilt für `seats[i + 1][j]` (der Platz **dahinter**): dann darf `i` nur bis
`seats.length - 2` gehen.

---

## 3. Eine Schleife lesen: die 3 Fragen

Bevor du aufs Gitter schaust, lies jede Schleife so:

1. **Wo startet die Variable?** `int j = 0` (links) oder `int j = seats[i].length - 1` (rechts)
2. **In welche Richtung zählt sie?** `j++` (vorwärts) oder `j--` (rückwärts)
3. **Was prüft das if?** `!seats[i][j]` (frei) oder `seats[i][j]` (belegt) – und welcher Nachbar?

Und bei zwei Schleifen: **Die äußere Schleife ist die langsame.** Die innere läuft für jeden
Wert der äußeren einmal komplett durch.

```java
for (int i = 0; i < seats.length; i++)        // außen: Zeilen  → Reihe für Reihe
    for (int j = 0; j < seats[i].length; j++)  // innen: Spalten → links nach rechts
```

```java
for (int j = 0; j < seats[0].length; j++)     // außen: Spalten → Spalte für Spalte
    for (int i = 0; i < seats.length; i++)     // innen: Zeilen  → oben nach unten
```

---

## 4. Die Grundmuster

| Muster | Signalwörter | Kern |
|---|---|---|
| **Zugriff per Index** | „Reihe …, Platz …“, „der letzte“ | `seats[i][j]`, letzter = `length - 1` |
| **Zählen** | „wie viele“, „Anzahl“, „zähle“ | Zähler vor der Schleife = 0, drin `++`, danach ausgeben |
| **Ersten finden** | „den ersten“, „gibt es …?“, „ob noch“ | beim Treffer sofort `return` / `break` |
| **Alle prüfen & markieren** | „alle …, die …“, „buche alle“ | jeden Platz prüfen, nicht abbrechen |
| **Bestwert / Maximum** | „die meisten“, „am wenigsten“ | pro Durchlauf zählen, mit Bestwert vergleichen |
| **Nachbarn** | „nebeneinander“, „dahinter“ | `j + 1` bzw. `i + 1`, Grenze `length - 1` |
| **Gegenbeweis** | „ist … komplett / ausgebucht?“ | einen Gegenbeweis suchen, dann sofort `return false` |

### Der kürzeste Weg

„Kürzester Weg“ heißt: **nicht mehr Plätze prüfen als nötig.**

- Suchst du *einen* Platz → stoppe beim ersten Treffer (`return`, `break`).
- Suchst du in *einer* Reihe → nur eine Schleife (`i` ist fest).
- Musst du *zählen* oder den *besten* finden → du musst alle sehen, da gibt es keine Abkürzung.

`return` beendet die **ganze Methode** (also beide Schleifen).
`break` beendet nur die **innerste** Schleife.

---

## 5. Text → Plan → Code

Zerlege jede Aufgabe mit vier Fragen, **bevor** du Code schreibst:

1. **Worüber laufe ich?**
2. **Was prüfe ich bei jedem Platz?**
3. **Was merke oder zähle ich?**
4. **Wann darf ich aufhören?**

Beispiel: *„Finde den ersten freien Platz und gib Reihe und Platznummer aus.“*

| Frage | Antwort | Code |
|---|---|---|
| Worüber? | alle Plätze | zwei Schleifen `i`, `j` |
| Was prüfen? | frei? | `if (!seats[i][j])` |
| Was merken? | Position | `i` und `j` ausgeben |
| Wann aufhören? | beim ersten Treffer („den ersten“) | `return` |

---

## 6. UML-Aktivitätsdiagramme

| Symbol | Name | Bedeutung |
|---|---|---|
| ● | Startknoten | hier beginnt der Ablauf |
| ◉ | Endknoten | hier endet er (es darf mehrere geben, z. B. bei `return`) |
| ▭ (abgerundet) | Aktion | eine Anweisung: `zaehler++`, `j = 0`, `Ausgabe …` |
| ◇ mit 1 Eingang, 2 Ausgängen | Verzweigung (Entscheidung) | if / Schleifenbedingung |
| ◇ mit 2 Eingängen, 1 Ausgang | Zusammenführung | Wege treffen sich wieder |
| `[Bedingung]` | Guard | steht an jedem Ausgang einer Verzweigung |

### Eine Schleife im Aktivitätsdiagramm

Zusammenführung → Verzweigung mit [Bedingung] → Schleifenkörper → Pfeil zurück nach oben.

```mermaid
flowchart TD
    S(( )) --> A1(j = 0)
    A1 --> M1{ }
    M1 --> D1{ }
    D1 -->|"[j #lt; länge]"| K(Schleifenkörper)
    D1 -->|"[j #gt;= länge]"| W(weiter nach der Schleife)
    K --> A2(j++)
    A2 --> M1
    W --> E((( )))

    classDef start fill:#1d1a2e,stroke:#1d1a2e
    classDef ende fill:#1d1a2e,stroke:#ffffff,stroke-width:3px
    class S start
    class E ende
```

### if / else im Aktivitätsdiagramm

```mermaid
flowchart TD
    D{ } -->|"[!seats[i][j]]"| F(Ausgabe 'frei')
    D -->|"[seats[i][j]]"| B(Ausgabe 'belegt')
    F --> M{ }
    B --> M
    M --> W(weiter)
```

Alle Muster als vollständige Aktivitätsdiagramme (mit Java-Code daneben) stehen in
**[DIAGRAMME.md](DIAGRAMME.md)**.

**Wichtig:** Die beiden Bedingungen an einer Verzweigung schließen sich immer gegenseitig aus
und decken zusammen alle Fälle ab:

- `[j < länge]` ↔ `[j >= länge]`
- `[!seats[i][j]]` ↔ `[seats[i][j]]`

Eine Falle wäre `[j <= länge]` – dann würde die Schleife einmal zu oft laufen.

---

## 7. Code auf Papier visualisieren

Zeichne eine Trace-Tabelle und schreibe **eine Zeile pro Durchlauf**:

| i | j | seats[i][j] | Bedingung | zaehler |
|---|---|---|---|---|
| 2 | 0 | true (belegt) | false | 0 |
| 2 | 1 | false (frei) | true | 1 |
| 2 | 2 | false (frei) | true | 2 |
| … | … | … | … | … |

Genau das zeigt das Code-Röntgen in der App. Wenn du es auf Papier kannst, kannst du es auch
in der Prüfung.
