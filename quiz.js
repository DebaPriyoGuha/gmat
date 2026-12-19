/* Beta starter-set engine: window.QUIZ = {title, intro, items:[{sec, q, opts, ans, why}]} . Progress in localStorage. */
(function () {
  const Q = window.QUIZ, KEY = "beta_" + Q.id, $ = s => document.querySelector(s);
  let S = JSON.parse(localStorage.getItem(KEY) || "{}"); S.ans = S.ans || {};
  const save = () => localStorage.setItem(KEY, JSON.stringify(S));
  const esc = s => String(s).replace(/[&<>]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
  function render() {
    const done = Object.keys(S.ans).length, right = Q.items.filter((it, i) => S.ans[i] === it.ans).length;
    $("#score").textContent = `${done}/${Q.items.length} answered · ${right} correct`;
    $("#list").innerHTML = Q.items.map((it, i) => {
      const a = S.ans[i], shown = a !== undefined;
      return `<div class="item"><div class="sec">${esc(it.sec)} · Question ${i + 1}</div><div class="q">${it.q}</div>
      <div class="opts">${it.opts.map((o, k) => `<button data-i="${i}" data-k="${k}" class="${shown ? (k === it.ans ? "ok" : k === a ? "bad" : "") : ""}" ${shown ? "disabled" : ""}>${String.fromCharCode(65 + k)}. ${o}</button>`).join("")}</div>
      ${shown ? `<div class="why"><b>${a === it.ans ? "Correct." : "Not quite. The answer is " + String.fromCharCode(65 + it.ans) + "."}</b> ${it.why}</div>` : ""}</div>`;
    }).join("");
    document.querySelectorAll(".opts button").forEach(b => b.onclick = () => { S.ans[+b.dataset.i] = +b.dataset.k; save(); render(); });
  }
  document.title = Q.title + " Practice (Beta) | Free Higher Study Tools";
  $("#title").textContent = Q.title; $("#intro").innerHTML = Q.intro;
  $("#reset").onclick = () => { if (confirm("Clear your answers for this set?")) { S = { ans: {} }; save(); render(); } };
  render();
})();
