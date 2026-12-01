"""
Sitzplatz-Dojo – UML-Aktivitätsdiagramme
========================================

Aufgabe: Java-Code lesen und das passende Aktivitätsdiagramm vervollständigen.
Das Diagramm-Gerüst ist vorgegeben, einige Beschriftungen fehlen ("?").
Man setzt Bausteine (Aktionen und Bedingungen in [eckigen Klammern]) ein.

UML-Elemente:
    start    ●      Startknoten
    end      ◉      Endknoten
    action   ▭      Aktion (abgerundetes Rechteck)
    decision ◇      Verzweigung – ausgehende Kanten tragen Bedingungen [ … ]
    merge    ◇      Zusammenführung – hier kommen Wege wieder zusammen
Eine Schleife ist im Aktivitätsdiagramm: Zusammenführung → Verzweigung
→ Schleifenkörper → Pfeil zurück zur Zusammenführung.

Jede Diagrammform hat ein festes Layout (x/y-Koordinaten), das Frontend
zeichnet daraus ein SVG.
"""
import exercises as ex


def node(id, kind, x, y, label=None, w=170):
    return {"id": id, "kind": kind, "x": x, "y": y, "label": label, "w": w}


def edge(pts, label=None, lx=None, ly=None, anchor="start", slot=None):
    return {"pts": pts, "label": label, "lx": lx, "ly": ly, "anchor": anchor, "slot": slot}


# ---------------------------------------------------------------------------
# Form A: Zählen in einer Reihe (Schleife + if)
# ---------------------------------------------------------------------------
def shape_count(g, r):
    L = f"seats[{r}].length"
    labels = {"a1": "zaehler = 0", "a2": "j = 0", "a3": "zaehler++", "a4": "j++",
              "a5": "Ausgabe zaehler", "g_loop": f"[j < {L}]", "g_exit": f"[j >= {L}]",
              "g_if": f"[!seats[{r}][j]]", "g_else": f"[seats[{r}][j]]"}
    nodes = [node("s", "start", 200, 28), node("a1", "action", 200, 80), node("a2", "action", 200, 140),
             node("m1", "merge", 200, 200), node("d1", "decision", 200, 262), node("d2", "decision", 200, 350),
             node("a3", "action", 200, 420), node("m2", "merge", 200, 480), node("a4", "action", 200, 540),
             node("a5", "action", 470, 600, w=150), node("e", "end", 470, 664)]
    edges = [edge([[200, 39], [200, 62]]), edge([[200, 98], [200, 122]]), edge([[200, 158], [200, 182]]),
             edge([[200, 218], [200, 244]]),
             edge([[200, 280], [200, 332]], slot="g_loop", lx=210, ly=306),
             edge([[218, 262], [470, 262], [470, 582]], slot="g_exit", lx=344, ly=254, anchor="middle"),
             edge([[200, 368], [200, 402]], slot="g_if", lx=210, ly=385),
             edge([[218, 350], [330, 350], [330, 480], [218, 480]], slot="g_else", lx=266, ly=342, anchor="middle"),
             edge([[200, 438], [200, 462]]), edge([[200, 498], [200, 522]]),
             edge([[115, 540], [70, 540], [70, 200], [182, 200]]),
             edge([[470, 618], [470, 650]])]
    java = ["int zaehler = 0;",
            f"for (int j = 0; j < seats[{r}].length; j++) {{",
            f"    if (!seats[{r}][j]) {{",
            "        zaehler++;",
            "    }",
            "}",
            "System.out.println(zaehler);"]
    pseudo = ["zaehler ← 0", "FÜR j VON 0 BIS spalten-1", f"  WENN plaetze[{r}][j] IST frei DANN",
              "    zaehler ← zaehler + 1", "  ENDE WENN", "ENDE FÜR", "AUSGABE zaehler"]
    n, cols = 0, len(g[r])
    tr = [ex.step(0, "Aktion: zaehler = 0", vars={"zaehler": 0}, node="a1"),
          ex.step(1, "Aktion: j = 0 (Schleifenstart)", vars={"j": 0, "zaehler": 0}, node="a2")]
    for j in range(cols):
        v = {"j": j, "zaehler": n}
        tr.append(ex.step(1, f"Verzweigung: {j} < {cols}? → ja, in die Schleife", row=r, vars=v, node="d1"))
        free = not g[r][j]
        tr.append(ex.step(2, "Verzweigung: Platz frei? → " + ("ja" if free else "nein"), cell=[r, j], row=r,
                          vars={**v, f"seats[{r}][j]": ex.jb(g[r][j])}) | {"node": "d2"})
        if free:
            n += 1
            tr.append(ex.step(3, f"Aktion: zaehler++ → {n}", cell=[r, j], row=r, mark=True,
                              vars={"j": j, "zaehler": n}) | {"node": "a3"})
        tr.append(ex.step(1, "Aktion: j++, Pfeil zurück zur Zusammenführung", row=r,
                          vars={"j": j + 1, "zaehler": n}) | {"node": "a4"})
    tr.append(ex.step(1, f"Verzweigung: {cols} < {cols}? → nein, Schleife verlassen",
                      vars={"j": cols, "zaehler": n}) | {"node": "d1"})
    tr.append(ex.step(6, f"Aktion: Ausgabe {n}", vars={"zaehler": n}, node="a5"))
    return labels, nodes, edges, java, pseudo, tr, 700


