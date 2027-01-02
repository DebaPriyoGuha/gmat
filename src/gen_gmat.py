"""Generate GMAT Focus Quant (21) and Data Insights (20) items for forms 2-20 from exact templates.
Forms 2-10 keep their original draws; a question already used in an earlier form is redrawn, so no question repeats across the 20 forms.
Forms 11-20 also use the extra templates below (QT2, DS2, TP2). Every answer is computed, most by brute force."""
import random, math
from fractions import Fraction as F
from gmat_lib import num, table

POS = [1, 3, 0, 4, 2]
def mcq(sec, diff, dom, skill, q, right, wrongs, solve, expl, bn, slot, unit=""):
    """numeric MC with sorted options and the right answer placed at POS[slot % 5]."""
    R = F(right); t = POS[slot % 5]
    pool, seen = [], {R}
    for w in wrongs:
        w = F(w)
        if w not in seen: seen.add(w); pool.append(w)
    below = sorted([w for w in pool if w < R], reverse=True); above = sorted([w for w in pool if w > R])
    k = 1
    while len(below) < t:
        v = R - k * max(1, abs(R) // 6 or 1) if R.denominator == 1 else R * (1 - F(k, 6))
        if R > 0 and v <= 0:
            v = R * (1 - F(k, 8)) if R * (1 - F(k, 8)) > 0 else None
            if v is None: t = len(below); break
        if v not in seen: seen.add(v); below.append(v)
        k += 1
    k = 1
    while len(above) < 4 - t:
        v = R + k * max(1, abs(R) // 6 or 1) if R.denominator == 1 else R * (1 + F(k, 6))
        if v not in seen: seen.add(v); above.append(v)
        k += 1
    vals = sorted(below[:t]) + [R] + above[:4 - t]
    opts = [num(v, unit) for v in vals]
    return dict(sec=sec, kind="mc", diff=diff, domain=dom, skill=skill, q=q, opts=opts, ans=opts.index(num(R, unit)),
                why=["Correct." if v == R else "Recheck each step." for v in vals], solve=solve, expl=expl, bn=bn)

# ---------------- Quant templates: fn(r, slot) -> item ----------------
def t_percent(r, s):
    p, y = r.choice([5, 12, 15, 25, 35, 40, 45, 60, 75]), r.choice([80, 120, 160, 240, 320, 480, 600])
    v = F(p * y, 100)
    return mcq("q", 1, "Arithmetic", "Percents", f"What is {p}% of {y}?", v, [F(y, p) if p else 0, v * 2, v / 2, F(p * y, 10)], f"{p}/100 × {y} = {num(v)}.", "Change the percent to a fraction of 100.", f"{y} এর {p}% = {num(v)}।", s)
def t_avg(r, s):
    n = r.randint(4, 6); m = r.randint(10, 30); known = [m + r.randint(-6, 6) for _ in range(n - 1)]
    v = n * m - sum(known)
    return mcq("q", 1, "Arithmetic", "Averages", f"The average of {n} numbers is {m}. {n - 1} of them are {', '.join(map(str, known))}. What is the remaining number?", v, [m, v + n, v - n, sum(known) // (n - 1)], f"Total = {n} × {m} = {n * m}. Remaining = {n * m} − {sum(known)} = {v}.", "Average × count = total.", f"মোট {n * m}, বাকি সংখ্যা {v}।", s)
def t_profit(r, s):
    c, p = r.choice([40, 60, 80, 120, 150, 200, 250]), r.choice([10, 20, 25, 30, 40, 50])
    v = F(c * (100 + p), 100)
    return mcq("q", 2, "Arithmetic", "Profit and loss", f"An item costs a store ${c}. The store sells it at a {p}% profit on cost. What is the selling price?", v, [c + p, F(c * (100 - p), 100), F(c * p, 100), c * 2], f"{c} × (1 + {p}/100) = {num(v)}.", "Profit percent is taken on cost.", f"বিক্রয়মূল্য {num(v)} ডলার।", s, unit="$")
def t_ratio(r, s):
    a, b = r.choice([(2, 3), (3, 4), (3, 5), (4, 5), (2, 5)]); k = r.randint(2, 6)
    extra = (b - a) * k
    return mcq("q", 2, "Arithmetic", "Ratios", f"A box holds red and blue pens in the ratio {a} : {b}. After {extra} red pens are added, the ratio is 1 : 1. How many blue pens are there?", b * k, [a * k, b * k + extra, (a + b) * k, extra], f"Red {a}k + {extra} = blue {b}k, so k = {k} and blue = {b * k}.", "Write both amounts with one multiplier k.", f"নীল কলম {b * k}টি।", s)
def t_simple(r, s):
    P, rate, t = r.choice([1000, 1500, 2000, 2500, 4000]), r.choice([3, 4, 5, 6, 8]), r.randint(2, 5)
    v = F(P * rate * t, 100)
    return mcq("q", 2, "Arithmetic", "Interest", f"What is the simple interest on ${P:,} at {rate}% per year for {t} years?", v, [F(P * rate, 100), v * 2, P + v, F(P * rate * (t - 1), 100)], f"{P} × {rate}/100 × {t} = {num(v)}.", "Simple interest is the same every year.", f"সরল সুদ {num(v)} ডলার।", s, unit="$")
def t_compound(r, s):
    P, rate = r.choice([1000, 2000, 5000, 10000]), r.choice([10, 20])
    v = F(P * (100 + rate) ** 2, 10000)
    return mcq("q", 3, "Arithmetic", "Interest", f"${P:,} earns {rate}% interest compounded once a year. What is the total after 2 years?", v, [P + F(2 * P * rate, 100), P + F(P * rate, 100), F(P * (100 + rate) ** 3, 1000000), P * 2], f"{P} × {1 + F(rate, 100)}² = {num(v)}.", "Interest is earned on interest.", f"দুই বছরে মোট {num(v)} ডলার।", s, unit="$")
def t_work(r, s):
    a, b = r.choice([(3, 6), (4, 12), (6, 12), (10, 15), (12, 24), (6, 3), (20, 30)])
    v = F(a * b, a + b)
    return mcq("q", 2, "Arithmetic", "Work rates", f"Pump A fills a tank in {a} hours and pump B fills it in {b} hours. Working together, how many hours do they need?", v, [F(a + b, 2), F(a + b), min(a, b), F(a * b, a + b) + 1], f"1/{a} + 1/{b} = {F(a + b, a * b)} tank per hour, so {num(v)} hours.", "Add rates, not times.", f"একসাথে {num(v)} ঘণ্টা।", s)
def t_speed(r, s):
    v1, v2 = r.choice([(60, 40), (30, 20), (45, 30), (50, 75), (90, 60), (40, 60)]); d = r.choice([120, 180, 240, 360])
    v = F(2 * v1 * v2, v1 + v2)
    return mcq("q", 2, "Arithmetic", "Speed", f"A cyclist rides {d} km at {v1} km/h and returns the same distance at {v2} km/h. What is the average speed for the whole trip, in km/h?", v, [F(v1 + v2, 2), max(v1, v2), min(v1, v2), v + 2], f"Time = {d}/{v1} + {d}/{v2}. Average = {2 * d} ÷ total time = {num(v)}.", "Average speed = total distance ÷ total time.", f"গড় গতি {num(v)} কিমি/ঘণ্টা।", s)
def t_count(r, s):
    a, b, N = r.choice([(2, 3), (3, 5), (2, 5), (3, 7), (4, 6)]) + (r.choice([60, 90, 100, 120, 150]),)
    l = a * b // math.gcd(a, b); v = N // a + N // b - N // l
    return mcq("q", 3, "Arithmetic", "Counting", f"How many integers from 1 to {N}, inclusive, are divisible by {a} or by {b}?", v, [N // a + N // b, N // a, N // b, v + 1], f"{N // a} + {N // b} − {N // l} (multiples of {l}) = {v}.", "Add the groups and subtract the overlap.", f"উত্তর {v}।", s)
def t_dice(r, s):
    t = r.choice([2, 3, 4, 5, 6, 8, 9, 10, 11, 12])
    ways = sum(1 for i in range(1, 7) for j in range(1, 7) if i + j == t); v = F(ways, 36)
    return mcq("q", 2, "Arithmetic", "Probability", f"Two fair six-sided dice are rolled. What is the probability that the sum is {t}?", v, [F(1, 36), F(t, 36), F(ways, 6), F(1, 6) if v != F(1, 6) else F(1, 12)], f"{ways} of the 36 outcomes give {t}, so {num(v)}.", "Count ordered pairs.", f"৩৬টির মধ্যে {ways}টি, তাই {num(v)}।", s)
def t_remainder(r, s):
    a, m = r.choice([(2, 5), (3, 5), (7, 5), (3, 7), (2, 7), (4, 5), (3, 4)]); n = r.randint(20, 99)
    v = pow(a, n, m)
    return mcq("q", 3, "Arithmetic", "Remainders", f"What is the remainder when {a}^{n} is divided by {m}?", v, [(v + 1) % m, (v + 2) % m, (m - 1 - v) % m, 0], f"Remainders of powers of {a} mod {m} repeat; {a}^{n} leaves {v}.", "Find the repeating cycle of remainders.", f"ভাগশেষ {v}।", s)
def t_linear(r, s):
    a, x, b = r.randint(2, 9), r.randint(-6, 12), r.randint(1, 20)
    return mcq("q", 1, "Algebra", "Linear equations", f"If {a}x + {b} = {a * x + b}, what is x?", x, [x + 1, -x, F(a * x + b, a), x + b], f"{a}x = {a * x}, so x = {x}.", "Undo the operations in reverse order.", f"x = {x}।", s)
def t_roots(r, s):
    r1, r2 = r.randint(-6, 7), r.randint(-6, 7)
    b, c = -(r1 + r2), r1 * r2
    def t(x, sym): return ("+ " if x >= 0 else "− ") + f"{abs(x)}{sym}"
    return mcq("q", 2, "Algebra", "Quadratics", f"What is the product of the roots of x² {t(b, 'x')} {t(c, '')} = 0?", c, [-c, r1 + r2, -(r1 + r2), c + 1], f"Roots {r1} and {r2}; product = c/a = {c}.", "Product of roots = c/a.", f"মূলগুলোর গুণফল {c}।", s)
def t_system(r, s):
    x, y = r.randint(3, 15), r.randint(1, 9)
    return mcq("q", 2, "Algebra", "Systems", f"If x + y = {x + y} and x − y = {x - y}, what is xy?", x * y, [(x + y) * (x - y), x + y, x * y + x, x * y - y], f"x = {x}, y = {y}, so xy = {x * y}.", "Add the equations to find x.", f"x = {x}, y = {y}, xy = {x * y}।", s)
def t_func(r, s):
    a, b, k = r.randint(2, 5), r.randint(-5, 6), r.randint(1, 4)
    v = a * (a * k + b) + b
    def t(x): return ("+ " if x >= 0 else "− ") + str(abs(x))
    return mcq("q", 2, "Algebra", "Functions", f"If f(x) = {a}x {t(b)}, what is f(f({k}))?", v, [a * k + b, v + a, a * a * k, v - b], f"f({k}) = {a * k + b}; f({a * k + b}) = {v}.", "Work from the inside out.", f"f(f({k})) = {v}।", s)
def t_abs(r, s):
    a, b, c = r.choice([1, 2, 3]), r.randint(-4, 4), r.randint(3, 9)
    xs = [x for x in range(-40, 41) if abs(a * x - b) < c]
    v = len(xs)
    def t(x): return ("− " if x >= 0 else "+ ") + str(abs(x))
    return mcq("q", 2, "Algebra", "Inequalities", f"How many integers x satisfy |{a if a > 1 else ''}x {t(b)}| < {c}?", v, [v + 2, v + 1, v - 1, 2 * c], f"{-c} < {a if a > 1 else ''}x {t(b)} < {c}; the integers are {xs[0]} to {xs[-1]}, so {v}.", "Turn |A| < k into −k < A < k.", f"পূর্ণসংখ্যা {v}টি।", s)
def t_seq(r, s):
    a1, c = r.randint(1, 6), r.randint(1, 3)
    a = a1
    for _ in range(3): a = 2 * a + c
    return mcq("q", 3, "Algebra", "Sequences", f"In a sequence, a₁ = {a1} and aₙ = 2aₙ₋₁ + {c} for n ≥ 2. What is a₄?", a, [(a - c) // 2, 2 * a + c, a - c, a + 2], f"Build the terms one by one to get a₄ = {a}.", "Write out each term.", f"a₄ = {a}।", s)
def t_exp(r, s):
    base, e, k = r.choice([2, 3, 5]), r.randint(3, 6), r.randint(1, 2)
    return mcq("q", 2, "Algebra", "Exponents", f"If {base}^(x + {k}) = {base ** e}, what is x?", e - k, [e, e + k, base ** (e - k), e - k - 1], f"{base ** e} = {base}^{e}, so x + {k} = {e} and x = {e - k}.", "Use the same base on both sides.", f"x = {e - k}।", s)
def t_revenue(r, s):
    B = r.choice([1, 2, 4, 5]); p0 = r.choice([10, 20, 25, 30, 40]); A = 2 * B * p0
    v = A * A // (4 * B)
    return mcq("q", 3, "Algebra", "Word problems", f"A company sells q = {A} − {B}p units at a price of p dollars. What is the greatest possible revenue p × q, in dollars?", v, [v * 2, A * p0, v - A, p0 * p0], f"R = {A}p − {B}p², greatest at p = {p0}: R = {v}.", "A downward parabola peaks midway between its zeros.", f"সর্বোচ্চ আয় {v} ডলার।", s, unit="$")
def t_ident(r, s):
    a, b = r.randint(1, 8), r.randint(1, 8)
    S, P = (a + b) ** 2, a * b
    return mcq("q", 2, "Algebra", "Identities", f"If (a + b)² = {S} and ab = {P}, what is a² + b²?", S - 2 * P, [S - P, S, S + 2 * P, S - 4 * P], f"a² + b² = {S} − 2 × {P} = {S - 2 * P}.", "(a + b)² = a² + 2ab + b².", f"a² + b² = {S - 2 * P}।", s)
def t_mix(r, s):
    x, y, p, q = r.choice([10, 20, 30]), r.choice([10, 20, 30]), r.choice([10, 20, 30]), r.choice([40, 50, 60])
    v = F(x * p + y * q, x + y)
    return mcq("q", 3, "Arithmetic", "Mixtures", f"{x} liters of a {p}% salt solution are mixed with {y} liters of a {q}% salt solution. What percent of the mixture is salt?", v, [F(p + q, 2), F(p * q, 100), v + 5, F(q - p)], f"({x}×{p} + {y}×{q})/({x} + {y}) = {num(v)}%.", "Weighted average by volume.", f"মিশ্রণে লবণ {num(v)}%।", s, unit="%")
def t_disc(r, s):
    d1, d2 = r.choice([10, 20, 25]), r.choice([10, 20, 30])
    v = 100 - F((100 - d1) * (100 - d2), 100)
    return mcq("q", 2, "Arithmetic", "Percents", f"A price is cut by {d1}% and then the new price is cut by {d2}%. What is the total percent decrease?", v, [d1 + d2, F(d1 * d2, 100), abs(d1 - d2), v + 2], f"Remaining: {F(100 - d1, 100)} × {F(100 - d2, 100)} = {F((100 - d1) * (100 - d2), 10000)}, so {num(v)}% off.", "Successive changes multiply.", f"মোট ছাড় {num(v)}%।", s, unit="%")
QT = [t_percent, t_avg, t_profit, t_ratio, t_simple, t_compound, t_work, t_speed, t_count, t_dice, t_remainder, t_mix, t_disc,
      t_linear, t_roots, t_system, t_func, t_abs, t_seq, t_exp, t_revenue, t_ident]

# ---------------- Data Insights ----------------
DS_A, DS_B, DS_C, DS_D, DS_E = range(5)
def ds_item(diff, skill, q, s1, s2, ans, solve, bn):
    return dict(sec="di", kind="ds", diff=diff, domain="Data Sufficiency", skill=skill, q=q, s1=s1, s2=s2, ans=ans, solve=solve,
                expl="Test each statement alone, then together only if both fail.", bn=bn,
                concept="Data Sufficiency: you only need to know IF the question can be answered.")
def m(x): return str(x).replace("-", "−")
def ds_set(r):
    a, b, x, y = r.randint(2, 6), r.randint(1, 9), r.randint(2, 9), r.randint(1, 8)
    while x == y: y = r.randint(1, 8)
    k, p, d = r.randint(2, 7), r.choice([40, 60, 80, 120, 150]), r.choice([10, 20, 25])
    n3 = r.randint(10, 30)
    return [
     ds_item(1, "Algebra", "What is the value of x?", f"{a}x + {b} = {a * x + b}", f"x² = {x * x}", DS_A, f"(1) gives x = {x}. (2) gives x = ±{x}.", "(১) যথেষ্ট, (২) নয়।"),
     ds_item(2, "Algebra", "What is the value of x?", "x > 0", f"x² = {k * k}", DS_C, f"(1) alone: any positive. (2) alone: ±{k}. Together: {k}.", "দুটো মিলিয়ে যথেষ্ট।"),
     ds_item(2, "Algebra", "What is the value of x?", f"{a}x = {a * x}", f"x + {b} = {x + b}", DS_D, "Each equation alone gives x.", "প্রতিটি আলাদাভাবে যথেষ্ট।"),
     ds_item(2, "Algebra", "What is the value of x?", f"x + y = {x + y}", f"x − y = {m(x - y)}", DS_C, f"Together x = {x}; each alone has two unknowns.", "দুটো মিলিয়ে যথেষ্ট।"),
     ds_item(3, "Algebra", "What is the value of x + y?", f"2x + 2y = {2 * (x + y)}", f"3x − y = {m(3 * x - y)}", DS_A, f"(1) gives x + y = {x + y}. (2) has two unknowns.", "(১) যথেষ্ট।"),
     ds_item(3, "Algebra", "What is the value of y?", f"x + y = {x + y}", f"3x + 3y = {3 * (x + y)}", DS_E, "Both statements say the same thing, so y is not fixed.", "দুটো মিলিয়েও যথেষ্ট নয়।"),
     ds_item(2, "Number properties", f"Is the integer n divisible by {k * 2}?", f"n is divisible by {k}", f"n is divisible by {4 * k}", DS_B, f"(1) {k} works and fails. (2) every multiple of {4 * k} is a multiple of {2 * k}.", "(২) যথেষ্ট।"),
     ds_item(2, "Percents", "What was the original price of the jacket?", f"After a {d}% discount, the jacket cost ${num(F(p * (100 - d), 100))}.", f"The discount was {d}%.", DS_A, f"(1) gives the price after a known discount, so the original is ${p}. (2) gives only the rate.", "(১) যথেষ্ট।"),
     ds_item(2, "Inequalities", "Is x > y?", f"x − y = {k}", "x² > y²", DS_A, "(1) x − y is positive, so yes. (2) holds for x = 3, y = 2 and for x = −3, y = 2.", "(১) যথেষ্ট।"),
     ds_item(3, "Statistics", "What is the average of three numbers a, b and c?", f"a + b = {n3}", f"c = {k}", DS_C, f"Together the sum is {n3 + k}, so the average is {num(F(n3 + k, 3))}.", "দুটো মিলিয়ে যথেষ্ট।"),
     ds_item(2, "Number properties", "Is the integer n even?", "n + 1 is odd", "3n is even", DS_D, "(1) n + 1 odd means n is even. (2) 3n even means n is even.", "প্রতিটি আলাদাভাবে যথেষ্ট।"),
     ds_item(3, "Word problems", "How many hours does it take machines A and B together to finish a job?", f"A alone takes {k} hours.", f"B alone takes {2 * k} hours.", DS_C, f"Together: 1/{k} + 1/{2 * k} gives {num(F(2 * k, 3))} hours.", "দুটো মিলিয়ে যথেষ্ট।"),
    ]
def ta_set(r, sid):
    names = r.choice([["North", "South", "East", "West", "Central"], ["Model A", "Model B", "Model C", "Model D", "Model E"], ["Store 1", "Store 2", "Store 3", "Store 4", "Store 5"]])
    rows = []
    for n in names:
        units, sales = r.randint(4, 20), r.choice(range(200, 1000, 10))
        rows.append([n, units, sales, 0])
    for row, ch in zip(rows, r.sample([-8, -5, -3, 2, 5, 8, 10, 12, 15, 20], 5)): row[3] = ch
    rows = [tuple(x) for x in rows]
    html = "<p><b>Data for 2025</b></p>" + table(["Name", "Units", "Sales ($ thousands)", "Change from 2024"], [[n, u, sl, ("+" if c > 0 else "−") + f"{abs(c)}%"] for n, u, sl, c in rows])
    per = {n: sl / u for n, u, sl, c in rows}; best = max(per, key=per.get); top_ch = max(rows, key=lambda x: x[3])[0]
    total = sum(x[2] for x in rows); med = sorted(x[2] for x in rows)[2]; grew = sum(1 for x in rows if x[3] > 0)
    thr = r.choice([total - 50, total + 50]); fake = r.choice([x[0] for x in rows if x[0] != best])
    stm = [[(f"{best} had the highest sales per unit.", 0), (f"Total sales were more than ${thr:,} thousand.", 0 if total > thr else 1), (f"{top_ch} had the largest percent change.", 0)],
           [(f"The median sales value is ${med} thousand.", 0), (f"{fake} had the highest sales per unit.", 1), (f"More than half of the rows grew from 2024.", 0 if grew >= 3 else 1)],
           [(f"Total units are {sum(x[1] for x in rows)}.", 0), (f"{rows[0][0]} sold more units than {rows[1][0]}.", 0 if rows[0][1] > rows[1][1] else 1), (f"Average sales per row is above ${med} thousand.", 0 if total / 5 > med else 1)]]
    out = []
    for i, st in enumerate(stm):
        out.append(dict(sec="di", kind="multi", diff=2 + (i == 1), domain="Table Analysis", skill="Tables", q="For each statement, choose True if it is supported by the table. Otherwise choose False.",
                        subs=[dict(p=p, opts=["True", "False"], ans=a) for p, a in st], layout="yn", cols=["True", "False"], solve="Compute each value from the table.", expl="Check only what each statement needs.", bn="সারণি থেকে যাচাই করুন।", set=sid))
    return out, html
def gi_set(r):
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]; vals = [r.choice(range(10, 60, 5)) for _ in months]
    while len(set(vals)) < 6: vals = [r.choice(range(10, 60, 5)) for _ in months]
    svg = '<svg viewBox="0 0 360 200" width="360" style="display:block;max-width:100%;margin-bottom:8px"><line x1="40" y1="170" x2="350" y2="170" stroke="#333"/>' + "".join(
        f'<rect x="{50 + i * 50}" y="{170 - n * 2.5}" width="32" height="{n * 2.5}" fill="#2b5797"/><text x="{66 + i * 50}" y="{165 - n * 2.5}" font-size="11" text-anchor="middle">{n}</text><text x="{66 + i * 50}" y="185" font-size="11" text-anchor="middle">{m}</text>'
        for i, (m, n) in enumerate(zip(months, vals))) + '<text x="5" y="15" font-size="11">Orders (hundreds)</text></svg>'
    tot = sum(vals); mx = months[vals.index(max(vals))]; mn = months[vals.index(min(vals))]
    a, b = vals[0], vals[5]; rel = "greater than" if b > a else "less than" if b < a else "equal to"
    others = [m for m in months if m != mx][:2]
    mk = lambda text, subs, sol, d: dict(sec="di", kind="multi", diff=d, domain="Graphics Interpretation", skill="Bar charts", q="The graph shows monthly orders. Use the drop-down menus to complete each statement.",
                                          subs=[dict(p="", opts=o, ans=a) for o, a in subs], layout="dd", text=text, fig=svg, solve=sol, expl="Read the bar labels carefully.", bn="লেখচিত্র থেকে মান পড়ুন।")
    tot_opts = sorted({tot, tot + 10, tot - 10}); mx_opts = [mx] + others
    return [mk("Orders in June were [[0]] orders in January.", [(["greater than", "less than", "equal to"], ["greater than", "less than", "equal to"].index(rel))], f"January {a}, June {b}.", 1),
            mk("The month with the most orders was [[0]], and the month with the fewest was [[1]].", [(mx_opts, 0), ([mn] + [m for m in months if m != mn][:2], 0)], f"Highest {mx}, lowest {mn}.", 2),
            mk("The total for January to June was [[0]] hundred orders.", [([str(x) for x in tot_opts], tot_opts.index(tot))], f"Sum = {tot}.", 2)]
def tp_set(r):
    x, y = r.randint(2, 10), r.randint(2, 10)
    while x == y: y = r.randint(2, 10)
    rows = sorted({x, y, x + 2, y + 1, abs(x - y) + 1} | {1, 12})[:5]
    if x not in rows: rows[-1] = x
    if y not in rows: rows[0] = y
    rows = sorted(set(rows)); rows = [str(v) for v in rows]
    fee, per = r.choice([20, 25, 30, 40]), r.choice([F(1, 4), F(2, 5), F(1, 2)])
    d1, d2 = 100, 200; c1, c2 = fee + per * d1, fee + per * d2
    rows2 = [num(per), num(per * 2), str(fee), str(fee + 10), str(fee - 10)]
    return [dict(sec="di", kind="multi", diff=1, domain="Two-Part Analysis", skill="Equations", q=f"x + y = {x + y} and x − y = {x - y}. Select a value for x and a value for y. Make only one selection in each column.",
                 subs=[dict(p="x", opts=rows, ans=rows.index(str(x))), dict(p="y", opts=rows, ans=rows.index(str(y)))], layout="tp", cols=["Value of x", "Value of y"],
                 solve=f"Adding gives 2x = {2 * x}, so x = {x} and y = {y}.", expl="Solve the system first.", bn=f"x = {x}, y = {y}।"),
            dict(sec="di", kind="multi", diff=2, domain="Two-Part Analysis", skill="Linear models", q=f"A rental costs a fixed fee plus a charge per kilometer. A {d1} km trip costs ${num(c1)} and a {d2} km trip costs ${num(c2)}. Select the fixed fee and the cost per kilometer.",
                 subs=[dict(p="fee", opts=rows2, ans=rows2.index(str(fee))), dict(p="per", opts=rows2, ans=rows2.index(num(per)))], layout="tp", cols=["Fixed fee ($)", "Cost per km ($)"],
                 solve=f"Extra {d2 - d1} km costs ${num(c2 - c1)}, so ${num(per)} per km; fee = {num(c1)} − {num(per * d1)} = {fee}.", expl="The difference removes the fixed fee.", bn=f"ফি {fee}, প্রতি কিমি {num(per)}।")]
def msr_set(r, sid):
    n = r.choice([20, 24, 30, 36]); budget = r.choice([9000, 10000, 12000]); tr = r.choice([25, 30, 40])
    A = r.choice([180, 200, 220, 250]); Bf, Bl = r.choice([4000, 5000, 6000]), r.choice([40, 50, 60]); Cf, Ccap = r.choice([7000, 8000, 9000]), n - 5
    costA, costB = n * A + n * tr, Bf + n * Bl + n * tr
    okA, okB = costA <= budget, costB <= budget
    html = {"tabs": [{"t": "Email", "html": f"<p><b>From the manager:</b> We are planning a training day for all {n} staff. The budget is ${budget:,} and must cover the venue, lunch and transport.</p>"},
                     {"t": "Venue quotes", "html": table(["Venue", "Price", "Lunch", "Capacity"], [["A", f"${A} per person", "Included", f"Up to {n + 20}"], ["B", f"${Bf:,} flat fee", f"${Bl} per person", f"Up to {n + 10}"], ["C", f"${Cf:,} flat fee", "Included", f"Up to {Ccap}"]])},
                     {"t": "Policy", "html": f"<p>Transport costs ${tr} per person and comes from the same budget. The venue must hold everyone.</p>"}]}
    fits = [v for v, ok in (("A", okA), ("B", okB)) if ok]
    label = " and ".join(fits) + " only" if fits else "none of them"
    opts = ["A and B only", "A only", "B only", "A, B and C", "none of them"]
    right = label if label in opts else "none of them"
    order = list(range(5)); r.shuffle(order); o = [opts[i] for i in order]
    m1 = dict(sec="di", kind="mc", diff=2, domain="Multi-Source Reasoning", skill="Combining sources", q="Which venues meet both the capacity rule and the budget, including lunch and transport?", opts=o, ans=o.index(right),
              why=["Correct." if x == right else "Check the capacity and the total cost." for x in o], solve=f"A: {n}×{A} + {n}×{tr} = {costA:,}. B: {Bf:,} + {n}×{Bl} + {n}×{tr} = {costB:,}. C is too small.", expl="Check every rule in every tab.", bn="সব শর্ত মিলিয়ে দেখুন।", set=sid)
    cheap = min(c for c, ok in ((costA, okA), (costB, okB)) if ok) if fits else min(costA, costB)
    m2 = mcq("di", 2, "Multi-Source Reasoning", "Combining sources", "What is the lowest total cost (venue, lunch and transport) among the venues that hold everyone?", min(costA, costB), [max(costA, costB), min(costA, costB) - n * tr, budget, Cf + n * tr], f"A = {costA:,}, B = {costB:,}.", "Include every cost.", "সবচেয়ে কম খরচ।", r.randint(0, 4), unit="$"); m2["set"] = sid
    return [m1, m2], html


# ================= forms 11-20: extra templates (many at the hardest level) =================
from itertools import permutations, combinations, product
from collections import Counter
import statistics
def sg(x): return ("+ " if x >= 0 else "− ") + str(abs(x))
def term(c, v):
    """signed term for polynomials: c·v with sign, coefficient 1 hidden."""
    if c == 0: return ""
    return (" + " if c > 0 else " − ") + (str(abs(c)) if abs(c) != 1 or not v else "") + v
def hrs(t): return "1 hour" if t == 1 else f"{t} hours"
def fits(v, s):
    """True if mcq can place integer answer v (options must stay >= 0) at POS[s % 5] without negative options."""
    return v >= POS[s % 5]

def t_divisors(r, s):
    a, b, c = r.randint(1, 4), r.randint(1, 3), r.randint(0, 2); N = 2 ** a * 3 ** b * 5 ** c
    odd = r.random() < 0.5; divs = [d for d in range(1, N + 1) if N % d == 0]
    fac = f"2^{a} × 3^{b}" + (f" × 5^{c}" if c else "")
    if odd:
        v = sum(1 for d in divs if d % 2); assert v == (b + 1) * (c + 1)
        return mcq("q", 3, "Arithmetic", "Number properties", f"How many positive odd divisors does {N:,} have?", v, [len(divs), b + c, v + a, (b + 1) * (c + 1) * a],
                   f"{N:,} = {fac}. An odd divisor has no factor 2, so it is 3^i" + (" × 5^j" if c else "") + f" with 0 ≤ i ≤ {b}" + (f" and 0 ≤ j ≤ {c}" if c else "") + f": {(b + 1)} × {(c + 1)} = {v}.",
                   "Drop the factor 2, then count exponent choices for the odd primes.", f"বিজোড় ভাজক {v}টি।", s)
    v = len(divs); assert v == (a + 1) * (b + 1) * (c + 1)
    return mcq("q", 3 if c else 2, "Arithmetic", "Number properties", f"How many positive divisors does {N:,} have?", v, [a * b * max(c, 1), a + b + c + 1, v - 1, (a + 1) * (b + 1) + c],
               f"{N:,} = {fac}. Number of divisors = ({a} + 1)({b} + 1)" + (f"({c} + 1)" if c else "") + f" = {v}.", "Add 1 to each prime exponent and multiply.", f"ভাজক {v}টি।", s)
def t_zeros(r, s):
    n = r.randint(26, 160); f = str(math.factorial(n)); v = len(f) - len(f.rstrip("0"))
    assert v == n // 5 + n // 25 + n // 125
    return mcq("q", 3, "Arithmetic", "Number properties", f"How many consecutive zeros are at the end of {n}!, the product of all the integers from 1 to {n}?", v, [n // 5, n // 10, v + 1, n // 5 + n // 10],
               f"Each zero needs a factor 10 = 2 × 5, and factors of 5 are scarcer. Count them: {n // 5} + {n // 25}" + (f" + {n // 125}" if n >= 125 else "") + f" = {v}.", "Multiples of 25 give an extra 5 each; do not stop at n ÷ 5.", f"শেষে {v}টি শূন্য।", s)
def t_crt(r, s):
    a, b = r.choice([(3, 4), (3, 5), (4, 5), (3, 7), (4, 7), (5, 6), (5, 7), (4, 9), (5, 8), (7, 8), (6, 7), (5, 9), (2, 9), (3, 8)])
    r1, r2 = r.randint(1, a - 1), r.randint(1, b - 1); L = a * b; assert math.gcd(a, b) == 1
    sols = [n for n in range(1, 1001) if n % a == r1 and n % b == r2]
    if r.random() < 0.5:
        v = sols[0]
        return mcq("q", 3, "Arithmetic", "Remainders", f"What is the smallest positive integer that leaves a remainder of {r1} when divided by {a} and a remainder of {r2} when divided by {b}?", v, [v + L, r1 + r2, L + r1, L + r2],
                   f"List numbers that leave {r2} when divided by {b}: {r2}, {r2 + b}, {r2 + 2 * b}, … The first that leaves {r1} when divided by {a} is {v}.", "List the terms of the larger divisor and test them against the smaller one.", f"উত্তর {v}।", s)
    N = r.choice([200, 300, 400, 500]); v = sum(1 for n in sols if n <= N)
    return mcq("q", 3, "Arithmetic", "Remainders", f"How many positive integers less than or equal to {N} leave a remainder of {r1} when divided by {a} and a remainder of {r2} when divided by {b}?", v, [N // L, v + 1, v - 1, N // a, v + 2],
               f"The first such integer is {sols[0]}. The pattern repeats every {L} (the least common multiple), so the numbers are {sols[0]}, {sols[0] + L}, {sols[0] + 2 * L}, … up to {N}: {v} numbers.", "Find the first one, then step by the LCM.", f"এমন সংখ্যা {v}টি।", s)
def t_committee(r, s):
    mm, w, k = r.randint(4, 8), r.randint(3, 6), r.choice([3, 4]); ppl = ["M"] * mm + ["W"] * w
    cs = list(combinations(range(mm + w), k))
    if r.random() < 0.5:
        v = sum(1 for c in cs if any(ppl[i] == "W" for i in c)); assert v == math.comb(mm + w, k) - math.comb(mm, k)
        return mcq("q", 3, "Arithmetic", "Combinatorics", f"A committee of {k} is to be chosen from {mm} men and {w} women. How many different committees include at least one woman?", v, [math.comb(mm + w, k), w * math.comb(mm + w - 1, k - 1), math.comb(mm, k), v - math.comb(w, k)],
                   f"All committees: C({mm + w}, {k}) = {math.comb(mm + w, k)}. All-men committees: C({mm}, {k}) = {math.comb(mm, k)}. Subtract: {v}.", "For at least one, subtract the none case from the total. Picking one woman first and then any others counts some committees twice.", f"কমিটি {v}টি।", s)
    j = r.randint(1, min(w, k - 1)); v = sum(1 for c in cs if sum(ppl[i] == "W" for i in c) == j); assert v == math.comb(w, j) * math.comb(mm, k - j)
    return mcq("q", 3, "Arithmetic", "Combinatorics", f"A committee of {k} is to be chosen from {mm} men and {w} women. How many different committees include exactly {j} {'woman' if j == 1 else 'women'}?", v, [math.comb(w, j) + math.comb(mm, k - j), math.comb(mm + w, k), math.comb(w, j) * math.comb(mm + w - j, k - j), v * 2],
               f"Choose the women: C({w}, {j}) = {math.comb(w, j)}. Choose the men: C({mm}, {k - j}) = {math.comb(mm, k - j)}. Multiply: {v}.", "Independent choices multiply.", f"কমিটি {v}টি।", s)
WORDS = ["LEVEL", "BANANA", "LETTER", "COFFEE", "PEPPER", "ACCESS", "SETTLE", "GOOGLE", "RADAR", "TOFFEE", "BALLOON", "SUCCESS", "CANNON", "PAPAYA",
         "ASSESS", "COOKIE", "BOTTLE", "ALPACA", "TATTOO", "CHEESE", "MAMMAL", "LETTERS", "DEEDED", "MISSES", "REFERRAL", "BOOKKEEP"]
def t_arrange(r, s):
    W = r.choice(WORDS); cnt = Counter(W); perms = set(permutations(W)); n = len(W)
    base = math.factorial(n)
    for c in cnt.values(): base //= math.factorial(c)
    assert len(perms) == base
    reps = ", ".join(f"{c} {l}'s" for l, c in sorted(cnt.items()) if c > 1)
    if r.random() < 0.5:
        return mcq("q", 2 if n <= 5 else 3, "Arithmetic", "Combinatorics", f"How many different arrangements of the letters of the word {W} are possible?", base, [math.factorial(n), math.factorial(n) // 2, base * 2, base // 2 if base % 2 == 0 else base + 6],
                   f"{n}! = {math.factorial(n):,} orders, divided by the factorial of each repeat ({reps}): {base:,}.", "Divide by the ways to reorder identical letters.", f"বিন্যাস {base:,}টি।", s)
    X = r.choice([l for l, c in cnt.items() if c > 1]); cx = cnt[X]
    v = sum(1 for p in perms if X * cx in "".join(p))
    blk = math.factorial(n - cx + 1)
    for l, c in cnt.items():
        if l != X: blk //= math.factorial(c)
    assert v == blk
    return mcq("q", 3, "Arithmetic", "Combinatorics", f"How many different arrangements of the letters of the word {W} keep all the {X}'s next to each other?", v, [base, math.factorial(n - cx + 1), v * math.factorial(cx), base - v],
               f"Glue the {cx} {X}'s into one block. That leaves {n - cx + 1} units to arrange, divided by the factorials of the other repeated letters: {v:,}.", "Treat the letters that must stay together as one block.", f"বিন্যাস {v:,}টি।", s)
def t_draw2(r, s):
    rr, bb, gg = r.randint(2, 6), r.randint(2, 6), r.randint(0, 4); balls = "R" * rr + "B" * bb + "G" * gg; n = len(balls)
    prs = list(permutations(range(n), 2)); same = F(sum(1 for i, j in prs if balls[i] == balls[j]), len(prs))
    wr = sum(F(c, n) ** 2 for c in (rr, bb, gg) if c)
    col = f"{rr} red, {bb} blue" + (f" and {gg} green" if gg else "") if gg else f"{rr} red and {bb} blue"
    if r.random() < 0.5:
        v = same; ask = "the same color"; alt = 1 - same
    else:
        v = 1 - same; ask = "different colors"; alt = same; wr = 1 - wr
    return mcq("q", 3, "Arithmetic", "Probability", f"A bag holds {col} marbles. Two marbles are drawn at random without replacement. What is the probability that they are {ask}?", v, [wr, alt, F(rr * (rr - 1), n * (n - 1)), F(1, 3 if gg else 2)],
               f"Same color: " + " + ".join(f"({c}/{n})({c - 1}/{n - 1})" for c in (rr, bb, gg) if c) + f" = {num(same)}." + ("" if v == same else f" Different colors: 1 − {num(same)} = {num(v)}."),
               "Without replacement the second draw has one fewer marble of that color.", f"সম্ভাবনা {num(v)}।", s)
def t_coins(r, s):
    n = r.randint(4, 7); k = r.randint(2, n - 1); outs = list(product([0, 1], repeat=n))
    if r.random() < 0.5:
        v = F(sum(1 for o in outs if sum(o) >= k), 2 ** n); ask = f"at least {k} heads"
    else:
        v = F(sum(1 for o in outs if sum(o) <= k), 2 ** n); ask = f"at most {k} heads"
    ex = F(math.comb(n, k), 2 ** n)
    return mcq("q", 3, "Arithmetic", "Probability", f"A fair coin is tossed {n} times. What is the probability of getting {ask}?", v, [ex, 1 - v, F(k, n), F(1, 2) if v != F(1, 2) else F(1, 4)],
               f"There are 2^{n} = {2 ** n} equally likely outcomes. Add C({n}, j) for the allowed numbers of heads j: {num(v * 2 ** n)} outcomes, so {num(v)}.", "Use C(n, j) for each allowed count, or the complement if shorter.", f"সম্ভাবনা {num(v)}।", s)
def t_seats(r, s):
    n = r.randint(4, 7); mode = r.choice(["apart", "together", "left", "gap"]); ps = list(permutations(range(n)))
    d = lambda p: abs(p.index(0) - p.index(1))
    v = sum(1 for p in ps if {"apart": d(p) > 1, "together": d(p) == 1, "left": p.index(0) < p.index(1), "gap": d(p) == 2}[mode])
    ask = {"apart": "are Ana and Ben not next to each other", "together": "do Ana and Ben sit next to each other", "left": "does Ana sit somewhere to the left of Ben", "gap": "is there exactly one person between Ana and Ben"}[mode]
    sol = {"apart": f"All seatings: {n}! = {math.factorial(n)}. Together: treat Ana and Ben as one block, 2 × {n - 1}! = {2 * math.factorial(n - 1)}. Not together: {v}.",
           "together": f"Treat Ana and Ben as one block: {n - 1}! orders of the units, times 2 orders inside the block = {v}.",
           "left": f"By symmetry, Ana is left of Ben in exactly half of the {n}! = {math.factorial(n)} seatings: {v}.",
           "gap": f"The pair of chairs with one chair between can be chosen {n - 2} ways, Ana and Ben can swap (2 ways), and the other {n - 2} people fill the rest in {n - 2}! ways: {v}."}[mode]
    f = math.factorial
    return mcq("q", 3, "Arithmetic", "Combinatorics", f"{n} people, including Ana and Ben, sit in a row of {n} chairs. In how many seatings {ask}?", v, [f(n), f(n - 1), 2 * f(n - 1), f(n) // 2, f(n) - f(n - 1), v * 2],
               sol, "Count the restricted case directly, or count its opposite and subtract from n!.", f"উত্তর {v}।", s)
def t_meet(r, s):
    D = r.choice([300, 360, 420, 480, 540, 600]); v1, v2 = r.choice([(40, 60), (50, 70), (45, 75), (60, 80), (50, 100), (40, 80), (55, 65), (60, 90)]); t0 = r.choice([1, 2])
    T = F(D + v2 * t0, v1 + v2); assert v1 * T + v2 * (T - t0) == D and T > t0
    return mcq("q", 3, "Arithmetic", "Rates", f"Two towns are {D} km apart. A bus leaves the first town toward the second at {v1} km/h. {hrs(t0).capitalize()} later, a car leaves the second town toward the first at {v2} km/h. How many hours after the bus leaves do they meet?", T,
               [F(D, v1 + v2), F(D, v1 + v2) + t0, F(D - v1 * t0, v1 + v2), F(D, v1)],
               f"Let T be the bus's time. Then {v1}T + {v2}(T − {t0}) = {D}, so {v1 + v2}T = {D + v2 * t0} and T = {num(T)}.", "Measure both times from the same start; the later vehicle travels for T minus the delay.", f"{num(T)} ঘণ্টা পর দেখা হয়।", s)
def t_catch(r, s):
    a = r.choice([40, 45, 50, 60]); b = a + r.choice([10, 15, 20, 30]); t0 = r.choice([1, 2, 3]); T = F(a * t0, b - a); assert b * T == a * (T + t0)
    q0 = f"A truck leaves a depot at {a} km/h. {hrs(t0).capitalize()} later, a van leaves the same depot on the same road, in the same direction, at {b} km/h."
    if r.random() < 0.5:
        return mcq("q", 2, "Arithmetic", "Rates", q0 + " How many hours after the van leaves does it catch the truck?", T, [T + t0, F(a * t0, b), F(b * t0, b - a), F(a * t0, a + b)],
                   f"The truck's head start is {a} × {t0} = {a * t0} km. The gap closes at {b} − {a} = {b - a} km/h, so {a * t0}/{b - a} = {num(T)} hours.", "Head start ÷ difference in speeds.", f"{num(T)} ঘণ্টা।", s)
    return mcq("q", 3, "Arithmetic", "Rates", q0 + " How many kilometers from the depot does the van catch the truck?", b * T, [a * T, a * t0, b * (T + t0), b * T / 2],
               f"Catch-up time = {a * t0}/{b - a} = {num(T)} hours after the van leaves. Distance = {b} × {num(T)} = {num(b * T)} km.", "Find the catch-up time first, then use the van's speed.", f"{num(b * T)} কিমি দূরে।", s)
def t_workjoin(r, s):
    a, b = r.choice([(6, 12), (8, 12), (10, 15), (12, 18), (9, 18), (10, 20), (12, 24), (15, 30), (6, 9), (8, 24), (4, 12), (20, 30)]); t = r.randint(1, a // 2)
    rem = 1 - F(t, a); T2 = rem / (F(1, a) + F(1, b)); tot = t + T2; assert F(t, a) + T2 * (F(1, a) + F(1, b)) == 1
    return mcq("q", 3, "Arithmetic", "Work rates", f"Machine A alone can finish a job in {a} hours, and machine B alone can finish it in {b} hours. A works alone for {hrs(t)}, and then B joins A until the job is done. How many hours does the whole job take?", tot,
               [T2, F(a * b, a + b), F(a * b, a + b) + t, t + rem * b],
               f"In {hrs(t)} A does {num(F(t, a))} of the job, leaving {num(rem)}. Together they do 1/{a} + 1/{b} = {num(F(1, a) + F(1, b))} per hour, so they need {num(T2)} more hours. Total {num(tot)}.", "Work done = rate × time; finish the leftover at the combined rate.", f"মোট {num(tot)} ঘণ্টা।", s)
def t_median5(r, s):
    while True:
        M = r.randint(10, 30); Md = r.randint(4, M)
        es = [5 * M - a - b - Md - d for a in range(1, Md - 1) for b in range(a + 1, Md) for d in range(Md + 1, 5 * M) if 5 * M - a - b - Md - d > d]
        if es: break
    big = r.random() < 0.5; v = max(es) if big else min(es)
    q = f"A list of 5 different positive integers has an average (arithmetic mean) of {M} and a median of {Md}. What is the {'greatest' if big else 'least'} possible value of the largest integer in the list?"
    if big:
        sol = f"Sum = 5 × {M} = {5 * M}. Make the others as small as the rules allow: 1, 2, {Md}, {Md + 1}. Largest = {5 * M} − {3 + 2 * Md + 1} = {v}."
    else:
        ex = next((a, b, d) for a in range(1, Md - 1) for b in range(a + 1, Md) for d in range(Md + 1, 5 * M) if 5 * M - a - b - Md - d == v and v > d)
        sol = f"Sum = {5 * M}. To keep the largest small, make the two values below the median as large as possible ({Md - 2} and {Md - 1}) and split what is left between the top two values as evenly as the rule 'different' allows. One such list is {ex[0]}, {ex[1]}, {Md}, {ex[2]}, {v}, and no valid list has a smaller largest value."
    return mcq("q", 3, "Arithmetic", "Statistics", q, v, [5 * M - Md, v + 1, v - 1, 5 * M - 2 * Md, M + Md], sol, "To push one value to an extreme, push all the others to the opposite extreme within the rules.", f"উত্তর {v}।", s)
def t_sd(r, s):
    mu, sd, k, c = r.randint(10, 60), r.randint(2, 9), r.choice([2, 3, 4, 5]), r.randint(5, 20)
    data = [mu - sd, mu + sd]; assert statistics.mean(data) == mu and statistics.pstdev(data) == sd
    new = [k * x + c for x in data]; q0 = f"A data set has a mean of {mu} and a standard deviation of {sd}. Every value is multiplied by {k}, and then {c} is added to each result."
    if r.random() < 0.5:
        v = statistics.pstdev(new); assert v == k * sd
        return mcq("q", 2, "Arithmetic", "Statistics", q0 + " What is the standard deviation of the new data set?", v, [k * sd + c, sd, sd + c, k * k * sd],
                   f"Multiplying by {k} stretches every distance from the mean by {k}. Adding {c} moves every value the same amount and does not change the spread. New SD = {k} × {sd} = {v}.", "Adding a constant never changes standard deviation.", f"নতুন SD = {v}।", s)
    v = statistics.pvariance(new); assert v == (k * sd) ** 2
    return mcq("q", 3, "Arithmetic", "Statistics", q0 + " What is the variance of the new data set?", v, [k * sd * sd, k * sd, v + c, k * sd * sd + c],
               f"New SD = {k} × {sd} = {k * sd}. Variance is the square of the SD: {v}.", "Variance scales by k², not by k.", f"নতুন ভ্যারিয়েন্স {v}।", s)
EXPR = [("xy", lambda x, y: x * y), ("x − y", lambda x, y: x - y), ("x² − y", lambda x, y: x * x - y), ("xy²", lambda x, y: x * y * y), ("x²y", lambda x, y: x * x * y), ("x − y²", lambda x, y: x - y * y)]
def t_intrange(r, s):
    x1, x2, y1, y2 = -r.randint(2, 7), r.randint(2, 8), -r.randint(2, 7), r.randint(2, 8); name, f = r.choice(EXPR); big = r.random() < 0.5
    vals = [f(x, y) for x in range(x1, x2 + 1) for y in range(y1, y2 + 1)]; v = max(vals) if big else min(vals)
    corners = [f(x, y) for x in (x1, x2) for y in (y1, y2)]
    return mcq("q", 3, "Algebra", "Inequalities", f"If x and y are integers with {m(x1)} ≤ x ≤ {x2} and {m(y1)} ≤ y ≤ {y2}, what is the {'greatest' if big else 'least'} possible value of {name}?", v, corners + [f(0, 0), v + 1, v - 1],
               f"Test the extreme choices, including y = 0 when a square of y is involved. The {'greatest' if big else 'least'} value of {name} is {m(v)}.", "With negatives, the extreme is not always at the largest numbers; check every corner and zero.", f"উত্তর {m(v)}।", s)
def t_ff(r, s):
    a, b, k = r.randint(2, 5), r.choice([x for x in range(-7, 8) if x]), r.randint(1, 5); A, B = a * a, a * b + b
    sols = [(aa, bb) for aa in range(1, 11) for bb in range(-60, 61) if aa * aa == A and aa * bb + bb == B]; assert sols == [(a, b)]
    v = a * k + b
    return mcq("q", 3, "Algebra", "Functions", f"If f(x) = ax + b, where a > 0, and f(f(x)) = {A}x {sg(B)} for all x, what is f({k})?", v, [A * k + B, a * k, v + a, k + B],
               f"f(f(x)) = a(ax + b) + b = a²x + ab + b. So a² = {A}, a = {a}, and {a}b + b = {B}, b = {b}. f({k}) = {a} × {k} {sg(b)} = {v}.", "Compose, then match coefficients.", f"f({k}) = {v}।", s)
def t_op(r, s):
    p, qq = r.choice([x for x in range(-3, 4) if x]), r.choice([x for x in range(-3, 4) if x]); u, w, z = r.randint(1, 6), r.randint(1, 6), r.randint(1, 5)
    op = lambda x, y: x * y + p * x + qq * y; v = op(op(u, w), z)
    return mcq("q", 2, "Algebra", "Functions", f"For all numbers x and y, the operation ◆ is defined by x ◆ y = xy{term(p, 'x')}{term(qq, 'y')}. What is ({u} ◆ {w}) ◆ {z}?", v, [op(u, op(w, z)), op(u, w) + z, u * w * z, op(u, w) * z],
               f"Inside first: {u} ◆ {w} = {op(u, w)}. Then {op(u, w)} ◆ {z} = {v}.", "Work the parentheses first; the operation need not be associative.", f"উত্তর {v}।", s)
def t_units(r, s):
    while True:
        a, b, mm, n = r.choice([2, 3, 4, 7, 8, 9]), r.choice([2, 3, 4, 7, 8, 9]), r.randint(21, 99), r.randint(21, 99); add = r.random() < 0.5
        v = (pow(a, mm, 10) + pow(b, n, 10)) % 10 if add else pow(a, mm, 10) * pow(b, n, 10) % 10
        if fits(v, s) and v <= 9 - (4 - POS[s % 5]) and a != b: break
    assert v == int(str(a ** mm + b ** n if add else a ** mm * b ** n)[-1])
    return mcq("q", 2, "Arithmetic", "Number properties", f"What is the units digit of {a}^{mm} {'+' if add else '×'} {b}^{n}?", v, [d for d in range(10) if d != v],
               f"Units digits of powers repeat in cycles of at most 4. {a}^{mm} ends in {pow(a, mm, 10)} and {b}^{n} ends in {pow(b, n, 10)}, so the {'sum' if add else 'product'} ends in {v}.", "Use the cycle of last digits and the exponent's remainder when divided by 4.", f"একক অঙ্ক {v}।", s)
def t_multsum(r, s):
    d, A, B = r.choice([3, 4, 6, 7, 8, 9, 11, 12]), r.randint(10, 60), r.randint(150, 400); xs = [x for x in range(A, B + 1) if x % d == 0]; v = sum(xs)
    assert v == len(xs) * (xs[0] + xs[-1]) // 2
    return mcq("q", 2, "Arithmetic", "Sequences", f"What is the sum of all the multiples of {d} from {A} to {B}, inclusive?", v, [v - xs[0], v + xs[-1] + d, (len(xs) + 1) * (xs[0] + xs[-1]) // 2, len(xs) * (A + B) // 2],
               f"The multiples run from {xs[0]} to {xs[-1]}: ({xs[-1]} − {xs[0]})/{d} + 1 = {len(xs)} terms. Sum = {len(xs)} × ({xs[0]} + {xs[-1]})/2 = {v:,}.", "Use the first and last multiples, not the endpoints of the range.", f"যোগফল {v:,}।", s)
def t_revpct(r, s):
    o, p, qq = r.choice([200, 400, 500, 800, 1000, 1200, 1600, 2000]), r.choice([10, 20, 25, 50]), r.choice([10, 20, 25, 40]); fin = F(o * (100 + p) * (100 - qq), 10000)
    return mcq("q", 3, "Arithmetic", "Percents", f"A price rises by {p}%, and the new price then falls by {qq}%. The final price is ${num(fin)}. What was the original price?", o,
               [fin * F(100 - p + qq, 100), fin, fin * F(100 + qq, 100) * F(100 - p, 100), o + o * (p - qq) // 100 if p != qq else o * F(9, 10), o * F(9, 10)],
               f"Original × {num(F(100 + p, 100))} × {num(F(100 - qq, 100))} = {num(fin)}, so original = {num(fin)} ÷ {num(F((100 + p) * (100 - qq), 10000))} = {o}.", "Undo successive percents by dividing by each multiplier.", f"আসল দাম {o} ডলার।", s, unit="$")
def t_venn(r, s):
    both, oa, ob, ne = r.randint(5, 30), r.randint(5, 40), r.randint(5, 40), r.randint(0, 20); N = both + oa + ob + ne; A, B = oa + both, ob + both
    q0 = f"In a survey of {N} people, {A} said they read newspaper P, {B} said they read newspaper Q, and {ne} said they read neither."
    if r.random() < 0.5:
        v = A + B + ne - N; assert v == both
        return mcq("q", 2, "Arithmetic", "Overlapping sets", q0 + " How many read both?", v, [N - ne, A + B - N, abs(A - B), v + ne],
                   f"People who read at least one: {N} − {ne} = {N - ne}. Both = {A} + {B} − {N - ne} = {v}.", "Total = P + Q − both + neither.", f"দুটোই পড়ে {v} জন।", s)
    v = A - both; assert v == oa
    return mcq("q", 3, "Arithmetic", "Overlapping sets", q0 + " How many read P but not Q?", v, [A, N - ne - B + both, both, A - ne],
               f"Both = {A} + {B} + {ne} − {N} = {both}. P only = {A} − {both} = {v}.", "Find the overlap first.", f"শুধু P পড়ে {v} জন।", s)
def t_quadint(r, s):
    while True:
        p, qq = r.randint(-8, 6), r.randint(-6, 10)
        if qq - p >= 3: break
    strict = r.random() < 0.5; bb, cc = -(p + qq), p * qq
    poly = "x²" + term(bb, "x") + term(cc, "")
    v = sum(1 for x in range(-60, 61) if (x * x + bb * x + cc < 0 if strict else x * x + bb * x + cc <= 0))
    return mcq("q", 3, "Algebra", "Inequalities", f"How many integers x satisfy {poly} {'<' if strict else '≤'} 0?", v, [qq - p, qq - p + 1, qq - p - 1, v + 2],
               f"{poly} = (x {sg(-p)})(x {sg(-qq)}), with roots {m(p)} and {qq}. The expression is negative between the roots" + ("" if strict else " and zero at them") + f", so x runs from {m(p + 1) if strict else m(p)} to {qq - 1 if strict else qq}: {v} integers.", "Factor, find the roots, then decide whether the endpoints count.", f"পূর্ণসংখ্যা {v}টি।", s)
def t_weighted(r, s):
    while True:
        b, a = r.randint(55, 74), r.randint(77, 95); c = r.randint(b + 1, a - 1); w = F(a - c, a - b)
        if w.denominator <= 10: break
    assert w * b + (1 - w) * a == c
    return mcq("q", 3, "Arithmetic", "Weighted averages", f"In a class, the men's average score is {a} and the women's average score is {b}. The average score of the whole class is {c}. What fraction of the class are women?", w, [1 - w, F(a - c, c - b), F(1, 2), F(b, a + b)],
               f"Let w be the women's share: {b}w + {a}(1 − w) = {c}, so w = ({a} − {c})/({a} − {b}) = {num(w)}.", "The overall average sits closer to the larger group.", f"নারী {num(w)} অংশ।", s)
QT2 = [t_divisors, t_zeros, t_crt, t_committee, t_arrange, t_draw2, t_coins, t_seats, t_meet, t_catch, t_workjoin, t_median5, t_sd, t_intrange,
       t_ff, t_op, t_units, t_multsum, t_revpct, t_venn, t_quadint, t_weighted]

# ---------------- DS templates verified by brute-force enumeration of cases ----------------
def ds_eval(worlds, s1, s2, qf, show):
    """Return (answer index, solve text). worlds: all cases allowed by the question; s1/s2: predicates; qf: the asked value."""
    def look(pred):
        ws = [w for w in worlds if pred(w)]; assert ws, "statement has no case"
        vals = {}
        for w in ws: vals.setdefault(qf(w), w)
        return len(vals) == 1, vals
    def txt(v): return "Yes" if v is True else "No" if v is False else m(num(v) if not isinstance(v, str) else v)
    def say(tag, ok, vals):
        if ok: v = next(iter(vals)); return f"{tag} Every case gives {txt(v)}, so it is sufficient."
        (v1, w1), (v2, w2) = list(vals.items())[:2]
        return f"{tag} {show(w1)} gives {txt(v1)}, but {show(w2)} gives {txt(v2)}. Not sufficient."
    o1, a1 = look(s1); o2, a2 = look(s2)
    out = [say("(1)", o1, a1), say("(2)", o2, a2)]
    if o1 and o2: return DS_D, " ".join(out)
    if o1: return DS_A, " ".join(out)
    if o2: return DS_B, " ".join(out)
    ob, ab = look(lambda w: s1(w) and s2(w)); out.append(say("Together:", ob, ab))
    return (DS_C if ob else DS_E), " ".join(out)
BN_DS = ["(১) যথেষ্ট, (২) নয়।", "(২) যথেষ্ট, (১) নয়।", "দুটো মিলিয়ে যথেষ্ট।", "প্রতিটি আলাদাভাবে যথেষ্ট।", "দুটো মিলিয়েও যথেষ্ট নয়।"]
def dsv(diff, skill, q, t1, t2, worlds, s1, s2, qf, show, r):
    if r.random() < 0.5: t1, t2, s1, s2 = t2, t1, s2, s1
    ans, sol = ds_eval(worlds, s1, s2, qf, show)
    return ds_item(diff, skill, q, t1, t2, ans, sol, BN_DS[ans])
def d_rem(r):
    p, q = r.choice([(3, 4), (4, 5), (3, 5), (2, 7), (5, 6), (4, 7), (3, 8), (2, 9), (5, 7)]); N = list(range(1, 2521)); r1, r2 = r.randint(0, p - 1), r.randint(0, q - 1)
    mode = r.choice(["C", "big", "E"]); Q = f"What is the remainder when the positive integer n is divided by {p * q}?"
    if mode == "C": t2, s2 = f"When n is divided by {q}, the remainder is {r2}.", (lambda n: n % q == r2)
    elif mode == "big": x = r.randint(0, 2 * p * q - 1); t2, s2 = f"When n is divided by {2 * p * q}, the remainder is {x}.", (lambda n: n % (2 * p * q) == x)
    else: x = r.choice([y for y in range(2 * p) if y % p == r1]); t2, s2 = f"When n is divided by {2 * p}, the remainder is {x}.", (lambda n: n % (2 * p) == x)
    return dsv(3, "Remainders", Q, f"When n is divided by {p}, the remainder is {r1}.", t2, N, lambda n: n % p == r1, s2, lambda n: n % (p * q), lambda n: f"n = {n}", r)
def d_sqdiv(r):
    p, q = r.sample([2, 3, 5, 7], 2); N = list(range(1, 3001))
    if r.random() < 0.5:
        return dsv(3, "Divisibility", f"Is the positive integer n divisible by {p * q}?", f"n² is divisible by {p * q}.", f"n is divisible by {p}.", N, lambda n: n * n % (p * q) == 0, lambda n: n % p == 0, lambda n: n % (p * q) == 0, lambda n: f"n = {n}", r)
    return dsv(3, "Divisibility", f"Is the positive integer n divisible by {p * p * q}?", f"n² is divisible by {p * p * q}.", f"n is divisible by {p * p}.", N, lambda n: n * n % (p * p * q) == 0, lambda n: n % (p * p) == 0, lambda n: n % (p * p * q) == 0, lambda n: f"n = {n}", r)
def d_sign(r):
    c = r.randint(2, 9); X = [F(i, 2) for i in range(-80, 81)]; mode = r.randint(0, 2)
    t2, s2 = [(f"x > −{c}", lambda x: x > -c), (f"x³ > {c ** 3}", lambda x: x ** 3 > c ** 3), (f"x < {c + 3}", lambda x: x < c + 3)][mode]
    return dsv(3, "Inequalities", f"Is x > {c}?", f"x² > {c * c}", t2, X, lambda x: x * x > c * c, s2, lambda x: x > c, lambda x: f"x = {num(x)}", r)
def d_xy(r):
    a, b = r.randint(1, 7), r.randint(1, 7)
    while a == b: b = r.randint(1, 7)
    W = [(x, y) for x in range(-40, 41) for y in range(-40, 41)]; sh = lambda w: f"x = {m(w[0])}, y = {m(w[1])}"; mode = r.randint(0, 2)
    if mode == 0: return dsv(3, "Algebra", "If x and y are integers, what is the value of x + y?", f"x² − y² = {m(a * a - b * b)}", f"x − y = {m(a - b)}", W, lambda w: w[0] ** 2 - w[1] ** 2 == a * a - b * b, lambda w: w[0] - w[1] == a - b, lambda w: w[0] + w[1], sh, r)
    if mode == 1: return dsv(3, "Algebra", "If x and y are integers, what is the value of x − y?", f"x² + y² = {a * a + b * b}", f"xy = {a * b}", W, lambda w: w[0] ** 2 + w[1] ** 2 == a * a + b * b, lambda w: w[0] * w[1] == a * b, lambda w: w[0] - w[1], sh, r)
    return dsv(3, "Algebra", "If x and y are integers, what is the value of |x − y|?", f"x² + y² = {a * a + b * b}", f"xy = {a * b}", W, lambda w: w[0] ** 2 + w[1] ** 2 == a * a + b * b, lambda w: w[0] * w[1] == a * b, lambda w: abs(w[0] - w[1]), sh, r)
PAR_S = [("m + n is odd", lambda a, b: (a + b) % 2 == 1), ("m − n is even", lambda a, b: (a - b) % 2 == 0), ("mn is even", lambda a, b: a * b % 2 == 0), ("m² + n is odd", lambda a, b: (a * a + b) % 2 == 1),
         ("3m + n is even", lambda a, b: (3 * a + b) % 2 == 0), ("m is odd", lambda a, b: a % 2 == 1), ("n + 4 is even", lambda a, b: (b + 4) % 2 == 0), ("m(n + 1) is odd", lambda a, b: a * (b + 1) % 2 == 1),
         ("mn is odd", lambda a, b: a * b % 2 == 1), ("m + 2n is even", lambda a, b: (a + 2 * b) % 2 == 0), ("n² − 1 is odd", lambda a, b: (b * b - 1) % 2 == 1), ("5m − n is odd", lambda a, b: (5 * a - b) % 2 == 1)]
PAR_Q = [("Is m + n even?", lambda a, b: (a + b) % 2 == 0), ("Is mn even?", lambda a, b: a * b % 2 == 0), ("Is m² − n odd?", lambda a, b: (a * a - b) % 2 == 1), ("Is 2m + n odd?", lambda a, b: (2 * a + b) % 2 == 1), ("Is m − 3n even?", lambda a, b: (a - 3 * b) % 2 == 0)]
def d_parity(r):
    W = [(a, b) for a in range(-6, 7) for b in range(-6, 7)]
    while True:
        (t1, f1), (t2, f2) = r.sample(PAR_S, 2); qt, qf = r.choice(PAR_Q)
        if any(f1(*w) and f2(*w) for w in W): break
    return dsv(2, "Number properties", f"If m and n are integers, {qt[0].lower()}{qt[1:]}", t1, t2, W, lambda w: f1(*w), lambda w: f2(*w), lambda w: qf(*w), lambda w: f"m = {m(w[0])}, n = {m(w[1])}", r)
def d_ratio(r):
    k = r.randint(2, 6); W = [(F(i, 2), F(j, 2)) for i in range(-24, 25) for j in range(-24, 25) if j]; sh = lambda w: f"x = {m(num(w[0]))}, y = {m(num(w[1]))}"; neg = r.random() < 0.5
    t2, s2 = r.choice([("y < 0" if neg else "y > 0", (lambda w: w[1] < 0) if neg else (lambda w: w[1] > 0)), ("xy > 0", lambda w: w[0] * w[1] > 0)])
    return dsv(3, "Inequalities", f"Is x/y > {k}?", f"x > {k}y", t2, W, lambda w: w[0] > k * w[1], s2, lambda w: w[0] / w[1] > k, sh, r)
def d_consec(r):
    n = r.choice([5, 7, 9, 11]); lo = r.randint(-20, 40); W = list(range(-200, 201)); med = lo + n // 2; big = r.random() < 0.5
    t2, s2 = (f"The range of the list is {n - 1}.", lambda L: True) if big else (f"The smallest integer in the list is {m(lo)}.", lambda L: L == lo)
    return dsv(2, "Statistics", f"A list consists of {n} consecutive integers. What is the median of the list?", f"The sum of the integers in the list is {m(n * med)}.", t2, W, lambda L: n * (L + n // 2) == n * med, s2, lambda L: L + n // 2, lambda L: f"a list starting at {m(L)}", r)
def d_profit(r):
    p = r.choice([5, 10, 20, 30]); q = r.choice([x for x in (5, 10, 20, 30) if x != p]); W = [(R, C, pp, qq) for R in range(10, 310, 10) for C in range(10, 310, 10) for pp in (5, 10, 20, 30) for qq in (5, 10, 20, 30)]
    return dsv(3, "Percents", "Did the company's profit (revenue minus costs) rise from last year to this year?", "Last year the company's costs were less than its revenue.", f"This year the company's revenue rose {p}% and its costs rose {q}%.",
               W, lambda w: w[1] < w[0], lambda w: (w[2], w[3]) == (p, q), lambda w: w[2] * w[0] - w[3] * w[1] > 0, lambda w: f"revenue {w[0]}, costs {w[1]}, revenue up {w[2]}%, costs up {w[3]}%", r)
def d_langs(r):
    N = r.choice([40, 45, 50, 55, 60]); both = r.randint(3, 12); fo = r.randint(5, 15); so = r.randint(5, 15); ne = N - both - fo - so
    W = [(b, f, s_, N - b - f - s_) for b in range(N + 1) for f in range(N + 1 - b) for s_ in range(N + 1 - b - f)]
    sh = lambda w: f"{w[0]} both, {w[1]} French only, {w[2]} Spanish only, {w[3]} neither"; mode = r.randint(0, 2)
    Q = f"Of the {N} employees at a firm, how many speak both French and Spanish?"
    t1, s1 = f"{both + fo} employees speak French and {both + so} speak Spanish.", (lambda w: (w[0] + w[1], w[0] + w[2]) == (both + fo, both + so))
    if mode == 0: t2, s2 = f"{ne} employees speak neither language.", (lambda w: w[3] == ne)
    elif mode == 1: t2, s2 = f"{fo + so} employees speak exactly one of the two languages.", (lambda w: w[1] + w[2] == fo + so)
    else: t2, s2 = f"{fo + so + ne} employees do not speak both languages.", (lambda w: w[1] + w[2] + w[3] == fo + so + ne)
    return dsv(3, "Overlapping sets", Q, t1, t2, W, s1, s2, lambda w: w[0], sh, r)
def d_teams(r):
    n = r.randint(6, 30); W = list(range(2, 80)); mode = r.randint(0, 2)
    t1, s1 = f"Exactly {math.comb(n, 2)} different two-person teams can be formed from the members.", (lambda x: math.comb(x, 2) == math.comb(n, 2))
    if mode == 0: t2, s2 = f"There are exactly {n * (n - 1)} ways to choose a president and a different vice president from the members.", (lambda x: x * (x - 1) == n * (n - 1))
    elif mode == 1: j = r.randint(2, 5); t2, s2 = f"If {j} more people joined, exactly {math.comb(n + j, 2)} different two-person teams could be formed.", (lambda x: math.comb(x + j, 2) == math.comb(n + j, 2))
    else: t2, s2 = f"The club has more than {n - 3} members.", (lambda x: x > n - 3)
    return dsv(3, "Combinatorics", "How many members does the club have?", t1, t2, W, s1, s2, lambda x: x, lambda x: f"{x} members", r)
DS2 = [d_rem, d_sqdiv, d_sign, d_xy, d_parity, d_ratio, d_consec, d_profit, d_langs, d_teams]

# ---------------- Two-Part templates for forms 11-20 ----------------
def tp_buy(r):
    while True:
        a, b, n = r.randint(2, 6), r.randint(7, 15), r.randint(12, 30); x = r.randint(2, n - 2); y = n - x; T = a * x + b * y
        sols = [(i, n - i) for i in range(n + 1) if a * i + b * (n - i) == T]
        if sols == [(x, y)] and x != y: break
    opts = sorted({x, y, x + 1, y - 1, n - 2 * y if n - 2 * y > 0 else n, x + 2} - {0})[:6]
    for need in (x, y):
        if need not in opts: opts[-1] = need
    opts = [str(v) for v in sorted(set(opts))]
    return dict(sec="di", kind="multi", diff=2, domain="Two-Part Analysis", skill="Equations", q=f"A customer buys {n} items, each a pen at ${a} or a notebook at ${b}, and pays ${T} in all. Select the number of pens and the number of notebooks. Make only one selection in each column.",
                subs=[dict(p="pens", opts=opts, ans=opts.index(str(x))), dict(p="notebooks", opts=opts, ans=opts.index(str(y)))], layout="tp", cols=["Pens", "Notebooks"],
                solve=f"If all {n} were pens the cost would be ${a * n}. Each swap to a notebook adds ${b - a}, so notebooks = ({T} − {a * n})/{b - a} = {y} and pens = {x}.", expl="Two equations: count and cost.", bn=f"কলম {x}টি, খাতা {y}টি।")
def tp_pipes(r):
    while True:
        a, b = r.randint(2, 8), r.randint(3, 12)
        if b > a and (a * b) % (b - a) == 0: break
    T = F(a * b, b - a); h = r.randint(1, 2); part = h * (F(1, a) - F(1, b))
    vals = sorted({T, part, F(a * b, a + b), F(h, a), T + 1, 1 - part if part < 1 else part / 2})
    opts = [num(v) for v in vals]
    return dict(sec="di", kind="multi", diff=3, domain="Two-Part Analysis", skill="Rates", q=f"Pipe A fills an empty tank in {a} hours. Drain B empties a full tank in {b} hours. Both are opened together on an empty tank. Select the number of hours needed to fill the tank, and the fraction of the tank filled after {hrs(h)}. Make only one selection in each column.",
                subs=[dict(p="time", opts=opts, ans=opts.index(num(T))), dict(p="part", opts=opts, ans=opts.index(num(part)))], layout="tp", cols=["Hours to fill", f"Fraction after {hrs(h)}"],
                solve=f"Net rate = 1/{a} − 1/{b} = {num(F(1, a) - F(1, b))} tank per hour. Time = {num(T)} hours. After {hrs(h)}: {h} × {num(F(1, a) - F(1, b))} = {num(part)}.", expl="A drain subtracts its rate.", bn=f"সময় {num(T)} ঘণ্টা, {num(part)} অংশ পূর্ণ।")

# ---------------- form assembly with no repeats across forms ----------------
def fp(it):
    """identity of a question for the no-repeat rule (set-based items also differ by their shared table or tabs)."""
    return "\n".join([it.get("q", ""), it.get("s1", ""), it.get("s2", ""), it.get("text", ""), it.get("fig", "")] + [sb["p"] + "|" + "/".join(sb["opts"]) for sb in it.get("subs", [])])
def tidy(it):
    """options look natural: an integer answer gets only integer options, and no option falls below zero for a positive answer."""
    if it.get("kind") != "mc" or it.get("sec") != "q": return True
    a = it["opts"][it["ans"]]
    if "/" in a or "." in a: return True
    return all("/" not in o and "." not in o for o in it["opts"]) and (a.startswith("−") or it["opts"][0] != "0" or a == "0" or "count" not in it.get("skill", "").lower())
def _fresh(gen, k, tag, used, tries=80, strict=False):
    for n in range(tries):
        it = gen(random.Random(f"{k}-{tag}" + (f"-{n}" if n else "")))
        if fp(it) not in used and (not strict or tidy(it)): return it
    return None
def make_form(k, used=None):
    """used: set of fingerprints of questions in earlier forms (updated in place)."""
    used = set() if used is None else used
    r = random.Random(f"gmat-form-{k}")
    pool = QT if k <= 10 else QT + QT2
    tm = r.sample(pool, 21); spare = [fn for fn in QT + QT2 if fn not in tm]; random.Random(f"spare-{k}").shuffle(spare)
    q = []
    for i, fn in enumerate(tm):
        it = _fresh(lambda g: fn(g, k + i), k, fn.__name__, used, strict=k > 10)
        while it is None:
            alt = spare.pop(0); it = _fresh(lambda g: alt(g, k + i), k, alt.__name__, used, strict=True)
        used.add(fp(it)); q.append(it)
    base = ds_set(r)
    ds = r.sample(base, 10) if k <= 10 else r.sample(base, 4)
    ta, ta_html = ta_set(r, f"ta{k}"); gi = gi_set(r); tp = tp_set(r); msr, msr_html = msr_set(r, f"msr{k}")
    for it in gi:  # spread the right drop-down choice
        for sb in it["subs"]:
            right = sb["opts"][sb["ans"]]; o = sb["opts"][:]; r.shuffle(o); sb["opts"] = o; sb["ans"] = o.index(right)
    dgen = [(fn.__name__, fn) for fn in DS2]; random.Random(f"ds2-{k}").shuffle(dgen)
    if k > 10:
        ds += [None] * 6; tp = [tp_buy(random.Random(f"{k}-tpbuy")), tp_pipes(random.Random(f"{k}-tppipe"))]
    for i in range(len(ds)):  # redraw any DS question already used (or the new slots of forms 11-20)
        if ds[i] is not None and fp(ds[i]) not in used: used.add(fp(ds[i])); continue
        it = None
        while it is None:
            name, fn = dgen.pop(0); it = _fresh(fn, k, name, used)
        used.add(fp(it)); ds[i] = it
    for i, it in enumerate(tp):
        if fp(it) in used:
            it = _fresh(lambda g: (tp_set(g) if k <= 10 else [tp_buy(g), tp_pipes(g)])[i], k, f"tp{i}", used); assert it
            tp[i] = it
        used.add(fp(tp[i]))
    for it in gi + ta + msr: used.add(fp(it) + (it.get("set") or ""))
    di = ds + ta + gi + tp + msr  # 10 + 3 + 3 + 2 + 2 = 20
    return q, di, {f"ta{k}": {"html": ta_html}, f"msr{k}": msr_html}
