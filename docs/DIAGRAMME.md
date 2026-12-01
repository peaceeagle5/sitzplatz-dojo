# UML-Diagramme (Mermaid)

Alle Diagramme sind als **Mermaid-Code** geschrieben. GitHub zeigt sie direkt als Grafik an.
In VS Code helfen die Erweiterungen „Markdown Preview Mermaid Support“ oder „Mermaid Chart“.
Zum Ausprobieren und Ändern: <https://mermaid.live>

**Teil A** zeigt die Algorithmen als **Aktivitätsdiagramme** – genau die Formen aus der UML-Übung.
**Teil B** zeigt, wie die App selbst aufgebaut ist.

Hinweis zur Schreibweise: In Mermaid stehen `<` und `>` in Beschriftungen als `#lt;` und `#gt;`.
Ein Startknoten ist ein gefüllter Kreis, ein Endknoten ein doppelter Kreis, Verzweigungen und
Zusammenführungen sind Rauten.

---

## Teil A – Algorithmen als Aktivitätsdiagramme

### A1 Zählen in einer Reihe (Schleife + if)

```java
int zaehler = 0;
for (int j = 0; j < seats[2].length; j++) {
    if (!seats[2][j]) {
        zaehler++;
    }
}
System.out.println(zaehler);
```

```mermaid
flowchart TD
    S(( )) --> A1(zaehler = 0)
    A1 --> A2(j = 0)
    A2 --> M1{ }
    M1 --> D1{ }
    D1 -->|"[j #lt; seats[2].length]"| D2{ }
    D1 -->|"[j #gt;= seats[2].length]"| A5(Ausgabe zaehler)
    D2 -->|"[!seats[2][j]]"| A3(zaehler++)
    D2 -->|"[seats[2][j]]"| M2{ }
    A3 --> M2
    M2 --> A4(j++)
    A4 --> M1
    A5 --> E((( )))

    classDef start fill:#1d1a2e,stroke:#1d1a2e
    classDef ende fill:#1d1a2e,stroke:#ffffff,stroke-width:3px
    class S start
    class E ende
```

### A2 Ersten freien Platz finden (früh stoppen mit `return`)

```java
for (int j = 0; j < seats[2].length; j++) {
    if (!seats[2][j]) {
        return j;   // sofort raus
    }
}
return -1;          // nichts frei
```

```mermaid
flowchart TD
    S(( )) --> A1(j = 0)
    A1 --> M1{ }
    M1 --> D1{ }
    D1 -->|"[j #lt; seats[2].length]"| D2{ }
    D1 -->|"[j #gt;= seats[2].length]"| A4(return -1)
    D2 -->|"[!seats[2][j]]"| A3(return j)
    D2 -->|"[seats[2][j]]"| A2(j++)
    A2 --> M1
    A3 --> E1((( )))
    A4 --> E2((( )))

    classDef start fill:#1d1a2e,stroke:#1d1a2e
    classDef ende fill:#1d1a2e,stroke:#ffffff,stroke-width:3px
    class S start
    class E1,E2 ende
```

Zwei Endknoten sind erlaubt: Jedes `return` beendet den Ablauf.

### A3 if / else in der Schleife

```java
for (int j = 0; j < seats[2].length; j++) {
    if (!seats[2][j]) {
        System.out.println("frei");
    } else {
        System.out.println("belegt");
    }
}
```

```mermaid
flowchart TD
    S(( )) --> A1(j = 0)
    A1 --> M1{ }
    M1 --> D1{ }
    D1 -->|"[j #lt; seats[2].length]"| D2{ }
    D1 -->|"[j #gt;= seats[2].length]"| E((( )))
    D2 -->|"[!seats[2][j]]"| A2(Ausgabe 'frei')
    D2 -->|"[seats[2][j]]"| A3(Ausgabe 'belegt')
    A2 --> M2{ }
    A3 --> M2
    M2 --> A4(j++)
    A4 --> M1

    classDef start fill:#1d1a2e,stroke:#1d1a2e
    classDef ende fill:#1d1a2e,stroke:#ffffff,stroke-width:3px
    class S start
    class E ende
```

### A4 Zwei verschachtelte Schleifen: alle freien Plätze zählen

```java
int zaehler = 0;
for (int i = 0; i < seats.length; i++) {
    for (int j = 0; j < seats[i].length; j++) {
        if (!seats[i][j]) {
            zaehler++;
        }
    }
}
System.out.println("Freie Plätze: " + zaehler);
```

