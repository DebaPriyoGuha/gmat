/* GMAT Practice: GMAT Focus Edition style (Quantitative Reasoning, Verbal Reasoning, Data Insights). Offline, no tracking. */
"use strict";
function setExam(on) { try { document.body.classList.toggle("exam", !!on); } catch (e) {} }
const D = window.GMAT;
const KEY = "gmat_practice_app_v1";
const BY = {}; ["q", "v", "di"].forEach(s => D[s].forEach(q => (BY[q.id] = q)));
const LET = "ABCDE";
const SEC = { q: { name: "Quantitative Reasoning", n: 21, min: 45 }, v: { name: "Verbal Reasoning", n: 23, min: 45 }, di: { name: "Data Insights", n: 20, min: 45 } };
const DIFF = { 1: "Easy", 2: "Medium", 3: "Hard" };
const DOMAINS = { q: ["Arithmetic", "Algebra"], v: ["Critical Reasoning", "Reading Comprehension"],
  di: ["Data Sufficiency", "Multi-Source Reasoning", "Table Analysis", "Graphics Interpretation", "Two-Part Analysis"] };
const DS_OPTS = ["Statement (1) ALONE is sufficient, but statement (2) alone is not sufficient.",
  "Statement (2) ALONE is sufficient, but statement (1) alone is not sufficient.",
  "BOTH statements TOGETHER are sufficient, but NEITHER statement ALONE is sufficient.",
  "EACH statement ALONE is sufficient.",
  "Statements (1) and (2) TOGETHER are NOT sufficient."];

