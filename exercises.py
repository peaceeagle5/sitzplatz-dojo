"""
Sitzplatz-Dojo – Übungsgenerator
================================

Konvention in ALLEN Übungen (wie im Unterricht):
    seats[i][j] == true   -> Platz ist BELEGT
    seats[i][j] == false  -> Platz ist FREI
    i = Zeile  (Reihe, von oben gezählt, beginnt bei 0)
    j = Spalte (Platz in der Reihe, von links gezählt, beginnt bei 0)

Jede Übung wird aus (template, seed, level) deterministisch erzeugt.
Darum kann eine falsch beantwortete Übung später exakt wiederholt werden.

Jede Übung enthält einen "trace": eine Liste von Schritten, die zeigt,
was der Code Zeile für Zeile tut (welche Zeile läuft, welche Variablen
welchen Wert haben, welcher Platz gerade angeschaut wird).
Das Frontend spielt diesen Trace wie einen Debugger ab ("Code-Röntgen").

Neue Übung hinzufügen:
    1. Funktion t_meine_uebung(rng, level) schreiben, die ein dict zurückgibt
    2. In TEMPLATES unten eintragen
"""
import random

# Gittergröße pro Level (Zeilen, Spalten)
SIZES = {1: (4, 5), 2: (5, 6), 3: (6, 7), 4: (7, 8), 5: (8, 10), 6: (10, 10), 7: (12, 12)}


def grid_size(level, cap=None):
    rows, cols = SIZES[min(max(level, 1), 7)]
    if cap:
        rows, cols = min(rows, cap[0]), min(cols, cap[1])
    return rows, cols


def make_grid(rng, rows, cols, p_taken):
    """Erzeugt ein boolean[][]: True = belegt, False = frei."""
    return [[rng.random() < p_taken for _ in range(cols)] for _ in range(rows)]


def jb(value):
    """Java-Schreibweise eines boolean-Werts mit Erklärung."""
    return "true (belegt)" if value else "false (frei)"


def step(line, note, cell=None, cell2=None, row=None, col=None, mark=False, vars=None, node=None):
    """Ein Schritt im Trace.
    line  = welche Codezeile gerade läuft (Index ab 0)
    cell  = welcher Platz gerade angeschaut wird [i, j]
    row/col = ganze Zeile/Spalte hervorheben
    mark  = dieser Platz ist ein "Treffer" (gezählt, markiert, gefunden)
    """
    return {"line": line, "note": note, "cell": cell, "cell2": cell2, "row": row,
            "col": col, "mark": mark, "vars": vars or {}, "node": node}


# ---------------------------------------------------------------------------
# 1) INDIZES – Wo ist seats[i][j]?
# ---------------------------------------------------------------------------