```mermaid
flowchart TD
    S(( )) --> A0(zaehler = 0)
    A0 --> AI(i = 0)
    AI --> MI{ }
    MI --> DI{ }
    DI -->|"[i #gt;= seats.length]"| AOUT(Ausgabe zaehler)
    DI -->|"[i #lt; seats.length]"| AJ(j = 0)
    AJ --> MJ{ }
    MJ --> DJ{ }
    DJ -->|"[j #lt; seats[i].length]"| DF{ }
    DJ -->|"[j #gt;= seats[i].length]"| IINC(i++)
    DF -->|"[!seats[i][j]]"| CNT(zaehler++)
    DF -->|"[seats[i][j]]"| MF{ }
    CNT --> MF
    MF --> JINC(j++)
    JINC --> MJ
    IINC --> MI
    AOUT --> E((( )))

    classDef start fill:#1d1a2e,stroke:#1d1a2e
    classDef ende fill:#1d1a2e,stroke:#ffffff,stroke-width:3px
    class S start
    class E ende
```

Die **innere** Schleife (j) liegt komplett im Körper der **äußeren** Schleife (i).
Wenn die innere fertig ist, geht es mit `i++` zurück zur äußeren.

### A5 Erstes freies Paar nebeneinander (Nachbarn)

```java
for (int i = 0; i < seats.length; i++) {
    for (int j = 0; j < seats[i].length - 1; j++) {   // -1 wegen j + 1
        if (!seats[i][j] && !seats[i][j + 1]) {
            return new int[]{i, j};
        }
    }
}
return null;
```

```mermaid
flowchart TD
    S(( )) --> AI(i = 0)
    AI --> MI{ }
    MI --> DI{ }
    DI -->|"[i #gt;= seats.length]"| NUL(return null)
    DI -->|"[i #lt; seats.length]"| AJ(j = 0)
    AJ --> MJ{ }
    MJ --> DJ{ }
    DJ -->|"[j #lt; seats[i].length - 1]"| DP{ }
    DJ -->|"[j #gt;= seats[i].length - 1]"| IINC(i++)
    DP -->|"[!seats[i][j] && !seats[i][j + 1]]"| RET(return i, j)
    DP -->|"[sonst]"| JINC(j++)
    JINC --> MJ
    IINC --> MI
    RET --> E1((( )))
    NUL --> E2((( )))

    classDef start fill:#1d1a2e,stroke:#1d1a2e
    classDef ende fill:#1d1a2e,stroke:#ffffff,stroke-width:3px
    class S start
    class E1,E2 ende
```

### A6 Bestwert: Reihe mit den meisten freien Plätzen

```java
int besteReihe = -1, maxFrei = -1;
for (int i = 0; i < seats.length; i++) {
    int frei = 0;
    for (int j = 0; j < seats[i].length; j++) {
        if (!seats[i][j]) frei++;
    }
    if (frei > maxFrei) {
        maxFrei = frei;
        besteReihe = i;
    }
}
System.out.println(besteReihe);
```

```mermaid
flowchart TD
    S(( )) --> A0("besteReihe = -1, maxFrei = -1")
    A0 --> AI(i = 0)
    AI --> MI{ }
    MI --> DI{ }
    DI -->|"[i #gt;= seats.length]"| OUT(Ausgabe besteReihe)
    DI -->|"[i #lt; seats.length]"| F0(frei = 0)
    F0 --> AJ(j = 0)
    AJ --> MJ{ }
    MJ --> DJ{ }
    DJ -->|"[j #lt; seats[i].length]"| DF{ }
    DJ -->|"[j #gt;= seats[i].length]"| DB{ }
    DF -->|"[!seats[i][j]]"| CNT(frei++)
    DF -->|"[seats[i][j]]"| MF{ }
    CNT --> MF
    MF --> JINC(j++)
    JINC --> MJ
    DB -->|"[frei #gt; maxFrei]"| NEU("maxFrei = frei, besteReihe = i")
    DB -->|"[frei #lt;= maxFrei]"| MB{ }
    NEU --> MB
    MB --> IINC(i++)
    IINC --> MI
    OUT --> E((( )))

    classDef start fill:#1d1a2e,stroke:#1d1a2e
    classDef ende fill:#1d1a2e,stroke:#ffffff,stroke-width:3px
    class S start
    class E ende
```

---

## Teil B – Aufbau der App

### B1 Komponenten

```mermaid
flowchart LR
    subgraph Browser
        UI["index.html + style.css"]
        JS["app.js<br/>Anzeige, Klicks, Code-Röntgen"]
    end
    subgraph Flask["Flask-Server (app.py)"]
        API["API-Routen<br/>/api/session, /api/answer, …"]
    end
    subgraph Python["Python-Module"]
        EX["exercises.py<br/>Übungen, Prüfung, Trace"]
        UML["uml.py<br/>Aktivitätsdiagramme"]
        PL["plans.py<br/>Text → Plan → Code"]
        DB["db.py<br/>XP, Streak, Wiederholung"]
    end
    SQL[("dojo.db<br/>SQLite")]

    UI --- JS
    JS -- "fetch (JSON)" --> API
    API --> EX
    API --> PL
    API --> DB
    EX --> UML
    DB --> SQL
```

