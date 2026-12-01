// Sitzplatz-Dojo – Frontend
// Die Logik (Übungen erzeugen, prüfen, Trace berechnen) läuft in Python (Flask).
// Dieses Skript zeigt nur an, nimmt Klicks entgegen und schickt Antworten an den Server.
'use strict';
{
  const $ = (s) => document.querySelector(s);
  const key = (c) => c[0] + ',' + c[1];
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const escRe = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

  // Zustand der laufenden Übung
  const S = { queue: [], idx: 0, ex: null, full: null, picked: [], combo: 0, lang: 'java',
              step: -1, timer: null, slots: {}, sel: null, right: 0, gained: 0, demo: false, cat: null, stats: null };
  // Zustand Text → Plan → Code
  const P = { tasks: [], idx: 0, q: 0, answers: [], res: null, lang: 'java', right: 0 };

  // Die 6 Grundmuster für den Spickzettel
  const PATTERNS = [
    { t: 'idx_tap', name: 'Zugriff per Index', sig: 'Platz in Reihe …, Platz Nr. …, der letzte Platz',
      text: 'Erste Klammer = Zeile (runter), zweite Klammer = Spalte (rüber). Gezählt wird ab 0, der letzte Index ist length - 1.',
      code: 'seats[2][4]                  // Zeile 2, Spalte 4\nseats[seats.length - 1][0]   // letzte Zeile, erster Platz' },
    { t: 'count_free', name: 'Zählen', sig: 'wie viele, Anzahl, zähle',
      text: 'Zähler VOR der Schleife auf 0, IN der Schleife +1 wenn die Bedingung stimmt, NACH der Schleife ausgeben.',
      code: 'int zaehler = 0;\nfor (...) {\n    if (!seats[i][j]) zaehler++;\n}\nSystem.out.println(zaehler);' },
    { t: 'first_free', name: 'Ersten finden & früh stoppen', sig: 'den ersten, gibt es …?, ob noch',
      text: 'Sobald du hast, was du suchst: return oder break. Jeder weitere Durchlauf ist verschwendete Arbeit.',
      code: 'for (...) {\n    for (...) {\n        if (!seats[i][j]) {\n            return new int[]{i, j};\n        }\n    }\n}' },
    { t: 'trace_cells', name: 'Alle prüfen & markieren', sig: 'alle …, die …; markiere; buche alle',
      text: 'Die Schleife besucht jeden Platz. Für jeden Platz setzt der Computer i und j in die Bedingung ein.',
      code: 'for (...) {\n    for (...) {\n        if (BEDINGUNG) markiere(i, j);\n    }\n}' },
    { t: 'best_row', name: 'Bestwert / Maximum', sig: 'die meisten, am wenigsten, größte',
      text: 'Bestwert mit -1 starten. Für jede Reihe zählen, dann vergleichen: besser? → Bestwert und Reihe merken.',
      code: 'int best = -1, max = -1;\nfor (int i ...) {\n    int frei = 0;\n    for (int j ...) if (!seats[i][j]) frei++;\n    if (frei > max) { max = frei; best = i; }\n}' },
    { t: 'neighbors', name: 'Nachbarn', sig: 'nebeneinander, daneben, zusammen',
      text: 'Nebeneinander = gleiche Zeile, j + 1. Darum läuft j nur bis length - 1, sonst greifst du ins Leere.',
      code: 'for (int j = 0; j < seats[i].length - 1; j++) {\n    if (!seats[i][j] && !seats[i][j + 1]) ...\n}' },
    { t: 'uml', name: 'UML-Aktivitätsdiagramm', sig: 'Schleife, Verzweigung (if/else), Ablauf darstellen',
      text: 'Schleife = Zusammenführung → Verzweigung [Bedingung] → Körper → Pfeil zurück. if/else = Verzweigung mit zwei Wegen, die sich in einer Zusammenführung wieder treffen.',
      code: '●  Start\n▭  Aktion           zaehler++\n◇  Verzweigung      [j < länge] / [j >= länge]\n◇  Zusammenführung  Wege treffen sich\n◉  Ende' },
  ];

  // ---------- Hilfen ----------
  async function api(path, body) {
    const opt = body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {};
    const r = await fetch(path, opt);
    if (!r.ok) throw new Error('HTTP ' + r.status);
    return r.json();
  }
  function show(id) {
    stopPlay();
    document.querySelectorAll('.screen').forEach((s) => { s.hidden = s.id !== id; });
    window.scrollTo(0, 0);
  }
  let toastTimer = null;
  function toast(msg) {
    const t = $('#toast');
    t.textContent = msg; t.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { t.hidden = true; }, 2600);
  }
  function updateHud(st) {
    if (!st) return;
    S.stats = st;
    $('#hudLevel').textContent = st.level;
    $('#hudXp').textContent = st.xp;
    $('#hudStreak').textContent = st.streak;
    const pct = st.level_next ? (st.xp - st.level_start) / (st.level_next - st.level_start) * 100 : 100;
    $('#hudXpBar').style.width = Math.max(0, Math.min(100, pct)) + '%';
  }
  function setCombo(n) {
    S.combo = n;
    $('#hudCombo').textContent = 'x' + n;
    const box = $('#hudComboBox');
    box.classList.remove('hot');
    if (n >= 2) { void box.offsetWidth; box.classList.add('hot'); }
  }
  function renderCodeInto(el, lines, active) {
    el.innerHTML = lines.map((l, k) => `<li class="${k === active ? 'on' : ''}"><code>${esc(l)}</code></li>`).join('');
  }

  // ---------- Start ----------
  async function loadHome() {
    show('home');
    try {
      const st = await api('/api/stats');
      updateHud(st);
      $('#dueInfo').textContent = st.due ? `${st.due} Wiederholung${st.due > 1 ? 'en' : ''} fällig` : 'keine Wiederholungen fällig';
      $('#catChips').innerHTML = st.categories.filter((c) => c.name !== 'Text → Code').map((c) =>
        `<button class="chip" data-cat="${esc(c.name)}">${esc(c.name)}<small>${c.total ? Math.round(c.correct / c.total * 100) + ' %' : 'neu'}</small></button>`).join('');
    } catch (e) {
      $('#dueInfo').textContent = 'Server nicht erreichbar – läuft python app.py?';
    }
  }
  function heroDemo() {
    // Kleine Animation: eine Schleife "scannt" das Gitter Reihe für Reihe
    const el = $('#heroGrid');
    const seats = Array.from({ length: 40 }, (_, k) => (Math.sin(k * 12.9898) * 43758.5453 % 1 + 1) % 1 < 0.55);
    el.innerHTML = seats.map((t) => `<i class="seat ${t ? 'taken' : 'free'}"></i>`).join('');
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    let k = 0;
    setInterval(() => {
      const cells = el.children;
      for (const c of cells) c.classList.remove('scan');
      cells[k % cells.length].classList.add('scan');
      k++;
    }, 220);
  }

  // ---------- Übungen ----------
  async function startSession(cat) {
    S.cat = cat || null;
    try {
      S.queue = await api('/api/session' + (cat ? '?category=' + encodeURIComponent(cat) : ''));
    } catch (e) { toast('Server nicht erreichbar'); return; }
    S.idx = 0; S.right = 0; S.gained = 0; S.demo = false;
    show('exercise');
    render();
  }
  async function startDemo(tpl) {
    try { const ex = await api('/api/demo/' + tpl); S.queue = [ex]; S.full = ex; }
    catch (e) { toast('Server nicht erreichbar'); return; }
    S.idx = 0; S.demo = true;
    show('exercise');
    render();
  }

  function render() {
    stopPlay();
    const ex = S.ex = S.queue[S.idx];
    S.full = S.demo ? ex : null;
    S.picked = []; S.step = -1; S.slots = {}; S.sel = null;
    $('#exProg').style.width = (S.demo ? 100 : S.idx / S.queue.length * 100) + '%';
    $('#exTag').textContent = ex.category;
    $('#exCount').textContent = S.demo ? 'Beispiel mit Lösung' : `Aufgabe ${S.idx + 1} von ${S.queue.length}${ex.review ? ' · Wiederholung' : ''}`;
    $('#exTitle').textContent = ex.title;
    $('#exPrompt').textContent = ex.prompt;
    $('#codeBox').hidden = !ex.code;
    $('#feedback').hidden = true;
    $('#stepper').hidden = true;
    $('#nextBtn').hidden = !S.demo;
    $('#nextBtn').textContent = S.demo ? '◀ Zurück zum Spickzettel' : 'Weiter ▶';
    renderAnswer();
    if (S.demo) { S.step = 0; $('#stepper').hidden = false; renderStep(); }
    else { renderCode(); renderGrid(); renderDiagram(); }
  }

  function renderCode() {
    const ex = S.ex;
    if (!ex.code) return;
    const active = S.step >= 0 ? S.full.trace[S.step].line : -1;
    renderCodeInto($('#codeLines'), ex.code[S.lang], active);
    document.querySelectorAll('#codeTabs button').forEach((b) => b.classList.toggle('on', b.dataset.lang === S.lang));
  }

  // ---------- UML-Aktivitätsdiagramm ----------
  function slotIds() {
    const d = S.ex.diagram;
    return [...d.nodes.filter((n) => n.slot).map((n) => n.slot), ...d.edges.filter((e) => e.slot).map((e) => e.slot)];
  }
  function slotText(id) {
    if (S.full && S.full.solution) return S.full.solution[id];
    return S.slots[id] !== undefined ? S.ex.tiles[S.slots[id]] : '?';
  }
  function slotState(id) {
    if (!S.full || !S.full.solution) return S.sel === id ? 'sel' : (S.slots[id] !== undefined ? 'filled' : 'empty');
    return S.ex.tiles[S.slots[id]] === S.full.solution[id] ? 'ok' : 'bad';
  }
  function renderDiagram() {
    const d = S.ex.diagram, box = $('#diagram');
    box.hidden = !d;
    if (!d) return;
    const st = S.step >= 0 ? S.full.trace[S.step] : null;
    const tw = (t) => Math.max(40, String(t).length * 8 + 16);
    let h = `<svg viewBox="0 0 ${d.w} ${d.h}" role="img" aria-label="Aktivitätsdiagramm">` +
      '<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">' +
      '<path d="M0,0 L10,5 L0,10 z" class="arrhead"/></marker></defs>';
    for (const e of d.edges) {
      h += `<polyline class="edge" points="${e.pts.map((p) => p.join(',')).join(' ')}" marker-end="url(#arr)"/>`;
    }
    for (const e of d.edges) {
      if (!e.label && !e.slot) continue;
      const txt = e.slot ? slotText(e.slot) : e.label, w = tw(txt);
      const x = e.anchor === 'middle' ? e.lx - w / 2 : e.lx;
      if (e.slot) {
        h += `<g class="slot ${slotState(e.slot)}" data-slot="${esc(e.slot)}"><rect x="${x}" y="${e.ly - 15}" width="${w}" height="26" rx="4"/>` +
          `<text x="${x + w / 2}" y="${e.ly + 3}" text-anchor="middle">${esc(txt)}</text></g>`;
      } else {
        h += `<rect class="lblbg" x="${x}" y="${e.ly - 12}" width="${w}" height="20" rx="3"/>` +
          `<text class="guard" x="${x + w / 2}" y="${e.ly + 3}" text-anchor="middle">${esc(txt)}</text>`;
      }
    }
    for (const n of d.nodes) {
      const on = st && st.node === n.id ? ' on' : '';
      if (n.kind === 'start') h += `<circle class="startn${on}" cx="${n.x}" cy="${n.y}" r="11"/>`;
      else if (n.kind === 'end') h += `<circle class="endo" cx="${n.x}" cy="${n.y}" r="13"/><circle class="startn" cx="${n.x}" cy="${n.y}" r="7"/>`;
      else if (n.kind === 'decision' || n.kind === 'merge') {
        h += `<path class="dia${on}" d="M${n.x},${n.y - 18} L${n.x + 18},${n.y} L${n.x},${n.y + 18} L${n.x - 18},${n.y} Z"/>`;
      } else {
        const txt = n.slot ? slotText(n.slot) : n.label;
        const cls = n.slot ? `slot ${slotState(n.slot)}` : 'act';
        h += `<g class="${cls}${on}"${n.slot ? ` data-slot="${esc(n.slot)}"` : ''}>` +
          `<rect x="${n.x - n.w / 2}" y="${n.y - 18}" width="${n.w}" height="36" rx="12"/>` +
          `<text x="${n.x}" y="${n.y + 5}" text-anchor="middle">${esc(txt)}</text></g>`;
      }
    }
    box.innerHTML = h + '</svg>';
  }
  function renderTiles() {
    const used = new Set(Object.values(S.slots));
    $('#tiles').innerHTML = S.ex.tiles.map((t, k) =>
      `<button class="tile${used.has(k) ? ' used' : ''}" data-k="${k}"><code>${esc(t)}</code></button>`).join('');
    const cb = $('#checkBtn');
    if (cb) cb.disabled = slotIds().some((id) => S.slots[id] === undefined);
  }
  function placeTile(k) {
    if (S.full) return;
    const ids = slotIds();
    if (!S.sel) S.sel = ids.find((id) => S.slots[id] === undefined) || null;
    if (!S.sel) return;
    for (const id of ids) if (S.slots[id] === k) delete S.slots[id];
    S.slots[S.sel] = k;
    S.sel = ids.find((id) => S.slots[id] === undefined) || null;
    renderDiagram(); renderTiles();
  }

  function renderGrid() {
    const ex = S.ex, g = ex.grid, R = g.length, C = g[0].length;
    const st = S.step >= 0 ? S.full.trace[S.step] : null;
    // Was hat der Trace bis zum aktuellen Schritt schon besucht / getroffen?
    const seen = new Set(), hits = new Set();
    if (st) {
      for (let k = 0; k <= S.step; k++) {
        const t = S.full.trace[k];
        if (t.cell) { seen.add(key(t.cell)); if (t.mark) hits.add(key(t.cell)); }
      }
    }
    // Lösung anzeigen, sobald beantwortet
    const sol = new Set(); let solRow = -1;
    if (S.full) {
      const t = S.full.answer_type, s = S.full.solution;
      if (t === 'cell') sol.add(key(s));
      else if (t === 'cells') s.forEach((c) => sol.add(key(c)));
      else if (t === 'row') solRow = s;
    }
    const picked = new Set(S.picked.map(key));
    const glow = new Set((ex.highlight || []).map(key));
    let h = '<div class="gh corner">i\\j</div>';
    for (let j = 0; j < C; j++) h += `<div class="gh${st && st.col === j ? ' hl' : ''}">${j}</div>`;
    for (let i = 0; i < R; i++) {
      h += `<div class="gh${st && st.row === i ? ' hl' : ''}">${i}</div>`;
      for (let j = 0; j < C; j++) {
        const k = i + ',' + j, isSol = sol.has(k) || i === solRow;
        const cls = ['seat', g[i][j] ? 'taken' : 'free'];
        if (glow.has(k)) cls.push('glow');
        if (picked.has(k)) cls.push(S.full && !isSol ? 'wrong' : 'picked');
        if (isSol && S.full && (!st || S.step === S.full.trace.length - 1)) cls.push('sol');
        if (st) {
          if (seen.has(k)) cls.push('seen');
          if (hits.has(k)) cls.push('hit');
          if (st.row === i || st.col === j) cls.push('line');
          if ((st.cell && key(st.cell) === k) || (st.cell2 && key(st.cell2) === k)) cls.push('cur');
        }
        h += `<button class="${cls.join(' ')}" data-i="${i}" data-j="${j}" aria-label="Zeile ${i}, Spalte ${j}, ${g[i][j] ? 'belegt' : 'frei'}"></button>`;
      }
    }
    const el = $('#grid');
    el.style.gridTemplateColumns = `1.8em repeat(${C}, minmax(0, 1fr))`;
    el.innerHTML = h;
  }

  function renderAnswer() {
    const ex = S.ex, t = ex.answer_type, box = $('#answerBox');
    if (S.demo) { box.innerHTML = ''; return; }
    if (t === 'slots') {
      box.innerHTML = '<p class="hint">Bausteine (jeder passt höchstens einmal):</p><div class="tiles" id="tiles"></div>' +
        '<button class="go" id="checkBtn" disabled>Prüfen</button>';
      renderTiles();
    } else if (t === 'choice') {
      box.innerHTML = `<div class="choices">${ex.choices.map((c, k) => `<button class="choice" data-k="${k}"><code>${esc(c)}</code></button>`).join('')}</div>`;
    } else if (t === 'number') {
      box.innerHTML = '<form class="numform" id="numForm"><label for="numIn">Deine Antwort</label>' +
        '<input id="numIn" type="number" inputmode="numeric" required><button class="go">Prüfen</button></form>';
    } else {
      const hint = t === 'cells' ? 'Tippe alle passenden Plätze an (nochmal tippen = abwählen).'
        : t === 'row' ? 'Tippe einen Platz in der richtigen Zeile an.' : 'Tippe einen Platz an.';
      box.innerHTML = `<p class="hint">${hint}</p><button class="go" id="checkBtn"${t === 'cells' ? '' : ' disabled'}>Prüfen</button>`;
    }
  }

  async function submit(answer) {
    if (S.full) return;
    const ex = S.ex;
    let res;
    try {
      res = await api('/api/answer', { template: ex.template, seed: ex.seed, level: ex.level, answer, combo: S.combo });
    } catch (e) { toast('Server nicht erreichbar'); return; }
    S.full = res;
    if (res.correct) { setCombo(S.combo + 1); S.right++; S.gained += res.points; } else setCombo(0);
    updateHud(res.stats);
    if (res.level_up) toast(`LEVEL UP! Jetzt Level ${res.stats.level}`);

    const fb = $('#feedback');
    fb.className = 'feedback ' + (res.correct ? 'ok' : 'bad');
    let extra = '';
    if (!res.correct && res.answer_type === 'number') extra = ` Richtig wäre: ${res.solution}.`;
    if (!res.correct && res.answer_type === 'slots') extra = ' Grün = richtig gesetzt, orange = falsch (dort steht jetzt die richtige Beschriftung).';
    fb.innerHTML = `<b>${res.correct ? 'TREFFER! +' + res.points + ' XP' : 'KNAPP DANEBEN'}</b>` +
      `<p>${esc(res.explanation + extra)}</p>` +
      (res.correct ? '' : '<p>Schau im Code-Röntgen Schritt für Schritt zu, was der Code macht.</p>');
    fb.hidden = false;

    // Antwort-Elemente sperren und markieren
    document.querySelectorAll('#answerBox .choice').forEach((b) => {
      const k = +b.dataset.k;
      b.disabled = true;
      if (k === res.solution) b.classList.add('sol');
      else if (k === answer) b.classList.add('wrong');
    });
    document.querySelectorAll('#answerBox .go, #answerBox input').forEach((b) => { b.disabled = true; });

    if (res.trace && res.trace.length) {
      $('#stepper').hidden = false;
      S.step = 0;
      renderStep();
      if (!res.correct) play();
    } else { renderGrid(); renderDiagram(); }
    if (res.answer_type === 'slots') {
      document.querySelectorAll('#tiles .tile').forEach((b) => { b.disabled = true; });
      renderDiagram();
    }
    $('#nextBtn').hidden = false;
  }

  function next() {
    if (S.demo) { openPatterns(); return; }
    S.idx++;
    if (S.idx < S.queue.length) { render(); return; }
    show('done');
    $('#doneBox').innerHTML = `<h1>Session geschafft!</h1><div class="bigscore">${S.right}/${S.queue.length}</div>` +
      `<p>+${S.gained} XP · Falsche Aufgaben kommen morgen wieder, dann in 3 und 7 Tagen.</p>` +
      '<button class="big start" id="again">▶ Nochmal</button><button class="big c2" id="toHome">Zur Übersicht</button>';
  }

  // ---------- Code-Röntgen (Stepper) ----------
  function renderStep() {
    const tr = S.full.trace, s = tr[S.step];
    $('#stepCount').textContent = `Schritt ${S.step + 1} / ${tr.length}`;
    $('#stepNote').textContent = s.note;
    $('#varTable').innerHTML = Object.entries(s.vars).map(([k, v]) => `<tr><th>${esc(k)}</th><td>${esc(v)}</td></tr>`).join('');
    renderCode();
    renderGrid();
    renderDiagram();
  }
  function go(n) {
    if (!S.full || !S.full.trace) return;
    S.step = Math.max(0, Math.min(S.full.trace.length - 1, n));
    renderStep();
  }
  function play() {
    stopPlay();
    if (S.step >= S.full.trace.length - 1) S.step = -1;
    $('#stPlay').textContent = '❚❚ Pause';
    S.timer = setInterval(() => {
      if (S.step >= S.full.trace.length - 1) { stopPlay(); return; }
      go(S.step + 1);
    }, +$('#stSpeed').value);
  }
  function stopPlay() {
    if (S.timer) clearInterval(S.timer);
    S.timer = null;
    const b = $('#stPlay');
    if (b) b.textContent = '▶ Abspielen';
  }

  // ---------- Text → Plan → Code ----------
  async function startPlan() {
    try { P.tasks = await api('/api/plan/session'); } catch (e) { toast('Server nicht erreichbar'); return; }
    P.idx = 0; P.right = 0;
    show('plan');
    renderPlan();
  }
  function renderPlan() {
    const t = P.tasks[P.idx];
    P.q = 0; P.answers = []; P.res = null;
    $('#planProg').style.width = (P.idx / P.tasks.length * 100) + '%';
    $('#planText').innerHTML = `<small>Aufgabe ${P.idx + 1} von ${P.tasks.length}${t.review ? ' · Wiederholung' : ''}</small><p>${esc(t.text)}</p>`;
    $('#planResult').hidden = true;
    $('#planNext').hidden = true;
    renderPlanQ();
  }
  function renderPlanQ() {
    const t = P.tasks[P.idx], q = t.questions[P.q];
    $('#planQ').innerHTML = `<div class="qsteps">${t.questions.map((_, k) => `<i class="${k < P.q ? 'done' : k === P.q ? 'on' : ''}"></i>`).join('')}</div>` +
      `<h3>${esc(q.q)}</h3><div class="choices">${q.options.map((o, k) => `<button class="choice" data-k="${k}">${esc(o)}</button>`).join('')}</div>`;
  }
  async function submitPlan() {
    const t = P.tasks[P.idx];
    let res;
    try { res = await api('/api/plan/answer', { task: t.id, answers: P.answers }); }
    catch (e) { toast('Server nicht erreichbar'); return; }
    P.res = res;
    if (res.score === res.results.length) P.right++;
    updateHud(res.stats);
    if (res.level_up) toast(`LEVEL UP! Jetzt Level ${res.stats.level}`);
    $('#planQ').innerHTML = '';
    let txt = esc(res.text);
    res.signal.forEach((w) => { txt = txt.replace(new RegExp(escRe(esc(w)), 'gi'), (m) => `<mark>${m}</mark>`); });
    $('#planText').innerHTML = `<small>Signalwörter markiert</small><p>${txt}</p>`;
    $('#planResult').innerHTML = `<div class="score">${res.score}/4 richtig · +${res.points} XP</div>` +
      res.results.map((r) => `<div class="qres ${r.correct ? 'ok' : 'bad'}"><h4>${esc(r.q)}</h4>` +
        `<p>${r.correct ? '✓' : '✗'} ${esc(r.chosen)}</p>${r.correct ? '' : `<p>Richtig: ${esc(r.right)}</p>`}` +
        `<p class="why">${esc(r.why)}</p></div>`).join('') +
      '<h3>Daraus wird dieser Code</h3><div class="codebox"><div class="codetabs" id="planTabs">' +
      '<button data-lang="java">Java</button><button data-lang="pseudo">Pseudocode</button></div><ol class="code" id="planCode"></ol></div>';
    renderPlanCode();
    $('#planResult').hidden = false;
    $('#planNext').hidden = false;
    $('#planNext').textContent = P.idx < P.tasks.length - 1 ? 'Nächste Aufgabe ▶' : 'Fertig ▶';
  }
  function renderPlanCode() {
    renderCodeInto($('#planCode'), P.res[P.lang], -1);
    document.querySelectorAll('#planTabs button').forEach((b) => b.classList.toggle('on', b.dataset.lang === P.lang));
  }

  // ---------- Spickzettel & Statistik ----------
  function openPatterns() {
    show('patterns');
    $('#patternList').innerHTML = PATTERNS.map((p) => `<article class="pat"><h3>${esc(p.name)}</h3>` +
      `<p class="sig">Signalwörter: ${esc(p.sig)}</p><p>${esc(p.text)}</p><pre><code>${esc(p.code)}</code></pre>` +
      `<button class="go" data-demo="${p.t}">▶ Animation ansehen</button></article>`).join('');
  }
  async function openStats() {
    show('stats');
    let st;
    try { st = await api('/api/stats'); } catch (e) { $('#statsBox').textContent = 'Server nicht erreichbar.'; return; }
    updateHud(st);
    const cats = st.categories.map((c) => {
      const pct = c.total ? Math.round(c.correct / c.total * 100) : 0;
      return `<div class="row"><span>${esc(c.name)}</span><div class="track"><div class="fill${pct < 60 ? ' low' : ''}" style="width:${pct}%"></div></div>` +
        `<span class="num">${c.total ? pct + ' %' : '–'}</span></div>`;
    }).join('');
    const max = Math.max(1, ...st.days.map((d) => d.total));
    const days = st.days.map((d) => `<div class="${d.total ? '' : 'zero'}" style="height:${Math.max(4, d.total / max * 100)}%" title="${esc(d.day)}: ${d.correct}/${d.total}"></div>`).join('');
    $('#statsBox').innerHTML = `<div class="cards"><div class="card"><small>Level</small><b>${st.level}</b></div>` +
      `<div class="card"><small>XP gesamt</small><b>${st.xp}</b></div><div class="card"><small>Tage am Stück</small><b>${st.streak}</b></div>` +
      `<div class="card"><small>Wiederholungen fällig</small><b>${st.due}</b></div></div>` +
      `<h3>Trefferquote pro Thema</h3><div class="bars">${cats}</div>` +
      '<p class="lead">Rote Balken = unter 60 %. Genau dort lohnt sich „Gezielt üben“.</p>' +
      `<h3>Aufgaben der letzten 14 Tage</h3><div class="days">${days}</div><div class="daylab"><span>vor 13 Tagen</span><span>heute</span></div>`;
  }

  // ---------- Events ----------
  $('#homeBtn').addEventListener('click', loadHome);
  $('#startDaily').addEventListener('click', () => startSession(null));
  $('#catChips').addEventListener('click', (e) => { const b = e.target.closest('.chip'); if (b) startSession(b.dataset.cat); });
  $('#openPlan').addEventListener('click', startPlan);
  $('#openPatterns').addEventListener('click', openPatterns);
  $('#openStats').addEventListener('click', openStats);
  $('#patternList').addEventListener('click', (e) => { const b = e.target.closest('[data-demo]'); if (b) startDemo(b.dataset.demo); });

  $('#grid').addEventListener('click', (e) => {
    const b = e.target.closest('.seat');
    if (!b || S.full) return;
    const c = [+b.dataset.i, +b.dataset.j], t = S.ex.answer_type;
    if (t === 'cells') {
      const k = key(c);
      S.picked = S.picked.some((p) => key(p) === k) ? S.picked.filter((p) => key(p) !== k) : [...S.picked, c];
    } else if (t === 'cell' || t === 'row') {
      S.picked = [c];
      const cb = $('#checkBtn'); if (cb) cb.disabled = false;
    } else return;
    renderGrid();
  });
  $('#answerBox').addEventListener('click', (e) => {
    const ch = e.target.closest('.choice');
    if (ch) { submit(+ch.dataset.k); return; }
    const tile = e.target.closest('.tile');
    if (tile) { placeTile(+tile.dataset.k); return; }
    if (e.target.closest('#checkBtn')) {
      const t = S.ex.answer_type;
      if (t === 'slots') submit(S.slots);
      else if (t === 'cells') submit(S.picked);
      else if (S.picked.length) submit(t === 'row' ? S.picked[0][0] : S.picked[0]);
    }
  });
  $('#answerBox').addEventListener('submit', (e) => {
    e.preventDefault();
    const v = $('#numIn').value;
    if (v !== '') submit(parseInt(v, 10));
  });
  $('#codeTabs').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { S.lang = b.dataset.lang; P.lang = S.lang; renderCode(); } });
  $('#nextBtn').addEventListener('click', next);
  $('#diagram').addEventListener('click', (e) => {
    const g = e.target.closest('[data-slot]');
    if (!g || S.full) return;
    const id = g.dataset.slot;
    if (S.sel === id && S.slots[id] !== undefined) delete S.slots[id];  // zweimal tippen = leeren
    S.sel = id;
    renderDiagram(); renderTiles();
  });

  $('#stFirst').addEventListener('click', () => { stopPlay(); go(0); });
  $('#stPrev').addEventListener('click', () => { stopPlay(); go(S.step - 1); });
  $('#stNext').addEventListener('click', () => { stopPlay(); go(S.step + 1); });
  $('#stLast').addEventListener('click', () => { stopPlay(); go(Infinity); });
  $('#stPlay').addEventListener('click', () => { if (S.timer) stopPlay(); else play(); });
  $('#stSpeed').addEventListener('change', () => { if (S.timer) play(); });
  document.addEventListener('keydown', (e) => {
    if ($('#exercise').hidden || $('#stepper').hidden || e.target.matches('input, select')) return;
    if (e.key === 'ArrowRight') { stopPlay(); go(S.step + 1); }
    if (e.key === 'ArrowLeft') { stopPlay(); go(S.step - 1); }
  });

  $('#doneBox').addEventListener('click', (e) => {
    if (e.target.closest('#again')) startSession(S.cat);
    if (e.target.closest('#toHome')) loadHome();
  });
  $('#planQ').addEventListener('click', (e) => {
    const b = e.target.closest('.choice');
    if (!b) return;
    P.answers.push(+b.dataset.k);
    P.q++;
    if (P.q < P.tasks[P.idx].questions.length) renderPlanQ(); else submitPlan();
  });
  $('#planResult').addEventListener('click', (e) => {
    const b = e.target.closest('#planTabs button');
    if (b) { P.lang = b.dataset.lang; S.lang = P.lang; renderPlanCode(); }
  });
  $('#planNext').addEventListener('click', () => {
    P.idx++;
    if (P.idx < P.tasks.length) { renderPlan(); window.scrollTo(0, 0); }
    else { toast(`Plan-Training fertig: ${P.right}/${P.tasks.length} perfekt`); loadHome(); }
  });

  heroDemo();
  loadHome();
}