# ---------------------------------------------------------------------------
# Form B: Ersten freien Platz finden (früher Ausstieg mit return)
# ---------------------------------------------------------------------------
def shape_first(g, r):
    L = f"seats[{r}].length"
    labels = {"a1": "j = 0", "a2": "j++", "a3": "return j", "a4": "return -1",
              "g_loop": f"[j < {L}]", "g_exit": f"[j >= {L}]",
              "g_if": f"[!seats[{r}][j]]", "g_else": f"[seats[{r}][j]]"}
    nodes = [node("s", "start", 200, 28), node("a1", "action", 200, 80), node("m1", "merge", 200, 140),
             node("d1", "decision", 200, 200), node("d2", "decision", 200, 290), node("a2", "action", 200, 380),
             node("a3", "action", 360, 360, w=110), node("e1", "end", 360, 420),
             node("a4", "action", 480, 460, w=120), node("e2", "end", 480, 520)]
    edges = [edge([[200, 39], [200, 62]]), edge([[200, 98], [200, 122]]), edge([[200, 158], [200, 182]]),
             edge([[200, 218], [200, 272]], slot="g_loop", lx=210, ly=246),
             edge([[218, 200], [480, 200], [480, 442]], slot="g_exit", lx=350, ly=192, anchor="middle"),
             edge([[218, 290], [360, 290], [360, 342]], slot="g_if", lx=290, ly=282, anchor="middle"),
             edge([[200, 308], [200, 362]], slot="g_else", lx=210, ly=336),
             edge([[115, 380], [70, 380], [70, 140], [182, 140]]),
             edge([[360, 378], [360, 406]]), edge([[480, 478], [480, 506]])]
    java = [f"for (int j = 0; j < seats[{r}].length; j++) {{",
            f"    if (!seats[{r}][j]) {{",
            "        return j;  // sofort raus",
            "    }",
            "}",
            "return -1;  // nichts frei"]
    pseudo = ["FÜR j VON 0 BIS spalten-1", f"  WENN plaetze[{r}][j] IST frei DANN",
              "    GIB j ZURÜCK   // sofort raus", "  ENDE WENN", "ENDE FÜR", "GIB -1 ZURÜCK"]
    cols = len(g[r])
    tr = [ex.step(0, "Aktion: j = 0 (Schleifenstart)", vars={"j": 0}, node="a1")]
    found = None
    for j in range(cols):
        tr.append(ex.step(0, f"Verzweigung: {j} < {cols}? → ja", row=r, vars={"j": j}, node="d1"))
        free = not g[r][j]
        tr.append(ex.step(1, "Verzweigung: Platz frei? → " + ("ja" if free else "nein"), cell=[r, j], row=r,
                          vars={"j": j, f"seats[{r}][j]": ex.jb(g[r][j])}) | {"node": "d2"})
        if free:
            found = j
            tr.append(ex.step(2, f"Aktion: return {j} → Endknoten, Schleife ist vorbei.", cell=[r, j],
                              mark=True, vars={"j": j}) | {"node": "a3"})
            break
        tr.append(ex.step(0, "Aktion: j++, zurück zur Zusammenführung", row=r, vars={"j": j + 1}, node="a2"))
    if found is None:
        tr.append(ex.step(0, f"Verzweigung: {cols} < {cols}? → nein", vars={"j": cols}, node="d1"))
        tr.append(ex.step(5, "Aktion: return -1", vars={"j": cols}, node="a4"))
    return labels, nodes, edges, java, pseudo, tr, 560


