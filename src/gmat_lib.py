"""Helpers for GMAT practice items.
Item: sec (q|v|di), kind (mc|ds|multi), diff 1-3, domain, skill, q, solve, expl, bn, optional concept/traps/why.
mc: opts (5), ans (index). ds: s1, s2, ans (index into the fixed DS choices). multi: subs [{p, opts, ans}], layout (yn|tp|dd), cols, text."""
from fractions import Fraction as F

L = "ABCDE"

def num(x, unit=""):
    """Pretty number: integer, short decimal or a/b; minus sign U+2212; optional unit ($ prefix, % suffix)."""
    x = F(x).limit_denominator(100000)
    if x.denominator == 1: s = f"{abs(x.numerator):,}"
    elif x.denominator in (2, 4, 5, 8, 10, 20, 25, 40, 50, 100, 200, 1000): s = f"{abs(float(x)):,.4f}".rstrip("0").rstrip(".")
    else: s = f"{abs(x.numerator)}/{x.denominator}"
    s = ("−" if x < 0 else "") + s
    return ("$" + s if unit == "$" else s + unit) if unit else s

def mc(sec, diff, dom, skill, q, right, wrongs, solve, expl, bn, concept=None, traps=None, unit="", numeric=True):
    """right: value (numeric) or text; wrongs: list of (value, reason). Numeric options are sorted ascending."""
    seen, opts = set(), []
    key = (lambda v: num(v, unit)) if numeric else (lambda v: v)
    for v, why in [(right, "Correct.")] + list(wrongs):
        k = key(v)
        if k in seen: continue
        seen.add(k); opts.append((v, k, why))
        if len(opts) == 5: break
    step = 1
    while numeric and len(opts) < 5:
        v = F(right) + step * max(1, abs(F(right)) // 5 or 1); step = -step if step > 0 else -step + 1
        k = key(v)
        if k not in seen: seen.add(k); opts.append((v, k, "A computation slip; recheck each step."))
    if numeric: opts.sort(key=lambda t: F(t[0]))
    d = dict(sec=sec, kind="mc", diff=diff, domain=dom, skill=skill, q=q, opts=[k for _, k, _ in opts],
             ans=[k for _, k, _ in opts].index(key(right)), why=[w for _, _, w in opts], solve=solve, expl=expl, bn=bn)
    if not numeric: d["shuffle"] = True
    if concept: d["concept"] = concept
    if traps: d["traps"] = traps
    return d

def ds(diff, skill, q, s1, s2, ans, solve, expl, bn, concept=None, traps=None, why=None):
    """ans: 'A'..'E' (fixed Data Sufficiency answer choices)."""
    d = dict(sec="di", kind="ds", diff=diff, domain="Data Sufficiency", skill=skill, q=q, s1=s1, s2=s2, ans=L.index(ans),
             solve=solve, expl=expl, bn=bn,
             concept=concept or "Data Sufficiency: test (1) alone, then (2) alone, then together only if both fail. You only need to know IF the question can be answered, not the answer itself.")
    if why: d["why"] = why
    if traps: d["traps"] = traps
    return d

def multi(sec, diff, dom, skill, q, subs, layout, solve, expl, bn, cols=None, text=None, concept=None, subwhy=None, fig=None):
    d = dict(sec=sec, kind="multi", diff=diff, domain=dom, skill=skill, q=q, subs=[dict(p=p, opts=o, ans=a) for p, o, a in subs],
             layout=layout, solve=solve, expl=expl, bn=bn)
    if cols: d["cols"] = cols
    if text: d["text"] = text
    if concept: d["concept"] = concept
    if subwhy: d["subwhy"] = subwhy
    if fig: d["fig"] = fig
    return d

def table(head, rows):
    return "<table class='data'><tr>" + "".join(f"<th>{h}</th>" for h in head) + "</tr>" + "".join(
        "<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table>"