function blank() { return { practice: {}, history: [], current: null, seen: { q: [], v: [], di: [] } }; }
let S;
try { S = Object.assign(blank(), JSON.parse(localStorage.getItem(KEY) || "{}")); } catch (e) { S = blank(); }
function save() { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { alert("Could not save progress: " + e.message); } }
const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const fmt = t => { t = Math.max(0, Math.round(t)); return String(Math.floor(t / 60)).padStart(2, "0") + ":" + String(t % 60).padStart(2, "0"); };
function stamp(d) { d = d || new Date(); const p = n => String(n).padStart(2, "0"); return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`; }
const plain = h => String(h).replace(/<[^>]+>/g, " ").replace(/&lt;/g, " less than ").replace(/&gt;/g, " greater than ").replace(/&amp;/g, " and ").replace(/\s+/g, " ").trim();
function speak(text) {
  try { speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(text); u.lang = "en-US"; u.rate = 0.9; speechSynthesis.speak(u); }
  catch (e) { alert("This browser cannot speak. Try Chrome or Edge."); }
}
function announce(text) { if (S.voice === false) return; try { speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(text); u.lang = "en-US"; u.rate = 0.95; speechSynthesis.speak(u); } catch (e) {} }

/* ---------- grading ---------- */
const opts = q => q.kind === "ds" ? DS_OPTS : q.opts;
function answered(q, a) {
  if (q.kind === "multi") return Array.isArray(a) && a.length === q.subs.length && a.every(x => x != null);
  return a != null && a !== "";
}
function correct(q, a) {
  if (!answered(q, a)) return false;
  if (q.kind === "multi") return q.subs.every((s, i) => a[i] === s.ans);
  return a === q.ans;
}
function ansText(q) {
  if (q.kind === "multi") return q.subs.map((s, i) => (q.layout === "tp" ? q.cols[i] : plain(s.p).slice(0, 60)) + ": " + plain(s.opts[s.ans])).join(" · ");
  return LET[q.ans] + ". " + plain(opts(q)[q.ans]);
}
function yourText(q, a) {
  if (!answered(q, a)) return "(no answer)";
  if (q.kind === "multi") return q.subs.map((s, i) => plain(s.opts[a[i]])).join(" · ");
  return LET[a];
}

/* ---------- question rendering ---------- */
let CTX = null;
function setPart(i, v) { const a = (CTX.get() || CTX.q.subs.map(() => null)).slice(); a[i] = v; CTX.set(a); }
function partHTML(q, a, lock, reveal) {
  a = a || q.subs.map(() => null);
  const mark = (i, j) => reveal ? (q.subs[i].ans === j ? " right" : a[i] === j ? " wrong" : "") : "";
  if (q.layout === "tp") {
    const o = q.subs[0].opts;
    return `<table class="tp"><tr>${q.cols.map(c => `<th>${c}</th>`).join("")}<th></th></tr>` + o.map((t, j) =>
      `<tr>${q.subs.map((s, i) => `<td class="rad${mark(i, j)}"><input type="radio" name="tp${i}" ${a[i] === j ? "checked" : ""} ${lock ? "disabled" : `onclick="setPart(${i},${j})"`}></td>`).join("")}<td>${t}</td></tr>`).join("") + `</table>`;
  }
  if (q.layout === "dd") {
    let k = -1;
    return `<div class="ddtext">${q.text.replace(/\[\[\d\]\]/g, () => { k++; const i = k;
      return `<select class="dd${reveal ? (a[i] === q.subs[i].ans ? " right" : " wrong") : ""}" ${lock ? "disabled" : `onchange="setPart(${i}, this.value === '' ? null : +this.value)"`}><option value="">Select...</option>${q.subs[i].opts.map((t, j) => `<option value="${j}" ${a[i] === j ? "selected" : ""}>${t}</option>`).join("")}</select>`; })}</div>`;
  }
  const cols = q.cols || ["Yes", "No"];
  return `<table class="tp"><tr>${cols.map(c => `<th>${c}</th>`).join("")}<th></th></tr>` + q.subs.map((s, i) =>
    `<tr>${cols.map((c, j) => `<td class="rad${mark(i, j)}"><input type="radio" name="yn${i}" ${a[i] === j ? "checked" : ""} ${lock ? "disabled" : `onclick="setPart(${i},${j})"`}></td>`).join("")}<td>${s.p}</td></tr>`).join("") + `</table>`;
}
function setHTML(q) {
  const s = D.sets[q.set]; if (!s) return "";
  if (!s.tabs) return s.html;
  const k = (CTX && CTX.tab) || 0;
  return `<div class="tabs">${s.tabs.map((t, i) => `<button class="tab ${i === k ? "on" : ""}" onclick="CTX.tab=${i};CTX.redraw()">${t.t}</button>`).join("")}</div><div class="tabbody">${s.tabs[k].html}</div>`;
}
function questionHTML(q, a, reveal) {
  const lock = reveal || (CTX && CTX.locked);
  let right = `<div class="qtext">${q.fig || ""}${q.q}</div>`;
  if (q.kind === "ds") right += `<ol class="stmts"><li>(1) ${q.s1}</li><li>(2) ${q.s2}</li></ol>`;
  if (q.kind === "multi") right += partHTML(q, a, lock, reveal);
  else right += `<ul class="opts">` + opts(q).map((o, i) => {
    let cls = "opt" + (a === i ? " sel" : "");
    if (reveal) { if (q.ans === i) cls += " right"; else if (a === i) cls += " wrong"; }
    return `<li class="${cls}" ${lock ? "" : `onclick="CTX.set(${i})"`}><span class="mark oval"></span><span class="lt">${LET[i]}</span><span>${o}</span></li>`;
  }).join("") + `</ul>`;
  if (q.set) return `<div class="split"><div class="pane passage">${setHTML(q)}</div><div class="pane">${right}</div></div>`;
  return right;
}
function feedbackHTML(q, a) {
  const ok = correct(q, a);
  let h = `<div class="fb"><div class="verdict ${ok ? "ok" : "no"}">${ok ? "Correct" : answered(q, a) ? "Incorrect" : "Not answered"}</div>
    <div class="ans"><b>Correct answer:</b> ${esc(ansText(q))} &nbsp;<span class="small">(your answer: ${esc(yourText(q, a))})</span></div>
    <p class="topicline">📚 <b>${esc(q.domain)}</b> › ${esc(q.skill)} · ${DIFF[q.diff]}</p>
    <h4>Solve</h4><div>${q.solve}</div><h4>Explanation and tip</h4><div>${q.expl}</div>`;
  if (q.concept) h += `<h4>Key concept</h4><div class="concept">${q.concept}</div>`;
  if (q.why) h += `<h4>Why each option is right or wrong</h4><table class="om why"><tr><th>Option</th><th>Choice</th><th>Why</th></tr>` +
    q.why.map((w, i) => `<tr class="${q.ans === i ? "okrow" : ""}"><td><b>${LET[i]}</b>${q.ans === i ? " ✓" : ""}</td><td>${opts(q)[i]}</td><td>${w}</td></tr>`).join("") + `</table>`;
  if (q.kind === "multi" && q.subwhy) h += `<h4>Each part</h4><ul>${q.subwhy.map(w => `<li>${w}</li>`).join("")}</ul>`;
  if (q.traps) h += `<h4>Common traps</h4><div class="trap">${q.traps}</div>`;
  return h + `<h4>বাংলা অর্থ</h4><div class="bn">${q.bn}</div><p class="small">${q.id}</p></div>`;
}

/* ---------- adaptive section engine ---------- */
/* A section draws from a pool of units (a single question, or a set of questions sharing a passage).
   After each answer the target difficulty moves up (correct) or down (wrong); the next unit is the
   unused one closest to the target that still fits the remaining question count. */
function units(ids) {
  const out = [], seenSet = {};
  ids.forEach(id => { const q = BY[id]; if (!q) return;
    if (q.set) { if (seenSet[q.set]) { seenSet[q.set].push(id); return; } seenSet[q.set] = [id]; out.push(seenSet[q.set]); }
    else out.push([id]); });
  return out;
}
function poolFor(sec) {
  const f = S.current.form;
  if (f != null && D.forms[f]) return D.forms[f][sec];
  const seen = new Set(S.seen[sec]);
  const all = D[sec].map(q => q.id).sort(() => Math.random() - 0.5);
  return all.filter(id => !seen.has(id)).concat(all.filter(id => seen.has(id)));
}
function nextUnit(sec) {
  const T = S.current, X = T.sec;
  const left = SEC[sec].n - X.ids.length; if (left <= 0) return null;
  const used = new Set(X.ids);
  const us = units(X.pool).filter(u => !u.some(id => used.has(id)) && u.length <= left);
  if (!us.length) return null;
  const avg = u => u.reduce((s, id) => s + BY[id].diff, 0) / u.length;
  /* keep the section mix: Verbal about half Reading Comprehension; DI all five types */
  const dom = {}; X.ids.forEach(id => { const d = BY[id].domain; dom[d] = (dom[d] || 0) + 1; });
  const need = d => { const share = sec === "v" ? { "Critical Reasoning": 0.45, "Reading Comprehension": 0.55 } : sec === "di" ? { "Data Sufficiency": 0.35, "Multi-Source Reasoning": 0.15, "Table Analysis": 0.15, "Graphics Interpretation": 0.15, "Two-Part Analysis": 0.2 } : null;
    return share ? (dom[d] || 0) / Math.max(1, X.ids.length) - share[d] : 0; };
  const score = u => Math.abs(avg(u) - X.level) + 1.5 * need(BY[u[0]].domain) + (u.length > 1 && left - u.length < 0 ? 9 : 0) + Math.random() * 0.3;
  return us.sort((a, b) => score(a) - score(b))[0];
}
let TIMER = null, hideTime = false;
const DIR = {
  q: `<p><b>Problem Solving.</b> Solve the problem and indicate the best of the answer choices given.</p><p><b>Numbers:</b> All numbers used are real numbers.</p><p><b>Figures:</b> A figure accompanying a problem solving question is intended to provide information useful in solving the problem. Figures are drawn as accurately as possible, except when it is stated in a specific problem that the figure is not drawn to scale. Straight lines may sometimes appear jagged. All figures lie in a plane unless otherwise indicated.</p><p>A calculator is <b>not</b> available in this section.</p>`,
  v: `<p><b>Critical Reasoning.</b> For these questions, select the best of the answer choices given.</p><p><b>Reading Comprehension.</b> The questions in this group are based on the content of a passage. After reading the passage, choose the best answer to each question. Answer all questions following the passage on the basis of what is stated or implied in the passage.</p>`,
  di: `<p>Data Insights questions ask you to use data presented in text, tables and graphics to solve problems. Question types: Data Sufficiency, Multi-Source Reasoning, Table Analysis, Graphics Interpretation and Two-Part Analysis.</p>
   <p><b>Data Sufficiency.</b> Each question consists of a question and two statements, labeled (1) and (2). Using the data given in the statements, plus your knowledge of mathematics and everyday facts (such as the number of days in a leap year or the meaning of the word <i>counterclockwise</i>), decide whether the data given are sufficient for answering the question and then indicate one of the following answer choices:</p><ol type="A">${DS_OPTS.map(o => `<li>${o}</li>`).join("")}</ol>
   <p>Numbers: All numbers used are real numbers. A figure accompanying a data sufficiency problem will conform to the information given in the question but will not necessarily conform to the additional information given in statements (1) and (2).</p>
   <p>An on-screen calculator is available in this section.</p>`
};
function showDirections() {
  const m = document.createElement("div"); m.className = "modal-bg"; m.id = "dirModal";
  m.innerHTML = `<div class="modal wide dirs"><h2>Directions</h2>${DIR[S.current.secs[S.current.si]]}<p style="text-align:right"><button class="btn" onclick="document.getElementById('dirModal').remove()">Close</button></p></div>`;
  document.body.appendChild(m);
}
const ORDERS = [["q", "v", "di"], ["q", "di", "v"], ["v", "q", "di"], ["v", "di", "q"], ["di", "q", "v"], ["di", "v", "q"]];
function startTest(which, form) {
  if (S.current && !confirm("A test is already in progress. Discard it and start a new one?")) return;
  S.current = { secs: which === "full" ? ORDERS[0].slice() : [which], si: -1, done: [], started: stamp(), form: form == null ? null : form, brkAfter: 0, brk: false };
  save(); preTest();
}
function resumeTest() { const T = S.current; if (T.si < 0) return preTest(); if (T.brk) return showBreak(); if (!T.sec.began) return sectionIntro(); if (T.sec.phase === "review") return showEdit(); showQ(); }
function preTest() {
  setExam(true); const T = S.current, full = T.secs.length === 3;
  const title = T.form != null ? `GMAT Model Test ${T.form + 1}` : full ? "GMAT Practice Exam" : `${SEC[T.secs[0]].name} Section Test`;
  const sel = full ? `<h3>Select your section order</h3><p>${ORDERS.map((o, i) => `<label class="ordl"><input type="radio" name="ord" ${T.secs.join() === o.join() ? "checked" : ""} onclick="S.current.secs=${esc(JSON.stringify(o))};save()"> ${o.map(s => SEC[s].name).join(" → ")}</label>`).join("<br>")}</p>
     <h3>Optional 10-minute break</h3><p><label><input type="radio" name="brk" ${T.brkAfter === 1 ? "checked" : ""} onclick="S.current.brkAfter=1;save()"> After the first section</label> &nbsp; <label><input type="radio" name="brk" ${T.brkAfter === 2 ? "checked" : ""} onclick="S.current.brkAfter=2;save()"> After the second section</label> &nbsp; <label><input type="radio" name="brk" ${!T.brkAfter ? "checked" : ""} onclick="S.current.brkAfter=0;save()"> No break</label></p>` : "";
  $("#app").innerHTML = `<div class="topbar"><div class="brand">${title}</div></div><div class="content">
   <h2>Exam overview</h2>
   <table class="om"><tr><th>Section</th><th>Questions</th><th>Time</th></tr>${T.secs.map(s => `<tr><td>${SEC[s].name}</td><td>${SEC[s].n}</td><td>${SEC[s].min} minutes</td></tr>`).join("")}${full ? `<tr><td>Optional break</td><td></td><td>10 minutes</td></tr>` : ""}</table>
   <h3>How this exam works</h3><ul>
   <li><b>Computer adaptive:</b> the difficulty of each question depends on your earlier answers in the section.</li>
   <li><b>One question at a time:</b> you must answer each question to move on. Use <b>Bookmark</b> to flag questions you want to see again.</li>
   <li><b>Question Review &amp; Edit:</b> if you finish a section with time left, you can review any question and <b>change up to 3 answers</b> in that section.</li>
   <li><b>Incomplete sections are penalized:</b> unanswered questions count against you, so pace yourself (about 2 minutes per question).</li>
   <li><b>Calculator:</b> only in Data Insights. <b>Voice announcements</b> are read aloud. <label><input type="checkbox" ${S.voice === false ? "" : "checked"} onchange="S.voice=this.checked;save()"> Voice announcements</label></li></ul>
   ${sel}
   <p><button class="btn" onclick="nextSection()">Begin</button> <button class="btn alt" onclick="S.current=null;save();home()">Cancel</button></p></div>`;
}
function nextSection() {
  const T = S.current; T.si += 1;
  if (T.si >= T.secs.length) return finish();
  const sec = T.secs[T.si];
  T.sec = { sec, pool: poolFor(sec), ids: [], ans: {}, orig: {}, mark: {}, level: 2, left: SEC[sec].min * 60, began: false, phase: "q", edits: 0, cur: 0 };
  const u = nextUnit(sec); if (u) T.sec.ids.push(...u);
  save(); sectionIntro();
}
function sectionIntro() {
  const T = S.current, X = T.sec; setExam(true); calc.hide();
  $("#app").innerHTML = `<div class="topbar"><div class="brand">${SEC[X.sec].name}</div></div><div class="content">
   <h2>${SEC[X.sec].name} Instructions</h2><p class="note">${SEC[X.sec].n} questions · ${SEC[X.sec].min} minutes</p>${DIR[X.sec]}
   <p><button class="btn" onclick="S.current.sec.began=true;save();showQ()">Start section</button></p></div>`;
  announce(`${SEC[X.sec].name} section. ${SEC[X.sec].n} questions. You have ${SEC[X.sec].min} minutes. The timer starts when you begin.`);
}
function topbar(X, label) {
  return `<div class="topbar"><div class="brand">GMAT · ${SEC[X.sec].name}</div><div class="tbtns">
    <span class="timer ${X.left < 300 ? "low" : ""} ${hideTime && X.left >= 300 ? "hidden" : ""}" id="tm">⏱ ${fmt(X.left)}</span><button class="tb ghost" onclick="hideTime=!hideTime;${label}">${hideTime ? "Show time" : "Hide time"}</button>
    <span class="qcount">${Math.min(X.cur + 1, SEC[X.sec].n)} of ${SEC[X.sec].n}</span>${X.sec === "di" ? `<button class="tb" onclick="calc.toggle()">Calculator</button>` : ""}<button class="tb ghost" onclick="showDirections()">Directions</button><button class="tb ghost" onclick="quitTest()">Quit</button></div></div>`;
}
function startTimer(redraw) {
  clearInterval(TIMER);
  TIMER = setInterval(() => {
    const T = S.current; if (!T || T.brk || !T.sec) return clearInterval(TIMER);
    const X = T.sec; X.left -= 1; const el = $("#tm"); if (el) { el.textContent = "⏱ " + fmt(X.left); el.classList.toggle("low", X.left < 300); if (X.left < 300) el.classList.remove("hidden"); }
    if (X.left === 300) { announce("Five minutes remaining in this section."); toast("5 minutes remaining"); }
    if (X.left === 60) toast("1 minute remaining");
    if (X.left % 5 === 0) save();
    if (X.left <= 0) { clearInterval(TIMER); announce("Time is up for this section."); endSection(true); }
  }, 1000);
}
function showQ() {
  setExam(true);
  const T = S.current, X = T.sec, id = X.ids[X.cur], q = BY[id];
  if (!q) return endSection(false);
  CTX = { q, locked: false, tab: (CTX && CTX.q && CTX.q.set === q.set) ? CTX.tab : 0, get: () => X.ans[id],
    set: v => { X.ans[id] = v; save(); showQ(); }, redraw: () => showQ() };
  $("#app").innerHTML = topbar(X, "showQ()") + `<div class="content wide">${questionHTML(q, X.ans[id], false)}</div>
   <div class="gbar"><button class="tb ${X.mark[id] ? "on" : ""}" onclick="S.current.sec.mark['${id}']=!S.current.sec.mark['${id}'];save();showQ()">${X.mark[id] ? "🔖 Bookmarked" : "🔖 Bookmark"}</button><button class="btn" onclick="nextQ()">Next ›</button></div>`;
  calc.allowXfer(false); startTimer();
}
function nextQ() {
  const T = S.current, X = T.sec, id = X.ids[X.cur], q = BY[id];
  if (!answered(q, X.ans[id])) return alert("You must answer this question before moving on.");
  X.orig[id] = X.ans[id];
  /* adaptive step after each answer (sets move together) */
  const lastOfUnit = !q.set || X.ids[X.cur + 1] == null || BY[X.ids[X.cur + 1]].set !== q.set;
  X.level = Math.max(1, Math.min(3, X.level + (correct(q, X.ans[id]) ? 0.4 : -0.4)));
  if (X.cur + 1 >= X.ids.length && lastOfUnit) { const u = nextUnit(X.sec); if (u) X.ids.push(...u); }
  if (X.cur + 1 >= X.ids.length) { save(); return endSection(false); }
  X.cur += 1; save(); showQ(); scrollTo(0, 0);
}
function endSection(timeUp) {
  const T = S.current, X = T.sec; clearInterval(TIMER);
  if (!timeUp && X.left > 0 && X.ids.length) { X.phase = "review"; save(); return showEdit(); }
  closeSection();
}
function showEdit(openId) {
  setExam(true);
  const T = S.current, X = T.sec;
  if (openId) {
    const q = BY[openId];
    CTX = { q, locked: X.edits >= 3 && X.ans[openId] === X.orig[openId], tab: 0, get: () => X.ans[openId],
      set: v => { const was = X.ans[openId] !== undefined && JSON.stringify(X.ans[openId]) !== JSON.stringify(X.orig[openId]);
        const will = JSON.stringify(v) !== JSON.stringify(X.orig[openId]);
        if (!was && will && X.edits >= 3) return alert("You have already changed 3 answers in this section.");
        X.ans[openId] = v; X.edits = Object.keys(X.orig).filter(k => JSON.stringify(X.ans[k]) !== JSON.stringify(X.orig[k])).length; save(); showEdit(openId); },
      redraw: () => showEdit(openId) };
    $("#app").innerHTML = topbar(X, `showEdit('${openId}')`) + `<div class="content wide"><p class="note">Review &amp; Edit · answer changes used: <b>${X.edits}</b> of 3</p>${questionHTML(q, X.ans[openId], false)}</div>
      <div class="gbar"><span></span><button class="btn" onclick="showEdit()">Return to Review</button></div>`;
    return startTimer();
  }
  $("#app").innerHTML = topbar(X, "showEdit()") + `<div class="content"><h2>Question Review &amp; Edit</h2>
    <p class="note">You may review any question and change up to <b>3</b> answers before time runs out. Changes used: <b>${X.edits}</b> of 3.</p>
    <table class="hist"><tr><th>Question</th><th>Bookmarked</th><th>Changed</th><th></th></tr>${X.ids.map((id, i) => `<tr><td>Question ${i + 1}</td><td>${X.mark[id] ? "🔖" : ""}</td><td>${JSON.stringify(X.ans[id]) !== JSON.stringify(X.orig[id]) ? "✎" : ""}</td><td><button class="btn alt" onclick="showEdit('${id}')">Review</button></td></tr>`).join("")}</table>
    <p><button class="btn warn" onclick="if(confirm('End this section? You cannot return to it.'))closeSection()">End section review</button></p></div>`;
  startTimer();
}
function closeSection() {
  const T = S.current, X = T.sec; clearInterval(TIMER); calc.hide();
  T.done.push({ sec: X.sec, ids: X.ids.slice(), ans: X.ans, edits: X.edits, left: X.left });
  T.sec = null;
  if (T.si + 1 < T.secs.length && T.brkAfter === T.si + 1) { T.brk = true; T.brkLeft = 600; save(); announce("Your optional 10-minute break starts now."); return showBreak(); }
  if (T.si + 1 < T.secs.length) { save(); return interstitial("Section complete", `Your answers have been saved. Next: ${SEC[T.secs[T.si + 1]].name}.`, "nextSection()"); }
  finish();
}
function toast(msg) { const d = document.createElement("div"); d.className = "toast"; d.textContent = msg; document.body.appendChild(d); setTimeout(() => d.remove(), 6000); }
function interstitial(title, text, next) {
  setExam(true); calc.hide();
  $("#app").innerHTML = `<div class="topbar"><div class="brand">GMAT Practice</div></div><div class="content center"><h2>${title}</h2><p>${text}</p><button class="btn" onclick="${next}">Continue</button></div>`;
}
function showBreak() {
  setExam(true); calc.hide(); clearInterval(TIMER);
  const T = S.current;
  $("#app").innerHTML = `<div class="topbar"><div class="brand">Optional Break</div></div><div class="content center"><p class="small">Break time remaining:</p><p class="timer big" id="bt">${fmt(T.brkLeft)}</p><h2>Optional 10-minute break</h2>
    <p>On test day, if your break runs over 10 minutes, the extra time is taken from your next section.</p><p>Next: ${SEC[T.secs[T.si + 1]].name}.</p>
    <button class="btn" onclick="S.current.brk=false;save();nextSection()">End break and continue</button></div>`;
  TIMER = setInterval(() => { T.brkLeft -= 1; const el = $("#bt"); if (el) el.textContent = fmt(T.brkLeft); if (T.brkLeft === 60) announce("One minute of break time remains."); if (T.brkLeft <= 0) { clearInterval(TIMER); T.brk = false; save(); announce("Your break is over."); nextSection(); } }, 1000);
}

/* ---------- scoring (estimate) ---------- */
function secScore(d) {
  const n = SEC[d.sec].n; let pts = 0, max = 0, dsum = 0;
  d.ids.forEach(id => { const q = BY[id], w = 0.6 + 0.4 * q.diff; max += w; dsum += q.diff; if (correct(q, d.ans[id])) pts += w; });
  const miss = Math.max(0, n - d.ids.filter(id => answered(BY[id], d.ans[id])).length);
  const p = max ? pts / max : 0, ad = d.ids.length ? (dsum / d.ids.length - 1) / 2 : 0;
  return Math.max(60, Math.min(90, Math.round(60 + 30 * (0.65 * p + 0.35 * ad) - miss * 0.8)));
}
function total(scores) { const s = scores.reduce((a, b) => a + b, 0); return Math.max(205, Math.min(805, 205 + Math.round((s - 180) / 90 * 60) * 10)); }
function finish() {
  const T = S.current;
  const res = { date: stamp(), form: T.form, secs: T.secs, done: T.done.map(d => Object.assign({}, d, { score: secScore(d), right: d.ids.filter(id => correct(BY[id], d.ans[id])).length })) };
  if (res.done.length === 3) res.total = total(res.done.map(d => d.score));
  S.history.unshift(res); announce("You have completed the exam.");
  T.done.forEach(d => { S.seen[d.sec] = [...new Set(S.seen[d.sec].concat(d.ids))]; });
  S.current = null; save(); calc.hide(); showResult(0);
}
function quitTest() { if (confirm("Quit this test? Answers in this test will be lost.")) { clearInterval(TIMER); S.current = null; save(); calc.hide(); home(); } }
function showResult(h) {
  setExam(false);
  const r = S.history[h];
  const rows = r.done.map((d, di) => d.ids.map((id, i) => { const q = BY[id], a = d.ans[id], ok = correct(q, a);
    return `<tr class="row" onclick="reviewItem(${h},${di},${i})"><td>${d.sec.toUpperCase()}-${i + 1}</td><td>${esc(q.domain)}<br><span class="small">${esc(q.skill)}</span></td><td><span class="tag d${q.diff}">${DIFF[q.diff]}</span></td><td>${ok ? `<span class="tag ok">Correct</span>` : `<span class="tag no">${answered(q, a) ? "Incorrect" : "Blank"}</span>`}</td></tr>`; }).join("")).join("");
  const dom = {}; r.done.forEach(d => d.ids.forEach(id => { const q = BY[id], k = q.domain; dom[k] = dom[k] || [0, 0]; dom[k][1]++; if (correct(q, d.ans[id])) dom[k][0]++; }));
  $("#app").innerHTML = `<div class="topbar"><div class="brand">Result · ${r.date}</div><div class="tbtns"><button class="tb" onclick="home()">Home</button></div></div>
   <div class="content"><h2>Your result${r.total ? `: <span class="big">${r.total}</span> <span class="small">(estimate, scale 205 to 805)</span>` : ""}</h2>
   <table class="hist"><tr><th>Section</th><th>Correct</th><th>Estimated score (60 to 90)</th></tr>${r.done.map(d => `<tr><td><b>${SEC[d.sec].name}</b></td><td>${d.right}/${d.ids.length}</td><td>${d.score}</td></tr>`).join("")}</table>
   <p class="note">Scores are estimates from your accuracy and the difficulty you reached. Official GMAT scores use GMAC's scoring; use the official practice exams for a score you can rely on.</p>
   <h3>By question type</h3><table class="hist"><tr><th>Type</th><th>Correct</th></tr>${Object.entries(dom).map(([k, [a, b]]) => `<tr><td>${esc(k)}</td><td>${a}/${b}</td></tr>`).join("")}</table>
   <p class="note">Click any row for the full explanation and বাংলা অর্থ.</p>
   <table class="review"><tr><th>#</th><th>Topic</th><th>Level</th><th>Result</th></tr>${rows}</table></div>`;
  scrollTo(0, 0);
}
function reviewItem(h, di, i) {
  setExam(false);
  const d = S.history[h].done[di], q = BY[d.ids[i]], a = d.ans[q.id];
  CTX = { q, locked: true, tab: (CTX && CTX.q && CTX.q.set === q.set) ? CTX.tab : 0, get: () => a, set() {}, redraw: () => reviewItem(h, di, i) };
  $("#app").innerHTML = `<div class="topbar"><div class="brand">Review · ${SEC[d.sec].name}, Question ${i + 1}</div><div class="tbtns">
    <button class="tb" onclick="showResult(${h})">Result</button><button class="tb" ${i === 0 ? "disabled" : ""} onclick="reviewItem(${h},${di},${i - 1})">Back</button><button class="tb" ${i === d.ids.length - 1 ? "disabled" : ""} onclick="reviewItem(${h},${di},${i + 1})">Next</button></div></div>
    <div class="content wide">${questionHTML(q, a, true)}${feedbackHTML(q, a)}</div>`;
  scrollTo(0, 0);
}