def t_idx_tap(rng, level):
    rows, cols = grid_size(level, (8, 10))
    g = make_grid(rng, rows, cols, 0.45)
    kinds = ["plain", "plain", "plain"]
    if level >= 2:
        kinds += ["last_row", "last_col", "offset"]
    kind = rng.choice(kinds)
    pre_java, pre_pseudo, i0, j0 = [], [], None, None

    if kind == "plain":
        r, c = rng.randrange(rows), rng.randrange(cols)
        expr, pexpr = f"seats[{r}][{c}]", f"plaetze[{r}][{c}]"
        why_r, why_c = f"[{r}] → Zeile {r}", f"[{c}] → Spalte {c}"
    elif kind == "last_row":
        r, c = rows - 1, rng.randrange(cols)
        expr, pexpr = f"seats[seats.length - 1][{c}]", f"plaetze[zeilen - 1][{c}]"
        why_r = f"seats.length = {rows} (Anzahl Zeilen) → {rows} - 1 = Zeile {r}"
        why_c = f"[{c}] → Spalte {c}"
    elif kind == "last_col":
        r, c = rng.randrange(rows), cols - 1
        expr, pexpr = f"seats[{r}][seats[{r}].length - 1]", f"plaetze[{r}][spalten - 1]"
        why_r = f"[{r}] → Zeile {r}"
        why_c = f"seats[{r}].length = {cols} (Plätze pro Reihe) → {cols} - 1 = Spalte {c}"
    else:  # offset: mit Variablen rechnen
        i0, j0 = rng.randrange(rows - 1), rng.randrange(1, cols)
        r, c = i0 + 1, j0 - 1
        pre_java = [f"int i = {i0};", f"int j = {j0};"]
        pre_pseudo = [f"i ← {i0}", f"j ← {j0}"]
        expr, pexpr = "seats[i + 1][j - 1]", "plaetze[i + 1][j - 1]"
        why_r = f"i + 1 = {i0} + 1 = Zeile {r}"
        why_c = f"j - 1 = {j0} - 1 = Spalte {c}"

    L = len(pre_java)
    java = pre_java + [f"boolean platz = {expr};", "System.out.println(platz);"]
    pseudo = pre_pseudo + [f"platz ← {pexpr}", "AUSGABE platz"]
    trace = []
    if L:
        trace.append(step(0, f"i bekommt den Wert {i0}.", vars={"i": i0}))
        trace.append(step(1, f"j bekommt den Wert {j0}.", vars={"i": i0, "j": j0}))
    trace.append(step(L, f"Erste Klammer: {why_r}. Zeilen zählt man von oben, ab 0.",
                      row=r, vars={"Zeile": r}))
    trace.append(step(L, f"Zweite Klammer: {why_c}. Spalten zählt man von links, ab 0.",
                      cell=[r, c], row=r, col=c, mark=True,
                      vars={"Zeile": r, "Spalte": c, "Wert": jb(g[r][c])}))
    trace.append(step(L + 1, f"Ausgabe: {str(g[r][c]).lower()}", cell=[r, c], mark=True,
                      vars={"platz": jb(g[r][c])}))
    return {
        "mode": "grid", "answer_type": "cell", "title": "Index-Treffer",
        "prompt": "Auf welchen Platz zeigt der Ausdruck im Code? Tippe ihn an.",
        "grid": g, "code": {"java": java, "pseudo": pseudo},
        "solution": [r, c],
        "explanation": f"{expr} → Zeile {r}, Spalte {c}. Merksatz: erste Klammer = runter (Zeile i), "
                       f"zweite Klammer = rüber (Spalte j). Gezählt wird immer ab 0.",
        "trace": trace,
    }


def t_idx_name(rng, level):
    rows, cols = grid_size(level, (8, 10))
    g = make_grid(rng, rows, cols, 0.45)
    r, c = rng.randrange(rows), rng.randrange(cols)
    right = f"seats[{r}][{c}]"
    candidates = [f"seats[{c}][{r}]", f"seats[{r + 1}][{c + 1}]", f"seats[{r}][{c + 1}]",
                  f"seats[{r + 1}][{c}]", f"seats[{r - 1}][{c}]", f"seats[{r}][{c - 1}]"]
    wrong = []
    for x in candidates:
        if x != right and x not in wrong and "-1" not in x:
            wrong.append(x)
    choices = wrong[:3] + [right]
    rng.shuffle(choices)
    trace = [
        step(0, f"Zeile suchen: Der Platz liegt in Zeile {r} (von oben ab 0 gezählt) → erste Klammer [{r}].",
             row=r, vars={"i": r}),
        step(0, f"Spalte suchen: Er liegt in Spalte {c} (von links ab 0) → zweite Klammer [{c}].",
             cell=[r, c], row=r, col=c, mark=True, vars={"i": r, "j": c, "Ausdruck": right}),
    ]
    return {
        "mode": "grid", "answer_type": "choice", "title": "Wie heißt der Platz?",
        "prompt": "Welcher Ausdruck zeigt auf den leuchtenden Platz?",
        "grid": g, "highlight": [[r, c]], "choices": choices,
        "solution": choices.index(right),
        "explanation": f"Richtig ist {right}: zuerst die Zeile ({r}), dann die Spalte ({c}). "
                       f"Häufigster Fehler: die beiden vertauschen.",
        "trace": trace,
    }


# ---------------------------------------------------------------------------
# 2) FRÜH STOPPEN – den ersten freien Platz finden
# ---------------------------------------------------------------------------

