"""Precalculus and admission preparation. Original problems; every answer is computed
here, then re-checked by the app's own grader during the build. Maths is written
between [[ and ]] and rendered by the app."""
import math
from fractions import Fraction as F
import dsl
from dsl import fr


def poly(cs, var="x"):
    """[1, -5, 6] -> x^2 - 5x + 6"""
    out, n = "", len(cs) - 1
    for i, c in enumerate(cs):
        c = F(c)
        if c == 0:
            continue
        p = n - i
        mag = abs(c)
        body = (fr(mag) if (mag != 1 or p == 0) else "") + (var if p >= 1 else "") + ("^%d" % p if p > 1 else "")
        out += (" - " if c < 0 else " + ") + body if out else ("-" if c < 0 else "") + body
    return out or "0"


def sg(v, var=""):
    """Signed term for joining: 3 -> '+ 3', -2 -> '- 2', 0 -> ''."""
    v = F(v)
    return "" if v == 0 else ("+ " if v > 0 else "- ") + fr(abs(v)) + var


def num(ans, label="", **kw):
    return dict(type="number", answer=ans if isinstance(ans, str) else fr(ans), label=label, **kw)


def build():
    c = dsl.new_course("pre-calc", "Precalculus and admission prep",
                       "The algebra, functions and trigonometry that Calculus I assumes, with business and marketing numbers.",
                       prefix="pc", subject="math")
    a = dsl.Author(c)
    S = lambda k: "pc.s%s" % k

    # =================================================================== UNIT A
    a.unit("pcA", "Algebra readiness")

    # ------------------------------------------------------------------ S1
    a.section("Numbers you can trust", "Work exactly with fractions, percentages and exponents.")

    def frac(a1, b1, op, a2, b2):
        x, y = F(a1, b1), F(a2, b2)
        r = {"+": x + y, "-": x - y, "*": x * y, "/": x / y}[op]
        word = {"+": "add", "-": "subtract", "*": "multiply", "/": "divide"}[op]
        common = b1 * b2 // math.gcd(b1, b2)
        steps = {"+": "Common denominator %d: [[%d/%d %s %d/%d]]." % (common, a1 * common // b1, common, op, a2 * common // b2, common),
                 "-": "Common denominator %d: [[%d/%d %s %d/%d]]." % (common, a1 * common // b1, common, op, a2 * common // b2, common),
                 "*": "Multiply tops and bottoms: [[%d/%d]]." % (a1 * a2, b1 * b2),
                 "/": "Flip the second fraction and multiply: [[%d/%d * %d/%d = %d/%d]]." % (a1, b1, b2, a2, a1 * b2, b1 * a2)}[op]
        return dict(title="%s fractions" % word.capitalize(),
                    prompt="Calculate [[%d/%d %s %d/%d]]. Give an exact answer, reduced or not." % (a1, b1, op, a2, b2),
                    parts=[num(r, exact=True)],
                    method="For + and -, rewrite both fractions over a common denominator, then combine the tops. For *, multiply tops and bottoms. For /, flip the second fraction and multiply.",
                    hints=["Decide which rule applies: + and - need a common denominator; * and / do not.",
                           "To divide by a fraction, multiply by its reciprocal. To add, the denominators must match first." if op in "+/" else "Rewrite each fraction so both have the same denominator, or multiply straight across for *.",
                           steps + " Then reduce if you can."],
                    explain=steps + " Result: [[%s]]." % fr(r))
    a.mcomp("frac", "Calculate exactly with fractions",
        recap="A fraction is a division you have not carried out yet. Add and subtract over a common denominator. Multiply straight across. Divide by flipping the second fraction.",
        pages=[("concept", "Fractions are exact", """
Decimals round. Fractions do not, and calculus expects exact answers such as [[2/3]], not 0.67.

- **Add or subtract**: same denominator first. [[1/4 + 1/6 = 3/12 + 2/12 = 5/12]].
- **Multiply**: tops together, bottoms together. [[2/3 * 3/5 = 6/15 = 2/5]].
- **Divide**: flip the second fraction, then multiply. [[2/3 / 4/5 = 2/3 * 5/4 = 10/12 = 5/6]].

In this course you type fractions with a slash: `5/12`."""),
               ("example", "Worked example: share of budget", """
A team spends [[3/8]] of its budget on paid search and [[1/6]] on email. What fraction is left?

1. Spent: [[3/8 + 1/6]]. Common denominator 24: [[9/24 + 4/24 = 13/24]].
2. Left: [[1 - 13/24 = 24/24 - 13/24 = 11/24]].

The answer is [[11/24]]. It cannot be reduced because 11 is prime and does not divide 24.""")],
        fam=frac, variants=[dict(a1=1, b1=2, op="+", a2=1, b2=3), dict(a1=3, b1=4, op="-", a2=1, b2=6),
                            dict(a1=2, b1=3, op="*", a2=9, b2=10), dict(a1=5, b1=8, op="/", a2=15, b2=4), dict(a1=5, b1=6, op="+", a2=3, b2=8)])

    def pct(kind, p, q):
        if kind == "rate":
            r = F(q, p) * 100
            return dict(title="Click rate", prompt="A campaign sent %d emails and got %d clicks. What is the click rate, as a percentage?" % (p, q),
                        parts=[num(r, "%", pct=True)], method="rate = part / whole * 100.",
                        hints=["A rate is the part divided by the whole.", "Divide clicks by emails sent, then multiply by 100.", "[[%d / %d * 100]]." % (q, p)],
                        explain="[[%d / %d = %s]], and times 100 gives [[%s]]%%." % (q, p, fr(F(q, p)), fr(r)))
        if kind == "change":
            r = F(q - p, p) * 100
            return dict(title="Percent change", prompt="Weekly signups went from %d to %d. What is the percent change? Use a minus sign for a decrease." % (p, q),
                        parts=[num(r, "%", pct=True)], method="percent change = (new - old) / old * 100. Always divide by the old value.",
                        hints=["Find the change first: new minus old.", "Divide the change by the starting value, not the ending value.", "[[(%d - %d) / %d * 100]]." % (q, p, p)],
                        explain="Change is [[%d]]. Divided by the old value [[%d]] that is [[%s]], which is [[%s]]%%." % (q - p, p, fr(F(q - p, p)), fr(r)))
        if kind == "points":
            r = F(q - p, p) * 100
            return dict(title="Relative lift", prompt="An open rate rose from %d%% to %d%%. What is the relative increase, as a percentage of the original rate?" % (p, q),
                        parts=[num(r, "%", pct=True)], method="The rise in percentage points is new - old. The relative lift divides that by the old rate.",
                        hints=["%d%% to %d%% is a rise of %d percentage points. That is not the answer." % (p, q, q - p), "Relative change compares the rise to where you started.", "[[(%d - %d) / %d * 100]]." % (q, p, p)],
                        explain="The rise is [[%d]] points on a base of [[%d]]: [[%d/%d = %s]], so [[%s]]%%." % (q - p, p, q - p, p, fr(F(q - p, p)), fr(r)))
        r = F(q * 100, 100 - p)
        return dict(title="Undo a discount", prompt="After a %d%% discount a plan costs $%d. What was the price before the discount?" % (p, q),
                    parts=[num(r, "$")], method="A p% discount multiplies the price by (1 - p/100). Divide by that multiplier to go back.",
                    hints=["Do not add %d%% of $%d back on. The discount was a share of the original price." % (p, q), "The discounted price is [[%g]] times the original." % ((100 - p) / 100.0), "original = [[%d / %g]]." % (q, (100 - p) / 100.0)],
                    explain="[[%d = %g * original]], so original [[= %d / %g = %s]]." % (q, (100 - p) / 100.0, q, (100 - p) / 100.0, fr(r)))
    a.mcomp("pct", "Use percentages, rates and percent change", prereqs=[S("1.frac")],
        recap="A percentage is a fraction out of 100. A rate is part over whole. A percent change is the change divided by the starting value.",
        pages=[("concept", "Three questions that look alike", """
- **Rate**: what share is this? [[part / whole * 100]]. 90 opens from 600 sends is [[90/600 * 100 = 15]]%.
- **Percent change**: how much did it move? [[(new - old) / old * 100]]. From 80 to 100 is [[20/80 * 100 = 25]]%.
- **Reverse**: what was it before? Divide by the multiplier. A price after a 25% cut is [[0.75]] of the original.

Percentage points and percent are different things. A rate going from 10% to 12% rose 2 points, which is a 20% relative increase."""),
               ("example", "Worked example: reading an A/B test", """
Version A: 2,000 sends, 60 conversions. Version B: 2,000 sends, 75 conversions.

1. Rate A: [[60/2000 * 100 = 3]]%. Rate B: [[75/2000 * 100 = 3.75]]%.
2. Difference: [[0.75]] percentage points.
3. Relative lift: [[0.75 / 3 * 100 = 25]]%.

"B lifted conversions by 25%" and "B added 0.75 points" are both true. Say which one you mean.""")],
        fam=pct, variants=[dict(kind="rate", p=4000, q=120), dict(kind="change", p=250, q=300), dict(kind="points", p=20, q=25),
                           dict(kind="undo", p=20, q=60), dict(kind="change", p=400, q=340)])

    def expo(kind, m, n):
        if kind == "mul":
            return dict(title="Multiply powers", prompt="Simplify [[x^%d * x^%d]] to a single power of x." % (m, n), parts=[dict(type="expr", answer="x^%d" % (m + n), forbid=r"\*|x.*x", forbidMsg="Write it as one power of x.")],
                        method="Same base multiplied: add the exponents.", hints=["The base is the same, so only the exponents combine.", "Multiplying powers of the same base adds the exponents.", "[[x^(%d + %d)]]." % (m, n)],
                        explain="[[x^%d * x^%d = x^(%d+%d) = x^%d]]." % (m, n, m, n, m + n))
        if kind == "pow":
            return dict(title="Power of a power", prompt="Simplify [[(x^%d)^%d]] to a single power of x." % (m, n), parts=[dict(type="expr", answer="x^%d" % (m * n), forbid=r"\)\^", forbidMsg="Write it as one power of x.")],
                        method="A power raised to a power: multiply the exponents.", hints=["This is not the same as multiplying two powers.", "A power of a power multiplies the exponents.", "[[x^(%d * %d)]]." % (m, n)],
                        explain="[[(x^%d)^%d = x^(%d*%d) = x^%d]]." % (m, n, m, n, m * n))
        if kind == "div":
            return dict(title="Divide powers", prompt="Simplify [[x^%d / x^%d]] to a single power of x." % (m, n), parts=[dict(type="expr", answer="x^%d" % (m - n), forbid=r"x.*x", forbidMsg="Write it as one power of x.")],
                        method="Same base divided: subtract the exponents (top minus bottom).", hints=["The base is the same, so only the exponents combine.", "Dividing powers of the same base subtracts the exponents.", "[[x^(%d - %d)]]." % (m, n)],
                        explain="[[x^%d / x^%d = x^(%d-%d) = x^%d]]." % (m, n, m, n, m - n))
        r = F(1, m ** n)
        return dict(title="Negative exponent", prompt="Evaluate [[%d^(-%d)]] as an exact fraction." % (m, n), parts=[num(r, exact=True)],
                    method="A negative exponent means one over the positive power.", hints=["A negative exponent does not make the number negative.", "[[a^(-n) = 1 / a^n]].", "[[1 / %d^%d]]." % (m, n)],
                    explain="[[%d^(-%d) = 1/%d^%d = %s]]." % (m, n, m, n, fr(r)))
    a.mcomp("exp", "Apply the exponent rules", prereqs=[S("1.frac")],
        recap="Same base: multiplying adds exponents, dividing subtracts them, a power of a power multiplies them. A negative exponent means one over.",
        pages=[("concept", "Four rules", """
- [[x^a * x^b = x^(a+b)]]
- [[x^a / x^b = x^(a-b)]]
- [[(x^a)^b = x^(a*b)]]
- [[x^(-a) = 1 / x^a]] and [[x^0 = 1]]

A fractional exponent is a root: [[x^(1/2) = sqrt(x)]].

Type powers with `^`: `x^7`."""),
               ("example", "Worked example", """
Simplify [[(x^3)^2 * x^4 / x^5]].

1. Power of a power: [[(x^3)^2 = x^6]].
2. Multiply: [[x^6 * x^4 = x^10]].
3. Divide: [[x^10 / x^5 = x^5]].

Each step used exactly one rule. When a problem looks crowded, do one rule per line.""")],
        fam=expo, variants=[dict(kind="mul", m=3, n=4), dict(kind="pow", m=2, n=5), dict(kind="div", m=9, n=4), dict(kind="neg", m=2, n=3), dict(kind="mul", m=6, n=5)])

    # ------------------------------------------------------------------ S2
    a.section("Equations and inequalities", "Solve for an unknown and keep track of what each step does to both sides.")

    def lin(p, q, r, s):
        x = F(s - q, p - r)
        return dict(title="Solve a linear equation", prompt="Solve for x: [[%s = %s]]" % (poly([p, q]), poly([r, s])), parts=[num(x, "x =", exact=True)],
                    method="1. Collect the x terms on one side. 2. Collect the numbers on the other. 3. Divide by the number in front of x.",
                    hints=["Whatever you do to one side, do to the other.", "Subtract [[%s]] from both sides, then move the plain numbers." % poly([r, 0]), "You should reach [[%s = %s]]. Divide by %d." % (poly([p - r, 0]), fr(s - q), p - r)],
                    explain="Subtract [[%s]] from both sides: [[%s = %s]]. Move the number: [[%s = %s]]. Divide: [[x = %s]]." % (poly([r, 0]), poly([p - r, q]), fr(s), poly([p - r, 0]), fr(s - q), fr(x)))
    a.mcomp("lin", "Solve linear equations",
        recap="Do the same thing to both sides until x stands alone: gather the x terms, gather the numbers, divide.",
        pages=[("concept", "Keep the balance", """
An equation says two things are equal. Any step is allowed if you do it to both sides.

Solve [[5x - 3 = 2x + 9]].

1. Subtract [[2x]]: [[3x - 3 = 9]].
2. Add 3: [[3x = 12]].
3. Divide by 3: [[x = 4]].

Check by substituting: [[5*4 - 3 = 17]] and [[2*4 + 9 = 17]]. Always check; it takes ten seconds."""),
               ("example", "Worked example: break-even", """
A tool costs $40 a month plus $2 per contact. Another costs $100 a month plus $0.50 per contact. At how many contacts do they cost the same?

1. Set them equal: [[40 + 2x = 100 + 0.5x]].
2. Subtract [[0.5x]]: [[40 + 1.5x = 100]].
3. Subtract 40: [[1.5x = 60]].
4. Divide: [[x = 40]].

Below 40 contacts the first tool is cheaper. Above 40 the second is.""")],
        fam=lin, variants=[dict(p=3, q=5, r=1, s=13), dict(p=7, q=-4, r=2, s=11), dict(p=4, q=9, r=10, s=-3), dict(p=5, q=2, r=-3, s=8), dict(p=6, q=-7, r=2, s=4)])

    def ineq(p, q, op, s):
        x = F(s - q, p)
        flip = {"<": ">", ">": "<", "<=": ">=", ">=": "<="}
        res = op if p > 0 else flip[op]
        return dict(title="Solve an inequality", prompt="Solve for x: [[%s %s %d]]" % (poly([p, q]), op, s), parts=[dict(type="ineq", answer="x %s %s" % (res, fr(x)), label="")],
                    method="Solve it like an equation. One extra rule: multiplying or dividing both sides by a negative number reverses the sign.",
                    hints=["Move the number first, exactly as in an equation.", "You get [[%s %s %s]]. Look at the sign of the number in front of x." % (poly([p, 0]), op, fr(s - q)), ("Dividing by %d is dividing by a negative, so the sign reverses." % p) if p < 0 else ("Divide by %d. The sign stays as it is because %d is positive." % (p, p))],
                    explain="[[%s %s %s]]. Divide by [[%d]]%s: [[x %s %s]]." % (poly([p, 0]), op, fr(s - q), p, ", which reverses the sign" if p < 0 else "", res, fr(x)))
    a.mcomp("ineq", "Solve linear inequalities", prereqs=[S("2.lin")],
        recap="Treat an inequality like an equation, but reverse the sign whenever you multiply or divide both sides by a negative number.",
        pages=[("concept", "One rule that is easy to forget", """
[[2 < 5]] is true. Multiply both sides by [[-1]] and you get [[-2]] and [[-5]], and now [[-2 > -5]]. The order reversed.

So: adding and subtracting never change the sign. Multiplying or dividing by a **negative** reverses it.

Solve [[-3x + 4 <= 19]]: subtract 4 to get [[-3x <= 15]], divide by [[-3]] and reverse: [[x >= -5]].

Type answers as `x >= -5`. `>=` and `<=` are typed with two characters."""),
               ("example", "Worked example: staying in budget", """
You have $500. Setup costs $80 and each lead costs $12. How many leads can you buy?

1. [[80 + 12x <= 500]].
2. Subtract 80: [[12x <= 420]].
3. Divide by 12 (positive, no reversal): [[x <= 35]].

Up to 35 leads.""")],
        fam=ineq, variants=[dict(p=4, q=-3, op=">", s=9), dict(p=-2, q=7, op="<", s=1), dict(p=-5, q=-10, op=">=", s=15), dict(p=3, q=8, op="<=", s=-4), dict(p=-4, q=6, op=">", s=-10)])

    def sysm(x, y, a1, b1, a2, b2, story=""):
        c1, c2 = a1 * x + b1 * y, a2 * x + b2 * y
        return dict(title="Solve a system of two equations",
                    prompt=(story + "\n\n" if story else "") + "Solve the system:\n\n[[%s + %s = %d]]\n\n[[%s + %s = %d]]" % (poly([a1, 0]), poly([b1, 0], "y"), c1, poly([a2, 0]), poly([b2, 0], "y"), c2) if b1 > 0 and b2 > 0 else
                           "Solve the system:\n\n[[%s = %d]]\n\n[[%s = %d]]" % (poly([a1, 0]) + (" + " if b1 > 0 else " - ") + poly([abs(b1), 0], "y"), c1, poly([a2, 0]) + (" + " if b2 > 0 else " - ") + poly([abs(b2), 0], "y"), c2),
                    parts=[num(x, "x ="), num(y, "y =")],
                    method="Elimination: scale the equations so one variable has the same coefficient in both, subtract to remove it, solve for the other, then substitute back.",
                    hints=["Pick one variable to eliminate. Scale the equations so its coefficients match.", "Multiply the first equation by %d and the second by %d; the x terms then match." % (a2, a1), "After subtracting you get an equation in y only. Solve it, then put y back into either original equation."],
                    explain="Eliminating x leaves [[%s = %d]], so [[y = %s]]. Substituting back gives [[x = %s]]. Check in both equations." % (poly([a2 * b1 - a1 * b2, 0], "y"), a2 * c1 - a1 * c2, fr(y), fr(x)))
    a.mcomp("sys", "Solve a system of two linear equations", prereqs=[S("2.lin")],
        recap="Two equations, two unknowns: eliminate one unknown by scaling and subtracting, solve for the other, then substitute back.",
        pages=[("concept", "Two unknowns need two equations", """
[[x + y = 10]] has many solutions. Add [[x - y = 4]] and only one pair fits both.

**Elimination**: add the equations and y disappears: [[2x = 14]], so [[x = 7]], then [[y = 3]].

When coefficients do not line up, scale first. For [[2x + 3y = 12]] and [[x + y = 5]], double the second to get [[2x + 2y = 10]], then subtract: [[y = 2]], so [[x = 3]]."""),
               ("example", "Worked example: two ad channels", """
Search clicks cost $2 and social clicks cost $1. You bought 500 clicks for $800. How many of each?

1. Let x be search clicks and y social clicks. [[x + y = 500]] and [[2x + y = 800]].
2. Subtract the first from the second: [[x = 300]].
3. Substitute: [[y = 200]].

Check the money: [[2*300 + 200 = 800]]. Correct.""")],
        fam=sysm, variants=[dict(x=3, y=2, a1=1, b1=1, a2=2, b2=3), dict(x=4, y=-1, a1=2, b1=1, a2=1, b2=-3), dict(x=-2, y=5, a1=3, b1=2, a2=1, b2=1), dict(x=6, y=1, a1=1, b1=-2, a2=3, b2=4), dict(x=5, y=3, a1=2, b1=-1, a2=1, b2=2)])

    # ------------------------------------------------------------------ S3
    a.section("Functions", "Read function notation, find where a function is defined, and combine functions.")

    def fev(cs, k):
        v = sum(F(cf) * F(k) ** (len(cs) - 1 - i) for i, cf in enumerate(cs))
        sub = poly(cs).replace("x", "(%s)" % fr(k))
        return dict(title="Evaluate a function", prompt="Let [[f(x) = %s]]. Find [[f(%s)]]." % (poly(cs), fr(k)), parts=[num(v, "f(%s) =" % fr(k), exact=True)],
                    method="Replace every x with the input, in brackets, then calculate. Powers before multiplication.",
                    hints=["f(%s) means: put %s wherever x appears." % (fr(k), fr(k)), "Write the input in brackets so the sign survives: [[%s]]." % sub, "Square first, then multiply, then add. A negative number squared is positive."],
                    explain="[[f(%s) = %s = %s]]." % (fr(k), sub, fr(v)))
    a.mcomp("eval", "Evaluate functions and read function notation", prereqs=[S("1.exp")],
        recap="f(x) is a rule. f(3) means: replace x with 3 and calculate. Put negative inputs in brackets.",
        pages=[("concept", "A function is a rule with one output", """
[[f(x) = 2x^2 - 3x + 1]] takes an input and returns one output. The name of the input does not matter.

[[f(4) = 2*(4)^2 - 3*(4) + 1 = 32 - 12 + 1 = 21]].

Brackets matter for negatives: [[f(-2) = 2*(-2)^2 - 3*(-2) + 1 = 8 + 6 + 1 = 15]]. Note [[(-2)^2 = 4]], not [[-4]].

If you know Python, this is `def f(x): return 2*x**2 - 3*x + 1`."""),
               ("example", "Worked example: a cost function", """
Monthly cost of a platform: [[C(n) = 0.002n^2 + 5n + 300]] dollars for n thousand contacts.

[[C(10) = 0.002*(10)^2 + 5*(10) + 300 = 0.2 + 50 + 300 = 350.2]].

[[C(0) = 300]] is the fixed cost: what you pay with no contacts at all.""")],
        fam=fev, variants=[dict(cs=[2, -3, 1], k=3), dict(cs=[1, 4, -5], k=-2), dict(cs=[-1, 2, 7], k=-3), dict(cs=[3, 0, -4], k=F(1, 2)), dict(cs=[2, 5, -1], k=-1)])

    def dom(kind, p, q=0):
        if kind == "rat":
            return dict(title="Domain of a rational function", prompt="[[f(x) = %d / (%s)]]. Which value or values of x are **not** in the domain? Separate several with commas." % (q or 5, poly([1, -p])),
                        parts=[dict(type="set", answer=[fr(p)], label="x =")], method="A fraction is undefined where its denominator is zero. Set the denominator equal to zero and solve.",
                        hints=["What is the one thing you can never do with a fraction?", "Set [[%s = 0]]." % poly([1, -p]), "Solve it: x equals the number that makes the bracket zero."],
                        explain="The denominator [[%s]] is zero at [[x = %s]], so that value is excluded. Every other real number is allowed." % (poly([1, -p]), fr(p)))
        if kind == "rat2":
            return dict(title="Domain of a rational function", prompt="[[f(x) = (x + 1) / ((%s)(%s))]]. Which value or values of x are **not** in the domain? Separate several with commas." % (poly([1, -p]), poly([1, -q])),
                        parts=[dict(type="set", answer=[fr(p), fr(q)], label="x =")], method="A fraction is undefined where its denominator is zero. A product is zero when any factor is zero.",
                        hints=["Only the denominator matters for the domain.", "A product is zero when either bracket is zero.", "Solve [[%s = 0]] and [[%s = 0]]." % (poly([1, -p]), poly([1, -q]))],
                        explain="The denominator is zero at [[x = %s]] and at [[x = %s]]. Both are excluded." % (fr(p), fr(q)))
        return dict(title="Domain of a square root", prompt="[[f(x) = sqrt(%s)]]. Give the domain as an inequality." % poly([1, -p]),
                    parts=[dict(type="ineq", answer="x >= %s" % fr(p), label="")], method="A square root needs a value that is zero or positive inside it. Write that as an inequality and solve.",
                    hints=["What kind of number has no real square root?", "The inside must be at least zero: [[%s >= 0]]." % poly([1, -p]), "Solve that inequality for x. Zero inside is allowed."],
                    explain="[[%s >= 0]] gives [[x >= %s]]. At [[x = %s]] the root is 0, which is fine." % (poly([1, -p]), fr(p), fr(p)))
    a.mcomp("dom", "Find the domain of a function", prereqs=[S("3.eval"), S("2.ineq")],
        recap="The domain is every input the rule can accept. Two things break a rule in this course: dividing by zero and taking the square root of a negative number.",
        pages=[("concept", "Where the rule works", """
Most formulas accept any real number. Two do not:

- **Division**: the denominator cannot be zero. [[1 / (x - 4)]] excludes [[x = 4]].
- **Square roots**: the inside cannot be negative. [[sqrt(x - 4)]] needs [[x >= 4]].

Calculus asks this constantly, because limits and derivatives behave differently at the edges of a domain."""),
               ("example", "Worked example", """
Find the domain of [[g(x) = sqrt(x + 3) / (x - 2)]].

1. The root needs [[x + 3 >= 0]], so [[x >= -3]].
2. The denominator excludes [[x = 2]].
3. Together: all [[x >= -3]] except [[x = 2]].""")],
        fam=dom, variants=[dict(kind="rat", p=4, q=3), dict(kind="root", p=-6), dict(kind="rat2", p=2, q=-5), dict(kind="root", p=9), dict(kind="rat", p=-7, q=2)])

    def compo(kind, a1, b1, a2=0, b2=0, k=0):
        if kind == "inv":
            return dict(title="Inverse of a linear function", prompt="[[f(x) = %s]]. Find the inverse function, as an expression in x." % poly([a1, b1]),
                        parts=[dict(type="expr", answer="(x - (%s))/(%s)" % (fr(b1), fr(a1)), label="f^(-1)(x) =")], method="Write y = f(x), swap x and y, then solve for y.",
                        hints=["The inverse undoes f. If f multiplies then adds, the inverse subtracts then divides.", "Write [[x = %s]] with y in place of x on the right, then solve for y." % poly([a1, b1], "y"), "Move the [[%s]] to the other side, then divide by [[%s]]." % (fr(b1), fr(a1))],
                        explain="[[y = %s]]. Swap: [[x = %s]]. Solve: [[y = (x %s) / (%s)]]." % (poly([a1, b1]), poly([a1, b1], "y"), sg(-b1), fr(a1)))
        inner = a2 * k + b2
        outer = a1 * inner * inner + b1
        return dict(title="Compose two functions", prompt="[[f(x) = %s]] and [[g(x) = %s]]. Find [[f(g(%d))]]." % (poly([a1, 0, b1]), poly([a2, b2]), k),
                    parts=[num(outer, "f(g(%d)) =" % k)], method="Work from the inside out: find g of the input first, then feed that result to f.",
                    hints=["Start with the inner function.", "[[g(%d) = %d]]." % (k, inner), "Now find [[f(%d)]]." % inner],
                    explain="[[g(%d) = %d]]. Then [[f(%d) = %d]]." % (k, inner, inner, outer))
    a.mcomp("comp", "Compose functions and find inverses", prereqs=[S("3.eval"), S("2.lin")],
        recap="f(g(x)) means do g first, then f. An inverse function undoes the original: swap x and y and solve for y.",
        pages=[("concept", "Chains and reversals", """
**Composition** feeds one function's output to another. With [[f(x) = x^2 + 1]] and [[g(x) = 3x]]: [[f(g(2)) = f(6) = 37]], but [[g(f(2)) = g(5) = 15]]. Order matters.

**Inverse** runs a function backwards. If [[f(x) = 2x + 6]], write [[x = 2y + 6]] and solve: [[y = (x - 6)/2]].

The chain rule in Calculus I is about differentiating compositions, so being able to see the inner and outer function matters."""),
               ("example", "Worked example: a pipeline", """
Leads from spend: [[L(s) = 0.05s]]. Revenue from leads: [[R(n) = 40n - 100]].

Revenue from $2,000 of spend is [[R(L(2000))]]:

1. Inner: [[L(2000) = 100]] leads.
2. Outer: [[R(100) = 4000 - 100 = 3900]].

Two small functions chained give revenue directly from spend.""")],
        fam=compo, variants=[dict(kind="comp", a1=1, b1=1, a2=2, b2=-1, k=3), dict(kind="inv", a1=3, b1=-6), dict(kind="comp", a1=2, b1=-3, a2=1, b2=4, k=-2), dict(kind="inv", a1=-2, b1=5), dict(kind="comp", a1=1, b1=-5, a2=3, b2=1, k=1)])

    # =================================================================== UNIT B
    a.unit("pcB", "Precalculus")

    # ------------------------------------------------------------------ S4
    a.section("Lines and rates of change", "Measure how fast one quantity changes with another, and write the line that describes it.")

    def slope(x1, y1, x2, y2, story=None):
        m = F(y2 - y1, x2 - x1)
        return dict(title="Slope between two points", prompt=(story or "Find the slope of the line through [[(%d, %d)]] and [[(%d, %d)]].") % (x1, y1, x2, y2), parts=[num(m, "slope =", exact=True)],
                    method="slope = change in y / change in x = (y2 - y1) / (x2 - x1). Subtract in the same order on top and bottom.",
                    hints=["Slope is rise over run.", "Subtract the y values, then the x values, in the same order.", "[[(%d - (%d)) / (%d - (%d))]]." % (y2, y1, x2, x1)],
                    explain="[[(%d - (%d)) / (%d - (%d)) = %d/%d = %s]]." % (y2, y1, x2, x1, y2 - y1, x2 - x1, fr(m)))
    a.mcomp("slope", "Find a slope and an average rate of change", prereqs=[S("1.frac")],
        recap="Slope is change in output divided by change in input. It is the rate: how much y moves for each unit of x.",
        pages=[("concept", "Rise over run", """
Between two points, [[slope = (y_2 - y_1) / (x_2 - x_1)]].

Through [[(1, 3)]] and [[(4, 9)]]: [[(9 - 3)/(4 - 1) = 6/3 = 2]]. y rises 2 for every 1 of x.

A negative slope falls. A slope of zero is flat.

This is the single most important idea to bring into calculus. A derivative is a slope measured over a vanishingly short run."""),
               ("example", "Worked example: cost per extra lead", """
At $1,000 of spend you got 40 leads. At $2,500 you got 70 leads.

Average rate of change: [[(70 - 40)/(2500 - 1000) = 30/1500 = 1/50]] leads per dollar.

Flip it to read it as a cost: each extra lead cost about $50 over that range.""")],
        fam=slope, variants=[dict(x1=1, y1=2, x2=3, y2=10), dict(x1=-2, y1=5, x2=4, y2=-4), dict(x1=2, y1=30, x2=8, y2=75, story="In month %d a list had %d thousand subscribers. In month %d it had %d thousand. Find the average rate of change in thousands per month."),
                             dict(x1=-3, y1=-1, x2=5, y2=5), dict(x1=0, y1=7, x2=6, y2=-2)])

    def line(kind, x1, y1, x2=0, y2=0, m=None):
        if kind == "ps":
            m = F(m)
        else:
            m = F(y2 - y1, x2 - x1)
        b = y1 - m * x1
        ans = "(%s)x + (%s)" % (fr(m), fr(b))
        prompt = ("Write the equation of the line with slope [[%s]] through [[(%d, %d)]], in the form y = mx + b." % (fr(m), x1, y1)) if kind == "ps" else \
                 ("Write the equation of the line through [[(%d, %d)]] and [[(%d, %d)]], in the form y = mx + b." % (x1, y1, x2, y2))
        return dict(title="Equation of a line", prompt=prompt, parts=[dict(type="expr", answer=ans, label="y =")],
                    method="1. Find the slope m (if it is not given). 2. Put one point into y = mx + b and solve for b. 3. Write y = mx + b.",
                    hints=["You need two numbers: the slope m and the intercept b.", "The slope is [[%s]]. Substitute the point [[(%d, %d)]] into [[y = mx + b]]." % (fr(m), x1, y1), "[[%d = (%s)(%d) + b]], so [[b = %s]]." % (y1, fr(m), x1, fr(b))],
                    explain="Slope [[m = %s]]. From the point: [[%d = (%s)(%d) + b]] gives [[b = %s]]. So [[y = %s]]." % (fr(m), y1, fr(m), x1, fr(b), poly([m, b])))
    a.mcomp("line", "Write the equation of a line", prereqs=[S("4.slope"), S("2.lin")],
        recap="A line is y = mx + b. m is the slope. b is the value of y when x is 0. Find m, then use one point to find b.",
        pages=[("concept", "Slope and intercept", """
[[y = mx + b]]: m is the slope, b is where the line crosses the y-axis.

Line with slope 3 through [[(2, 1)]]: substitute to find b. [[1 = 3*2 + b]], so [[b = -5]] and [[y = 3x - 5]].

Given two points, find the slope first, then do the same.

In Calculus I the tangent line at a point is built exactly this way: the derivative gives m, the point gives b."""),
               ("example", "Worked example", """
Line through [[(-1, 4)]] and [[(3, -4)]].

1. Slope: [[(-4 - 4)/(3 - (-1)) = -8/4 = -2]].
2. Intercept: [[4 = -2*(-1) + b]], so [[4 = 2 + b]] and [[b = 2]].
3. [[y = -2x + 2]].

Check with the other point: [[-2*3 + 2 = -4]]. Correct.""")],
        fam=line, variants=[dict(kind="ps", x1=2, y1=5, m=3), dict(kind="pp", x1=1, y1=2, x2=3, y2=8), dict(kind="ps", x1=-4, y1=1, m=F(-1, 2)), dict(kind="pp", x1=-2, y1=7, x2=2, y2=-1), dict(kind="pp", x1=0, y1=-3, x2=6, y2=1)])

    def model(fixed, per, target, what, unit):
        x = F(target - fixed, per)
        per_txt = fr(per) if F(per).denominator == 1 else "%.2f" % float(per)
        return dict(title="Build a linear model", prompt="%s costs a fixed $%d a month plus $%s per %s. Write the monthly cost C as a function of the number of %ss x. Then find how many %ss give a monthly cost of $%d." % (what, fixed, per_txt, unit, unit, unit, target),
                    parts=[dict(type="expr", answer="%s*x + %d" % (fr(per), fixed), label="C(x) ="), num(x, "x =")],
                    method="The fixed amount is the intercept b. The per-unit amount is the slope m. Then set the function equal to the target and solve.",
                    hints=["Which number is paid even when x is 0? That is b.", "[[C(x) = %sx + %d]]." % (per_txt, fixed), "Solve [[%sx + %d = %d]]." % (per_txt, fixed, target)],
                    explain="[[C(x) = %sx + %d]]. Setting it to [[%d]]: [[%sx = %d]], so [[x = %s]]." % (per_txt, fixed, target, per_txt, target - fixed, fr(x)))
    a.mcomp("model", "Model a situation with a linear function", prereqs=[S("4.line")],
        recap="In a linear model the per-unit amount is the slope and the fixed amount is the intercept. Write the function, then solve for the input you need.",
        pages=[("concept", "From words to y = mx + b", """
Look for two numbers in the description:

- something paid or present **regardless** of x: the intercept b
- something **per unit** of x: the slope m

"$200 a month plus $15 per seat" is [[C(x) = 15x + 200]].

Once the function exists, questions become equations. "How many seats for $650?" is [[15x + 200 = 650]], so [[x = 30]]."""),
               ("example", "Worked example: commission", """
A rep earns $2,000 a month plus 4% of sales. What sales give $3,400?

1. [[P(s) = 0.04s + 2000]].
2. [[0.04s + 2000 = 3400]].
3. [[0.04s = 1400]], so [[s = 35000]].

The slope 0.04 is dollars of pay per dollar of sales.""")],
        fam=model, variants=[dict(fixed=50, per=4, target=330, what="An SMS tool", unit="campaign"), dict(fixed=120, per=15, target=570, what="A CRM", unit="seat"),
                             dict(fixed=300, per=F(5, 2), target=800, what="A webinar tool", unit="attendee"), dict(fixed=75, per=6, target=405, what="A survey tool", unit="project"), dict(fixed=200, per=8, target=1000, what="A call-tracking service", unit="line")])

    # ------------------------------------------------------------------ S5
    a.section("Quadratics", "Solve quadratic equations and find where a parabola peaks.")

    def factor(r1, r2):
        b, cst = -(r1 + r2), r1 * r2
        return dict(title="Solve by factoring", prompt="Solve [[%s = 0]]. Give every solution, separated by commas." % poly([1, b, cst]), parts=[dict(type="set", answer=sorted({fr(r1), fr(r2)}, key=lambda s: F(s)), label="x =")],
                    method="Find two numbers that multiply to the constant and add to the middle coefficient. Write the two brackets. Each bracket set to zero gives a solution.",
                    hints=["You need two numbers that multiply to [[%d]] and add to [[%d]]." % (cst, b), "The numbers are [[%d]] and [[%d]]." % (-r1, -r2), "[[(%s)(%s) = 0]]. A product is zero when one factor is zero." % (poly([1, -r1]), poly([1, -r2]))],
                    explain="[[%s = (%s)(%s)]]. So [[x = %d]] or [[x = %d]]." % (poly([1, b, cst]), poly([1, -r1]), poly([1, -r2]), r1, r2))
    a.mcomp("factor", "Solve quadratics by factoring", prereqs=[S("2.lin"), S("1.exp")],
        recap="Factor x^2 + bx + c into two brackets using two numbers that multiply to c and add to b. Each bracket gives one solution.",
        pages=[("concept", "Zero product", """
If two things multiply to zero, one of them is zero. That turns one hard equation into two easy ones.

[[x^2 - 5x + 6 = 0]]. Two numbers that multiply to 6 and add to [[-5]]: [[-2]] and [[-3]].

[[(x - 2)(x - 3) = 0]], so [[x = 2]] or [[x = 3]].

Watch the signs: the bracket [[(x - 2)]] gives the solution [[+2]]."""),
               ("example", "Worked example", """
Solve [[x^2 + 2x - 15 = 0]].

1. Multiply to [[-15]], add to [[2]]: the pair is [[5]] and [[-3]].
2. [[(x + 5)(x - 3) = 0]].
3. [[x = -5]] or [[x = 3]].

Check one: [[(-5)^2 + 2*(-5) - 15 = 25 - 10 - 15 = 0]].""")],
        fam=factor, variants=[dict(r1=2, r2=5), dict(r1=-3, r2=4), dict(r1=-6, r2=-1), dict(r1=7, r2=-2), dict(r1=3, r2=3)])

    def qform(a1, b1, c1):
        D = b1 * b1 - 4 * a1 * c1
        if D < 0:
            sols, text = [], "The discriminant is negative, so there are no real solutions."
        elif math.isqrt(D) ** 2 == D:
            r = math.isqrt(D)
            sols = sorted({fr(F(-b1 - r, 2 * a1)), fr(F(-b1 + r, 2 * a1))}, key=lambda s: F(s))
            text = "[[x = (%d +- %d) / %d]], giving [[%s]]." % (-b1, r, 2 * a1, ", ".join(sols))
        else:
            sols = ["(%d - sqrt(%d))/%d" % (-b1, D, 2 * a1), "(%d + sqrt(%d))/%d" % (-b1, D, 2 * a1)]
            text = "[[x = (%d +- sqrt(%d)) / %d]]." % (-b1, D, 2 * a1)
        return dict(title="Use the quadratic formula", prompt="For [[%s = 0]]: find the discriminant, then give every real solution, separated by commas. Type `none` if there are no real solutions. Roots can be typed as `sqrt(5)`." % poly([a1, b1, c1]),
                    parts=[num(D, "discriminant ="), dict(type="set", answer=sols, label="x =", tol=1e-4)],
                    method="discriminant D = b^2 - 4ac. If D < 0 there are no real solutions. Otherwise x = (-b +- sqrt(D)) / (2a).",
                    hints=["Read off a, b and c with their signs: a = %d, b = %d, c = %d." % (a1, b1, c1), "[[D = (%d)^2 - 4(%d)(%d)]]." % (b1, a1, c1), "D = %d. %s" % (D, "A negative discriminant means no real solutions." if D < 0 else "Now use [[x = (-b +- sqrt(D)) / (2a)]] with [[-b = %d]] and [[2a = %d]]." % (-b1, 2 * a1))],
                    explain="[[D = (%d)^2 - 4(%d)(%d) = %d]]. %s" % (b1, a1, c1, D, text))
    a.mcomp("qform", "Use the quadratic formula and the discriminant", prereqs=[S("5.factor")],
        recap="For ax^2 + bx + c = 0, D = b^2 - 4ac tells you how many real solutions exist, and x = (-b +- sqrt(D)) / (2a) gives them.",
        pages=[("concept", "When factoring does not work", """
For [[ax^2 + bx + c = 0]]:

[[x = (-b +- sqrt(b^2 - 4ac)) / (2a)]]

The part under the root, [[D = b^2 - 4ac]], is the **discriminant**:

- [[D > 0]]: two real solutions
- [[D = 0]]: one
- [[D < 0]]: none

Calculate D first. It tells you what kind of answer to expect before you do the rest."""),
               ("example", "Worked example", """
Solve [[2x^2 - 4x - 3 = 0]].

1. [[a = 2]], [[b = -4]], [[c = -3]].
2. [[D = (-4)^2 - 4*2*(-3) = 16 + 24 = 40]].
3. [[x = (4 +- sqrt(40)) / 4]], about [[2.58]] and [[-0.58]].

You can leave the answer with the root in it. That is the exact form.""")],
        fam=qform, variants=[dict(a1=1, b1=-3, c1=-10), dict(a1=2, b1=-7, c1=3), dict(a1=1, b1=4, c1=1), dict(a1=1, b1=2, c1=5), dict(a1=3, b1=5, c1=-2), dict(a1=1, b1=-6, c1=7)])

    def vertex(cap, k, what="subscription"):
        p = F(cap, 2 * k)
        rev = p * (cap - k * p)
        return dict(title="Find the maximum of a quadratic", prompt="At a price of p dollars, a %s sells [[%d - %dp]] units a month, so revenue is [[R(p) = p(%d - %dp)]]. Which price gives the most revenue, and what is that revenue?" % (what, cap, k, cap, k),
                    parts=[num(p, "p ="), num(rev, "R =")],
                    method="Expand to the form ap^2 + bp + c. The vertex is at p = -b / (2a). Substitute that p back in to get the maximum value.",
                    hints=["Expand the bracket first: [[R(p) = %dp - %dp^2]]." % (cap, k), "For [[ap^2 + bp + c]] the vertex is at [[p = -b/(2a)]]. Here [[a = %d]] and [[b = %d]]." % (-k, cap), "[[p = -%d / (2*(%d)) = %s]]. Then calculate R at that price." % (cap, -k, fr(p))],
                    explain="[[R(p) = -%dp^2 + %dp]]. Vertex at [[p = -%d/(2*(-%d)) = %s]]. [[R(%s) = %s]]." % (k, cap, cap, k, fr(p), fr(p), fr(rev)))
    a.mcomp("vertex", "Find the maximum or minimum of a quadratic", prereqs=[S("5.factor"), S("3.eval")],
        recap="A parabola ax^2 + bx + c turns at x = -b/(2a). If a is negative that point is a maximum; if a is positive it is a minimum.",
        pages=[("concept", "The turning point", """
The graph of [[ax^2 + bx + c]] is a parabola. It turns once, at

[[x = -b / (2a)]]

If [[a < 0]] it opens downward and the turning point is the **maximum**. If [[a > 0]] it is the **minimum**.

For [[y = -x^2 + 6x + 1]]: [[x = -6/(2*(-1)) = 3]], and [[y = -9 + 18 + 1 = 10]]. Highest point: [[(3, 10)]].

Calculus I finds maxima of any smooth function. This is the one case you can do without it."""),
               ("example", "Worked example: best price", """
At price p a course sells [[200 - 4p]] seats. Revenue: [[R(p) = p(200 - 4p) = -4p^2 + 200p]].

1. [[a = -4]], [[b = 200]]. It opens downward, so there is a maximum.
2. [[p = -200/(2*(-4)) = 25]].
3. [[R(25) = 25 * (200 - 100) = 2500]].

Charge $25 for $2,500 of revenue. Higher or lower both earn less.""")],
        fam=vertex, variants=[dict(cap=120, k=2), dict(cap=300, k=5, what="template pack"), dict(cap=90, k=3, what="workshop"), dict(cap=400, k=8, what="report"), dict(cap=160, k=4, what="plugin")])

    # ------------------------------------------------------------------ S6
    a.section("Polynomials and rational functions", "Expand products and read the behaviour of a fraction of polynomials.")

    def expand(p, q, r, s):
        cs = [p * r, p * s + q * r, q * s]
        return dict(title="Expand a product", prompt="Expand and simplify [[(%s)(%s)]]." % (poly([p, q]), poly([r, s])), parts=[dict(type="expr", answer=poly(cs), forbid=r"\(", forbidMsg="Multiply the brackets out.", label="")],
                    method="Multiply each term of the first bracket by each term of the second (four products), then combine the two x terms.",
                    hints=["Four multiplications: first, outer, inner, last.", "The products are [[%s]], [[%s]], [[%s]] and [[%s]]." % (poly([p * r, 0, 0]), poly([p * s, 0]), poly([q * r, 0]), fr(q * s)), "Combine the two x terms: [[%s]]." % poly([p * s + q * r, 0])],
                    explain="[[%s + (%s) + (%s) + (%s) = %s]]." % (poly([p * r, 0, 0]), poly([p * s, 0]), poly([q * r, 0]), fr(q * s), poly(cs)))
    a.mcomp("expand", "Expand and simplify polynomial products", prereqs=[S("1.exp")],
        recap="To expand two brackets, multiply every term in the first by every term in the second, then collect like terms.",
        pages=[("concept", "Every term meets every term", """
[[(x + 3)(x + 5) = x*x + 5x + 3x + 15 = x^2 + 8x + 15]].

With coefficients and signs: [[(2x - 1)(x + 4) = 2x^2 + 8x - x - 4 = 2x^2 + 7x - 4]].

A special case worth knowing by sight: [[(x + a)^2 = x^2 + 2ax + a^2]]. The middle term is the one people drop."""),
               ("example", "Worked example", """
Expand [[(3x - 2)(2x - 5)]].

1. First: [[6x^2]]. Outer: [[-15x]]. Inner: [[-4x]]. Last: [[+10]].
2. Combine: [[6x^2 - 19x + 10]].

Two negatives multiplied gave the [[+10]].""")],
        fam=expand, variants=[dict(p=1, q=3, r=1, s=4), dict(p=2, q=-1, r=1, s=5), dict(p=3, q=2, r=2, s=-3), dict(p=1, q=-6, r=1, s=-6), dict(p=4, q=1, r=1, s=-2)])

    def asym(kind, p, q, r=0):
        if kind == "lin":
            return dict(title="Asymptotes of a rational function", prompt="[[f(x) = (%s) / (%s)]]. Give the vertical asymptote and the horizontal asymptote." % (poly([p, q]), poly([1, -r])),
                        parts=[num(r, "vertical: x ="), num(p, "horizontal: y =")],
                        method="Vertical: where the denominator is zero (and the numerator is not). Horizontal: compare the highest powers. Same degree: divide the leading coefficients. Bigger degree below: y = 0.",
                        hints=["Find where the denominator is zero.", "For the horizontal asymptote, think about very large x. Only the leading terms matter.", "For huge x, [[f(x)]] is close to [[%s / x]]." % poly([p, 0])],
                        explain="The denominator is zero at [[x = %s]]. For large x the function behaves like [[%s/x = %d]], so [[y = %d]]." % (fr(r), poly([p, 0]), p, p))
        return dict(title="Asymptotes of a rational function", prompt="[[f(x) = %d / ((%s)(%s))]]. Give the vertical asymptotes (separate with commas) and the horizontal asymptote." % (r or 6, poly([1, -p]), poly([1, -q])),
                    parts=[dict(type="set", answer=sorted([fr(p), fr(q)], key=lambda s: F(s)), label="vertical: x ="), num(0, "horizontal: y =")],
                    method="Vertical: where the denominator is zero (and the numerator is not). Horizontal: compare the highest powers. Same degree: divide the leading coefficients. Bigger degree below: y = 0.",
                    hints=["Each factor of the denominator gives one vertical asymptote.", "For the horizontal asymptote, compare degrees: a constant over an x-squared term.", "As x grows, a fixed number divided by something huge approaches 0."],
                    explain="Zeros of the denominator: [[x = %s]] and [[x = %s]]. The degree below is larger, so [[y = 0]]." % (fr(p), fr(q)))
    a.mcomp("asym", "Find the asymptotes of a rational function", prereqs=[S("3.dom"), S("6.expand")],
        recap="Vertical asymptotes sit where the denominator is zero. The horizontal asymptote comes from the leading terms: equal degrees give the ratio of leading coefficients, a larger degree below gives 0.",
        pages=[("concept", "What happens at the edges", """
A rational function is one polynomial over another.

- **Vertical asymptote**: at a zero of the denominator the function shoots off to infinity. [[1/(x - 2)]] has one at [[x = 2]].
- **Horizontal asymptote**: for very large x only the leading terms count. [[(3x + 1)/(x - 2)]] behaves like [[3x/x = 3]], so it levels off at [[y = 3]]. [[5/(x^2 + 1)]] goes to 0.

This is your first look at a **limit**: what a function approaches without necessarily reaching it. Calculus I starts here."""),
               ("example", "Worked example: average cost", """
Producing x reports costs [[500 + 20x]] dollars. Average cost per report: [[A(x) = (20x + 500)/x]].

- Vertical asymptote at [[x = 0]]: with almost no reports, the fixed cost dominates.
- Horizontal asymptote [[y = 20]]: with many reports, average cost approaches the $20 unit cost but never goes below it.""")],
        fam=asym, variants=[dict(kind="lin", p=2, q=1, r=3), dict(kind="quad", p=1, q=-4, r=5), dict(kind="lin", p=-3, q=2, r=-1), dict(kind="quad", p=-2, q=6, r=3), dict(kind="lin", p=5, q=-4, r=2)])

    # ------------------------------------------------------------------ S7
    a.section("Exponential and logarithmic functions", "Model growth and decay, and use logarithms to solve for an exponent.")

    def growth(P, r, t, what, down=False):
        mult = F(100 - r, 100) if down else F(100 + r, 100)
        val = float(P) * float(mult) ** t
        return dict(title="Exponential %s" % ("decay" if down else "growth"), prompt="%s starts at %d and %s by %d%% each month. What is it after %d months? Round to the nearest whole number." % (what, P, "shrinks" if down else "grows", r, t),
                    parts=[num("%.6f" % val, "", tol=0.6)],
                    method="Each month multiplies by the same factor: 1 + r for growth, 1 - r for decay (r as a decimal). After t months: start * factor^t.",
                    hints=["A percentage change each period is a repeated multiplication, not a repeated addition.", "The monthly factor is [[%s]]." % fr(mult), "[[%d * (%s)^%d]]. Use a calculator for the power." % (P, fr(mult), t)],
                    explain="Factor [[%s]] per month. [[%d * (%s)^%d = %.1f]], which rounds to [[%d]]." % (fr(mult), P, fr(mult), t, val, round(val)))
    a.mcomp("growth", "Model growth and decay with exponential functions", prereqs=[S("1.pct"), S("1.exp")],
        recap="Changing by a fixed percentage each period means multiplying by a fixed factor each period: value = start * factor^t.",
        pages=[("concept", "Multiplying, not adding", """
Linear growth adds the same amount each step. Exponential growth multiplies by the same factor.

A list of 1,000 growing 10% a month: [[1000 * 1.1^t]]. After 3 months: [[1000 * 1.331 = 1331]], not 1,300.

Decay uses a factor below 1. Losing 5% a month: [[1000 * 0.95^t]].

General form: [[A = P * b^t]], where P is the start and b is the factor per period."""),
               ("example", "Worked example: churn", """
A cohort of 800 customers churns 6% a month. How many remain after 12 months?

1. Factor: [[1 - 0.06 = 0.94]].
2. [[800 * 0.94^12 = 800 * 0.4759 = 380.7]].

About 381 remain. Twelve months of 6% churn loses more than half the cohort, not 72%.""")],
        fam=growth, variants=[dict(P=2000, r=5, t=6, what="A subscriber list"), dict(P=500, r=12, t=4, what="Monthly recurring revenue (in dollars)"), dict(P=1200, r=8, t=5, what="A cohort of customers", down=True),
                              dict(P=10000, r=3, t=10, what="An audience"), dict(P=640, r=25, t=3, what="An unengaged segment", down=True)])

    def logs(kind, b, n, m=0):
        if kind == "one":
            v = F(n)
            arg = F(b) ** n
            return dict(title="Evaluate a logarithm", prompt="Evaluate [[log_%d(%s)]] exactly." % (b, fr(arg)), parts=[num(v, exact=True)],
                        method="log_b(x) asks: what power of b gives x? Rewrite x as a power of b and read off the exponent.",
                        hints=["Turn it into a question: %d to what power is %s?" % (b, fr(arg)), "Write %s as a power of %d. A fraction means a negative power." % (fr(arg), b), "[[%d^(%d) = %s]]." % (b, n, fr(arg))],
                        explain="[[%d^(%d) = %s]], so the logarithm is [[%d]]." % (b, n, fr(arg), n))
        v = n + m
        return dict(title="Combine logarithms", prompt="Evaluate [[log_%d(%d) + log_%d(%d)]] exactly." % (b, b ** n, b, b ** m), parts=[num(v, exact=True)],
                    method="Either evaluate each logarithm and add, or use log(a) + log(b) = log(a*b) and evaluate once.",
                    hints=["Each term is a separate question about powers of %d." % b, "[[log_%d(%d) = %d]]." % (b, b ** n, n), "Add the two results. Or multiply the arguments first: [[log_%d(%d)]]." % (b, b ** (n + m))],
                    explain="[[%d + %d = %d]]. The same thing in one step: [[log_%d(%d * %d) = log_%d(%d) = %d]]." % (n, m, v, b, b ** n, b ** m, b, b ** (n + m), v))
    a.mcomp("logs", "Evaluate logarithms and use their rules", prereqs=[S("1.exp")],
        recap="log_b(x) is the exponent you put on b to get x. Logs turn multiplication into addition: log(ab) = log(a) + log(b).",
        pages=[("concept", "A logarithm is an exponent", """
[[log_2(8) = 3]] because [[2^3 = 8]]. The log answers "what power?".

- [[log_10(1000) = 3]]
- [[log_3(1/9) = -2]] because [[3^(-2) = 1/9]]
- [[ln(x)]] is the log with base [[e]], about 2.718. [[ln(e^5) = 5]].

Rules, straight from the exponent rules:

- [[log(a*b) = log(a) + log(b)]]
- [[log(a/b) = log(a) - log(b)]]
- [[log(a^n) = n * log(a)]]"""),
               ("example", "Worked example", """
Evaluate [[log_2(32) - log_2(4)]].

Either: [[5 - 2 = 3]].

Or with the quotient rule: [[log_2(32/4) = log_2(8) = 3]].

Both routes agree. Use whichever keeps the numbers smaller.""")],
        fam=logs, variants=[dict(kind="one", b=2, n=4), dict(kind="one", b=10, n=3), dict(kind="one", b=3, n=-2), dict(kind="two", b=2, n=3, m=2), dict(kind="one", b=5, n=3), dict(kind="two", b=3, n=1, m=3)])

    def solve_exp(r, target, what):
        b = 1 + r / 100.0
        t = math.log(target) / math.log(b)
        word = {2: "double", 3: "triple", 5: "grow fivefold"}[target]
        return dict(title="Solve for time in a growth model", prompt="%s grows %s%% a month. How many months does it take to %s? Solve [[%s^t = %d]] and round to two decimal places." % (what, ("%g" % r), word, ("%g" % b), target),
                    parts=[num("%.6f" % t, "t =", tol=0.011)],
                    method="The unknown is in the exponent, so take a logarithm of both sides: t * ln(b) = ln(target), then t = ln(target) / ln(b).",
                    hints=["You cannot reach t with ordinary algebra while it is an exponent. A logarithm brings it down.", "[[ln(%s^t) = t * ln(%s)]]." % ("%g" % b, "%g" % b), "[[t = ln(%d) / ln(%s)]]. Use a calculator." % (target, "%g" % b)],
                    explain="[[t * ln(%s) = ln(%d)]], so [[t = ln(%d)/ln(%s) = %.2f]] months." % ("%g" % b, target, target, "%g" % b, t))
    a.mcomp("solve", "Solve exponential equations with logarithms", prereqs=[S("7.growth"), S("7.logs")],
        recap="When the unknown is an exponent, take logs of both sides: b^t = c becomes t = ln(c) / ln(b).",
        pages=[("concept", "Bringing the exponent down", """
Solve [[1.1^t = 2]]. No amount of adding or dividing reaches t.

Take the natural log of both sides and use [[ln(a^n) = n * ln(a)]]:

[[t * ln(1.1) = ln(2)]]

[[t = ln(2) / ln(1.1) = 0.6931 / 0.0953 = 7.27]]

Any log base works as long as it is the same on top and bottom."""),
               ("example", "Worked example: half-life of a list", """
A list loses 4% of its subscribers a month. When is it half its size?

1. [[0.96^t = 0.5]].
2. [[t = ln(0.5) / ln(0.96) = (-0.6931)/(-0.0408) = 16.98]].

About 17 months. Both logs are negative, so the answer is positive.""")],
        fam=solve_exp, variants=[dict(r=10, target=2, what="A newsletter"), dict(r=5, target=2, what="Revenue"), dict(r=8, target=3, what="An app's user base"), dict(r=20, target=5, what="A referral programme"), dict(r=4, target=2, what="Organic traffic")])

    # ------------------------------------------------------------------ S8
    a.section("Trigonometry", "Measure angles in radians and know the sine and cosine of the standard angles.")

    def rad(kind, n, d=1):
        if kind == "d2r":
            ans = F(n, 180)
            return dict(title="Degrees to radians", prompt="Convert [[%d]] degrees to radians. Give an exact answer using `pi`." % n, parts=[num("(%s)*pi" % fr(ans), exact=True)],
                        method="180 degrees is pi radians. Multiply degrees by pi/180.", hints=["A half turn is 180 degrees and also [[pi]] radians.", "Multiply by [[pi/180]].", "[[%d/180]] reduces to [[%s]]." % (n, fr(ans))],
                        explain="[[%d * pi/180 = %s]]." % (n, ("" if ans.numerator == 1 else str(ans.numerator)) + "pi" + ("" if ans.denominator == 1 else "/%d" % ans.denominator)))
        deg = F(n, d) * 180
        return dict(title="Radians to degrees", prompt="Convert [[%spi/%d]] radians to degrees." % ("" if n == 1 else str(n), d) if d != 1 else "Convert [[%spi]] radians to degrees." % ("" if n == 1 else str(n)), parts=[num(deg, "degrees")],
                    method="pi radians is 180 degrees. Replace pi with 180 and calculate.", hints=["[[pi]] radians is a half turn.", "Replace [[pi]] with 180.", "[[%d * 180 / %d]]." % (n, d)],
                    explain="[[%d * 180 / %d = %s]] degrees." % (n, d, fr(deg)))
    a.mcomp("rad", "Convert between degrees and radians", prereqs=[S("1.frac")],
        recap="pi radians equals 180 degrees. Degrees to radians: multiply by pi/180. Radians to degrees: replace pi with 180.",
        pages=[("concept", "Why radians", """
A radian measures an angle by the arc it cuts on a circle of radius 1. A full turn is [[2pi]], a half turn is [[pi]].

- [[180 degrees = pi]]
- [[90 = pi/2]], [[60 = pi/3]], [[45 = pi/4]], [[30 = pi/6]]

Calculus uses radians everywhere, because the derivative of [[sin(x)]] is [[cos(x)]] only when x is in radians.

Type pi as `pi`: `2pi/3`."""),
               ("example", "Worked example", """
Convert 150 degrees: [[150 * pi/180 = 5pi/6]].

Convert [[7pi/4]]: [[7 * 180 / 4 = 315]] degrees.""")],
        fam=rad, variants=[dict(kind="d2r", n=60), dict(kind="r2d", n=3, d=4), dict(kind="d2r", n=210), dict(kind="r2d", n=5, d=6), dict(kind="d2r", n=135), dict(kind="r2d", n=2, d=3)])

    UNIT = {0: ("0", "1"), 30: ("1/2", "sqrt(3)/2"), 45: ("sqrt(2)/2", "sqrt(2)/2"), 60: ("sqrt(3)/2", "1/2"), 90: ("1", "0"),
            120: ("sqrt(3)/2", "-1/2"), 135: ("sqrt(2)/2", "-sqrt(2)/2"), 150: ("1/2", "-sqrt(3)/2"), 180: ("0", "-1"), 210: ("-1/2", "-sqrt(3)/2"),
            225: ("-sqrt(2)/2", "-sqrt(2)/2"), 240: ("-sqrt(3)/2", "-1/2"), 270: ("-1", "0"), 300: ("-sqrt(3)/2", "1/2"), 315: ("-sqrt(2)/2", "sqrt(2)/2"), 330: ("-1/2", "sqrt(3)/2")}
    RADS = {30: "pi/6", 45: "pi/4", 60: "pi/3", 90: "pi/2", 120: "2pi/3", 135: "3pi/4", 150: "5pi/6", 180: "pi", 210: "7pi/6", 225: "5pi/4", 240: "4pi/3", 270: "3pi/2", 300: "5pi/3", 315: "7pi/4", 330: "11pi/6"}

    def unit(deg):
        s, co = UNIT[deg]
        ref = deg if deg <= 90 else 180 - deg if deg <= 180 else deg - 180 if deg <= 270 else 360 - deg
        quad = 1 if deg <= 90 else 2 if deg <= 180 else 3 if deg <= 270 else 4
        return dict(title="Exact values on the unit circle", prompt="Give the exact values of [[sin(%s)]] and [[cos(%s)]]. Roots are typed as `sqrt(3)/2`." % (RADS[deg], RADS[deg]),
                    parts=[num(s, "sin =", exact=True), num(co, "cos =", exact=True)],
                    method="1. Find the reference angle (distance to the x-axis). 2. Recall sin and cos of that angle. 3. Fix the signs by quadrant: cos is the x-coordinate, sin is the y-coordinate.",
                    hints=["[[%s]] is %d degrees. Which quadrant is that?" % (RADS[deg], deg), "It is in quadrant %d, with reference angle %d degrees." % (quad, ref), "In quadrant %d, x is %s and y is %s. Attach those signs to cos and sin of %d degrees." % (quad, "positive" if quad in (1, 4) else "negative", "positive" if quad in (1, 2) else "negative", ref)],
                    explain="%d degrees, quadrant %d, reference angle %d degrees. [[sin = %s]], [[cos = %s]]." % (deg, quad, ref, s, co))
    a.mcomp("unit", "Know sine and cosine at the standard angles", prereqs=[S("8.rad")],
        recap="On the unit circle, cos is the x-coordinate and sin is the y-coordinate. Learn 30, 45 and 60 degrees; every other standard angle is one of those with signs set by the quadrant.",
        pages=[("concept", "Three values and four quadrants", """
On a circle of radius 1, the point at angle [[theta]] is [[(cos(theta), sin(theta))]].

Learn these three:

- [[pi/6]] (30): [[sin = 1/2]], [[cos = sqrt(3)/2]]
- [[pi/4]] (45): [[sin = sqrt(2)/2]], [[cos = sqrt(2)/2]]
- [[pi/3]] (60): [[sin = sqrt(3)/2]], [[cos = 1/2]]

Everything else is a reflection. Find the **reference angle** to the x-axis, then set the signs: x is negative on the left half, y is negative on the bottom half.

Also: [[tan = sin/cos]], and always [[sin^2 + cos^2 = 1]]."""),
               ("example", "Worked example", """
[[sin(5pi/6)]] and [[cos(5pi/6)]].

1. [[5pi/6]] is 150 degrees: quadrant 2.
2. Reference angle: [[180 - 150 = 30]] degrees.
3. Quadrant 2 has negative x and positive y.

[[sin(5pi/6) = 1/2]] and [[cos(5pi/6) = -sqrt(3)/2]].""")],
        fam=unit, variants=[dict(deg=60), dict(deg=135), dict(deg=210), dict(deg=300), dict(deg=150), dict(deg=225)])

    def tri(kind, p, q, r):
        if kind == "sides":
            return dict(title="Right-triangle ratios", prompt="A right triangle has legs %d and %d. The angle [[theta]] is opposite the leg of length %d. Find the hypotenuse, [[sin(theta)]] and [[cos(theta)]]." % (p, q, p),
                        parts=[num(r, "hypotenuse ="), num(F(p, r), "sin =", exact=True), num(F(q, r), "cos =", exact=True)],
                        method="Hypotenuse from a^2 + b^2 = c^2. Then sin = opposite / hypotenuse and cos = adjacent / hypotenuse.",
                        hints=["Pythagoras gives the third side.", "[[%d^2 + %d^2 = %d]], and the square root of that is the hypotenuse." % (p, q, p * p + q * q), "Opposite is %d, adjacent is %d, hypotenuse is %d." % (p, q, r)],
                        explain="[[sqrt(%d^2 + %d^2) = %d]]. [[sin = %d/%d]], [[cos = %d/%d]]." % (p, q, r, p, r, q, r))
        sign = -1 if kind == "q2" else 1
        return dict(title="Use the Pythagorean identity", prompt="[[sin(theta) = %d/%d]] and [[theta]] is in quadrant %s. Find [[cos(theta)]] exactly." % (p, r, "2" if kind == "q2" else "1"),
                    parts=[num(F(sign * q, r), "cos =", exact=True)],
                    method="sin^2 + cos^2 = 1 gives cos^2. Take the square root, then choose the sign from the quadrant.",
                    hints=["[[cos^2 = 1 - sin^2]].", "[[1 - (%d/%d)^2 = %s]]." % (p, r, fr(1 - F(p, r) ** 2)), "The square root is [[%d/%d]]. In quadrant %s, cos is %s." % (q, r, "2" if kind == "q2" else "1", "negative" if kind == "q2" else "positive")],
                    explain="[[cos^2 = 1 - %s = %s]], so [[cos = +-%d/%d]]. Quadrant %s makes it [[%s]]." % (fr(F(p, r) ** 2), fr(1 - F(p, r) ** 2), q, r, "2" if kind == "q2" else "1", fr(F(sign * q, r))))
    a.mcomp("tri", "Use right-triangle ratios and the Pythagorean identity", prereqs=[S("8.unit")],
        recap="sin = opposite/hypotenuse, cos = adjacent/hypotenuse, tan = opposite/adjacent. And sin^2 + cos^2 = 1 for every angle.",
        pages=[("concept", "Ratios and one identity", """
In a right triangle, for an angle [[theta]]:

- [[sin(theta) = opposite / hypotenuse]]
- [[cos(theta) = adjacent / hypotenuse]]
- [[tan(theta) = opposite / adjacent]]

Because of Pythagoras, [[sin^2(theta) + cos^2(theta) = 1]] always. Given one of them and the quadrant, you can find the other.

A 3-4-5 triangle: the angle opposite the 3 has [[sin = 3/5]] and [[cos = 4/5]]."""),
               ("example", "Worked example", """
[[sin(theta) = 5/13]], quadrant 2. Find [[cos(theta)]].

1. [[cos^2 = 1 - 25/169 = 144/169]].
2. [[cos = +-12/13]].
3. Quadrant 2 is on the left, where x is negative: [[cos = -12/13]].""")],
        fam=tri, variants=[dict(kind="sides", p=3, q=4, r=5), dict(kind="q2", p=3, q=4, r=5), dict(kind="sides", p=5, q=12, r=13), dict(kind="q1", p=8, q=15, r=17), dict(kind="q2", p=12, q=5, r=13), dict(kind="sides", p=8, q=15, r=17)])

    # ------------------------------------------------------------------ S9
    a.section("Sequences and the road to calculus", "Work with patterns of numbers and with the difference quotient that defines the derivative.")

    def seq(kind, a1, d, n):
        if kind == "arith":
            term, total = a1 + (n - 1) * d, F(n * (2 * a1 + (n - 1) * d), 2)
            return dict(title="Arithmetic sequence", prompt="An arithmetic sequence starts at [[%d]] and changes by [[%d]] each step. Find term number %d, and the sum of the first %d terms." % (a1, d, n, n),
                        parts=[num(term, "a_%d =" % n), num(total, "sum =")],
                        method="nth term: a_n = a_1 + (n - 1)d. Sum of n terms: n * (first + last) / 2.",
                        hints=["From term 1 to term %d there are %d steps, not %d." % (n, n - 1, n), "[[a_%d = %d + %d*(%d)]]." % (n, a1, n - 1, d), "Sum: [[%d * (%d + %d) / 2]]." % (n, a1, term)],
                        explain="[[a_%d = %d + %d*(%d) = %d]]. Sum [[= %d*(%d + %d)/2 = %s]]." % (n, a1, n - 1, d, term, n, a1, term, fr(total)))
        term = a1 * F(d) ** (n - 1)
        return dict(title="Geometric sequence", prompt="A geometric sequence starts at [[%d]] and is multiplied by [[%s]] each step. Find term number %d exactly." % (a1, fr(d), n),
                    parts=[num(term, "a_%d =" % n, exact=True)],
                    method="nth term: a_n = a_1 * r^(n - 1).",
                    hints=["Each step multiplies. From term 1 to term %d there are %d multiplications." % (n, n - 1), "[[a_%d = %d * (%s)^%d]]." % (n, a1, fr(d), n - 1), "[[(%s)^%d = %s]]." % (fr(d), n - 1, fr(F(d) ** (n - 1)))],
                    explain="[[%d * (%s)^%d = %s]]." % (a1, fr(d), n - 1, fr(term)))
    a.mcomp("seq", "Work with arithmetic and geometric sequences", prereqs=[S("7.growth"), S("4.model")],
        recap="Arithmetic sequences add a fixed step: a_n = a_1 + (n-1)d. Geometric sequences multiply by a fixed ratio: a_n = a_1 * r^(n-1).",
        pages=[("concept", "Adding versus multiplying, again", """
- **Arithmetic**: 5, 8, 11, 14, ... adds [[d = 3]]. [[a_n = a_1 + (n - 1)d]]. Sum of the first n terms: [[n(a_1 + a_n)/2]].
- **Geometric**: 3, 6, 12, 24, ... multiplies by [[r = 2]]. [[a_n = a_1 * r^(n-1)]].

The [[n - 1]] is there because the first term has had zero steps applied.

These are the discrete versions of linear and exponential functions. Calculus II spends a long time on sums of sequences."""),
               ("example", "Worked example: a drip budget", """
A campaign spends $200 in week 1 and $50 more each week. Total over 8 weeks?

1. Week 8: [[200 + 7*50 = 550]].
2. Sum: [[8 * (200 + 550)/2 = 3000]].

Eight weeks cost $3,000.""")],
        fam=seq, variants=[dict(kind="arith", a1=4, d=3, n=10), dict(kind="geo", a1=5, d=2, n=6), dict(kind="arith", a1=50, d=-4, n=12), dict(kind="geo", a1=81, d=F(1, 3), n=5), dict(kind="arith", a1=-7, d=5, n=9), dict(kind="geo", a1=3, d=-2, n=5)])

    def dq(kind, b1, c1, x0=0, h=0):
        if kind == "num":
            f = lambda x: x * x + b1 * x + c1
            v = F(f(x0 + h) - f(x0), h)
            return dict(title="Average rate of change", prompt="[[f(x) = %s]]. Find the average rate of change from [[x = %d]] to [[x = %d]]." % (poly([1, b1, c1]), x0, x0 + h),
                        parts=[num(v, exact=True)], method="(f(b) - f(a)) / (b - a): the slope between the two points on the graph.",
                        hints=["This is the slope formula with function values as the y's.", "[[f(%d) = %d]] and [[f(%d) = %d]]." % (x0, f(x0), x0 + h, f(x0 + h)), "[[(%d - (%d)) / %d]]." % (f(x0 + h), f(x0), h)],
                        explain="[[f(%d) = %d]], [[f(%d) = %d]]. [[(%d - (%d))/%d = %s]]." % (x0 + h, f(x0 + h), x0, f(x0), f(x0 + h), f(x0), h, fr(v)))
        return dict(title="Simplify a difference quotient", prompt="[[f(x) = %s]]. Simplify [[(f(x + h) - f(x)) / h]] completely. Your answer will contain x and h." % poly([1, b1, c1]),
                    parts=[dict(type="expr", answer="2x + h + (%d)" % b1, vars=["x", "h"], forbid=r"/", forbidMsg="Cancel the h in the denominator.", label="")],
                    method="1. Write f(x + h) by replacing x with (x + h). 2. Expand. 3. Subtract f(x): every term without h cancels. 4. Divide what is left by h.",
                    hints=["Replace every x in f with (x + h): [[f(x + h) = (x + h)^2 %s %s]]." % (sg(b1, "(x + h)"), sg(c1)), "Expanded: [[x^2 + 2xh + h^2 %s %s %s]]. Now subtract [[f(x)]]." % (sg(b1, "x"), sg(b1, "h"), sg(c1)), "What remains is [[2xh + h^2 %s]]. Every term has an h, so divide it out." % sg(b1, "h")],
                    explain="[[f(x+h) - f(x) = 2xh + h^2 %s]]. Dividing by h: [[2x + h %s]]. As h shrinks to 0 this becomes [[2x %s]], which is the derivative." % (sg(b1, "h"), sg(b1), sg(b1)))
    a.mcomp("dq", "Compute average rates of change and difference quotients", prereqs=[S("4.slope"), S("6.expand"), S("3.eval")],
        recap="The average rate of change of f from a to b is (f(b) - f(a)) / (b - a). With b = x + h it becomes the difference quotient, the expression calculus turns into a derivative.",
        pages=[("concept", "The expression Calculus I is built on", """
The slope between two points on a curve is

[[(f(x + h) - f(x)) / h]]

where h is the gap between the inputs. This is the **difference quotient**.

For [[f(x) = x^2]]: [[((x + h)^2 - x^2)/h = (2xh + h^2)/h = 2x + h]].

Let h shrink towards 0 and the slope between two points becomes the slope **at** one point: [[2x]]. That limit is the derivative. Calculus I begins exactly here, so being fluent with this algebra is the best preparation there is."""),
               ("example", "Worked example", """
[[f(x) = x^2 + 3x]]. Simplify the difference quotient.

1. [[f(x + h) = (x + h)^2 + 3(x + h) = x^2 + 2xh + h^2 + 3x + 3h]].
2. Subtract [[f(x) = x^2 + 3x]]: left with [[2xh + h^2 + 3h]].
3. Divide by h: [[2x + h + 3]].

If any term without h survives step 2, there is an expansion error.""")],
        fam=dq, variants=[dict(kind="num", b1=0, c1=1, x0=1, h=2), dict(kind="sym", b1=2, c1=0), dict(kind="num", b1=-3, c1=2, x0=2, h=3), dict(kind="sym", b1=-5, c1=4), dict(kind="num", b1=4, c1=-1, x0=-1, h=4), dict(kind="sym", b1=1, c1=-7)])

    return a.finish()