/* ---------- practice ---------- */
let P = { sec: "q", dom: "all", skill: "all", diff: "all", stat: "all", i: 0 };
function practice(sec, dom, skill) { P = Object.assign(P, { sec, dom: dom || "all", skill: skill || "all", i: 0 }); showPractice(); }
function pList() {
  return D[P.sec].filter(q => { const st = S.practice[q.id];
    if (P.dom !== "all" && q.domain !== P.dom) return false;
    if (P.skill !== "all" && q.skill !== P.skill) return false;
    if (P.diff !== "all" && String(q.diff) !== P.diff) return false;
    if (P.stat === "new" && st && st.checked) return false;
    if (P.stat === "wrong" && !(st && st.checked && !st.ok)) return false;
    if (P.stat === "right" && !(st && st.checked && st.ok)) return false;
    return true; });
}
function showPractice() {
  setExam(false);
  const list = pList(); if (P.i >= list.length) P.i = Math.max(0, list.length - 1);
  const q = list[P.i], st = q ? (S.practice[q.id] = S.practice[q.id] || { a: null, checked: false, ok: false }) : null;
  const opt = (arr, v) => arr.map(([k, t]) => `<option value="${esc(k)}" ${k === v ? "selected" : ""}>${esc(t)}</option>`).join("");
  const skills = [...new Set(D[P.sec].filter(x => P.dom === "all" || x.domain === P.dom).map(x => x.skill))];
  const nums = list.map((x, j) => { const s = S.practice[x.id]; const c = s && s.checked ? (s.ok ? "ok" : "no") : (s && s.a != null ? "att" : ""); return `<button class="num ${c} ${j === P.i ? "cur" : ""}" onclick="P.i=${j};showPractice()">${parseInt(x.id.replace(/\D/g, ""))}</button>`; }).join("");
  const done = D[P.sec].filter(x => S.practice[x.id] && S.practice[x.id].checked), ok = done.filter(x => S.practice[x.id].ok).length;
  let main = `<div class="content"><p>No questions match these filters.</p></div>`;
  if (q) {
    CTX = { q, locked: st.checked, tab: (CTX && CTX.q && CTX.q.set && CTX.q.set === q.set) ? CTX.tab : 0, get: () => st.a, set: v => { st.a = v; save(); showPractice(); }, redraw: () => showPractice() };
    main = `<div class="content wide"><div class="subbar" style="position:static;margin:-22px -20px 16px"><span>${SEC[P.sec].name} · ${P.i + 1} of ${list.length}</span><span><span class="tag d${q.diff}">${DIFF[q.diff]}</span> ${esc(q.domain)} › ${esc(q.skill)}</span></div>
      ${questionHTML(q, st.a, st.checked)}
      <div class="pbtns"><button class="btn alt" ${P.i === 0 ? "disabled" : ""} onclick="P.i--;showPractice();scrollTo(0,0)">Previous</button>
      ${st.checked ? `<button class="btn alt" onclick="S.practice['${q.id}']={a:null,checked:false,ok:false};save();showPractice()">Try Again</button>` : `<button class="btn" onclick="pCheck()">Check Answer</button>`}
      <button class="btn alt" ${P.i >= list.length - 1 ? "disabled" : ""} onclick="P.i++;showPractice();scrollTo(0,0)">Next</button>
      ${P.sec === "di" ? `<button class="btn alt" onclick="calc.toggle()">Calculator</button>` : ""}</div>
      ${st.checked ? feedbackHTML(q, st.a) : ""}</div>`;
  }
  $("#app").innerHTML = `<div class="topbar"><div class="brand">Practice · ${SEC[P.sec].name}</div><div class="tbtns"><button class="tb" onclick="calc.hide();home()">Home</button></div></div>
   <div class="plain"><div class="side"><div class="stat"><b>${done.length}</b>/${D[P.sec].length} checked · <b>${ok}</b> correct</div><div class="barwrap"><div style="width:${100 * done.length / D[P.sec].length}%"></div></div>
   <label class="small">Type</label><select onchange="P.dom=this.value;P.skill='all';P.i=0;showPractice()">${opt([["all", "All types"]].concat(DOMAINS[P.sec].map(d => [d, d])), P.dom)}</select>
   <label class="small">Skill</label><select onchange="P.skill=this.value;P.i=0;showPractice()">${opt([["all", "All skills"]].concat(skills.map(s => [s, s])), P.skill)}</select>
   <label class="small">Level</label><select onchange="P.diff=this.value;P.i=0;showPractice()">${opt([["all", "All levels"], ["1", "Easy"], ["2", "Medium"], ["3", "Hard"]], P.diff)}</select>
   <label class="small">Status</label><select onchange="P.stat=this.value;P.i=0;showPractice()">${opt([["all", "All"], ["new", "Not checked yet"], ["wrong", "Wrong answers"], ["right", "Correct answers"]], P.stat)}</select>
   <div class="nums">${nums}</div><p class="small">Green = correct, red = wrong, gray = answered but not checked.</p></div><div class="main">${main}</div></div>`;
}
function pCheck() {
  const q = pList()[P.i], st = S.practice[q.id];
  if (!answered(q, st.a) && !confirm("You have not answered. Show the solution anyway?")) return;
  st.checked = true; st.ok = correct(q, st.a); save(); showPractice();
}