### B2 Ablauf einer Übung (Sequenzdiagramm)

```mermaid
sequenceDiagram
    actor P as Pascal
    participant B as Browser (app.js)
    participant F as Flask (app.py)
    participant E as exercises.py
    participant D as db.py / SQLite

    P->>B: tippt "Tagestraining"
    B->>F: GET /api/session
    F->>D: due_reviews()
    D-->>F: fällige Wiederholungen
    F->>E: generate(template, seed, level) × 10
    E-->>F: Übungen
    F-->>B: Übungen OHNE Lösung
    B-->>P: zeigt Code + Gitter

    P->>B: tippt Antwort
    B->>F: POST /api/answer {template, seed, level, answer}
    F->>E: generate(...) erneut
    F->>E: check(übung, antwort)
    E-->>F: richtig / falsch
    F->>D: record(...)
    D-->>F: neue XP, Level, Streak
    F-->>B: Lösung + Trace + Stats
    B-->>P: Feedback + Code-Röntgen
```

### B3 Bildschirme der App (Zustandsdiagramm)

```mermaid
stateDiagram-v2
    [*] --> Start
    Start --> Uebung: Tagestraining / Gezielt üben
    Start --> Plan: Text → Plan → Code
    Start --> Spickzettel: Muster-Spickzettel
    Start --> Statistik

    state Uebung {
        [*] --> Aufgabe
        Aufgabe --> Feedback: Antwort prüfen
        Feedback --> CodeRoentgen: Schritte abspielen
        CodeRoentgen --> Feedback
        Feedback --> Aufgabe: Weiter (noch Aufgaben)
        Feedback --> [*]: Weiter (10 von 10)
    }
    Uebung --> SessionEnde
    SessionEnde --> Uebung: Nochmal
    SessionEnde --> Start: Zur Übersicht

    Spickzettel --> Demo: Animation ansehen
    Demo --> Spickzettel: Zurück
    Plan --> Start: Fertig
    Statistik --> Start
```

### B4 Wiederholung einer Aufgabe (Spaced Repetition)

```mermaid
stateDiagram-v2
    [*] --> Neu
    Neu --> Gelernt: richtig
    Neu --> Stufe0: falsch
    Stufe0 --> Stufe1: richtig (nach 1 Tag)
    Stufe1 --> Stufe2: richtig (nach 3 Tagen)
    Stufe2 --> Gelernt: richtig (nach 7 Tagen)
    Stufe1 --> Stufe0: falsch
    Stufe2 --> Stufe0: falsch
    Stufe0 --> Stufe0: falsch
    Gelernt --> [*]

    note right of Stufe0: kommt morgen wieder
    note right of Stufe1: kommt in 3 Tagen wieder
    note right of Stufe2: kommt in 7 Tagen wieder
```

### B5 Datenbank (ER-Diagramm)

```mermaid
erDiagram
    ATTEMPTS {
        int id PK
        text ts "Zeitpunkt"
        text day "Datum"
        text template "Übungstyp"
        int seed "Zufallswert"
        int level
        text category "Thema"
        int correct "1 = richtig"
        int points "XP"
    }
    REVIEWS {
        text template PK
        int seed PK
        int level
        text category
        int stage "0, 1 oder 2"
        text due "wieder dran ab"
    }
    REVIEWS ||--o{ ATTEMPTS : "gleiche template + seed"
```

### B6 Module und wichtige Funktionen (Klassendiagramm)

Python-Module sind keine Klassen – das Diagramm zeigt sie trotzdem so, um die Funktionen zu ordnen.

```mermaid
classDiagram
    class app {
        +api_session()
        +api_answer()
        +api_demo(template)
        +api_plan_session()
        +api_plan_answer()
        +api_stats()
    }
    class exercises {
        +TEMPLATES
        +CATEGORIES
        +generate(template, seed, level) dict
        +public(ex) dict
        +check(ex, answer) bool
        +pick_template(rng, level, category) str
        +step(line, note, ...) dict
    }
    class uml {
        +SHAPES
        +t_uml(rng, level) dict
        +shape_count(g, r)
        +shape_first(g, r)
        +shape_ifelse(g, r)
    }
    class plans {
        +TASKS
        +public(task) dict
        +evaluate(task, answers) list
    }
    class db {
        +init()
        +record(template, seed, level, category, correct, points)
        +due_reviews(category, plan, limit) list
        +stats() dict
        +level_for(xp) int
    }
    app --> exercises
    app --> plans
    app --> db
    exercises --> uml
```
