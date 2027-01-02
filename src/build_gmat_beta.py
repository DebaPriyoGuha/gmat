"""GMAT Focus: 20 full model tests (each Quant 21, Verbal 23, Data Insights 20) for the existing engine.
Form 1 is hand-written below; forms 2-20 use generated Quant and DI (gen_gmat.py) and hand-written Verbal (verbal_a-e.py).
No question repeats across the 20 forms. Writes ../GMAT Practice App/data.js   Run: python3 build_gmat_beta.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gmat_lib import mc, ds, multi, table

Q, V, DI, SETS = [], [], [], {}

from fractions import Fraction as _F
_POS = [1, 3, 0, 4, 2]  # target position of the right answer, cycling, so sorted numeric options do not cluster on C
def q(d, dom, skill, text, right, wrongs, *rest, **k):
    t = _POS[len(Q) % 5]; R = _F(right)
    pool = [(v, w) for v, w in wrongs if _F(v) != R]
    below = sorted([x for x in pool if _F(x[0]) < R], key=lambda x: -_F(x[0])); above = sorted([x for x in pool if _F(x[0]) > R], key=lambda x: _F(x[0]))
    integral = R.denominator == 1; slip = "A computation slip. Recheck each step."
    def synth(sign, n):
        out, kk, used = [], 1, {_F(v) for v, _ in pool} | {R}
        while len(out) < n:
            v = R * (1 + sign * _F(kk, 5)) if not integral else R + sign * kk * max(1, abs(R) // 5)
            if integral: v = _F(round(v))
            if v not in used and (R <= 0 or v >= 0 or kk > 8): used.add(v); out.append((v.numerator if v.denominator == 1 else str(v), slip))
            kk += 1
        return out
    lo = below[:t] + synth(-1, max(0, t - len(below))); hi = above[:4 - t] + synth(1, max(0, 4 - t - len(above)))
    Q.append(mc("q", d, dom, skill, text, right, lo + hi, *rest, **k))
def v(*a, **k): V.append(mc("v", *a, numeric=False, **k))

# ---------------- Quantitative Reasoning (21) ----------------
q(1, "Arithmetic", "Percents", "What is 15% of 240?", 36, [(24, "This is 10%."), (30, "This is 12.5%."), (40, "Check 0.15 × 240."), (48, "This is 20%.")],
  "0.15 × 240 = 36.", "Find 10% (24) and add half of it (12): 24 + 12 = 36.", "২৪০ এর ১৫% = ৩৬।")
q(1, "Arithmetic", "Averages", "The average of five numbers is 12. Four of them are 10, 11, 14 and 15. What is the fifth number?", 10,
  [(12, "That is the average, not the missing number."), (8, "The sum must be 60."), (14, "Recheck 60 − 50."), (9, "Recheck the sum of the four numbers.")],
  "Sum = 5 × 12 = 60. Known sum = 10 + 11 + 14 + 15 = 50. Fifth = 60 − 50 = 10.", "Average × count = total.", "মোট ৬০, জানা চারটির যোগফল ৫০, তাই পঞ্চমটি ১০।")
q(2, "Arithmetic", "Profit and loss", "A store buys an item for $80 and sells it at a 25% profit on cost. What is the selling price?", 100,
  [(105, "Profit is 25% of $80, which is $20."), (96, "This is a 20% profit."), (120, "This is a 50% profit."), (85, "This adds $5, not 25%.")],
  "Profit = 0.25 × 80 = 20. Price = 80 + 20 = $100.", "Profit percent is taken on cost.", "খরচ ৮০, লাভ ২৫% = ২০, বিক্রয়মূল্য ১০০ ডলার।", unit="$")
q(2, "Arithmetic", "Ratios", "A bag has red and blue marbles in the ratio 2 : 3. After 10 red marbles are added, the ratio becomes 1 : 1. How many blue marbles are in the bag?", 30,
  [(20, "This is the original number of red marbles."), (15, "Set 2k + 10 = 3k."), (25, "Recheck k."), (40, "This is the new total of red marbles plus 20.")],
  "Let red = 2k, blue = 3k. Then 2k + 10 = 3k, so k = 10 and blue = 30.", "Write each quantity with one multiplier k.", "লাল ২k, নীল ৩k; ২k + ১০ = ৩k, তাই k = ১০, নীল ৩০টি।")
q(2, "Arithmetic", "Interest", "What is the simple interest on $2,000 at 5% per year for 3 years?", 300,
  [(100, "This is one year of interest."), (315.25, "This is compound interest."), (600, "This doubles the rate."), (150, "This is 1.5 years.")],
  "I = P × r × t = 2,000 × 0.05 × 3 = $300.", "Simple interest is the same every year.", "সরল সুদ = ২০০০ × ০.০৫ × ৩ = ৩০০ ডলার।", unit="$")
q(3, "Arithmetic", "Interest", "$1,000 is invested at 10% interest compounded once a year. What is the value after 2 years?", 1210,
  [(1200, "This is simple interest."), (1100, "This is one year."), (1221, "Compounded once a year, not twice."), (1331, "This is three years.")],
  "1,000 × 1.1 × 1.1 = 1,210.", "Each year's interest is earned on the new total.", "চক্রবৃদ্ধি: ১০০০ × ১.১² = ১২১০ ডলার।", unit="$")
q(2, "Arithmetic", "Work rates", "Ann can paint a fence in 6 hours and Ben can paint it in 3 hours. Working together, how many hours do they need?", 2,
  [(4.5, "Do not average the times."), (3, "That is Ben alone."), (1.5, "Add the rates 1/6 + 1/3."), (9, "Times do not add.")],
  "Rates: 1/6 + 1/3 = 1/2 fence per hour, so 2 hours.", "Add rates, not times.", "একসাথে প্রতি ঘণ্টায় ১/২ অংশ, তাই ২ ঘণ্টা।")
q(2, "Arithmetic", "Speed", "A car travels 300 km at 60 km/h and returns the same 300 km at 40 km/h. What is its average speed for the whole trip, in km/h?", 48,
  [(50, "The simple average of speeds is a trap."), (45, "Recheck total time."), (52, "Use total distance ÷ total time."), (100, "Speeds do not add.")],
  "Time = 5 h + 7.5 h = 12.5 h. Average = 600 ÷ 12.5 = 48.", "Average speed = total distance ÷ total time.", "মোট দূরত্ব ৬০০, মোট সময় ১২.৫ ঘণ্টা, গড় গতি ৪৮।")
q(3, "Arithmetic", "Counting", "How many integers from 1 to 100, inclusive, are divisible by 3 or by 5?", 47,
  [(53, "Subtract the overlap (multiples of 15) once."), (33, "These are only the multiples of 3."), (40, "Recheck the overlap."), (50, "Count each group.")],
  "Multiples of 3: 33. Multiples of 5: 20. Both (15): 6. Total = 33 + 20 − 6 = 47.", "Inclusion and exclusion: add the groups, subtract the overlap.", "৩ দিয়ে ৩৩টি, ৫ দিয়ে ২০টি, দুটো দিয়ে ৬টি; ৩৩ + ২০ − ৬ = ৪৭।")
q(2, "Arithmetic", "Probability", "Two fair six-sided dice are rolled. What is the probability that the sum is 7?", "1/6",
  [("1/12", "There are 6 ways, not 3."), ("1/36", "That is one specific pair."), ("7/36", "There are 6 ways out of 36."), ("1/3", "Too large.")],
  "Pairs: (1,6),(2,5),(3,4),(4,3),(5,2),(6,1) = 6 of 36 = 1/6.", "Count ordered outcomes.", "৩৬টির মধ্যে ৬টি জোড়ায় যোগফল ৭, তাই ১/৬।")
q(3, "Arithmetic", "Remainders", "What is the remainder when 7¹⁰⁰ is divided by 5?", 1,
  [(2, "That is 7¹."), (4, "That is 7²."), (3, "That is 7³."), (0, "7¹⁰⁰ is not a multiple of 5.")],
  "Remainders of 7ⁿ ÷ 5 repeat 2, 4, 3, 1. 100 is a multiple of 4, so the remainder is 1.", "Find the cycle of remainders.", "৭ এর ঘাতের ভাগশেষ ২, ৪, ৩, ১ চক্রে ঘোরে; ১০০ = ৪ × ২৫, তাই ১।")
q(1, "Algebra", "Linear equations", "If 2x − 3 = 11, what is x?", 7, [(4, "Add 3 first, then divide."), (8, "Recheck 14 ÷ 2."), (5.5, "Add 3, do not subtract."), (14, "Divide by 2.")],
  "2x = 14, so x = 7.", "Undo operations in reverse order.", "২x = ১৪, x = ৭।")
q(1, "Algebra", "Quadratics", "What is the product of the roots of x² − 5x + 6 = 0?", 6, [(5, "This is the sum of the roots."), (-6, "Check the sign."), (-5, "Check the sign."), (1, "The roots are 2 and 3.")],
  "Roots are 2 and 3, product 6 (also c/a = 6).", "For ax² + bx + c, product of roots = c/a.", "মূল ২ ও ৩, গুণফল ৬।")
q(2, "Algebra", "Systems", "If x + y = 10 and x − y = 4, what is xy?", 21, [(24, "x = 7 and y = 3."), (40, "This multiplies the two equations' right sides."), (14, "Recheck y."), (6, "Recheck x.")],
  "Adding: 2x = 14, x = 7, y = 3, xy = 21.", "Add or subtract the equations to remove one variable.", "x = ৭, y = ৩, তাই xy = ২১।")
q(2, "Algebra", "Functions", "If f(x) = 3x − 2, what is f(f(2))?", 10, [(4, "This is f(2) only."), (16, "Recheck 3 × 4 − 2."), (12, "Subtract 2."), (7, "Apply f twice.")],
  "f(2) = 4, f(4) = 10.", "Work from the inside out.", "f(2) = ৪, তারপর f(4) = ১০।")
q(2, "Algebra", "Inequalities", "How many integers x satisfy |2x − 1| < 5?", 4, [(5, "The ends −2 and 3 are not included."), (3, "Count −1, 0, 1, 2."), (6, "The inequality is strict."), (2, "Count both sides.")],
  "−5 < 2x − 1 < 5 gives −2 < x < 3, so x = −1, 0, 1, 2.", "Turn |A| < k into −k < A < k.", "−২ < x < ৩, পূর্ণসংখ্যা −১, ০, ১, ২ = ৪টি।")
q(3, "Algebra", "Quadratics", "If x > 0 and x² = 4x + 12, what is x?", 6, [(2, "Solve x² − 4x − 12 = 0."), (4, "Factor first."), (-2, "x must be positive."), (12, "Check 144 = 60?")],
  "x² − 4x − 12 = 0, (x − 6)(x + 2) = 0, x = 6.", "Move all terms to one side and factor.", "(x − ৬)(x + ২) = ০, ধনাত্মক মূল ৬।")
q(3, "Algebra", "Sequences", "In a sequence, a₁ = 3 and aₙ = 2aₙ₋₁ + 1 for n ≥ 2. What is a₄?", 31, [(15, "This is a₃."), (7, "This is a₂."), (63, "This is a₅."), (25, "Recheck 2 × 15 + 1.")],
  "a₂ = 7, a₃ = 15, a₄ = 31.", "Build the terms one by one.", "a₂ = ৭, a₃ = ১৫, a₄ = ৩১।")
q(2, "Algebra", "Exponents", "If 3ˣ⁺¹ = 81, what is x?", 3, [(4, "81 = 3⁴, so x + 1 = 4."), (27, "Compare exponents."), (2, "Recheck."), (5, "Subtract 1.")],
  "81 = 3⁴, so x + 1 = 4 and x = 3.", "Write both sides with the same base.", "৮১ = ৩⁴, তাই x + ১ = ৪, x = ৩।")
q(3, "Algebra", "Word problems", "A company sells q = 100 − 2p units at price p dollars. What is the greatest possible revenue p × q, in dollars?", 1250,
  [(2500, "Revenue = p(100 − 2p), which peaks at p = 25."), (1200, "Check p = 25."), (1000, "Check the vertex at p = 25."), (625, "Recheck.")],
  "R = 100p − 2p², vertex at p = 25, R = 25 × 50 = 1,250.", "A downward parabola peaks halfway between its zeros (p = 0 and p = 50).", "আয় = ১০০p − ২p², সর্বোচ্চ p = ২৫ এ, আয় ১২৫০।", unit="$")
q(2, "Algebra", "Identities", "If (a + b)² = 49 and ab = 6, what is a² + b²?", 37, [(43, "Subtract 2ab, not ab."), (49, "Subtract 2ab."), (55, "Subtract, do not add."), (25, "Recheck 49 − 12.")],
  "a² + b² = (a + b)² − 2ab = 49 − 12 = 37.", "Use (a + b)² = a² + 2ab + b².", "a² + b² = ৪৯ − ১২ = ৩৭।")

# ---------------- Verbal Reasoning (23): 10 CR + 13 RC ----------------
v(2, "Critical Reasoning", "Weaken", "In 2024 a school district started a new reading program, and average reading scores rose 10% that year. The superintendent concludes that the program caused the rise. Which statement most weakens this conclusion?",
  "In 2024 the district also cut average class size by a third.", [("Teachers liked the new program.", "Liking it does not show cause."), ("The program cost less than planned.", "Cost is irrelevant."), ("Reading scores in math classes were not measured.", "Irrelevant."), ("Some parents asked for the program.", "Does not affect cause.")],
  "Another big change at the same time could explain the rise.", "Weaken a cause claim by giving another possible cause.", "একই বছরে ক্লাসের আকার কমানো হয়েছিল, তাই উন্নতির অন্য কারণ থাকতে পারে।")
v(2, "Critical Reasoning", "Strengthen", "After a company switched to new packaging, damage claims for shipped goods fell 40%. The company says the packaging reduced damage. Which statement most strengthens this claim?",
  "Shipping volume, routes and carriers stayed the same over the period.", [("The new packaging is greener.", "Irrelevant to damage."), ("Customers like the new design.", "Irrelevant."), ("Damage claims had been rising for years.", "Does not rule out other causes."), ("The packaging costs more.", "Irrelevant.")],
  "It removes other explanations for the drop.", "Strengthen by ruling out alternatives.", "অন্য সব কিছু একই ছিল, তাই প্যাকেজিংই কারণ হওয়ার সম্ভাবনা বাড়ে।")
v(3, "Critical Reasoning", "Assumption", "Electric scooters produce no exhaust. Therefore, if more city trips are made by scooter, city air pollution will fall. The argument assumes that:",
  "scooter trips will mostly replace car trips rather than walking or transit trips.", [("scooters are cheaper than cars.", "Cost is not needed."), ("all residents can ride scooters.", "Too strong and not needed."), ("cars will soon be banned.", "Not needed."), ("scooters are faster than buses.", "Not needed.")],
  "If scooters replace walking, pollution does not fall.", "Negate the choice: if false, the argument breaks.", "স্কুটার মূলত গাড়ির যাত্রা প্রতিস্থাপন করবে, এই অনুমান দরকার।")
v(2, "Critical Reasoning", "Inference", "Every member of the chess club is a student. Some students are on the swim team. Which statement must be true?",
  "Every member of the chess club is a student, whether or not any is a swimmer.", [("Some chess club members swim.", "Not guaranteed."), ("No swimmer is in the chess club.", "Not guaranteed."), ("All students are in the chess club.", "Reverses the statement."), ("Some swimmers are not students.", "Not stated.")],
  "Only the first statement is certain. The swimmers may or may not overlap with the club.", "Must-be-true answers repeat or combine facts without adding.", "শুধু এটুকু নিশ্চিত: দাবা ক্লাবের সবাই ছাত্র।")
v(2, "Critical Reasoning", "Evaluate", "A city plans a fee for driving downtown at rush hour to reduce traffic. Which question is most useful for judging whether the plan will work?",
  "Do drivers have practical other ways to travel downtown at rush hour?", [("How many tourists visit each year?", "Not about rush-hour driving."), ("What color will the toll signs be?", "Irrelevant."), ("Did the mayor win the last election?", "Irrelevant."), ("How old are downtown buildings?", "Irrelevant.")],
  "A fee reduces driving only if people can switch to other options.", "Pick the question whose answer could make the plan succeed or fail.", "চালকদের বিকল্প পথ বা যানবাহন আছে কিনা, তাই মূল প্রশ্ন।")
v(3, "Critical Reasoning", "Paradox", "The city doubled downtown parking fees in March, yet the number of cars parked downtown rose that month. Which statement best explains this?",
  "A large new office complex opened downtown in March, bringing thousands of commuters.", [("Parking fees are higher in other cities.", "Does not explain the rise."), ("Some drivers complained about the fees.", "Does not explain it."), ("The fee change was reported in the news.", "Does not explain it."), ("Downtown streets were cleaned in March.", "Irrelevant.")],
  "More demand from new workers outweighed the higher price.", "Find a new factor that lets both facts be true.", "নতুন অফিস খোলায় চাহিদা বেড়েছে, তাই ফি বাড়লেও গাড়ি বেড়েছে।")
v(2, "Critical Reasoning", "Flaw", "Most successful chief executives read many books a year. So reading many books will make a person a successful chief executive. The reasoning is flawed because it",
  "treats a link between two things as proof that one causes the other.", [("uses an average instead of a total.", "No average is used."), ("relies on a biased survey.", "No survey is described."), ("ignores the cost of books.", "Irrelevant."), ("defines success too narrowly.", "Not the main flaw.")],
  "A correlation does not show causation.", "Look for cause claims built only on a pattern.", "সম্পর্ক থাকলেই কারণ প্রমাণ হয় না।")
v(2, "Critical Reasoning", "Weaken", "In a large study, people who drank green tea daily lived longer on average. Researchers conclude that green tea increases life span. Which statement most weakens this?",
  "The daily tea drinkers in the study also exercised more and smoked less than the others.", [("Green tea contains antioxidants.", "Strengthens."), ("Some people dislike green tea.", "Irrelevant."), ("The study lasted ten years.", "Neutral."), ("Black tea is also popular.", "Irrelevant.")],
  "Other habits could explain the longer lives.", "Another cause weakens a cause claim.", "চা পানকারীরা বেশি ব্যায়াম করত ও কম ধূমপান করত, অন্য কারণ।")
v(2, "Critical Reasoning", "Strengthen", "A farm plans to switch from sprinklers to drip irrigation to cut its water use. Which statement most supports the plan?",
  "Drip irrigation delivers water at the roots, so much less is lost to evaporation and runoff.", [("Drip systems are newer.", "Newness is not evidence."), ("Sprinklers are noisy.", "Irrelevant."), ("Neighbors use sprinklers.", "Irrelevant."), ("The farm grows several crops.", "Irrelevant.")],
  "It gives a reason the switch saves water.", "Supply a mechanism that links the plan to the goal.", "ড্রিপ সেচে বাষ্পীভবন ও অপচয় কম, তাই পানি বাঁচে।")
v(3, "Critical Reasoning", "Complete the argument", "The museum is considering an entry fee. But free admission brings many first-time visitors, and first-time visitors are the main source of new members, whose yearly fees fund most programs. So the museum should keep free admission, because ____",
  "an entry fee could reduce the new memberships that pay for most programs.", [("members prefer quiet galleries.", "Irrelevant."), ("other museums charge fees.", "Does not support keeping it free."), ("tickets are hard to print.", "Irrelevant."), ("the museum has many paintings.", "Irrelevant.")],
  "It completes the chain: fee, fewer first-timers, fewer members, less money.", "The blank should finish the logic already given.", "ফি দিলে নতুন সদস্য কমবে, আর তাদের ফি-ই বেশিরভাগ কাজ চালায়।")

SETS["rc1"] = {"html": "<p><b>Passage 1</b></p><p>Coral reefs cover less than one percent of the ocean floor, yet they support roughly a quarter of all known marine species. This richness depends on a partnership: tiny algae live inside coral tissue, making food through photosynthesis and passing much of it to the coral. In return, the coral provides shelter and nutrients.</p><p>When water becomes too warm, this partnership breaks down. Stressed corals expel their algae and turn white, a process called bleaching. Bleached corals are not dead, and many recover if temperatures fall within weeks. If heat persists, however, the corals starve. Some researchers are now breeding heat-tolerant corals, but critics warn that such efforts can treat only small areas and do not address the warming that causes bleaching.</p>"}
SETS["rc2"] = {"html": "<p><b>Passage 2</b></p><p>For decades, many retailers measured success mainly by sales per square foot. Online shopping has weakened that measure. A customer may examine a product in a store and then buy it on the same company's website, so the store's contribution never appears in its own sales figures.</p><p>Some firms now assign part of each online sale to the nearest store, arguing that stores act as showrooms. Store managers welcome the change, since it rewards service that previously went unrecognized. Finance officers are more cautious: they note that the formulas used to share credit are often arbitrary and can make weak stores look healthier than they are.</p>"}
SETS["rc3"] = {"html": "<p><b>Passage 3</b></p><p>Economists once assumed that people save money mainly according to their income and interest rates. Behavioral research has shown that the design of choices also matters. When companies enroll new workers in a retirement plan automatically, letting them opt out, participation often rises above 80 percent. When workers must actively sign up, participation can be far lower, even though the plan is identical.</p><p>Supporters call this a gentle nudge that helps people act on their own long-term goals. Critics reply that defaults can steer people into choices that do not suit them, for example a contribution rate that is too low to provide enough retirement income. Even many supporters now favor defaults that rise slowly over time, combined with clear information about how to change them.</p>"}
RC = [
 ("rc1", 1, "Main idea", "The passage is mainly concerned with", "explaining how coral bleaching happens and discussing one response to it",
  [("arguing that all coral reefs will soon die", "Too extreme; many recover."), ("comparing coral reefs with rain forests", "Not discussed."), ("describing how algae reproduce", "Not discussed."), ("praising researchers who breed corals", "Critics are also presented.")]),
 ("rc1", 2, "Detail", "According to the passage, bleached corals", "can recover if the water cools within a few weeks",
  [("are always dead", "The passage says they are not dead."), ("produce more algae", "They expel algae."), ("cover most of the ocean floor", "Reefs cover less than one percent."), ("grow faster in warm water", "Not stated.")]),
 ("rc1", 2, "Inference", "The critics mentioned in the passage would most likely agree that", "breeding heat-tolerant corals cannot by itself solve the problem of bleaching",
  [("breeding corals is the best solution", "They criticize it."), ("ocean warming is not a cause of bleaching", "They name warming as the cause."), ("coral reefs support few species", "Contradicts the passage."), ("algae harm corals", "The passage says they help.")]),
 ("rc1", 3, "Function", "The first paragraph serves mainly to", "explain why the partnership between coral and algae matters before describing how it fails",
  [("argue against coral breeding", "That comes later."), ("give the history of reef research", "No history is given."), ("list threats to fish", "Not discussed."), ("define photosynthesis in detail", "Only mentioned briefly.")]),
 ("rc2", 1, "Main idea", "The primary purpose of the passage is to", "describe a change in how retailers measure store performance and the reactions to it",
  [("argue that physical stores should close", "Not argued."), ("explain how websites are designed", "Not discussed."), ("prove that sales per square foot is useless", "Too strong."), ("compare retailers in different countries", "Not discussed.")]),
 ("rc2", 2, "Detail", "According to the passage, sales per square foot has become a weaker measure because", "customers may see a product in a store but buy it online",
  [("stores have grown larger", "Not stated."), ("prices have risen", "Not stated."), ("managers report sales late", "Not stated."), ("online sales have fallen", "The opposite is implied.")]),
 ("rc2", 2, "Inference", "The finance officers' concern suggests that they believe", "shared-credit formulas could hide real weaknesses in some stores",
  [("stores give no value to customers", "Too extreme."), ("online sales should be ignored", "Not suggested."), ("managers work too little", "Not suggested."), ("showrooms should be bigger", "Not suggested.")]),
 ("rc2", 3, "Attitude", "The author's attitude toward the new credit-sharing practice is best described as", "balanced, presenting both its appeal and its risks",
  [("strongly opposed", "The author does not take a side."), ("enthusiastic", "Risks are also given."), ("dismissive", "Not dismissive."), ("confused", "The explanation is clear.")]),
 ("rc3", 1, "Main idea", "The passage is primarily concerned with", "the effect of default settings on saving and the debate about using them",
  [("how interest rates are set", "Not the focus."), ("why economists dislike behavioral research", "Not stated."), ("the history of retirement plans", "Not discussed."), ("how to choose stocks", "Not discussed.")]),
 ("rc3", 2, "Detail", "According to the passage, automatic enrollment in retirement plans", "often raises participation compared with plans that require signing up",
  [("lowers participation", "The opposite."), ("is illegal in most firms", "Not stated."), ("forces workers to stay in the plan", "Workers can opt out."), ("changes the plan's investments", "The plan is identical.")]),
 ("rc3", 2, "Inference", "The critics would most likely object to a default that", "sets a savings rate too low for most workers' retirement needs",
  [("lets workers opt out", "They do not object to that."), ("provides clear information", "Not their concern."), ("rises over time", "That is a proposed fix."), ("uses interest rates", "Irrelevant.")]),
 ("rc3", 3, "Function", "The phrase \"even though the plan is identical\" is used to emphasize that", "the difference in participation comes from how the choice is presented, not from the plan itself",
  [("the plans have different costs", "They are identical."), ("workers misunderstand interest rates", "Not stated."), ("companies hide information", "Not stated."), ("participation cannot be measured", "It is measured.")]),
 ("rc3", 3, "Application", "Which policy would best match the approach that many supporters now favor?", "Start workers at a modest saving rate that rises a little each year, with simple steps to change it",
  [("Require every worker to save half of income", "Too forceful, not a default."), ("Remove retirement plans entirely", "Opposite."), ("Hide the opt-out option", "Opposes clear information."), ("Let interest rates decide enrollment", "Unrelated.")]),
]
for st, d, skill, qq, right, wrongs in RC:
    it = mc("v", d, "Reading Comprehension", skill, qq, right, wrongs, "Find the lines in the passage that support the answer.", "Choose the option the passage supports, not one that only sounds reasonable.", "উত্তরটি অনুচ্ছেদের তথ্যের সাথে মেলে।", numeric=False)
    it["set"] = st; V.append(it)

# ---------------- Data Insights (20) ----------------
DI.append(ds(1, "Number properties", "Is x > 0?", "x³ > 0", "x² > 0", "A", "(1) A cube keeps the sign, so x > 0. (2) x² > 0 is true for any nonzero x, positive or negative.", "Squares hide the sign; cubes keep it.", "(১) যথেষ্ট, (২) যথেষ্ট নয়।"))
DI.append(ds(2, "Integers", "What is the value of the integer n?", "3 < n < 6", "n is even", "C", "(1) n = 4 or 5. (2) Many even values. Together n = 4.", "Combine only after each alone fails.", "দুটো মিলিয়ে n = ৪।"))
DI.append(ds(1, "Word problems", "What is the total price of 3 pens and 2 notebooks?", "A pen costs $2.", "A notebook costs $3.", "C", "Each gives one price only. Together: 3 × 2 + 2 × 3 = $12.", "You need both unit prices.", "দুটো দাম একসাথে লাগবে।"))
DI.append(ds(2, "Geometry", "Is triangle ABC a right triangle?", "Its sides are 5, 12 and 13.", "Angle A is 30° and angle B is 60°.", "D", "(1) 5² + 12² = 13², yes. (2) Angle C = 90°, yes.", "Each statement alone answers yes.", "প্রতিটি আলাদাভাবে যথেষ্ট।"))
DI.append(ds(2, "Statistics", "What is the average of x, y and z?", "x + y = 10", "z = 5", "C", "Together the sum is 15, so the average is 5.", "An average needs the total.", "মোট ১৫, গড় ৫, দুটো লাগবে।"))
DI.append(ds(3, "Divisibility", "Is the positive integer n divisible by 6?", "n is divisible by 3.", "n is divisible by 4.", "C", "(1) 3 or 6 possible. (2) 4 or 12 possible. Together n is divisible by 12, so yes.", "6 = 2 × 3; you need both factors.", "দুটো মিলিয়ে ১২ দিয়ে বিভাজ্য, তাই ৬ দিয়েও।"))
DI.append(ds(3, "Ratios", "What is the ratio of men to women in a club?", "There are 12 more women than men.", "The club has 60 members.", "C", "Together: m + w = 60, w = m + 12, so m = 24, w = 36, ratio 2 : 3.", "Two equations for two unknowns.", "দুটো মিলিয়ে পুরুষ ২৪, নারী ৩৬।"))

SETS["ta1"] = {"html": "<p><b>Sales by region, 2025</b></p>" + table(["Region", "Stores", "Sales 2025 ($ thousands)", "Change from 2024"],
               [["North", 12, 840, "+5%"], ["South", 8, 720, "+12%"], ["East", 15, 900, "−3%"], ["West", 10, 650, "+8%"], ["Central", 5, 410, "+20%"]])}
TA = [
 [("East had the highest sales per store.", 1), ("Total 2025 sales of all regions were more than $3.5 million.", 0), ("Central had the largest percent change from 2024.", 0)],
 [("The median 2025 sales value is $720 thousand.", 0), ("South's 2024 sales were more than $650 thousand.", 1), ("More than half of the regions had higher sales in 2025 than in 2024.", 0)],
 [("North's 2024 sales were $800 thousand.", 0), ("The average number of stores per region is 10.", 0), ("West has more stores than South and Central combined.", 1)],
]
TAW = [["East: 900/15 = 60, South: 720/8 = 90, so false.", "840 + 720 + 900 + 650 + 410 = 3,520, true.", "+20% is the largest, true."],
       ["Sorted: 410, 650, 720, 840, 900, so the median is 720, true.", "720 ÷ 1.12 ≈ 643, false.", "4 of 5 grew, true."],
       ["840 ÷ 1.05 = 800, true.", "50 stores ÷ 5 = 10, true.", "10 versus 8 + 5 = 13, false."]]
for i, (rows, why) in enumerate(zip(TA, TAW)):
    it = multi("di", 2 + (i == 1), "Table Analysis", "Tables", "For each statement, choose True if it is supported by the table. Otherwise choose False.",
               [(p, ["True", "False"], a) for p, a in rows], "yn", "<br>".join(why), "Compute only what each statement needs.", "সারণি থেকে প্রতিটি বিবৃতি যাচাই করুন।", cols=["True", "False"], subwhy=why)
    it["set"] = "ta1"; DI.append(it)

bars = [("Jan", 20), ("Feb", 25), ("Mar", 30), ("Apr", 45), ("May", 50), ("Jun", 40)]
svg = '<svg viewBox="0 0 360 200" width="360" style="display:block;max-width:100%;margin-bottom:8px" role="img" aria-label="Monthly museum visitors"><line x1="40" y1="170" x2="350" y2="170" stroke="#333"/>' + "".join(
    f'<rect x="{50 + i * 50}" y="{170 - n * 3}" width="32" height="{n * 3}" fill="#2b5797"/><text x="{66 + i * 50}" y="{165 - n * 3}" font-size="11" text-anchor="middle">{n}</text><text x="{66 + i * 50}" y="185" font-size="11" text-anchor="middle">{m}</text>'
    for i, (m, n) in enumerate(bars)) + '<text x="5" y="15" font-size="11">Visitors (thousands)</text></svg>'
GI = [("The increase in visitors from March to April was [[0]] the increase from January to February.", [(["less than", "equal to", "three times"], 2)], "Mar to Apr: 15. Jan to Feb: 5. 15 = 3 × 5."),
      ("The number of visitors in May was [[0]] percent greater than in March.", [(["20", "50", "about 67"], 2)], "(50 − 30) ÷ 30 ≈ 0.667, about 67%."),
      ("The total number of visitors from January to June was [[0]] thousand, and the month with the most visitors was [[1]].", [(["180", "210", "240"], 1), (["April", "May", "June"], 1)], "20 + 25 + 30 + 45 + 50 + 40 = 210. May has 50.")]
for d, (text, subs, sol) in enumerate(GI):
    DI.append(multi("di", d + 1, "Graphics Interpretation", "Bar charts", "The graph shows the number of visitors to a museum each month. Use the drop-down menus to complete each statement.",
                    [("", o, a) for o, a in subs], "dd", sol, "Read values carefully from the bar labels.", "লেখচিত্র থেকে মান পড়ে হিসাব করুন।", text=text, fig=svg))

DI.append(multi("di", 1, "Two-Part Analysis", "Equations", "x + y = 12 and x − y = 4. Select a value for x and a value for y. Make only one selection in each column.",
                [("x", ["2", "4", "6", "8", "10"], 3), ("y", ["2", "4", "6", "8", "10"], 1)], "tp", "Adding gives 2x = 16, x = 8, y = 4.", "Solve the system first.", "x = ৮, y = ৪।", cols=["Value of x", "Value of y"]))
DI.append(multi("di", 2, "Two-Part Analysis", "Linear models", "A car rental costs a fixed fee plus a charge per kilometer. A 100 km trip costs $70 and a 200 km trip costs $110. Select the fixed fee and the cost per kilometer.",
                [("fee", ["0.25", "0.40", "20", "30", "40"], 3), ("perkm", ["0.25", "0.40", "20", "30", "40"], 1)], "tp", "Extra 100 km costs $40, so $0.40 per km. Fee = 70 − 40 = $30.", "The difference removes the fixed fee.", "প্রতি কিমি ০.৪০ ডলার, স্থির ফি ৩০ ডলার।", cols=["Fixed fee ($)", "Cost per km ($)"]))
DI.append(multi("di", 3, "Two-Part Analysis", "Arguments", "Claim: opening the campus library on Sundays will increase the total hours students spend studying. Select the statement that most strengthens the claim and the statement that most weakens it.",
                [("s", ["Surveys show many students lack a quiet place to study on Sundays.", "The library painted its reading rooms last year.", "In a pilot term, students studied about the same total hours whether or not the library opened on Sundays.", "Some professors hold office hours on Fridays.", "The campus café opens at noon on Sundays."], 0),
                 ("w", ["Surveys show many students lack a quiet place to study on Sundays.", "The library painted its reading rooms last year.", "In a pilot term, students studied about the same total hours whether or not the library opened on Sundays.", "Some professors hold office hours on Fridays.", "The campus café opens at noon on Sundays."], 2)],
                "tp", "A shows unmet need (strengthens). The pilot result shows no change in total hours (weakens).", "Direct evidence about total study hours matters most.", "প্রথমটি দাবি জোরালো করে, পাইলট ফলাফল দুর্বল করে।", cols=["Strengthens", "Weakens"]))

SETS["msr1"] = {"tabs": [
    {"t": "Email", "html": "<p><b>From the manager:</b> We are planning a one-day team offsite for all 30 employees. The total budget is $12,000 and must cover the venue, lunch and transport.</p>"},
    {"t": "Venue quotes", "html": table(["Venue", "Price", "Lunch", "Capacity"], [["A", "$250 per person", "Included", "Up to 50"], ["B", "$6,000 flat fee", "$60 per person", "Up to 40"], ["C", "$9,500 flat fee", "Included", "Up to 25"]])},
    {"t": "Policy", "html": "<p><b>Travel policy:</b> Transport to the venue costs $40 per person and must come from the offsite budget. The venue must hold everyone attending.</p>"}]}
m1 = mc("di", 2, "Multi-Source Reasoning", "Combining sources", "Which venues meet both the capacity rule and the budget, including lunch and transport?", "A and B only",
        [("A only", "B costs $9,000, within budget."), ("B only", "A costs $8,700, within budget."), ("A, B and C", "C holds only 25 people."), ("C only", "C is too small.")],
        "Transport 30 × 40 = 1,200. A: 7,500 + 1,200 = 8,700. B: 6,000 + 1,800 + 1,200 = 9,000. C: too small.", "Check every rule from every tab.", "A ও B দুটোই শর্ত মানে; C তে জায়গা কম।", numeric=False)
m2 = mc("di", 2, "Multi-Source Reasoning", "Combining sources", "What is the lowest total cost (venue, lunch and transport) for a venue that meets all the rules?", 8700,
        [(7500, "This leaves out transport."), (9000, "This is Venue B."), (10700, "This is Venue C, which is too small."), (12000, "This is the budget.")],
        "Venue A: 30 × 250 + 1,200 = $8,700.", "Include every cost the policy lists.", "সবচেয়ে কম খরচ ভেন্যু A, ৮৭০০ ডলার।", unit="$")
m3 = multi("di", 3, "Multi-Source Reasoning", "Inference", "For each statement, choose Yes if it can be concluded from the information. Otherwise choose No.",
           [("With Venue B, $3,000 of the budget would be left.", ["Yes", "No"], 0), ("If 10 more employees attended, Venue A would still be within budget.", ["Yes", "No"], 0), ("If 10 more employees attended, Venue B would be over its capacity.", ["Yes", "No"], 1)],
           "yn", "12,000 − 9,000 = 3,000 (yes). A for 40: 10,000 + 1,600 = 11,600 (yes). B holds up to 40 (no).", "Recompute with the new numbers.", "নতুন সংখ্যা দিয়ে আবার হিসাব করুন।", cols=["Yes", "No"])
m4 = mc("di", 3, "Multi-Source Reasoning", "What if", "If 40 employees attended, which venue would cost less in total, and by how much?", "Venue B, by $1,600",
        [("Venue A, by $1,600", "A costs $11,600, B costs $10,000."), ("Venue B, by $400", "Recheck lunch for 40."), ("They would cost the same", "Not equal."), ("Venue C, by $500", "C holds only 25.")],
        "A: 40 × 250 + 1,600 = 11,600. B: 6,000 + 2,400 + 1,600 = 10,000. Difference 1,600.", "Per-person and flat prices change differently as the group grows.", "৪০ জন হলে B সস্তা, ১৬০০ ডলার কম।", numeric=False)
for it in (m1, m2, m3, m4):
    it["set"] = "msr1"; DI.append(it)

import random
# ---------------- forms 2-20: generated Quant + DI, hand-written Verbal ----------------
from gen_gmat import make_form, fp
import verbal_a, verbal_b, verbal_c, verbal_d, verbal_e
VF = {**verbal_a.FORMS, **verbal_b.FORMS, **verbal_c.FORMS, **verbal_d.FORMS, **verbal_e.FORMS}
USED = {fp(x) for x in Q + DI if not x.get("set")}  # form 1 questions count as used
CR_TIP = {"Weaken": "Find the gap between the evidence and the conclusion, then pick the fact that widens it, often another cause.", "Strengthen": "Pick the fact that closes the gap between the evidence and the conclusion, often by ruling out another cause.",
          "Assumption": "Negate each option. The right one, once negated, makes the argument fall apart.", "Flaw": "Name the gap in the reasoning in your own words before you read the options.",
          "Evaluate": "Pick the question whose two possible answers would push the conclusion in opposite directions.", "Boldface": "Label each bold part (conclusion, evidence for it, or a view the author opposes) before you read the options.",
          "Inference": "The answer must follow from the statements alone. Reject anything stronger or wider than what is given.", "Paradox": "Find a fact that lets both surprising statements be true at the same time.",
          "Complete the argument": "The blank must finish the author's own line of reasoning.", "Method": "Describe how the argument works, not what it says."}
RC_TIP = {"Main idea": "The right answer covers the whole passage, not one paragraph.", "Detail": "Find the exact lines. The right answer restates them.", "Inference": "The right answer is a small step from the text, never a leap.",
          "Function": "Ask why the author put the sentence there.", "Application": "Match the structure of the idea, not its topic.", "Tone": "Watch the author's qualifiers and word choices.",
          "Structure": "Map each paragraph's job before you read the options.", "Strengthen": "Find the claim first, then the fact that supports it most directly.", "Weaken": "Find the claim first, then the fact that most directly undercuts it."}
FORM_IDS = [None]
CR_BN = "যুক্তিটি কোন বিকল্পে সবচেয়ে বেশি প্রভাবিত হয় তা দেখুন।"; RC_BN = "উত্তরটি অনুচ্ছেদের তথ্যের সাথে মেলে।"
for k in range(2, 21):
    fq, fdi, fsets = make_form(k, USED); SETS.update(fsets)
    fv = []
    for row in VF[k]["cr"]:
        if len(row) == 6:  # forms 11-20: (skill, diff, stem, right, why right, [(wrong, why wrong)])
            skill, d, stem, right, rw, wr = row
            it = mc("v", d, "Critical Reasoning", skill, stem, right, wr, rw, CR_TIP.get(skill, CR_TIP["Inference"]), CR_BN, numeric=False); it["why"][it["ans"]] = "Correct. " + rw; fv.append(it); continue
        skill, stem, right, wrongs = row
        fv.append(mc("v", 2, "Critical Reasoning", skill, stem, right, [(w, "This does not answer what the question asks.") for w in wrongs],
                     "Find the conclusion and the evidence, then test each option against them.", "Pick the option that changes the link between evidence and conclusion.", CR_BN, numeric=False))
    for j, (html, qs) in enumerate(VF[k]["rc"]):
        sid = f"rc{k}_{j}"; SETS[sid] = {"html": html}
        for row in qs:
            if len(row) == 6:
                skill, d, q, right, rw, wr = row
                it = mc("v", d, "Reading Comprehension", skill, q, right, wr, rw, RC_TIP.get(skill, RC_TIP["Inference"]), RC_BN, numeric=False); it["why"][it["ans"]] = "Correct. " + rw
                it["set"] = sid; fv.append(it); continue
            skill, q, right, wrongs = row
            it = mc("v", 2, "Reading Comprehension", skill, q, right, [(w, "Not supported by the passage.") for w in wrongs], "Find the lines in the passage that support the answer.", "Choose what the passage supports, not what only sounds reasonable.", RC_BN, numeric=False)
            it["set"] = sid; fv.append(it)
    assert (len(fq), len(fv), len(fdi)) == (21, 23, 20), (k, len(fq), len(fv), len(fdi))
    if k >= 11:  # unreleased forms 11-20: each letter A-E is the Verbal answer 4 or 5 times per form (forms 1-10 keep their released order)
        rs = random.Random(f"gmat-verbal-form{k}"); slots = [0, 1, 2, 3, 4] * 4 + rs.sample(range(5), 3); rs.shuffle(slots)
        for it, t in zip(fv, slots): it["target"] = t
    FORM_IDS.append((fq, fv, fdi))
    Q.extend(fq); V.extend(fv); DI.extend(fdi)
for pre, arr in (("q", Q), ("v", V), ("di", DI)):
    for i, it in enumerate(arr, 1):
        it["id"] = f"{pre}{i:03d}"
        if it.pop("shuffle", False):  # spread correct text answers over A-E (seeded, stable)
            rng = random.Random(it["id"] + "gmat-beta"); order = list(range(len(it["opts"]))); rng.shuffle(order)
            if "target" in it: order.remove(it["ans"]); order.insert(it["target"], it["ans"])  # right answer lands on its balanced slot
            it.pop("target", None)
            it["opts"] = [it["opts"][k] for k in order]; it["why"] = [it["why"][k] for k in order]; it["ans"] = order.index(it["ans"])
assert (len(Q), len(V), len(DI)) == (420, 460, 400), (len(Q), len(V), len(DI))
forms = [{"q": [x["id"] for x in Q[:21]], "v": [x["id"] for x in V[:23]], "di": [x["id"] for x in DI[:20]]}]
forms += [{"q": [x["id"] for x in fq], "v": [x["id"] for x in fv], "di": [x["id"] for x in fdi]} for fq, fv, fdi in FORM_IDS[1:]]
# Keep released ids stable: saved history is keyed by id. A released item whose content changed
# (a repeated question that was redrawn) keeps its old content under its old id; the new question
# gets a fresh id at the end and the form points to it.
_rel = os.path.join(os.path.dirname(os.path.abspath(__file__)), "released_v10_data.js")
if os.path.exists(_rel):
    _t = open(_rel, encoding="utf-8").read(); REL = json.loads(_t[_t.index("=") + 1:].rstrip().rstrip(";"))
    _key = lambda x: json.dumps({a: b for a, b in x.items() if a != "id"}, sort_keys=True, ensure_ascii=False)
    for pre, arr, fk in (("q", Q, "q"), ("v", V, "v"), ("di", DI, "di")):
        rm = {x["id"]: x for x in REL[pre]}; swap = {}
        for i, it in enumerate(list(arr)):
            old = rm.get(it["id"])
            if old and _key(old) != _key(it):
                new = dict(it); new["id"] = f"{pre}{len(arr) + 1:03d}"; swap[it["id"]] = new["id"]
                arr[i] = old; arr.append(new)
        for f in forms:
            f[fk] = [swap.get(x, x) for x in f[fk]]
        if swap: print(f"{pre}: {len(swap)} redrawn released items moved to new ids")
data = {"q": Q, "v": V, "di": DI, "sets": SETS, "forms": forms, "beta": False,
        "built": "2027-01-02"}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "GMAT Practice App", "data.js")
open(out, "w", encoding="utf-8").write("window.GMAT = " + json.dumps(data, ensure_ascii=False) + ";\n")
print("wrote", out, len(Q), len(V), len(DI))