def _first_free_once(rng, level):
    """Erster Treffer mit früh stoppen – mit Varianten, damit man den CODE lesen muss:
      - gesucht:      erster freier ODER erster belegter Platz
      - Laufrichtung: i vorwärts/rückwärts, j vorwärts/rückwärts, oder Spalte für Spalte
    Die Kombination "erster freier, normal von vorne links" kommt bewusst nicht vor,
    weil man die nur durch Hinschauen lösen könnte.
    """
    rows, cols = grid_size(level, (10, 12))
    combos = [(t, o) for t in (False, True) for o in ("fwd", "jback")]
    if level >= 2:
        combos += [(t, "iback") for t in (False, True)]
    if level >= 3:
        combos += [(t, "colmajor") for t in (False, True)]
    combos = [c for c in combos if c != (False, "fwd")]
    target, orient = rng.choice(combos)

    if orient == "colmajor":
        order = [(i, j) for j in range(cols) for i in range(rows)]
    else:
        i_seq = range(rows - 1, -1, -1) if orient == "iback" else range(rows)
        j_seq = list(range(cols - 1, -1, -1)) if orient == "jback" else list(range(cols))
        order = [(i, j) for i in i_seq for j in j_seq]
    k = rng.randrange(max(2, len(order) // 6), len(order) * 3 // 5)
    g = make_grid(rng, rows, cols, 0.5)
    for idx in range(k):
        i, j = order[idx]
        g[i][j] = not target
    fi, fj = order[k]
    g[fi][fj] = target

    word = "Belegten" if target else "Freien"
    cond, pcond = ("seats[i][j]", "plaetze[i][j] IST belegt") if target else ("!seats[i][j]", "plaetze[i][j] IST frei")
    loops = {
        "fwd": (["    for (int i = 0; i < seats.length; i++) {",
                 "        for (int j = 0; j < seats[i].length; j++) {"],
                ["  FÜR i VON 0 BIS zeilen-1", "    FÜR j VON 0 BIS spalten-1"]),
        "jback": (["    for (int i = 0; i < seats.length; i++) {",
                   "        for (int j = seats[i].length - 1; j >= 0; j--) {  // von RECHTS"],
                  ["  FÜR i VON 0 BIS zeilen-1", "    FÜR j VON spalten-1 RÜCKWÄRTS BIS 0"]),
        "iback": (["    for (int i = seats.length - 1; i >= 0; i--) {  // von HINTEN",
                   "        for (int j = 0; j < seats[i].length; j++) {"],
                  ["  FÜR i VON zeilen-1 RÜCKWÄRTS BIS 0", "    FÜR j VON 0 BIS spalten-1"]),
        "colmajor": (["    for (int j = 0; j < seats[0].length; j++) {  // Spalten außen!",
                      "        for (int i = 0; i < seats.length; i++) {"],
                     ["  FÜR j VON 0 BIS spalten-1   // Spalten außen!", "    FÜR i VON 0 BIS zeilen-1"]),
    }
    jl, pl = loops[orient]
    java = ([f"int[] findeErsten{word}(boolean[][] seats) {{"] + jl
            + [f"            if ({cond}) {{",
               "                return new int[]{i, j};  // sofort raus!",
               "            }", "        }", "    }",
               "    return null;  // nichts gefunden", "}"])
    pseudo = ([f"FUNKTION findeErsten{word}(plaetze)"] + pl
              + [f"      WENN {pcond} DANN",
                 "        GIB (i, j) ZURÜCK   // sofort raus!",
                 "      ENDE WENN", "    ENDE FÜR", "  ENDE FÜR",
                 "  GIB 'nichts gefunden' ZURÜCK", "ENDE FUNKTION"])
    trace = [step(1, f"Start bei [{order[0][0]}][{order[0][1]}] – so wie die Schleifen es vorgeben.",
                  cell=list(order[0]), vars={"i": order[0][0], "j": order[0][1]})]
    for idx in range(k + 1):
        i, j = order[idx]
        v = {"i": i, "j": j, "seats[i][j]": jb(g[i][j]), "Bedingung": "true" if idx == k else "false",
             "Prüfungen": idx + 1}
        if idx < k:
            trace.append(step(3, f"Bedingung {cond} ist false → weiter.", cell=[i, j], vars=v))
        else:
            trace.append(step(3, f"Treffer! {cond} ist true.", cell=[i, j], vars=v))
            trace.append(step(4, f"return beendet BEIDE Schleifen sofort. Nur {k + 1} von {len(order)} "
                                 f"Plätzen geprüft.", cell=[i, j], mark=True, vars=v))
    ways = {"fwd": "Reihe für Reihe von vorne, jeweils von links nach rechts",
            "jback": "Reihe für Reihe von vorne, aber jeweils von RECHTS nach links",
            "iback": "von der LETZTEN Reihe nach vorne, jeweils von links nach rechts",
            "colmajor": "Spalte für Spalte, jeweils von oben nach unten"}
    return {"orient": orient, "way": ways[orient], "what": "belegten" if target else "freien",
            "grid": g, "found": [fi, fj], "checks": k + 1, "total": len(order),
            "java": java, "pseudo": pseudo, "trace": trace}


def _first_free(rng, level):
    """Neu würfeln, bis die Lösung NICHT einfach der erste freie Platz oben links ist."""
    for _ in range(40):
        d = _first_free_once(rng, level)
        g = d["grid"]
        naive = next(([i, j] for i in range(len(g)) for j in range(len(g[0])) if not g[i][j]), None)
        if d["found"] != naive:
            return d
    return d


def _first_free_expl(d):
    return (f"Die Schleife läuft {d['way']} und sucht den ersten {d['what']} Platz: "
            f"[{d['found'][0]}][{d['found'][1]}] – nach {d['checks']} statt {d['total']} Prüfungen. "
            f"Lies immer zuerst: Wo startet i, wo startet j, in welche Richtung zählen sie, "
            f"und was prüft das if?")


def t_first_free(rng, level):
    d = _first_free(rng, level)
    return {
        "mode": "grid", "answer_type": "cell", "title": "Wo stoppt die Schleife?",
        "prompt": "Lies die Schleifen und das if genau: Welchen Platz gibt die Methode zurück? Tippe ihn an.",
        "grid": d["grid"], "code": {"java": d["java"], "pseudo": d["pseudo"]},
        "solution": d["found"], "explanation": _first_free_expl(d), "trace": d["trace"],
    }


def t_steps_count(rng, level):
    d = _first_free(rng, level)
    return {
        "mode": "grid", "answer_type": "number", "title": "Wie viele Schritte?",
        "prompt": "Wie oft wird die if-Prüfung (Zeile 4) ausgeführt, bis die Methode zurückkehrt? Achte auf Start und Richtung der Schleifen.",
        "grid": d["grid"], "code": {"java": d["java"], "pseudo": d["pseudo"]},
        "solution": d["checks"], "explanation": _first_free_expl(d), "trace": d["trace"],
    }


# ---------------------------------------------------------------------------
# 3) ZÄHLEN – Was gibt der Code aus?
# ---------------------------------------------------------------------------

def t_count_free(rng, level):
    rows, cols = grid_size(level, (8, 10))
    g = make_grid(rng, rows, cols, 0.5)
    kinds = ["row"] + (["col"] if level >= 2 else []) + (["window"] if level >= 3 else [])
    kind = rng.choice(kinds)
    n = 0
    trace = [step(0, "Der Zähler startet bei 0 – VOR der Schleife.", vars={"zaehler": 0})]

    if kind in ("row", "col"):
        if kind == "row":
            r = rng.randrange(rows)
            java = ["int zaehler = 0;",
                    f"for (int j = 0; j < seats[{r}].length; j++) {{",
                    f"    if (!seats[{r}][j]) {{",
                    "        zaehler++;", "    }", "}", "System.out.println(zaehler);"]
            pseudo = ["zaehler ← 0", "FÜR j VON 0 BIS spalten-1",
                      f"  WENN plaetze[{r}][j] IST frei DANN",
                      "    zaehler ← zaehler + 1", "  ENDE WENN", "ENDE FÜR", "AUSGABE zaehler"]
            cells, hl_row, hl_col, what = [(r, j) for j in range(cols)], r, None, f"in Zeile {r}"
        else:
            c = rng.randrange(cols)
            java = ["int zaehler = 0;",
                    "for (int i = 0; i < seats.length; i++) {",
                    f"    if (!seats[i][{c}]) {{",
                    "        zaehler++;", "    }", "}", "System.out.println(zaehler);"]
            pseudo = ["zaehler ← 0", "FÜR i VON 0 BIS zeilen-1",
                      f"  WENN plaetze[i][{c}] IST frei DANN",
                      "    zaehler ← zaehler + 1", "  ENDE WENN", "ENDE FÜR", "AUSGABE zaehler"]
            cells, hl_row, hl_col, what = [(i, c) for i in range(rows)], None, c, f"in Spalte {c}"
        for (i, j) in cells:
            free = not g[i][j]
            v = {"i": i, "j": j, "seats[i][j]": jb(g[i][j]), "zaehler": n}
            trace.append(step(2, "Frei → zählen!" if free else "Belegt → nicht zählen.",
                              cell=[i, j], row=hl_row, col=hl_col, vars=v))
            if free:
                n += 1
                trace.append(step(3, f"zaehler++ → jetzt {n}", cell=[i, j], row=hl_row, col=hl_col,
                                  mark=True, vars={**v, "zaehler": n}))
    else:  # Fensterplätze: erste und letzte Spalte
        last = cols - 1
        java = ["int zaehler = 0;",
                "int letzte = seats[0].length - 1;",
                "for (int i = 0; i < seats.length; i++) {",
                "    if (!seats[i][0]) zaehler++;",
                "    if (!seats[i][letzte]) zaehler++;",
                "}", "System.out.println(zaehler);"]
        pseudo = ["zaehler ← 0", "letzte ← spalten - 1", "FÜR i VON 0 BIS zeilen-1",
                  "  WENN plaetze[i][0] IST frei DANN zaehler ← zaehler + 1",
                  "  WENN plaetze[i][letzte] IST frei DANN zaehler ← zaehler + 1",
                  "ENDE FÜR", "AUSGABE zaehler"]
        what = "am Fenster (erste und letzte Spalte)"
        trace.append(step(1, f"letzte = {cols} - 1 = {last}", vars={"zaehler": 0, "letzte": last}))
        for i in range(rows):
            for line, j in ((3, 0), (4, last)):
                free = not g[i][j]
                if free:
                    n += 1
                trace.append(step(line, f"Platz [{i}][{j}] frei → zaehler = {n}" if free
                                  else f"Platz [{i}][{j}] belegt → nichts tun",
                                  cell=[i, j], row=i, mark=free,
                                  vars={"i": i, "letzte": last, "seats[i][..]": jb(g[i][j]), "zaehler": n}))
    trace.append(step(6, f"Nach der Schleife: Ausgabe {n}", vars={"zaehler": n}))
    return {
        "mode": "grid", "answer_type": "number", "title": "Was gibt der Code aus?",
        "prompt": "Lies den Code und das Sitz-Array. Welche Zahl wird ausgegeben?",
        "grid": g, "code": {"java": java, "pseudo": pseudo}, "solution": n,
        "explanation": f"Es gibt {n} freie Plätze {what}. Muster ZÄHLEN: Zähler vor der Schleife auf 0, "
                       f"in der Schleife bei passender Bedingung +1, nach der Schleife ausgeben.",
        "trace": trace,
    }


def t_best_row(rng, level):
    rows, cols = grid_size(level, (6, 8))
    for _ in range(50):
        g = make_grid(rng, rows, cols, 0.55)
        counts = [sum(1 for x in row if not x) for row in g]
        if counts.count(max(counts)) == 1:
            break
    else:
        g[0] = [False] * cols
        counts = [sum(1 for x in row if not x) for row in g]
    java = ["int besteReihe = -1;",
            "int maxFrei = -1;",
            "for (int i = 0; i < seats.length; i++) {",
            "    int frei = 0;",
            "    for (int j = 0; j < seats[i].length; j++) {",
            "        if (!seats[i][j]) frei++;",
            "    }",
            "    if (frei > maxFrei) {",
            "        maxFrei = frei;",
            "        besteReihe = i;",
            "    }",
            "}",
            "System.out.println(besteReihe);"]
    pseudo = ["besteReihe ← -1",
              "maxFrei ← -1",
              "FÜR i VON 0 BIS zeilen-1",
              "  frei ← 0",
              "  FÜR j VON 0 BIS spalten-1",
              "    WENN plaetze[i][j] IST frei DANN frei ← frei + 1",
              "  ENDE FÜR",
              "  WENN frei > maxFrei DANN",
              "    maxFrei ← frei",
              "    besteReihe ← i",
              "  ENDE WENN",
              "ENDE FÜR",
              "AUSGABE besteReihe"]
    best, mx = -1, -1
    trace = [step(1, "Startwerte: noch keine beste Reihe.", vars={"besteReihe": -1, "maxFrei": -1})]
    for i in range(rows):
        f = 0
        trace.append(step(3, f"Neue Reihe {i}: Zähler frei wieder auf 0.", row=i,
                          vars={"i": i, "frei": 0, "maxFrei": mx, "besteReihe": best}))
        for j in range(cols):
            if not g[i][j]:
                f += 1
            trace.append(step(5, "frei → frei++" if not g[i][j] else "belegt", cell=[i, j], row=i,
                              mark=not g[i][j],
                              vars={"i": i, "j": j, "frei": f, "maxFrei": mx, "besteReihe": best}))
        better = f > mx
        trace.append(step(7, f"Vergleich: {f} > {mx}? → {'ja' if better else 'nein'}", row=i,
                          vars={"i": i, "frei": f, "maxFrei": mx, "besteReihe": best}))
        if better:
            mx, best = f, i
            trace.append(step(9, f"Neue Bestmarke: Reihe {i} mit {f} freien Plätzen.", row=i,
                              vars={"i": i, "frei": f, "maxFrei": mx, "besteReihe": best}))
    trace.append(step(12, f"Ausgabe: {best}", row=best, vars={"maxFrei": mx, "besteReihe": best}))
    return {
        "mode": "grid", "answer_type": "row", "title": "Die beste Reihe",
        "prompt": "Welche Zeile gibt der Code aus? Tippe irgendeinen Platz in dieser Zeile an.",
        "grid": g, "code": {"java": java, "pseudo": pseudo}, "solution": best,
        "explanation": f"Zeile {best} hat mit {mx} die meisten freien Plätze. Muster MAXIMUM: pro Reihe zählen, "
                       f"dann mit der bisherigen Bestmarke vergleichen und sie bei Bedarf ersetzen.",
        "trace": trace,
    }


# ---------------------------------------------------------------------------
# 4) CODE LESEN – Welche Plätze markiert der Code?
# ---------------------------------------------------------------------------

def t_trace_cells(rng, level):
    rows, cols = grid_size(level, (6, 8))
    kr, kc = rng.randrange(rows), rng.randrange(cols)
    conds = [
        (1, f"i == {kr}", f"i = {kr}", lambda g, i, j: i == kr),
        (1, f"j == {kc}", f"j = {kc}", lambda g, i, j: j == kc),
        (2, "i == j", "i = j", lambda g, i, j: i == j),
        (2, f"!seats[i][j] && i == {kr}", f"plaetze[i][j] IST frei UND i = {kr}",
         lambda g, i, j: not g[i][j] and i == kr),
        (2, f"seats[i][j] && j == {kc}", f"plaetze[i][j] IST belegt UND j = {kc}",
         lambda g, i, j: g[i][j] and j == kc),
        (3, "(i + j) % 2 == 0 && !seats[i][j]", "(i + j) MOD 2 = 0 UND plaetze[i][j] IST frei",
         lambda g, i, j: (i + j) % 2 == 0 and not g[i][j]),
        (3, "i == 0 || i == seats.length - 1", "i = 0 ODER i = zeilen - 1",
         lambda g, i, j: i == 0 or i == len(g) - 1),
        (3, "j > 0 && !seats[i][j] && !seats[i][j - 1]",
         "j > 0 UND plaetze[i][j] frei UND plaetze[i][j-1] frei",
         lambda g, i, j: j > 0 and not g[i][j] and not g[i][j - 1]),
        (4, "i + j == seats.length - 1", "i + j = zeilen - 1",
         lambda g, i, j: i + j == len(g) - 1),
        (4, "!seats[i][j] && (j == 0 || j == seats[i].length - 1)",
         "plaetze[i][j] frei UND (j = 0 ODER j = spalten - 1)",
         lambda g, i, j: not g[i][j] and (j == 0 or j == len(g[i]) - 1)),
    ]
    pool = [c for c in conds if c[0] <= level]
    _, jcond, pcond, fn = rng.choice(pool)
    for _ in range(20):  # Gitter suchen, in dem mindestens ein Platz markiert wird
        g = make_grid(rng, rows, cols, 0.5)
        if any(fn(g, i, j) for i in range(rows) for j in range(cols)):
            break
    java = ["for (int i = 0; i < seats.length; i++) {",
            "    for (int j = 0; j < seats[i].length; j++) {",
            f"        if ({jcond}) {{",
            "            markiere(i, j);",
            "        }", "    }", "}"]
    pseudo = ["FÜR i VON 0 BIS zeilen-1",
              "  FÜR j VON 0 BIS spalten-1",
              f"    WENN {pcond} DANN",
              "      markiere(i, j)",
              "    ENDE WENN", "  ENDE FÜR", "ENDE FÜR"]
    trace, sol = [], []
    for i in range(rows):
        for j in range(cols):
            ok = fn(g, i, j)
            v = {"i": i, "j": j, "seats[i][j]": jb(g[i][j]), "Bedingung": "true" if ok else "false",
                 "markiert": len(sol)}
            trace.append(step(2, "Bedingung true → markieren!" if ok else "Bedingung false → nichts tun.",
                              cell=[i, j], vars=v))
            if ok:
                sol.append([i, j])
                trace.append(step(3, f"markiere({i}, {j})", cell=[i, j], mark=True,
                                  vars={**v, "markiert": len(sol)}))
    return {
        "mode": "grid", "answer_type": "cells", "title": "Code lesen",
        "prompt": "Welche Plätze markiert dieser Code? Tippe alle an und drücke dann „Prüfen“.",
        "grid": g, "code": {"java": java, "pseudo": pseudo}, "solution": sol,
        "explanation": f"Die Bedingung {jcond} trifft auf {len(sol)} Plätze zu. Tipp: Setze für einen Platz "
                       f"die Werte von i und j in die Bedingung ein – genau das macht der Computer bei jedem Platz.",
        "trace": trace,
    }


# ---------------------------------------------------------------------------
# 5) NACHBARN – zwei freie Plätze nebeneinander
# ---------------------------------------------------------------------------

def t_neighbors(rng, level):
    """Nachbar-Suche mit wechselnden Varianten, damit man den CODE lesen muss
    und nicht einfach das erste freie Paar im Gitter antippen kann:
      - Richtung:   rechts daneben (j + 1) oder dahinter (i + 1)
      - Gesucht:    frei+frei, belegt+belegt oder frei+belegt
      - Reihenfolge: von vorne (i = 0 …) oder von hinten (i = letzte …)
    """
    rows, cols = grid_size(level, (8, 10))
    for _ in range(80):
        direction = rng.choice(["right", "below"])
        want = rng.choice([(False, False), (True, True), (False, True)])
        backwards = rng.random() < 0.4
        g = make_grid(rng, rows, cols, 0.55)
        di, dj = (0, 1) if direction == "right" else (1, 0)
        last_i, last_j = rows - 1 - di, cols - 1 - dj
        i_order = list(range(last_i, -1, -1)) if backwards else list(range(last_i + 1))
        order = [(i, j) for i in i_order for j in range(last_j + 1)]
        hit = lambda i, j: g[i][j] == want[0] and g[i + di][j + dj] == want[1]
        sol = next(((i, j) for (i, j) in order if hit(i, j)), None)
        naive = next(((i, j) for i in range(rows) for j in range(cols - 1)
                      if not g[i][j] and not g[i][j + 1]), None)
        if sol and sol != naive and sol != order[0]:
            break
    fi, fj = sol

    nb = "seats[i][j + 1]" if direction == "right" else "seats[i + 1][j]"
    pnb = "plaetze[i][j+1]" if direction == "right" else "plaetze[i+1][j]"
    cond = " && ".join(("" if w else "!") + x for w, x in zip(want, ["seats[i][j]", nb]))
    pcond = " UND ".join(f"{x} {'belegt' if w else 'frei'}" for w, x in zip(want, ["plaetze[i][j]", pnb]))
    if direction == "right":
        i_lim_j, i_lim_p = "seats.length", "zeilen"
        j_line = "    for (int j = 0; j < seats[i].length - 1; j++) {  // -1 wegen j + 1"
        pj_line = "  FÜR j VON 0 BIS spalten-2   // wegen j+1"
    else:
        i_lim_j, i_lim_p = "seats.length - 1", "zeilen - 1"
        j_line = "    for (int j = 0; j < seats[i].length; j++) {"
        pj_line = "  FÜR j VON 0 BIS spalten-1"
    if backwards:
        top = "seats.length - 2" if direction == "below" else "seats.length - 1"
        i_line = f"for (int i = {top}; i >= 0; i--) {{  // von HINTEN!"
        pi_line = f"FÜR i VON {'zeilen-2' if direction == 'below' else 'zeilen-1'} RÜCKWÄRTS BIS 0"
    else:
        i_line = f"for (int i = 0; i < {i_lim_j}; i++) {{"
        pi_line = f"FÜR i VON 0 BIS {i_lim_p}-1"
    java = [i_line, j_line, f"        if ({cond}) {{", "            return new int[]{i, j};",
            "        }", "    }", "}", "return null;"]
    pseudo = [pi_line, pj_line, f"    WENN {pcond} DANN", "      GIB (i, j) ZURÜCK",
              "    ENDE WENN", "  ENDE FÜR", "ENDE FÜR", "GIB 'nichts' ZURÜCK"]

    trace = [step(0, "Startpunkt: i beginnt bei " + str(order[0][0]) +
                  (" und läuft RÜCKWÄRTS." if backwards else " und läuft vorwärts."), row=order[0][0],
                  vars={"i": order[0][0]})]
    nb_name = "seats[i][j+1]" if direction == "right" else "seats[i+1][j]"
    for count, (i, j) in enumerate(order, 1):
        v = {"i": i, "j": j, "seats[i][j]": jb(g[i][j]), nb_name: jb(g[i + di][j + dj]), "Prüfungen": count}
        if (i, j) == (fi, fj):
            trace.append(step(2, "Beide passen zur Bedingung!", cell=[i, j], cell2=[i + di, j + dj], vars=v))
            trace.append(step(3, f"return [{i}, {j}] → fertig.", cell=[i, j], cell2=[i + di, j + dj],
                              mark=True, vars=v))
            break
        trace.append(step(2, "Passt nicht → weiter.", cell=[i, j], cell2=[i + di, j + dj], vars=v))

    where = "rechts daneben" if direction == "right" else "direkt dahinter (nächste Zeile)"
    what = {(False, False): "beide frei", (True, True): "beide belegt", (False, True): "erster frei, zweiter belegt"}[want]
    return {
        "mode": "grid", "answer_type": "cell", "title": "Nachbarn",
        "prompt": "Lies den Code genau: Welchen Platz [i][j] gibt return zurück? Tippe ihn an.",
        "grid": g, "code": {"java": java, "pseudo": pseudo}, "solution": [fi, fj],
        "explanation": f"Der Code vergleicht jeden Platz mit dem Nachbarn {where}, sucht „{what}“ und läuft "
                       f"{'von hinten nach vorne' if backwards else 'von vorne nach hinten'}. Der erste Treffer ist "
                       f"[{fi}][{fj}]. Merke: Die Grenze ist länge - 1, weil der Code immer einen Platz weiter schaut.",
        "trace": trace,
    }


# ---------------------------------------------------------------------------
# Verwaltung
# ---------------------------------------------------------------------------

# name: (funktion, kategorie, ab_level, gewicht)
TEMPLATES = {
    "idx_tap": (t_idx_tap, "Indizes", 1, 3),
    "idx_name": (t_idx_name, "Indizes", 1, 2),
    "first_free": (t_first_free, "Früh stoppen", 1, 3),
    "steps_count": (t_steps_count, "Früh stoppen", 1, 2),
    "trace_cells": (t_trace_cells, "Code lesen", 1, 3),
    "count_free": (t_count_free, "Zählen", 1, 2),
    "best_row": (t_best_row, "Zählen", 2, 1),
    "neighbors": (t_neighbors, "Nachbarn", 2, 2),
}
CATEGORIES = ["Indizes", "Früh stoppen", "Code lesen", "Zählen", "Nachbarn", "UML"]

SECRET_KEYS = ("solution", "explanation", "trace")


def generate(template, seed, level):
    fn, category, _, _ = TEMPLATES[template]
    rng = random.Random(f"{template}:{seed}:{level}")
    ex = fn(rng, level)
    ex.update(template=template, seed=seed, level=level, category=category)
    ex.setdefault("highlight", [])
    ex.setdefault("code", None)
    ex.setdefault("choices", None)
    return ex


def public(ex):
    """Version ohne Lösung – die bekommt der Browser vor dem Antworten."""
    return {k: v for k, v in ex.items() if k not in SECRET_KEYS}


def pick_template(rng, level, category=None):
    pool = [(n, t) for n, t in TEMPLATES.items() if category in (None, t[1])]
    allowed = [(n, t) for n, t in pool if t[2] <= level] or pool
    return rng.choices([n for n, _ in allowed], weights=[t[3] for _, t in allowed])[0]


def check(ex, answer):
    t, sol = ex["answer_type"], ex["solution"]
    try:
        if t == "cell":
            return [int(answer[0]), int(answer[1])] == sol
        if t == "slots":
            tiles = ex["tiles"]
            return all(tiles[int(answer[k])] == v for k, v in sol.items())
        if t == "cells":
            return {(int(a[0]), int(a[1])) for a in answer} == {tuple(s) for s in sol}
        return int(answer) == sol  # number, choice, row
    except (TypeError, ValueError, IndexError, KeyError, AttributeError):
        return False


# UML-Übungen liegen in uml.py (braucht die Hilfsfunktionen oben)
import uml  # noqa: E402
TEMPLATES["uml"] = (uml.t_uml, "UML", 1, 2)
