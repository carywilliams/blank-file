"""Unit 1: foundations. Sections 1-5 and the first project. All content original."""


def add(a):
    a.unit("u1", "Foundations")

    # ------------------------------------------------------------------ S1
    a.section("Programs as instructions", "Read and write a program as an ordered list of steps.")

    a.comp("seq", "Run steps in order with print()",
        recap="A program is a list of instructions. Python runs them one at a time, top to bottom. `print(...)` shows whatever is inside the brackets. Text needs quotes; numbers do not.",
        recap_code='print("Step one")\nprint(2)',
        pages=[
            ("concept", "A program is a list of steps", """
Python reads your file from the top and runs one line at a time. Nothing is skipped and nothing runs twice unless you say so.

`print(...)` shows something in the output panel. Text goes inside quotes. Numbers go in as they are.

Press **Run** to see it. Then press **Step** to watch Python take one line at a time. Change the text and run it again.""",
             'print("Campaign report")\nprint("Emails sent:")\nprint(4200)'),
            ("example", "Worked example: a status board", """
Several values can go in one `print`, separated by commas. Python puts a space between them. An empty `print()` gives a blank line.""",
             'print("Welcome series")\nprint("Sent", 4200)\nprint()\nprint("Opened", 1344)'),
        ],
        predicts=['print("B")\nprint("A")\nprint("C")',
                  'print("Leads", 12)\nprint(7, "calls")\nprint("done")'],
        fam=dict(
            title="Print a $what",
            prompt="Write a program that prints exactly these three lines, in this order:\n\n```\n$l1\n$l2\n$l3\n```",
            solution='print("$l1")\nprint("$l2")\nprint("$l3")',
            guided='print("$l1")\nprint(____)\n',
            hints=["Each line of output needs its own `print(...)`.",
                   "Text must be wrapped in quotes. The order of your lines is the order of the output.",
                   'You need three lines. The first is `print("$l1")`. Write the other two the same way, with the text copied exactly, capitals and spaces included.'],
            explain="Three `print` calls, one per line, in the order the output is wanted. Text is quoted so Python shows it as written.",
            variants=[
                dict(what="send summary", l1="Newsletter", l2="Sent 5000", l3="Bounced 40",
                     alts=['print("Newsletter")\nprint("Sent", 5000)\nprint("Bounced", 40)']),
                dict(what="launch checklist", l1="Launch checklist", l2="Audience ready", l3="Links tested"),
                dict(what="daily status", l1="Monday", l2="Signups 18", l3="Cancellations 2"),
                dict(what="segment label", l1="Segment: lapsed", l2="Size 730", l3="Action: win-back"),
            ]))

    a.comp("plan", "Turn a written plan into code", prereqs=["s1.seq"],
        recap="Write the steps in plain words first, as comments starting with `#`. Then write one line of code under each comment. Python ignores comments; they are for you.",
        recap_code='# 1. show the title\nprint("Totals")\n# 2. show the sum\nprint(120 + 80)',
        pages=[
            ("concept", "Plan first, then code", """
Lines that start with `#` are comments. Python skips them. Use them to write your plan in plain words before any code.

Python can also do arithmetic inside `print`: `print(120 + 80)` shows `200`.

A good habit: one comment per step, then one line of code under each.""",
             '# 1. show the title\nprint("Weekly sends")\n# 2. show the total of two days\nprint(1200 + 850)\n# 3. show that we finished\nprint("Done")'),
            ("example", "Worked example: from brief to program", """
The brief: show the campaign name, then how many contacts are left after removing 300 unsubscribed from 2400, then the word OK.

The plan becomes three comments, and each comment becomes one line.""",
             '# 1. campaign name\nprint("Autumn promo")\n# 2. contacts left\nprint(2400 - 300)\n# 3. confirmation\nprint("OK")'),
        ],
        predicts=['# print("hidden")\nprint(10 + 5)\nprint("10 + 5")',
                  'print(3 * 4)\n# print(100)\nprint("Total", 20 - 8)'],
        fam=dict(
            title="From plan to program: $name",
            prompt="Follow the plan in the comments. Under each comment write one line of code.\n\n- Step 1 prints the text `$name`\n- Step 2 prints the result of `$a $op $b` (let Python calculate it)\n- Step 3 prints the text `$end`",
            solution='print("$name")\nprint($a $op $b)\nprint("$end")',
            guided='# 1. show the name\nprint("$name")\n# 2. show $a $op $b\nprint(____)\n# 3. show the closing word\n',
            stub='# 1. show the name\n\n# 2. show $a $op $b\n\n# 3. show the closing word\n',
            require=[("BinOp", "Let Python do the arithmetic: put the calculation itself inside print(), for example print(120 + 80).")],
            hints=["Work through the plan one comment at a time. Each step is a single `print`.",
                   "For step 2, put the calculation inside the brackets with no quotes. Quotes would print the characters instead of the answer.",
                   'Step 1 is `print("$name")`. Step 2 has the same shape with `$a $op $b` inside and no quotes. Step 3 prints `$end` as text.'],
            explain="Text is quoted, the calculation is not. `print($a $op $b)` makes Python work out the number first and then show it.",
            variants=[
                dict(name="Spring sale", a=1500, op="+", b=720, end="Sent"),
                dict(name="Reactivation", a=980, op="-", b=145, end="Ready"),
                dict(name="Loyalty mailer", a=4, op="*", b=250, end="Queued"),
                dict(name="Survey invite", a=3600, op="-", b=480, end="Checked"),
            ]))

    a.comp("fix", "Read an error message and fix the line", prereqs=["s1.seq"],
        recap="When Python stops, read the last line of the message: it names the kind of error. The line number tells you where Python noticed the problem. Check that line and the one above it for a missing quote, a missing bracket or a misspelled name.",
        recap_code='print("Fixed")\nprint("All lines run")',
        pages=[
            ("error-demo", "Errors are information", """
Everyone's code breaks. When it does, Python tells you two things: **which line** it was on and **what kind** of problem it saw.

- `SyntaxError` means the line is not valid Python, often a missing quote or bracket.
- `NameError` means Python met a word it does not know, often a typo or missing quotes.

Run this program. It stops on line 2. Read the message, fix the line, and run again.""",
             'print("Report")\nprint("Opens)\nprint("Clicks")'),
            ("example", "Worked example: reading a NameError", """
Suppose line 2 had said `pritn(730)`. The message would be `name 'pritn' is not defined`: Python does not know that word. The fix is the spelling.

The corrected program is below. Step through it.""",
             'print("Checking list size")\nprint(730)\nprint("Finished")'),
        ],
        fam=dict(
            role="debug",
            title="Fix the $what",
            prompt="This program should print:\n\n```\n$out\n```\n\nIt stops with an error. Run it, read the message, and fix it. Change as little as possible.",
            solution="$fix", guided="$bug", stub="$bug",
            hints=["Run the program and read the last line of the red message. What kind of error is it, and which line does it point to?",
                   "Look closely at that line. Compare it character by character with a line that works: quotes, brackets and spelling.",
                   "$h"],
            explain="$e",
            variants=[
                dict(what="sign-up report", out="Sign-ups\n48\nTarget met",
                     bug='print("Sign-ups")\nprint(48\nprint("Target met")', fix='print("Sign-ups")\nprint(48)\nprint("Target met")',
                     h="Line 2 opens a bracket and never closes it.",
                     e="Every `(` needs a matching `)`. Python often notices only on the next line, so the reported line can be one below the real mistake."),
                dict(what="send log", out="Batch 1 sent\nBatch 2 sent\nAll batches sent",
                     bug='print("Batch 1 sent")\nprint(Batch 2 sent")\nprint("All batches sent")', fix='print("Batch 1 sent")\nprint("Batch 2 sent")\nprint("All batches sent")',
                     h="On line 2 the text is missing its opening quote.",
                     e="Text needs a quote at both ends. With only one, Python cannot tell where the text starts and stops."),
                dict(what="bounce check", out="Bounces\n15\nChecked",
                     bug='print("Bounces")\nPrint(12 + 3)\nprint("Checked")', fix='print("Bounces")\nprint(12 + 3)\nprint("Checked")',
                     h="Python is case-sensitive: `Print` and `print` are different words.",
                     e="`Print` with a capital P is an unknown name, so Python raises a NameError. Names must match exactly, including capitals."),
                dict(what="audience summary", out="Audience\nSize 840\nReady",
                     bug='print("Audience")\nprint("Size", 900 - 60)\nprint(Ready)', fix='print("Audience")\nprint("Size", 900 - 60)\nprint("Ready")',
                     h="`Ready` without quotes is treated as a name Python should already know. It is meant to be text.",
                     e="Without quotes, `Ready` is read as a variable name that was never created. Quoting it makes it text."),
            ]))

    # ------------------------------------------------------------------ S2
    a.section("Variables", "Store values under names, use them, and change them.")

    a.comp("assign", "Store a value in a variable and use it", prereqs=["s1.plan"],
        recap="A variable is a name attached to a value. `sends = 4200` stores 4200 under the name `sends`. After that, writing `sends` gives you 4200. The name goes on the left of `=`, the value on the right.",
        recap_code="sends = 4200\nbounces = 60\ndelivered = sends - bounces\nprint(delivered)",
        pages=[
            ("concept", "Names for values", """
`=` in Python means *store*, not *equals*. `sends = 4200` stores the number under the name `sends`.

Once a value has a name you can reuse it, calculate with it, and print it. Names have no spaces; use `_` instead, as in `open_rate`.

Press **Step** and watch the variables table fill in as each line runs.""",
             'campaign = "Spring sale"\nsends = 4200\nbounces = 60\nprint(campaign)\nprint(sends - bounces)'),
            ("example", "Worked example: keep the result", """
Store a result in a new variable when you need it again. Here `delivered` is calculated once and then used twice.""",
             'sends = 4200\nbounces = 60\ndelivered = sends - bounces\nprint("Delivered", delivered)\nprint("Bounced", sends - delivered)'),
        ],
        predicts=["budget = 500\nspent = 120\nleft = budget - spent\nprint(left)\nprint(budget)",
                  'a = 3\nb = a + 2\nprint("a", a)\nprint("b", b)'],
        fam=dict(
            title="Calculate $res",
            data="$x = $xv\n$y = $yv",
            prompt="The data block gives you `$x` and `$y`.\n\nCreate a variable named `$res` that holds `$x` $word `$y`. Then print `$res`.\n\nThe tests run your code with other numbers too, so use the variable names, not the numbers themselves.",
            solution="$res = $x $op $y\nprint($res)",
            guided="$res = $x ____ $y\nprint(____)",
            check="both", vars=["$res"],
            alts=["answer = $x $op $y\n$res = answer\nprint($res)"],
            hints=["You need two lines: one that creates `$res`, one that prints it.",
                   "A variable is created with `name = calculation`. The calculation uses the two names from the data block.",
                   "The first line has the shape `$res = $x ? $y` with the right arithmetic symbol in place of `?`. The second line is `print($res)`."],
            explain="`$res = $x $op $y` calculates from whatever values the names hold, so the same line works when the data changes. Typing the numbers in directly would break as soon as the data did.",
            variants=[
                dict(x="sends", xv=4200, y="bounces", yv=60, res="delivered", op="-", word="minus", alt=[dict(xv=1000, yv=0), dict(xv=950, yv=17)]),
                dict(x="budget", xv=5000, y="spent", yv=1840, res="remaining", op="-", word="minus", bad="spend", alt=[dict(xv=100, yv=100), dict(xv=75, yv=3)]),
                dict(x="subscribers", xv=12800, y="new_signups", yv=345, res="list_size", op="+", word="plus", alt=[dict(xv=0, yv=9), dict(xv=10, yv=10)]),
                dict(x="orders", xv=86, y="average_value", yv=42, res="revenue", op="*", word="multiplied by", alt=[dict(xv=3, yv=5), dict(xv=0, yv=99)]),
            ]),
        debug=dict(variant=1, buggy="$res = $x $op $bad\nprint($res)"))

    a.comp("update", "Change a variable and follow its value", prereqs=["s2.assign"],
        recap="A variable holds one value at a time. Assigning again replaces the old value. `total = total + 5` means: take what `total` holds now, add 5, store the result back in `total`.",
        recap_code="total = 10\ntotal = total + 5\nprint(total)",
        pages=[
            ("concept", "Variables can change", """
Assigning to a name that already exists replaces its value. The old value is gone.

The right side is worked out first, using current values. So `total = total + 95` reads the old total, adds 95, and stores the new total.

Step through the program and watch `total` change in the variables table.""",
             "total = 0\ntotal = total + 120\ntotal = total + 95\nprint(total)"),
            ("example", "Worked example: order matters", """
Python never goes back. `snapshot` copies the value `count` had at that moment; changing `count` later does not change `snapshot`.""",
             "count = 10\nsnapshot = count\ncount = count + 5\nprint(snapshot)\nprint(count)"),
        ],
        predicts=["x = 4\nx = x + 1\nx = x * 2\nprint(x)",
                  "price = 20\nold = price\nprice = price - 5\nprint(old, price)"],
        fam=dict(
            title="Running total of $what",
            data="$a = $av\n$b = $bv\n$c = $cv",
            prompt="Build a running total of $what.\n\n1. Create `total` starting at `0`.\n2. Add `$a` to `total` and print `total`.\n3. Add `$b` and print `total` again.\n4. Add `$c` and print `total` again.\n\nYour program prints three numbers, one per line.",
            solution="total = 0\ntotal = total + $a\nprint(total)\ntotal = total + $b\nprint(total)\ntotal = total + $c\nprint(total)",
            guided="total = 0\ntotal = total + $a\nprint(total)\ntotal = ____\nprint(total)\n",
            check="both", vars=["total"],
            alts=["total = 0\ntotal += $a\nprint(total)\ntotal += $b\nprint(total)\ntotal += $c\nprint(total)"],
            hints=["`total` changes three times. After each change, print it.",
                   "To add to a variable, read its current value on the right side: `total = total + something`.",
                   "After `total = 0`, repeat a pair of lines three times: `total = total + $a` then `print(total)`, using `$b` and `$c` for the second and third pairs."],
            explain="Each `total = total + ...` reads the current total, adds one value and stores the result back. Printing after each step shows the total growing.",
            variants=[
                dict(what="daily sign-ups", a="mon", av=120, b="tue", bv=95, c="wed", cv=143, alt=[dict(av=1, bv=2, cv=3), dict(av=0, bv=50, cv=0)]),
                dict(what="weekly revenue", a="week_1", av=2400, b="week_2", bv=1850, c="week_3", cv=3100, alt=[dict(av=10, bv=10, cv=10), dict(av=5, bv=0, cv=1)]),
                dict(what="unsubscribes per send", a="send_a", av=12, b="send_b", bv=7, c="send_c", cv=21, alt=[dict(av=0, bv=0, cv=0), dict(av=9, bv=1, cv=4)]),
                dict(what="leads per channel", a="email_leads", av=34, b="search_leads", bv=58, c="social_leads", cv=19, alt=[dict(av=100, bv=1, cv=1), dict(av=2, bv=4, cv=8)]),
            ]))

    # ------------------------------------------------------------------ S3
    a.section("Data types", "Recognise text, numbers and True/False, convert between them, and format output.")

    a.comp("types", "Tell text, whole numbers, decimals and True/False apart", prereqs=["s2.assign"],
        recap='Every value has a type. Text in quotes is `str`. Whole numbers are `int`. Numbers with a decimal point are `float`. `True` and `False` are `bool`. `"42"` in quotes is text, not a number. `type(x)` tells you which you have.',
        recap_code='print(type("42"))\nprint(type(42))\nprint(type(4.2))\nprint(type(True))',
        pages=[
            ("concept", "Four basic types", """
Python treats values differently depending on their type.

- `str`: text, always in quotes
- `int`: whole numbers
- `float`: numbers with a decimal point
- `bool`: `True` or `False`, capital first letter, no quotes

The type decides what an operator does. `+` adds numbers but joins text. Run the program and compare lines 3 and 4.""",
             'print(type("Spring sale"))\nprint(type(4200))\nprint(4 + 2)\nprint("4" + "2")'),
            ("example", "Worked example: one record, four types", """
A row of CRM data usually mixes types. Step through and read the Type column of the variables table.""",
             'name = "Dana Ortiz"\norders = 7\naverage_order = 38.5\nsubscribed = True\nprint(name, orders, average_order, subscribed)\nprint(type(average_order))'),
        ],
        predicts=['print("10" + "5")\nprint(10 + 5)\nprint("ab" * 3)',
                  'a = "7"\nb = 7\nprint(a + a)\nprint(b + b)\nprint(a * b)'],
        fam=dict(
            title="Set up a $what record",
            prompt="Create these four variables with exactly these values. Pay attention to the type each one needs.\n\n- `$n1` holds the text $t1\n- `$n2` holds the whole number $t2\n- `$n3` holds the decimal number $t3\n- `$n4` holds the truth value $t4\n\nThen print all four in one `print`, separated by commas.",
            solution='$n1 = "$t1"\n$n2 = $t2\n$n3 = $t3\n$n4 = $t4\nprint($n1, $n2, $n3, $n4)',
            guided='$n1 = "$t1"\n$n2 = ____\n$n3 = ____\n$n4 = ____\nprint($n1, $n2, $n3, $n4)',
            check="both", vars=["$n1", "$n2", "$n3", "$n4"], strict=True,
            hints=["Text needs quotes. Numbers and True/False do not.",
                   "A whole number has no decimal point; a decimal number has one. `True` and `False` start with a capital letter.",
                   'The first line is `$n1 = "$t1"`. The others follow the same `name = value` shape with `$t2`, `$t3` and `$t4` written without quotes.'],
            explain='Quotes are what make a value text. `"$t2"` in quotes would be a `str` and could not be used in arithmetic; `$t4` without quotes is a `bool`.',
            variants=[
                dict(what="campaign", n1="name", t1="Welcome series", n2="sends", t2="4200", n3="open_rate", t3="31.5", n4="is_live", t4="True"),
                dict(what="customer", n1="customer", t1="Dana Ortiz", n2="orders", t2="7", n3="average_order", t3="38.5", n4="subscribed", t4="True"),
                dict(what="product", n1="product", t1="Starter plan", n2="seats", t2="25", n3="monthly_price", t3="49.0", n4="discontinued", t4="False"),
                dict(what="lead", n1="company", t1="Northwind Supply", n2="employees", t2="140", n3="lead_score", t3="72.5", n4="contacted", t4="False"),
            ]))

    a.comp("convert", "Convert between text and numbers", prereqs=["s3.types"],
        recap='Data from files and forms often arrives as text. `int("42")` turns text into a whole number, `float("3.5")` into a decimal, and `str(42)` turns a number into text. Convert before doing arithmetic on text.',
        recap_code='raw = "42"\nnumber = int(raw)\nprint(number + 1)',
        pages=[
            ("concept", "Text that looks like a number", """
An export often gives you `"4200"` as text. Arithmetic on it fails or does the wrong thing.

- `int("4200")` gives the whole number 4200
- `float("31.5")` gives the decimal 31.5
- `str(4200)` gives the text "4200"

Conversion makes a new value. Store it in a variable to keep it.""",
             'sends_text = "4200"\nsends = int(sends_text)\nprint(sends + 100)\nprint(sends_text + "100")'),
            ("example", "Worked example: clean, then calculate", """
Convert each text value first, then calculate with the numbers. The original text variables are left unchanged.""",
             'opens_text = "1344"\nrate_text = "31.5"\nopens = int(opens_text)\nrate = float(rate_text)\nprint(opens * 2)\nprint(rate + 0.5)'),
        ],
        predicts=['a = "3"\nb = int(a)\nprint(a * 2)\nprint(b * 2)',
                  "n = 25\nt = str(n)\nprint(t + t)\nprint(int(t) + n)"],
        fam=dict(
            title="Clean the $what export",
            data='$x = "$xv"\n$y = "$yv"',
            prompt="Both values in the data block arrived as text.\n\nConvert them to whole numbers, then create `$res` holding `$x` $word `$y` as a number. Print `$res`.",
            solution="$res = int($x) $op int($y)\nprint($res)",
            guided="first = int($x)\nsecond = ____\n$res = first $op second\nprint($res)",
            check="both", vars=["$res"], strict=True,
            alts=["a = int($x)\nb = int($y)\n$res = a $op b\nprint($res)"],
            hints=["You cannot calculate with text. Each value has to be converted first.",
                   "`int(...)` takes text and gives back a whole number. Use it on both variables.",
                   "One way: `$res = int($x) ? int($y)` with the right arithmetic symbol in place of `?`, then `print($res)`."],
            explain="`int()` is applied to each text value before the arithmetic. Without it, `-` and `*` raise a TypeError and `+` would glue the two texts together.",
            variants=[
                dict(what="send", x="sends_text", xv="4200", y="bounces_text", yv="60", res="delivered", op="-", word="minus", alt=[dict(xv="100", yv="1"), dict(xv="87", yv="0")]),
                dict(what="orders", x="orders_text", xv="86", y="returns_text", yv="9", res="kept", op="-", word="minus", alt=[dict(xv="5", yv="5"), dict(xv="1000", yv="1")]),
                dict(what="list", x="old_list_text", xv="12800", y="imported_text", yv="345", res="list_size", op="+", word="plus", alt=[dict(xv="1", yv="1"), dict(xv="0", yv="70")]),
                dict(what="seats", x="teams_text", xv="12", y="seats_each_text", yv="25", res="total_seats", op="*", word="multiplied by", alt=[dict(xv="3", yv="3"), dict(xv="1", yv="40")]),
            ]),
        debug=dict(variant=2, buggy="$res = $x $op $y\nprint($res)"))

    a.comp("fstring", "Build readable output with f-strings", prereqs=["s3.types"],
        recap="Put `f` before the opening quote and write variables inside `{ }`. Python replaces each `{name}` with its value. After a colon you can format numbers: `{x:.2f}` shows two decimals, `{x:,}` adds thousands separators.",
        recap_code='name = "Spring sale"\nrevenue = 1234.5\nprint(f"{name} earned {revenue:.2f}")',
        pages=[
            ("concept", "Text with values inside", """
An f-string is text with holes. Start it with `f"` and put a variable in curly brackets wherever its value should appear.

A format after a colon controls how a number is shown:

- `{rate:.1f}` one decimal place
- `{revenue:,.2f}` thousands separator and two decimals
- `{sends:,}` thousands separator

Change the numbers and formats and run it again.""",
             'campaign = "Spring sale"\nsends = 14200\nrate = 31.4567\nprint(f"{campaign}: {sends:,} sends")\nprint(f"Open rate {rate:.1f}%")'),
            ("example", "Worked example: a one-line summary", """
You can put a calculation inside the brackets too. Each `{ }` is worked out, formatted and dropped into the text.""",
             'orders = 310\nrevenue = 12345.5\nprint(f"{orders} orders, {revenue:,.2f} total")\nprint(f"Average {revenue / orders:.2f}")'),
        ],
        predicts=['name = "Ana"\npoints = 7\nprint(f"{name} has {points} points")\nprint("{name} has {points} points")',
                  'total = 2500\nshare = 0.256\nprint(f"Total: {total:,}")\nprint(f"Share: {share:.1f}")'],
        fam=dict(
            title="Summary line for a $what",
            data='$a = "$av"\n$b = $bv\n$c = $cv',
            prompt="Print one line built from the three variables, in exactly this shape:\n\n```\n$shape\n```\n\nShow `$b` with a thousands separator and `$c` with two decimal places.",
            solution='print(f"{$a}: {$b:,} $w1, {$c:.2f} $w2")',
            guided='print(f"{$a}: {$b:,} $w1, ____ $w2")',
            hints=['Start the text with `f"` and put each variable in curly brackets where its value belongs.',
                   "A format goes after a colon inside the brackets: `:,` for the thousands separator, `:.2f` for two decimals.",
                   'The line has this shape: `print(f"{$a}: {$b:,} $w1, {...} $w2")`. Replace `...` with `$c` and its two-decimal format.'],
            explain="Each `{ }` is replaced by the formatted value: `{$b:,}` adds the comma and `{$c:.2f}` fixes two decimals. Everything outside the brackets is printed as written.",
            variants=[
                dict(what="campaign", a="campaign", av="Spring sale", b="sends", bv=14200, c="cost", cv=310.5, w1="sends", w2="cost",
                     shape="Spring sale: 14,200 sends, 310.50 cost", alt=[dict(av="Test", bv=999, cv=0.5), dict(av="Big push", bv=1250000, cv=99.999)]),
                dict(what="customer", a="customer", av="Dana Ortiz", b="points", bv=12450, c="balance", cv=86.4, w1="points", w2="balance",
                     shape="Dana Ortiz: 12,450 points, 86.40 balance", alt=[dict(av="Lee", bv=5, cv=0.0), dict(av="Ana Silva", bv=1000, cv=7.125)]),
                dict(what="product", a="product", av="Starter plan", b="users", bv=3180, c="price", cv=49.0, w1="users", w2="price",
                     shape="Starter plan: 3,180 users, 49.00 price", alt=[dict(av="Pro", bv=20500, cv=99.5), dict(av="Trial", bv=0, cv=0.0)]),
                dict(what="region", a="region", av="North", b="contacts", bv=28750, c="rate", cv=4.256, w1="contacts", w2="rate",
                     shape="North: 28,750 contacts, 4.26 rate", alt=[dict(av="South", bv=900, cv=12.0), dict(av="West", bv=1000000, cv=0.004)]),
            ]))

    # ------------------------------------------------------------------ S4
    a.section("Operators", "Calculate, compare and combine conditions.")

    a.comp("arith", "Calculate with arithmetic operators", prereqs=["s2.assign"],
        recap="`+ - * /` work as on a calculator. `/` always gives a decimal. `//` divides and drops the remainder, `%` gives the remainder, `**` is a power. Multiplication and division happen before addition and subtraction; brackets change the order. `round(x, 2)` rounds to two decimals.",
        recap_code="clicks = 130\nsends = 4000\nprint(round(clicks / sends * 100, 2))\nprint(17 // 5, 17 % 5)",
        pages=[
            ("concept", "Seven operators", """
- `+` `-` `*` add, subtract, multiply
- `/` divide, always a decimal: `10 / 4` is `2.5`
- `//` whole-number division: `10 // 4` is `2`
- `%` remainder: `10 % 4` is `2`
- `**` power: `2 ** 3` is `8`

`*` and `/` run before `+` and `-`. Brackets go first. `round(value, 2)` rounds to two decimal places.""",
             "print(10 / 4)\nprint(10 // 4, 10 % 4)\nprint(2 + 3 * 4)\nprint((2 + 3) * 4)\nprint(round(3.14159, 2))"),
            ("example", "Worked example: a rate as a percentage", """
A rate is part divided by whole, times 100. Calculating in steps with named variables makes each number checkable.

The last three lines split 4000 sends into batches of 1500: two full batches and 1000 left over.""",
             "clicks = 130\nsends = 4000\nctr = clicks / sends * 100\nprint(round(ctr, 2))\nbatches = sends // 1500\nleft_over = sends % 1500\nprint(batches, left_over)"),
        ],
        predicts=["print(7 // 2)\nprint(7 % 2)\nprint(7 / 2)",
                  "print(1 + 2 * 3)\nprint((1 + 2) * 3)\nprint(2 ** 3 + 1)"],
        fam=dict(
            title="Calculate the $what",
            data="$x = $xv\n$y = $yv",
            prompt="Create `$res`: `$x` as a percentage of `$y`, rounded to 2 decimal places with `round()`.\n\nPrint `$res`.",
            solution="$res = round($x / $y * 100, 2)\nprint($res)",
            guided="$res = round($x ____ $y * 100, ____)\nprint($res)",
            check="both", vars=["$res"],
            alts=["rate = $x / $y\n$res = round(rate * 100, 2)\nprint($res)"],
            hints=["A percentage is part divided by whole, multiplied by 100.",
                   "Wrap the whole calculation in `round(..., 2)` so the stored value has two decimals.",
                   "`$res = round($x / $y * 100, 2)` is the calculation. Then `print($res)`."],
            explain="`$x / $y` gives the share as a decimal, `* 100` turns it into a percentage and `round(..., 2)` trims it. The rounded value is what gets stored in `$res`.",
            variants=[
                dict(what="click rate", x="clicks", xv=130, y="sends", yv=4000, res="ctr", alt=[dict(xv=1, yv=3), dict(xv=50, yv=200)]),
                dict(what="open rate", x="opens", xv=1344, y="delivered", yv=4140, res="open_rate", alt=[dict(xv=1, yv=8), dict(xv=0, yv=10)]),
                dict(what="conversion rate", x="orders", xv=86, y="visits", yv=5200, res="conversion_rate", alt=[dict(xv=5, yv=5), dict(xv=2, yv=3)]),
                dict(what="bounce rate", x="bounces", xv=60, y="sends", yv=4200, res="bounce_rate", alt=[dict(xv=7, yv=9), dict(xv=1, yv=1000)]),
            ]))

    a.comp("compare", "Compare values and combine conditions", prereqs=["s4.arith"],
        recap="A comparison gives `True` or `False`: `==` equal, `!=` not equal, `<`, `>`, `<=`, `>=`. `and` is True only when both sides are True. `or` is True when at least one side is. `not` flips the value. One `=` stores; two `==` compare.",
        recap_code="rate = 24.5\nprint(rate >= 20)\nprint(rate >= 20 and rate < 30)",
        pages=[
            ("concept", "Questions with yes-or-no answers", """
A comparison asks a question and the answer is a `bool`.

- `==` equal to, `!=` not equal to
- `<` `>` `<=` `>=`

Combine questions with `and` (both must be True), `or` (at least one) and `not` (the opposite).

Remember: `=` stores a value, `==` compares two values.""",
             "open_rate = 24.5\nunsub_rate = 0.8\nprint(open_rate >= 20)\nprint(unsub_rate < 0.5)\nprint(open_rate >= 20 and unsub_rate < 0.5)\nprint(open_rate >= 20 or unsub_rate < 0.5)"),
            ("example", "Worked example: store the answer", """
The result of a comparison can be stored like any other value. A name such as `needs_upgrade` makes later code read like a sentence.""",
             'plan = "pro"\nseats = 12\nis_pro = plan == "pro"\nneeds_upgrade = is_pro and seats > 10\nprint(is_pro)\nprint(needs_upgrade)\nprint(not needs_upgrade)'),
        ],
        predicts=["x = 5\nprint(x > 3)\nprint(x == 3)\nprint(x != 3 and x < 10)",
                  "a = True\nb = False\nprint(a and b)\nprint(a or b)\nprint(not a or b)"],
        fam=dict(
            title="Flag: $what",
            data="$x = $xv\n$y = $yv",
            prompt="Create a variable `$res` that is `True` when $rule, and `False` otherwise. Print `$res`.\n\nDo not use `if`. A comparison already gives `True` or `False`.",
            solution="$res = $cond\nprint($res)",
            guided="healthy = open_rate >= 20 ____ unsub_rate < 0.5\nprint(healthy)",
            check="both", vars=["$res"], strict=True,
            forbid=[("If", "No if is needed here. Store the result of the comparison directly in the variable.")],
            hints=["Write each half of the rule as its own comparison first.",
                   "Join the two comparisons with the word the rule uses. `and` needs both; `or` needs one.",
                   "The line has the shape `$res = (first comparison) and/or (second comparison)`. Check whether the rule says *at least* (`>=`), *above* (`>`) or *below* (`<`)."],
            explain="`$cond` is worked out to a single `True` or `False`, and that value is stored. No `if` is needed because the comparison is already the answer.",
            variants=[
                dict(what="healthy campaign", x="open_rate", xv=24.5, y="unsub_rate", yv=0.3, res="healthy",
                     rule="`open_rate` is at least 20 **and** `unsub_rate` is below 0.5", cond="open_rate >= 20 and unsub_rate < 0.5",
                     alt=[dict(xv=20, yv=0.5), dict(xv=19.9, yv=0.1), dict(xv=20, yv=0.49)]),
                dict(what="needs attention", x="bounce_rate", xv=3.2, y="complaints", yv=0, res="needs_attention",
                     rule="`bounce_rate` is above 2 **or** `complaints` is above 0", cond="bounce_rate > 2 or complaints > 0",
                     alt=[dict(xv=2, yv=0), dict(xv=1.0, yv=3), dict(xv=2.5, yv=1)]),
                dict(what="ready to send", x="status", xv='"approved"', y="audience_size", yv=1200, res="ready",
                     rule='`status` is equal to `"approved"` **and** `audience_size` is above 0', cond='status == "approved" and audience_size > 0',
                     alt=[dict(xv='"draft"', yv=1200), dict(xv='"approved"', yv=0), dict(xv='"approved"', yv=1)]),
                dict(what="eligible for discount", x="orders", xv=6, y="total_spend", yv=480, res="eligible",
                     rule="`orders` is at least 5 **or** `total_spend` is at least 1000", cond="orders >= 5 or total_spend >= 1000",
                     alt=[dict(xv=5, yv=0), dict(xv=4, yv=999), dict(xv=0, yv=1000)]),
            ]))

    a.comp("augment", "Update a value in place with += and friends", prereqs=["s2.update", "s4.arith"],
        recap="`x += 5` is short for `x = x + 5`. The same shortcut exists for the other operators: `-=`, `*=`, `/=`.",
        recap_code="budget = 1000\nbudget -= 250\nbudget *= 2\nprint(budget)",
        pages=[
            ("concept", "A shorter way to update", """
You already know `total = total + 95`. Python has a shortcut for exactly this pattern:

- `total += 95` add
- `budget -= 250` subtract
- `price *= 2` multiply
- `share /= 4` divide

The variable must already exist before you update it.""",
             "total = 0\ntotal += 120\ntotal += 95\nprint(total)\nprice = 50\nprice *= 2\nprint(price)"),
            ("example", "Worked example: spending down a budget", """
Each `-=` takes one cost off whatever is left. The last line shows what remains.""",
             "remaining = 5000\nremaining -= 1840\nremaining -= 760\nremaining -= 395\nprint(remaining)"),
        ],
        predicts=["n = 10\nn += 5\nn -= 3\nn *= 2\nprint(n)",
                  "a = 8\nb = 2\na /= b\nb += a\nprint(a)\nprint(b)"],
        fam=dict(
            title="Track a $what",
            data="$start = $sv\n$a = $av\n$b = $bv",
            prompt="Create `$res` starting at the value of `$start`.\n\nUsing the `$op=` shortcut, $verb `$a`, then $verb `$b`, each on its own line.\n\n$last\n\nPrint `$res`.",
            solution="$res = $start\n$res $op= $a\n$res $op= $b\n$lc\nprint($res)",
            guided="$res = $start\n$res $op= $a\n$res ____ $b\n____\nprint($res)",
            check="vars", vars=["$res"],
            require=[("AugAssign", "Use the shortcut operators such as += or -= for the updates.")],
            hints=["Start with `$res = $start`, then change `$res` one step at a time.",
                   "`name $op= value` changes the variable in place. You need one such line for `$a` and one for `$b`.",
                   "After `$res = $start` come `$res $op= $a` and `$res $op= $b`, then the last update given in the task, then `print($res)`."],
            explain="Each shortcut line reads the current value of `$res`, applies one operation and stores the result back, exactly like `$res = $res $op ...` written out in full.",
            variants=[
                dict(what="campaign budget", start="budget", sv=5000, a="design_cost", av=1840, b="media_cost", bv=760, res="remaining", op="-", verb="subtract",
                     last="A sponsor then doubles what is left: use `*= 2`.", lc="remaining *= 2", alt=[dict(sv=100, av=10, bv=20), dict(sv=0, av=0, bv=0)]),
                dict(what="subscriber count", start="subscribers", sv=12800, a="new_signups", av=345, b="imported", bv=1200, res="list_size", op="+", verb="add",
                     last="Then 10 test addresses are removed: use `-= 10`.", lc="list_size -= 10", alt=[dict(sv=10, av=0, bv=0), dict(sv=1, av=2, bv=3)]),
                dict(what="points balance", start="points", sv=900, a="redeemed", av=250, b="expired", bv=120, res="balance", op="-", verb="subtract",
                     last="A promotion then triples the balance: use `*= 3`.", lc="balance *= 3", alt=[dict(sv=10, av=1, bv=1), dict(sv=500, av=500, bv=0)]),
                dict(what="send volume", start="base_sends", sv=2000, a="retry_sends", av=150, b="followup_sends", bv=600, res="total_sends", op="+", verb="add",
                     last="Half of them go out today: use `/= 2`.", lc="total_sends /= 2", alt=[dict(sv=0, av=1, bv=1), dict(sv=10, av=10, bv=10)]),
            ]))

    # ------------------------------------------------------------------ S5
    a.section("Conditional statements", "Make a program choose what to do.")

    a.comp("ifelse", "Choose between two paths with if and else", prereqs=["s4.compare"],
        recap="`if` runs its indented block only when the condition is True. `else` runs its block otherwise. The condition line ends with a colon, and the lines that belong to it are indented by four spaces.",
        recap_code='rate = 18\nif rate >= 20:\n    print("Healthy")\nelse:\n    print("Needs work")',
        pages=[
            ("concept", "Run this only if…", """
An `if` statement lets the program skip lines.

- The condition ends with a colon `:`
- The lines that depend on it are indented four spaces
- `else:` gives the alternative, lined up with `if`

Exactly one of the two blocks runs. Press **Step** and watch Python jump over the block it does not need. Then change `open_rate` to 15 and step again.""",
             'open_rate = 24.5\nif open_rate >= 20:\n    print("Healthy")\nelse:\n    print("Needs work")\nprint("Check finished")'),
            ("example", "Worked example: a decision that sets a value", """
A branch can do anything, including storing a value for later. Both branches set `action`, so the last line always has something to print.""",
             'stock = 4\nif stock < 10:\n    action = "Pause the promotion"\nelse:\n    action = "Keep sending"\nprint(action)'),
        ],
        predicts=['x = 7\nif x > 10:\n    print("big")\nelse:\n    print("small")\nprint("end")',
                  'score = 50\nif score >= 50:\n    print("pass")\nif score > 50:\n    print("high")\nprint("done")'],
        fam=dict(
            title="Decide: $what",
            data="$x = $xv",
            prompt='Create a variable `$res`.\n\nIf $rule, set it to `"$yes"`. Otherwise set it to `"$no"`.\n\nPrint `$res`.',
            solution='if $cond:\n    $res = "$yes"\nelse:\n    $res = "$no"\nprint($res)',
            guided='if $cond:\n    $res = "$yes"\nelse:\n    $res = ____\nprint($res)',
            check="both", vars=["$res"],
            require=[("If", "Use an if statement to choose between the two values.")],
            alts=['$res = "$no"\nif $cond:\n    $res = "$yes"\nprint($res)'],
            hints=["You need an `if` line with the condition, an `else:` line, and one indented assignment under each.",
                   "The condition compares `$x` with a number. Read the rule for whether the boundary value itself counts.",
                   'Shape:\n\n```\nif $x ... :\n    $res = "$yes"\nelse:\n    $res = ...\nprint($res)\n```'],
            explain="The condition `$cond` picks one branch. Both branches assign `$res`, so it always exists by the time `print` runs.",
            variants=[
                dict(what="campaign health", x="open_rate", xv=24.5, res="verdict", rule="`open_rate` is at least 20", cond="open_rate >= 20", yes="Healthy", no="Needs work",
                     alt=[dict(xv=20), dict(xv=19.99), dict(xv=0)]),
                dict(what="stock check", x="stock", xv=4, res="action", rule="`stock` is below 10", cond="stock < 10", yes="Pause promotion", no="Keep sending",
                     alt=[dict(xv=10), dict(xv=9), dict(xv=250)]),
                dict(what="goal check", x="signups", xv=318, res="status", rule="`signups` is at least 300", cond="signups >= 300", yes="Goal met", no="Goal missed",
                     badcond="signups > 300", alt=[dict(xv=300), dict(xv=299), dict(xv=0)]),
                dict(what="send decision", x="complaints", xv=0, res="decision", rule="`complaints` is equal to 0", cond="complaints == 0", yes="Send", no="Hold",
                     alt=[dict(xv=1), dict(xv=0), dict(xv=12)]),
            ]),
        debug=dict(variant=2, buggy='if $badcond:\n    $res = "$yes"\nelse:\n    $res = "$no"\nprint($res)'))

    a.comp("elif", "Pick one of several tiers with elif", prereqs=["s5.ifelse"],
        recap="`elif` adds another condition that is checked only if the ones above were False. Python goes down the list and runs the first block whose condition is True, then skips the rest. `else` catches everything left over.",
        recap_code='spend = 650\nif spend >= 1000:\n    tier = "Gold"\nelif spend >= 500:\n    tier = "Silver"\nelse:\n    tier = "Bronze"\nprint(tier)',
        pages=[
            ("concept", "More than two choices", """
With three or more outcomes, chain the conditions:

- `if` first condition
- `elif` next condition, checked only if the first was False
- `else` everything else

Order matters. Python stops at the **first** True condition. Step through with `spend = 1500`: it is also above 500, but only the Gold block runs.""",
             'spend = 1500\nif spend >= 1000:\n    tier = "Gold"\nelif spend >= 500:\n    tier = "Silver"\nelse:\n    tier = "Bronze"\nprint(tier)'),
            ("example", "Worked example: why order matters", """
Here the conditions are in the wrong order on purpose. A spend of 1500 passes the first test and is labelled Silver.

Tiers must be checked from the strictest to the loosest. Swap the two conditions and their labels, and run again.""",
             'spend = 1500\nif spend >= 500:\n    tier = "Silver"\nelif spend >= 1000:\n    tier = "Gold"\nelse:\n    tier = "Bronze"\nprint(tier)'),
        ],
        predicts=['n = 15\nif n > 20:\n    print("A")\nelif n > 10:\n    print("B")\nelif n > 5:\n    print("C")\nelse:\n    print("D")',
                  'days = 45\nif days <= 30:\n    label = "Active"\nelif days <= 90:\n    label = "Lapsing"\nelse:\n    label = "Lost"\nprint(label)\nprint(days <= 90)'],
        fam=dict(
            title="Assign a $what",
            data="$x = $xv",
            prompt='Set `$res` from `$x` using these rules:\n\n- $r1\n- $r2\n- otherwise `"$l3"`\n\nPrint `$res`.',
            solution='if $c1:\n    $res = "$l1"\nelif $c2:\n    $res = "$l2"\nelse:\n    $res = "$l3"\nprint($res)',
            guided='if $c1:\n    $res = "$l1"\nelif ____:\n    $res = "$l2"\nelse:\n    $res = ____\nprint($res)',
            check="both", vars=["$res"],
            require=[("If", "Use if / elif / else to choose the value.")],
            alts=['$res = "$l3"\nif $c2:\n    $res = "$l2"\nif $c1:\n    $res = "$l1"\nprint($res)'],
            hints=["Three outcomes need `if`, `elif` and `else`, each followed by an indented assignment.",
                   "Put the strictest rule first. Python stops at the first condition that is True.",
                   'Shape:\n\n```\nif $c1:\n    $res = "$l1"\nelif ...:\n    $res = ...\nelse:\n    $res = ...\n```'],
            explain="The conditions are checked top to bottom and only the first True one runs, so `$c2` is only reached when `$c1` was False.",
            variants=[
                dict(what="spend tier", x="spend", xv=650, res="tier", r1='1000 or more: `"Gold"`', r2='500 or more: `"Silver"`', c1="spend >= 1000", c2="spend >= 500",
                     l1="Gold", l2="Silver", l3="Bronze", alt=[dict(xv=1000), dict(xv=999), dict(xv=500), dict(xv=499)]),
                dict(what="lead temperature", x="lead_score", xv=72, res="temperature", r1='80 or more: `"Hot"`', r2='50 or more: `"Warm"`', c1="lead_score >= 80", c2="lead_score >= 50",
                     l1="Hot", l2="Warm", l3="Cold", alt=[dict(xv=80), dict(xv=79), dict(xv=50), dict(xv=49)]),
                dict(what="lifecycle stage", x="days_since_purchase", xv=45, res="stage", r1='30 or fewer: `"Active"`', r2='90 or fewer: `"Lapsing"`', c1="days_since_purchase <= 30", c2="days_since_purchase <= 90",
                     l1="Active", l2="Lapsing", l3="Lost", alt=[dict(xv=30), dict(xv=31), dict(xv=90), dict(xv=91)]),
                dict(what="survey group", x="score", xv=8, res="group", r1='9 or more: `"Promoter"`', r2='7 or more: `"Passive"`', c1="score >= 9", c2="score >= 7",
                     l1="Promoter", l2="Passive", l3="Detractor", alt=[dict(xv=9), dict(xv=7), dict(xv=6), dict(xv=10)]),
            ]))

    a.comp("logic", "Combine conditions inside a decision", prereqs=["s5.ifelse", "s4.compare"],
        recap="The condition after `if` can combine several comparisons with `and`, `or` and `not`. Use brackets when you mix `and` with `or` so the grouping is obvious.",
        recap_code='days_inactive = 120\nopted_in = True\nif days_inactive > 90 and opted_in:\n    print("Send win-back")\nelse:\n    print("Skip")',
        pages=[
            ("concept", "Rules with more than one part", """
Real rules rarely depend on one number. Combine comparisons in a single condition:

- `and` every part must be True
- `or` one True part is enough
- `not` reverses a True/False value

A variable that already holds True or False can be used directly: `if opted_in:` means the same as `if opted_in == True:`.""",
             'days_inactive = 120\nopted_in = True\nif days_inactive > 90 and opted_in:\n    print("Send win-back email")\nelse:\n    print("Skip this customer")'),
            ("example", "Worked example: mixing and with or", """
Brackets make the grouping explicit. This rule reads: a big spender, or someone who is both a member and a recent buyer.""",
             'spend = 300\nis_member = True\ndays_since_order = 12\nif spend >= 1000 or (is_member and days_since_order <= 30):\n    print("Invite to preview sale")\nelse:\n    print("Standard newsletter")'),
        ],
        predicts=['a = 5\nb = 12\nif a > 3 and b > 20:\n    print("both")\nelif a > 3 or b > 20:\n    print("one")\nelse:\n    print("none")',
                  'active = False\nscore = 90\nif not active:\n    print("inactive")\nif score > 80 and not active:\n    print("review")'],
        fam=dict(
            title="Rule: $what",
            data="$x = $xv\n$y = $yv\n$z = $zv",
            prompt="Print `$yes` when $rule.\n\nIn every other case print `$no`.",
            solution='if $cond:\n    print("$yes")\nelse:\n    print("$no")',
            guided='if days_inactive > 90 and ____ and not ____:\n    print("$yes")\nelse:\n    print("$no")',
            hints=["Translate the rule one part at a time into comparisons, then join them.",
                   "`and` joins parts that must all hold; `or` joins alternatives. When the rule mixes them, put brackets around the part that belongs together.",
                   "The program is one `if` / `else`. The condition has the same structure as the sentence: $shape."],
            explain="The whole rule fits in one condition: `$cond`. Brackets decide which parts are grouped before `and` and `or` are applied.",
            variants=[
                dict(what="win-back eligibility", x="days_inactive", xv=120, y="opted_in", yv=True, z="complained", zv=False,
                     rule="the customer has been inactive for more than 90 days **and** is opted in **and** has not complained",
                     cond="days_inactive > 90 and opted_in and not complained", yes="Send win-back", no="Skip", shape="`A and B and not C`",
                     alt=[dict(xv=90, yv=True, zv=False), dict(xv=200, yv=False, zv=False), dict(xv=200, yv=True, zv=True), dict(xv=91, yv=True, zv=False)]),
                dict(what="priority support", x="plan", xv='"enterprise"', y="open_tickets", yv=2, z="is_trial", zv=False,
                     rule='the plan is `"enterprise"` **or** there are more than 5 open tickets, **and** in both cases the account is not a trial',
                     cond='(plan == "enterprise" or open_tickets > 5) and not is_trial', yes="Priority queue", no="Standard queue", shape="`(A or B) and not C`",
                     alt=[dict(xv='"basic"', yv=6, zv=False), dict(xv='"basic"', yv=5, zv=False), dict(xv='"enterprise"', yv=0, zv=True), dict(xv='"basic"', yv=9, zv=True)]),
                dict(what="discount offer", x="cart_value", xv=85, y="is_member", yv=True, z="used_coupon", zv=False,
                     rule="the cart is worth at least 100 **or** the customer is a member, **and** in both cases no coupon has been used yet",
                     cond="(cart_value >= 100 or is_member) and not used_coupon", yes="Offer discount", no="No offer", shape="`(A or B) and not C`",
                     alt=[dict(xv=100, yv=False, zv=False), dict(xv=99, yv=False, zv=False), dict(xv=500, yv=True, zv=True), dict(xv=10, yv=True, zv=False)]),
                dict(what="send-time check", x="hour", xv=14, y="is_weekend", yv=False, z="urgent", zv=False,
                     rule="it is urgent, **or** it is not the weekend and the hour is from 9 up to and including 17",
                     cond="urgent or (not is_weekend and hour >= 9 and hour <= 17)", yes="Send now", no="Schedule for later", shape="`A or (not B and C and D)`",
                     alt=[dict(xv=8, yv=False, zv=False), dict(xv=17, yv=False, zv=False), dict(xv=12, yv=True, zv=False), dict(xv=3, yv=True, zv=True), dict(xv=18, yv=False, zv=False)]),
            ]))

    # ------------------------------------------------------------ Project 1
    data = 'campaign = "$n"\nsends = $s\nbounces = $b\nopens = $o\nclicks = $c'
    params = dict(n="Spring sale", s=4200, b=60, o=1344, c=130)
    alt = [dict(n="Tiny test", s=200, b=0, o=20, c=1), dict(n="Big push", s=50000, b=1250, o=14625, c=2925),
           dict(n="Mid", s=1000, b=0, o=250, c=10), dict(n="Opens only", s=1000, b=0, o=400, c=10)]
    s1 = "delivered = sends - bounces\nopen_rate = round(opens / delivered * 100, 1)\nclick_rate = round(clicks / delivered * 100, 1)\n"
    s2 = 'if open_rate >= 30 and click_rate >= 3:\n    verdict = "Strong"\nelif open_rate >= 20:\n    verdict = "Average"\nelse:\n    verdict = "Weak"\n'
    a.project("campaign-calculator", "Campaign performance calculator", """
Build a small reporting tool in three stages. Each stage starts from your own code from the stage before.

Hints are available, but there is no solution to reveal. Everything you need was covered in Sections 1 to 5.""", [
        dict(title="Stage 1: delivery and rates", data=data, params=params, alt=alt, check="both", vars=["delivered", "open_rate", "click_rate"],
             prompt="Create three variables:\n\n- `delivered`: sends minus bounces\n- `open_rate`: opens as a percentage of delivered, rounded to 1 decimal\n- `click_rate`: clicks as a percentage of delivered, rounded to 1 decimal\n\nPrint all three, one per line, in that order.",
             solution=s1 + "print(delivered)\nprint(open_rate)\nprint(click_rate)",
             hints=["Work out `delivered` first; both rates depend on it.", "A rate is part / whole * 100. Wrap each in `round(..., 1)`.", "`open_rate = round(opens / delivered * 100, 1)`. The click rate has the same shape."],
             explain="`delivered` is calculated once and reused, so both rates are based on the same denominator."),
        dict(title="Stage 2: verdict", data=data, params=params, alt=alt, check="both", vars=["delivered", "open_rate", "click_rate", "verdict"],
             stub="# Stage 2: set verdict and print it on a fourth line\n",
             prompt='Keep your Stage 1 code. Add a variable `verdict`:\n\n- `"Strong"` when `open_rate` is at least 30 **and** `click_rate` is at least 3\n- `"Average"` when `open_rate` is at least 20\n- `"Weak"` otherwise\n\nPrint `verdict` on a fourth line.',
             solution=s1 + "print(delivered)\nprint(open_rate)\nprint(click_rate)\n" + s2 + "print(verdict)",
             hints=["Three outcomes: `if`, `elif`, `else`.", "The first condition has two parts joined with `and`. Check it before the looser rule.", "Start with `if open_rate >= 30 and click_rate >= 3:` and assign `verdict` in each branch."],
             explain="The strictest rule is tested first, so a campaign only falls through to Average when it missed the Strong rule."),
        dict(title="Stage 3: one-line report", data=data, params=params, alt=alt, check="stdout",
             stub="# Stage 3: replace the separate prints with one formatted line\n",
             prompt="Replace the four separate prints with a single line in exactly this shape:\n\n```\nSpring sale | delivered 4,140 | open 32.5% | click 3.1% | Strong\n```\n\nUse an f-string. `delivered` needs a thousands separator.",
             solution=s1 + s2 + 'print(f"{campaign} | delivered {delivered:,} | open {open_rate}% | click {click_rate}% | {verdict}")',
             hints=["Delete the old `print` lines first, so only one line of output remains.", "An f-string can hold all five values: `f\"{campaign} | delivered {delivered:,} | ...\"`.", "The rates are already rounded, so `{open_rate}%` is enough. Only `delivered` needs a format: `{delivered:,}`."],
             explain="All the calculation is unchanged; only the presentation moved into one f-string."),
    ])
