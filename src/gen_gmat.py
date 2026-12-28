"""Generate GMAT Focus Quant (21) and Data Insights (20) items for forms 2-10 from exact templates."""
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

def make_form(k):
    r = random.Random(f"gmat-form-{k}")
    q = [fn(random.Random(f"{k}-{fn.__name__}"), k + i) for i, fn in enumerate(r.sample(QT, 21))]
    ds = r.sample(ds_set(r), 10)
    ta, ta_html = ta_set(r, f"ta{k}"); gi = gi_set(r); tp = tp_set(r); msr, msr_html = msr_set(r, f"msr{k}")
    for it in gi:  # spread the right drop-down choice
        for sb in it["subs"]:
            right = sb["opts"][sb["ans"]]; o = sb["opts"][:]; r.shuffle(o); sb["opts"] = o; sb["ans"] = o.index(right)
    di = ds + ta + gi + tp + msr  # 10 + 3 + 3 + 2 + 2 = 20
    return q, di, {f"ta{k}": {"html": ta_html}, f"msr{k}": msr_html}
