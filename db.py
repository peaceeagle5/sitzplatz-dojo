"""
Sitzplatz-Dojo – Datenbank (SQLite)
===================================

Zwei Tabellen:
    attempts – jeder Versuch (für XP, Streak und Statistik)
    reviews  – falsch beantwortete Aufgaben, die wiederkommen sollen

Wiederholung (Spaced Repetition):
    falsch beantwortet   → kommt morgen wieder (Stufe 0)
    dann richtig         → in 3 Tagen (Stufe 1)
    wieder richtig       → in 7 Tagen (Stufe 2)
    nochmal richtig      → gelernt, fliegt raus

Später auf PostgreSQL umsteigen? Die SQL-Befehle hier sind fast
Standard-SQL; nur "INSERT OR REPLACE" und "?" als Platzhalter
müssten angepasst werden.
"""
import datetime
import os
import sqlite3

DB_PATH = os.environ.get("DOJO_DB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "dojo.db"))
INTERVALS = [1, 3, 7]
LEVEL_XP = [0, 100, 250, 450, 700, 1000, 1400]  # XP-Schwelle für Level 1..7

SCHEMA = """
CREATE TABLE IF NOT EXISTS attempts (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    ts        TEXT    NOT NULL,
    day       TEXT    NOT NULL,
    template  TEXT    NOT NULL,
    seed      INTEGER NOT NULL,
    level     INTEGER NOT NULL,
    category  TEXT    NOT NULL,
    correct   INTEGER NOT NULL,
    points    INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS reviews (
    template  TEXT    NOT NULL,
    seed      INTEGER NOT NULL,
    level     INTEGER NOT NULL,
    category  TEXT    NOT NULL,
    stage     INTEGER NOT NULL,
    due       TEXT    NOT NULL,
    PRIMARY KEY (template, seed)
);
"""


def _conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def today():
    return datetime.date.today()


def init():
    c = _conn()
    c.executescript(SCHEMA)
    c.close()


def level_for(xp):
    return sum(1 for t in LEVEL_XP if xp >= t)


def record(template, seed, level, category, correct, points):
    """Speichert einen Versuch und plant ggf. eine Wiederholung."""
    now = datetime.datetime.now()
    c = _conn()
    c.execute("INSERT INTO attempts (ts, day, template, seed, level, category, correct, points) "
              "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
              (now.isoformat(timespec="seconds"), now.date().isoformat(), template, seed, level,
               category, int(correct), points))
    row = c.execute("SELECT stage FROM reviews WHERE template = ? AND seed = ?", (template, seed)).fetchone()
    if not correct:
        due = (today() + datetime.timedelta(days=INTERVALS[0])).isoformat()
        c.execute("INSERT OR REPLACE INTO reviews (template, seed, level, category, stage, due) "
                  "VALUES (?, ?, ?, ?, 0, ?)", (template, seed, level, category, due))
    elif row is not None:
        stage = row["stage"] + 1
        if stage >= len(INTERVALS):
            c.execute("DELETE FROM reviews WHERE template = ? AND seed = ?", (template, seed))
        else:
            due = (today() + datetime.timedelta(days=INTERVALS[stage])).isoformat()
            c.execute("UPDATE reviews SET stage = ?, due = ? WHERE template = ? AND seed = ?",
                      (stage, due, template, seed))
    c.commit()
    c.close()


def due_reviews(category=None, plan=False, limit=4):
    """Fällige Wiederholungen. plan=True → nur Text→Plan-Aufgaben."""
    sql = "SELECT * FROM reviews WHERE due <= ? AND " + ("template = 'plan'" if plan else "template != 'plan'")
    args = [today().isoformat()]
    if category:
        sql += " AND category = ?"
        args.append(category)
    sql += " ORDER BY due LIMIT ?"
    args.append(limit)
    c = _conn()
    rows = [dict(r) for r in c.execute(sql, args)]
    c.close()
    return rows


def stats():
    c = _conn()
    xp = c.execute("SELECT COALESCE(SUM(points), 0) FROM attempts").fetchone()[0]
    days = [r[0] for r in c.execute("SELECT DISTINCT day FROM attempts ORDER BY day DESC")]
    cats = {r["category"]: (r["total"], r["ok"]) for r in c.execute(
        "SELECT category, COUNT(*) AS total, SUM(correct) AS ok FROM attempts GROUP BY category")}
    start = (today() - datetime.timedelta(days=13)).isoformat()
    per_day = {r["day"]: (r["total"], r["ok"]) for r in c.execute(
        "SELECT day, COUNT(*) AS total, SUM(correct) AS ok FROM attempts WHERE day >= ? GROUP BY day",
        (start,))}
    due = c.execute("SELECT COUNT(*) FROM reviews WHERE due <= ?", (today().isoformat(),)).fetchone()[0]
    c.close()

    # Streak: aufeinanderfolgende Tage mit Training (heute oder gestern zählt als "läuft noch")
    streak, d = 0, today()
    if days and days[0] != d.isoformat():
        d -= datetime.timedelta(days=1)
    for day in days:
        if day == d.isoformat():
            streak += 1
            d -= datetime.timedelta(days=1)
        elif day < d.isoformat():
            break

    lvl = level_for(xp)
    from exercises import CATEGORIES  # nur hier gebraucht
    return {
        "xp": xp, "level": lvl,
        "level_start": LEVEL_XP[lvl - 1],
        "level_next": LEVEL_XP[lvl] if lvl < len(LEVEL_XP) else None,
        "streak": streak, "due": due,
        "categories": [{"name": n, "total": cats.get(n, (0, 0))[0], "correct": cats.get(n, (0, 0))[1] or 0}
                       for n in CATEGORIES + ["Text → Code"]],
        "days": [{"day": (today() - datetime.timedelta(days=k)).isoformat(),
                  "total": per_day.get((today() - datetime.timedelta(days=k)).isoformat(), (0, 0))[0],
                  "correct": per_day.get((today() - datetime.timedelta(days=k)).isoformat(), (0, 0))[1] or 0}
                 for k in range(13, -1, -1)],
    }