# ---------------------------------------------------------------------------
# Form C: if / else in der Schleife
# ---------------------------------------------------------------------------
def shape_ifelse(g, r):
    L = f"seats[{r}].length"
    labels = {"a1": "j = 0", "a2": 'Ausgabe "frei"', "a3": 'Ausgabe "belegt"', "a4": "j++",
              "g_loop": f"[j < {L}]", "g_exit": f"[j >= {L}]",
              "g_if": f"[!seats[{r}][j]]", "g_else": f"[seats[{r}][j]]"}
    nodes = [node("s", "start", 200, 28), node("a1", "action", 200, 80), node("m1", "merge", 200, 140),
             node("d1", "decision", 200, 200), node("d2", "decision", 200, 280),
             node("a2", "action", 200, 350), node("a3", "action", 375, 350, w=150),
             node("m2", "merge", 200, 420), node("a4", "action", 200, 480), node("e", "end", 510, 560)]
    edges = [edge([[200, 39], [200, 62]]), edge([[200, 98], [200, 122]]), edge([[200, 158], [200, 182]]),
             edge([[200, 218], [200, 262]], slot="g_loop", lx=210, ly=240),
             edge([[218, 200], [510, 200], [510, 546]], slot="g_exit", lx=364, ly=192, anchor="middle"),
             edge([[200, 298], [200, 332]], slot="g_if", lx=210, ly=315),
             edge([[218, 280], [375, 280], [375, 332]], slot="g_else", lx=296, ly=272, anchor="middle"),
             edge([[200, 368], [200, 402]]), edge([[375, 368], [375, 420], [218, 420]]),
             edge([[200, 438], [200, 462]]),
             edge([[115, 480], [70, 480], [70, 140], [182, 140]])]
    java = [f"for (int j = 0; j < seats[{r}].length; j++) {{",
            f"    if (!seats[{r}][j]) {{",
            '        System.out.println("frei");',
            "    } else {",
            '        System.out.println("belegt");',
            "    }",
            "}"]
    pseudo = ["FÜR j VON 0 BIS spalten-1", f"  WENN plaetze[{r}][j] IST frei DANN",
              '    AUSGABE "frei"', "  SONST", '    AUSGABE "belegt"', "  ENDE WENN", "ENDE FÜR"]
    cols = len(g[r])
    tr = [ex.step(0, "Aktion: j = 0 (Schleifenstart)", vars={"j": 0}, node="a1")]
    for j in range(cols):
        tr.append(ex.step(0, f"Verzweigung: {j} < {cols}? → ja", row=r, vars={"j": j}, node="d1"))
        free = not g[r][j]
        v = {"j": j, f"seats[{r}][j]": ex.jb(g[r][j])}
        tr.append(ex.step(1, "Verzweigung: frei? → " + ("ja, linker Weg" if free else "nein, rechter Weg (else)"),
                          cell=[r, j], row=r, vars=v) | {"node": "d2"})
        tr.append(ex.step(2 if free else 4, "Aktion: Ausgabe " + ('"frei"' if free else '"belegt"'),
                          cell=[r, j], row=r, mark=free, vars=v) | {"node": "a2" if free else "a3"})
        tr.append(ex.step(0, "Beide Wege treffen sich wieder → j++, zurück nach oben", row=r,
                          vars={"j": j + 1}) | {"node": "a4"})
    tr.append(ex.step(0, f"Verzweigung: {cols} < {cols}? → nein → Endknoten", vars={"j": cols}, node="d1"))
    return labels, nodes, edges, java, pseudo, tr, 600


SHAPES = {"count": shape_count, "first": shape_first, "ifelse": shape_ifelse}
BLANKS_PER_LEVEL = {1: 3, 2: 4, 3: 5}


def t_uml(rng, level):
    rows, cols = ex.grid_size(level, (4, 6))
    g = ex.make_grid(rng, rows, cols, 0.5)
    r = rng.randrange(rows)
    shape = rng.choice(list(SHAPES))
    labels, nodes, edges, java, pseudo, trace, height = SHAPES[shape](g, r)

    # Welche Beschriftungen fehlen? Immer mindestens eine Schleifen- und eine if-Bedingung.
    n = BLANKS_PER_LEVEL.get(level, len(labels))
    blanks = [rng.choice(["g_loop", "g_exit"]), rng.choice(["g_if", "g_else"])]
    rest = [k for k in labels if k not in blanks]
    rng.shuffle(rest)
    blanks += rest[:max(0, n - 2)]

    solution = {k: labels[k] for k in blanks}
    pool = [f"[j <= seats[{r}].length]", f"[seats[j][{r}]]", "i++", "j--", "zaehler = 1",
            "return i", f"[j > seats[{r}].length]", "Ausgabe j", "j = 1", "[j == 0]"]
    distract = [p for p in pool if p not in labels.values()]
    rng.shuffle(distract)
    tiles = list(solution.values()) + distract[:3]
    rng.shuffle(tiles)

    for nd in nodes:
        if nd["id"] in labels:
            nd["label"] = None if nd["id"] in blanks else labels[nd["id"]]
            nd["slot"] = nd["id"] if nd["id"] in blanks else None
    for e in edges:
        if e["slot"]:
            e["label"] = None if e["slot"] in blanks else labels[e["slot"]]
            if e["slot"] not in blanks:
                e["slot"] = None
    return {
        "mode": "grid", "answer_type": "slots", "title": "UML: Aktivitätsdiagramm",
        "prompt": "Lies den Code und vervollständige das Aktivitätsdiagramm: Tippe auf ein „?“ "
                  "und dann auf den passenden Baustein.",
        "grid": g, "code": {"java": java, "pseudo": pseudo},
        "diagram": {"w": 560, "h": height, "nodes": nodes, "edges": edges}, "tiles": tiles,
        "solution": solution,
        "explanation": "Im Aktivitätsdiagramm wird die Schleife zu: Zusammenführung → Verzweigung mit "
                       "[Bedingung] → Schleifenkörper → Pfeil zurück. Die beiden Bedingungen an einer "
                       "Verzweigung schließen sich immer gegenseitig aus (z. B. [j < länge] und [j >= länge]).",
        "trace": trace,
    }