/* ---------- calculator (Data Insights only) ---------- */
const calc = (() => {
  const el = document.createElement("div"); el.id = "calc"; el.className = "calc hidden"; document.body.appendChild(el);
  let expr = "", just = false;
  el.innerHTML = `<div class="ch"><span>Calculator</span><span style="cursor:pointer" onclick="calc.hide()">✕</span></div><div class="disp"><span id="cd">0</span></div>
   <div class="keys">${["7", "8", "9", "÷", "4", "5", "6", "×", "1", "2", "3", "−", "0", ".", "%", "+", "(", ")", "√", "=", "C", "±", "⌫", "^"].map(k => `<button class="${/[0-9.]/.test(k) ? "" : "op"}" data-k="${k}">${k}</button>`).join("")}</div>`;
  const disp = () => { el.querySelector("#cd").textContent = expr || "0"; };
  const ev = () => { const s = expr.replace(/×/g, "*").replace(/÷/g, "/").replace(/−/g, "-").replace(/%/g, "/100").replace(/\^/g, "**").replace(/√\(/g, "Math.sqrt(");
    if (!/^[-+*/().\d\se]*$/.test(s.replace(/Math\.sqrt/g, ""))) return NaN; try { return Function("return (" + s + ")")(); } catch (e) { return NaN; } };
  const tidy = v => isFinite(v) ? String(parseFloat(v.toPrecision(10))) : "Error";
  el.querySelector(".keys").addEventListener("click", e => { const k = e.target.dataset.k; if (!k) return;
    if (/[0-9.(]/.test(k)) { if (just) expr = ""; expr += k; just = false; }
    else if (k === "√") { if (just) expr = ""; expr += "√("; just = false; }
    else if ("+−×÷^)%".includes(k)) { expr += k; just = false; }
    else if (k === "C") expr = ""; else if (k === "⌫") expr = expr.slice(0, -1);
    else if (k === "=") { expr = tidy(ev()); just = true; }
    else if (k === "±") { expr = expr.startsWith("−") ? expr.slice(1) : "−" + expr; }
    disp(); });
  let dx = 0, dy = 0, drag = false;
  el.querySelector(".ch").addEventListener("mousedown", e => { drag = true; dx = e.clientX - el.offsetLeft; dy = e.clientY - el.offsetTop; });
  document.addEventListener("mousemove", e => { if (drag) { el.style.left = (e.clientX - dx) + "px"; el.style.top = (e.clientY - dy) + "px"; el.style.right = "auto"; } });
  document.addEventListener("mouseup", () => (drag = false));
  return { toggle() { el.classList.toggle("hidden"); }, hide() { el.classList.add("hidden"); }, allowXfer() {} };
})();

/* ---------- home ---------- */
function modelTests() {
  if (!D.forms || !D.forms.length) return "";
  return `<div class="card"><h2>🏁 Full-length model tests</h2><div class="stat">${D.forms.length === 1 ? "One fixed exam" : D.forms.length + " fixed exams"} in the GMAT Focus format: 3 sections × 45 minutes, your choice of section order, optional break, Review &amp; Edit. No question repeats across the model tests.</div><div class="mtgrid">${D.forms.map((f, i) => {
    const last = S.history.find(x => x.form === i);
    return `<button class="mt ${last ? "done" : ""}" onclick="startTest('full', ${i})"><b>Model Test ${i + 1}</b><span class="small">${last ? (last.total ? "Score " + last.total : last.done.map(d => d.sec.toUpperCase() + " " + d.score).join(" · ")) : "not taken"}</span></button>`; }).join("")}</div></div>`;
}
function home() {
  setExam(false); clearInterval(TIMER); CTX = null;
  const icon = { q: "🔢", v: "📖", di: "📊" };
  const card = sec => { const done = D[sec].filter(x => S.practice[x.id] && S.practice[x.id].checked), ok = done.filter(x => S.practice[x.id].ok).length;
    return `<div class="card"><h2>${icon[sec]} ${SEC[sec].name}</h2><div class="stat">${D[sec].length} questions · test: ${SEC[sec].n} questions, ${SEC[sec].min} min</div>
     <div class="stat">Practice: <b>${done.length}</b>/${D[sec].length} checked, <b>${ok}</b> correct</div><div class="barwrap"><div style="width:${100 * done.length / D[sec].length}%"></div></div>
     <button class="btn" onclick="startTest('${sec}')">Section test</button><button class="btn alt" onclick="practice('${sec}')">Practice all</button></div>`; };
  const topics = sec => DOMAINS[sec].map(dm => { const its = D[sec].filter(x => x.domain === dm); if (!its.length) return "";
    const skills = [...new Set(its.map(x => x.skill))];
    return `<div class="dom"><b>${esc(dm)}</b> <span class="small">${its.length} questions</span><div>${skills.map(sk => { const n = its.filter(x => x.skill === sk), dn = n.filter(x => S.practice[x.id] && S.practice[x.id].checked), ok = dn.filter(x => S.practice[x.id].ok).length;
      return `<button class="topicbtn" onclick="practice('${sec}', ${esc(JSON.stringify(dm))}, ${esc(JSON.stringify(sk))})"><span>${esc(sk)} <span class="small">(${n.length})</span></span><span class="small">${dn.length ? ok + "/" + dn.length + " correct" : "not started"}</span></button>`; }).join("")}</div></div>`; }).join("");
  const resume = S.current ? `<div class="card" style="border-color:#C98A1B;background:#FFFBEA"><b>Test in progress</b>, started ${S.current.started}. <button class="btn" onclick="resumeTest()">Resume</button> <button class="btn alt" onclick="quitTest()">Discard</button></div>` : "";
  const hist = S.history.length ? `<table class="hist"><tr><th>Date</th><th>Test</th><th>Result</th><th></th></tr>` + S.history.map((h, k) => `<tr><td>${h.date}</td><td>${h.form != null ? "Model Test " + (h.form + 1) : h.done.map(d => SEC[d.sec].name).join(" + ")}</td><td>${h.total ? "<b>" + h.total + "</b> · " : ""}${h.done.map(d => d.sec.toUpperCase() + " " + d.score).join(" · ")}</td><td><button class="btn alt" onclick="showResult(${k})">Review</button></td></tr>`).join("") + `</table>` : `<p class="note">No tests yet.</p>`;
  $("#app").innerHTML = `<div class="topbar"><div class="brand">GMAT Practice</div><div class="tbtns"><button class="tb ghost" onclick="checkUpdate(true)">Check for updates</button><button class="tb ghost" onclick="exportData()">Save backup</button><label class="tb ghost" style="cursor:pointer">Load backup<input type="file" accept=".json" class="hidden" onchange="importData(this)"></label></div></div>
   <div class="home"><h1>GMAT Practice${D.beta ? ' <span class="betatag">Beta</span>' : ""}</h1>${D.beta ? '<p class="note"><b>Beta:</b> one full model test in the real GMAT Focus format (64 questions, 3 sections × 45 min). Take it as a timed exam, or practice each section by topic. More model tests are coming.</p>' : ""}<div id="updBox"></div>
   <p class="note">Practice for the GMAT (Focus Edition): Quantitative Reasoning (21 questions), Verbal Reasoning (23) and Data Insights (20), 45 minutes each, scored 205 to 805. Every question has a full solution, why each option is right or wrong, and বাংলা অর্থ. Questions are original practice items, not official GMAC questions.</p>
   ${resume}${modelTests()}${D.beta ? "" : `<div class="card"><h2>📝 Random full exam</h2><div class="stat">A new adaptive exam from the whole question bank · 2 hours 15 minutes plus optional break</div><button class="btn" onclick="startTest('full')">Start random full exam</button></div>`}
   <div class="cards">${card("q")}${card("v")}${card("di")}</div>
   <h3>Practice by topic</h3><p class="note">Pick a skill to practice only that question type.</p>
   <div class="cards">${["q", "v", "di"].map(s => `<div class="card"><h2>${icon[s]} ${SEC[s].name}</h2>${topics(s)}</div>`).join("")}</div>
   <h3>History</h3>${hist}
   <p class="note" style="margin-top:24px">Tip: use <b>Save backup</b> now and then. Progress lives in this browser only. <button class="linkbtn" onclick="if(confirm('Delete ALL saved progress?')&&confirm('Are you sure?')){S=blank();save();home()}">Reset all progress</button></p>
   ${coffeeFooter()}</div>`;
}
function exportData() {
  const d = new Date(), p = n => String(n).padStart(2, "0");
  const name = `gmat_progress_${d.getFullYear()}${p(d.getMonth() + 1)}${p(d.getDate())}_${p(d.getHours())}${p(d.getMinutes())}${p(d.getSeconds())}.json`;
  const url = URL.createObjectURL(new Blob([JSON.stringify(S, null, 1)], { type: "application/json" }));
  const a = document.createElement("a"); a.href = url; a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(url), 2000);
}
function importData(inp) {
  const f = inp.files[0]; if (!f) return; const r = new FileReader();
  r.onload = () => { try { const x = JSON.parse(r.result); if (!x.practice || !x.history) throw new Error("not a progress file"); if (confirm("Replace current progress with this backup?")) { S = Object.assign(blank(), x); save(); home(); } } catch (e) { alert("Could not load: " + e.message); } };
  r.readAsText(f);
}

/* ---------- support (buy me a coffee) ---------- */
const SUPPORT = { url: "https://app.airtm.com/send-or-request/send", to: "debapriyoguha@gmail.com" };
function coffeeFooter() { return `<div class="coffee-foot"><button class="coffee-btn" onclick="openCoffee()">☕ Buy me a coffee</button><div class="small">Found this app useful? A small coffee keeps it growing.</div></div>`; }
function openCoffee() {
  closeCoffee(); const m = document.createElement("div"); m.id = "coffeeModal"; m.className = "modal-bg"; m.onclick = e => { if (e.target === m) closeCoffee(); };
  m.innerHTML = `<div class="modal" role="dialog" aria-label="Buy me a coffee"><button class="modal-x" onclick="closeCoffee()" title="Close">✕</button>
    <h2>☕ Buy me a coffee</h2><p>If this app helped your preparation, you can send any amount in one of two ways.</p><h3 class="opt1">From anywhere: Airtm</h3>
    <ol><li>Open Airtm Send: <a class="btn" href="${SUPPORT.url}" target="_blank" rel="noopener">Open Airtm ↗</a></li>
    <li>Send to this email:<div class="copyrow"><code>${SUPPORT.to}</code> <button class="btn alt" onclick="copyCoffee(this)">Copy</button></div></li><li>Choose any amount and confirm.</li></ol>
    <h3 class="opt2">From Bangladesh: Bangla QR</h3><p class="small">Scan with bKash, any bank app, Nagad, Rocket or any other app that supports Bangla QR, then choose Send Money.</p><img class="qrimg" src="assets/bangla-qr.png" alt="Bangla QR code for bKash Send Money">
    <p class="small verify">To check: the receiver is <b>Deba Priyo Guha</b> (bKash <b>01820886459</b>). Please make sure these match before you send.</p>
    <p class="small">Thank you for your support!</p></div>`;
  document.body.appendChild(m);
}
function closeCoffee() { const m = document.getElementById("coffeeModal"); if (m) m.remove(); }
function copyCoffee(b) {
  const done = () => { b.textContent = "Copied ✓"; setTimeout(() => (b.textContent = "Copy"), 1500); };
  const fallback = () => { const t = document.createElement("textarea"); t.value = SUPPORT.to; document.body.appendChild(t); t.select(); try { document.execCommand("copy"); done(); } catch (e) { alert("Copy this email: " + SUPPORT.to); } t.remove(); };
  try { if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(SUPPORT.to).then(done, fallback); else fallback(); } catch (e) { fallback(); }
}
document.addEventListener("keydown", e => { if (e.key === "Escape") closeCoffee(); });

/* ---------- update checker ---------- */
const APP_VERSION = "2026.12.20.1";
const ONLINE_URL = "https://debapriyoguha.github.io/gmat/";
const ZIP_URL = "https://github.com/DebaPriyoGuha/gmat/releases/latest/download/gmat-practice.zip";
function isOnlineCopy() { return location.protocol === "https:" && location.hostname.endsWith("github.io"); }
async function checkUpdate(manual) {
  const box = document.getElementById("updBox");
  if (isOnlineCopy()) { if (manual && box) box.innerHTML = `<div class="upd ok">You are using the online version, which is always the latest (version ${APP_VERSION}).</div>`; return; }
  if (manual && box) box.innerHTML = `<div class="upd">Checking for updates…</div>`;
  try {
    const r = await fetch(ONLINE_URL + "version.json?t=" + Date.now(), { cache: "no-store" }); const v = await r.json(); if (!box) return;
    if (v.version > APP_VERSION) box.innerHTML = `<div class="upd new"><b>A new version is available</b> (${v.version}; you have ${APP_VERSION}). ${v.notes || ""}<br><a class="btn" href="${ZIP_URL}">⬇ Download latest (ZIP)</a> <a class="btn alt" href="${ONLINE_URL}" target="_blank" rel="noopener">Open online version</a><div class="small">Before replacing your folder, click <b>Save backup</b>.</div></div>`;
    else if (manual) box.innerHTML = `<div class="upd ok">You have the latest version (${APP_VERSION}).</div>`;
  } catch (e) { if (manual && box) box.innerHTML = `<div class="upd">Could not check for updates (no internet?). Latest version: <a href="${ZIP_URL}">ZIP</a>.</div>`; }
}
window.addEventListener("beforeunload", save);
home();
setTimeout(() => checkUpdate(false), 800);
