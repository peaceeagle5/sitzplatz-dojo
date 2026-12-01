"""
Sitzplatz-Dojo – Flask-Server
=============================
Starten:  python app.py   → http://127.0.0.1:5000

Die ganze Logik (Übungen erzeugen, Antworten prüfen, Trace berechnen)
läuft hier in Python. Das JavaScript im Browser zeigt nur an.
"""
import random

from flask import Flask, abort, jsonify, render_template, request

import db
import exercises
import plans

app = Flask(__name__)
db.init()

SESSION_SIZE = 10
PLAN_SESSION_SIZE = 5


def points_for(correct, combo):
    """10 Punkte pro Treffer, plus Combo-Bonus (max. +10)."""
    return 10 + min(combo, 5) * 2 if correct else 0


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/stats")
def api_stats():
    return jsonify(db.stats())


@app.get("/api/session")
def api_session():
    category = request.args.get("category") or None
    if category and category not in exercises.CATEGORIES:
        abort(400)
    level = db.stats()["level"]
    items = []
    for r in db.due_reviews(category, limit=4):
        if r["template"] in exercises.TEMPLATES:
            ex = exercises.public(exercises.generate(r["template"], r["seed"], r["level"]))
            ex["review"] = True
            items.append(ex)
    rng = random.Random()
    while len(items) < SESSION_SIZE:
        tpl = exercises.pick_template(rng, level, category)
        items.append(exercises.public(exercises.generate(tpl, rng.randrange(1, 10**9), level)))
    rng.shuffle(items)
    return jsonify(items)


@app.post("/api/answer")
def api_answer():
    d = request.get_json(force=True)
    if d.get("template") not in exercises.TEMPLATES:
        abort(400)
    ex = exercises.generate(d["template"], int(d["seed"]), int(d["level"]))
    correct = exercises.check(ex, d.get("answer"))
    points = points_for(correct, int(d.get("combo", 0)))
    level_before = db.stats()["level"]
    db.record(ex["template"], ex["seed"], ex["level"], ex["category"], correct, points)
    st = db.stats()
    return jsonify({**ex, "correct": correct, "points": points, "stats": st,
                    "level_up": st["level"] > level_before})


@app.get("/api/demo/<template>")
def api_demo(template):
    """Komplette Beispiel-Übung mit Lösung – für den Muster-Spickzettel."""
    if template not in exercises.TEMPLATES:
        abort(404)
    return jsonify(exercises.generate(template, 7, 2))


@app.get("/api/plan/session")
def api_plan_session():
    items, ids = [], set()
    for r in db.due_reviews(plan=True, limit=2):
        if r["seed"] in plans.BY_ID:
            t = plans.public(plans.BY_ID[r["seed"]])
            t["review"] = True
            items.append(t)
            ids.add(r["seed"])
    rest = [t for t in plans.TASKS if t["id"] not in ids]
    random.shuffle(rest)
    items += [plans.public(t) for t in rest[:PLAN_SESSION_SIZE - len(items)]]
    return jsonify(items)


@app.post("/api/plan/answer")
def api_plan_answer():
    d = request.get_json(force=True)
    task = plans.BY_ID.get(int(d.get("task", 0)))
    if not task:
        abort(400)
    results = plans.evaluate(task, d.get("answers", []))
    score = sum(r["correct"] for r in results)
    points = score * 5
    level_before = db.stats()["level"]
    db.record("plan", task["id"], 1, "Text → Code", score == len(results), points)
    st = db.stats()
    return jsonify({"text": task["text"], "signal": task["signal"], "results": results, "score": score,
                    "points": points, "java": task["java"], "pseudo": task["pseudo"], "stats": st,
                    "level_up": st["level"] > level_before})


if __name__ == "__main__":
    app.run(debug=True)
