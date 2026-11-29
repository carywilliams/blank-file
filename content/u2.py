"""Unit 2: loops, collections, functions, debugging. Sections 6-10 and the second project."""

NO_BUILTIN = lambda *names: [(n, "Build the pattern yourself here: do not use %s()." % n) for n in names]


def add(a):
    a.unit("u2", "Working with data")

    # ------------------------------------------------------------------ S6
    a.section("Loops", "Repeat work without repeating code.")

    a.comp("range", "Repeat steps with for and range()", prereqs=["s5.ifelse"],
        recap="`for i in range(3):` runs its indented block three times, with `i` taking the values 0, 1, 2. `range(1, 4)` gives 1, 2, 3: it starts at the first number and stops before the second.",
        recap_code='for day in range(1, 4):\n    print("Day", day)',
        pages=[
            ("concept", "Do this several times", """
A `for` loop repeats its indented block once for each value it is given.

- `range(3)` gives 0, 1, 2
- `range(1, 4)` gives 1, 2, 3
- the stop number is never included

The loop variable (`day` here) holds the current value on each pass. Step through and watch it change.""",
             'for day in range(1, 4):\n    print("Day", day)\nprint("Schedule ready")'),
            ("example", "Worked example: a loop that calculates", """
Code before the loop runs once, code inside runs every pass, code after runs once. Here each pass adds one more week of sign-ups.""",
             'subscribers = 1000\nfor week in range(1, 5):\n    subscribers += 50\n    print(f"Week {week}: {subscribers}")\nprint("Final", subscribers)'),
        ],
        predicts=['for i in range(3):\n    print(i)\nprint("end")',
                  "total = 0\nfor n in range(1, 4):\n    total += n\nprint(total)\nprint(n)"],
        fam=dict(
            title="$what", data="$x = $xv", prompt="$task", solution="$sol",
            guided='for day in range(1, ____):\n    print(f"Day {____}: send reminder")',
            require=[("For", "Use a for loop so the number of lines follows the data.")],
            hints=["The number of repeats comes from `$x`. Use it inside `range(...)` instead of typing a number.",
                   "`range(1, n + 1)` gives 1 up to and including n. The loop variable holds the current number on each pass.",
                   "$h3"],
            explain="$ex",
            variants=[
                dict(what="Reminder schedule", x="days", xv=3, alt=[dict(xv=1), dict(xv=5)],
                     task="Print one line per day, from day 1 up to and including `days`, in this shape:\n\n```\nDay 1: send reminder\nDay 2: send reminder\n```",
                     sol='for day in range(1, days + 1):\n    print(f"Day {day}: send reminder")',
                     h3="Loop with `for day in range(1, days + 1):` and print an f-string that includes `{day}`.",
                     ex="`range(1, days + 1)` produces 1 to `days`. The `+ 1` is needed because the stop value is not included."),
                dict(what="Batch labels", x="batches", xv=4, alt=[dict(xv=1), dict(xv=6)],
                     task="Print one line per batch, numbered from 1 up to and including `batches`, in this shape:\n\n```\nBatch 1 of 4\nBatch 2 of 4\n```",
                     sol='for number in range(1, batches + 1):\n    print(f"Batch {number} of {batches}")',
                     h3="Loop with `for number in range(1, batches + 1):`. The f-string needs both `{number}` and `{batches}`.",
                     ex="The loop variable gives the batch number and `batches` itself supplies the total, so the labels stay right for any count."),
                dict(what="Growth forecast", x="months", xv=3, alt=[dict(xv=1), dict(xv=6)],
                     task="A list starts at 2000 subscribers and gains 150 each month. Print the size after each month, for `months` months, in this shape:\n\n```\nMonth 1: 2150\nMonth 2: 2300\n```",
                     sol='size = 2000\nfor month in range(1, months + 1):\n    size += 150\n    print(f"Month {month}: {size}")',
                     alts=['for month in range(months):\n    print(f"Month {month + 1}: {2000 + 150 * (month + 1)}")'],
                     h3="Create `size = 2000` before the loop. Inside the loop add 150 with `+=`, then print the month and the size.",
                     ex="`size` is created once before the loop and grows by 150 on every pass, so each line shows the running value."),
                dict(what="Countdown to launch", x="days_left", xv=3, alt=[dict(xv=1), dict(xv=5)],
                     task="Print a countdown from `days_left` down to 1, then the word `Launch`:\n\n```\n3 days to go\n2 days to go\n1 days to go\nLaunch\n```\n\nTip: `range(a, b, -1)` counts downwards and stops before `b`.",
                     sol='for day in range(days_left, 0, -1):\n    print(f"{day} days to go")\nprint("Launch")',
                     h3='Use `for day in range(days_left, 0, -1):` and print inside the loop. `print("Launch")` goes after the loop, not indented.',
                     ex="A third number in `range` sets the step. With -1 the values run downwards and stop before 0. The final print is outside the loop, so it runs once."),
            ]))

    a.comp("accumulate", "Total and count the items of a list with a loop", prereqs=["s6.range", "s4.augment"],
        recap="A list holds several values in square brackets. `for value in my_list:` gives you one item per pass. To total them, create a variable set to 0 before the loop and add each item to it inside the loop. This is the accumulate pattern.",
        recap_code="daily_clicks = [120, 95, 143]\ntotal = 0\nfor clicks in daily_clicks:\n    total += clicks\nprint(total)",
        pages=[
            ("concept", "Looping over data", """
A **list** is several values in one variable: `[120, 95, 143]`.

`for clicks in daily_clicks:` runs the block once per item, with `clicks` holding the current item.

The **accumulate pattern** has three parts:

- before the loop: `total = 0`
- inside the loop: `total += clicks`
- after the loop: use `total`

In SQL terms, this is what `SUM()` does for you.""",
             "daily_clicks = [120, 95, 143, 80]\ntotal = 0\nfor clicks in daily_clicks:\n    total += clicks\nprint(total)"),
            ("example", "Worked example: count and average", """
Counting is the same pattern with `+= 1`. With a total and a count you can calculate an average after the loop.""",
             "order_values = [40, 55, 25, 80]\ntotal = 0\ncount = 0\nfor value in order_values:\n    total += value\n    count += 1\nprint(total, count)\nprint(total / count)"),
        ],
        predicts=["nums = [2, 4, 6]\ntotal = 0\nfor n in nums:\n    total += n\n    print(total)",
                  'words = ["a", "b", "c"]\ncount = 0\nfor w in words:\n    count += 1\nprint(count)\nprint(w)'],
        fam=dict(
            title="Total $what", data="$x = $xv",
            prompt="Use a loop to add up every value in `$x`. Store the result in `total` and print it.\n\nAlso count the items in a variable `count` and print that on a second line.\n\nDo not use `sum()` or `len()` here. The point is to build the pattern yourself.",
            solution="total = 0\ncount = 0\nfor value in $x:\n    total += value\n    count += 1\nprint(total)\nprint(count)",
            guided="total = 0\ncount = 0\nfor value in $x:\n    total += ____\n    ____\nprint(total)\nprint(count)",
            check="both", vars=["total", "count"],
            require=[("For", "Use a for loop over the list.")], forbid_calls=NO_BUILTIN("sum", "len"),
            hints=["Create `total` and `count` before the loop, both starting at 0.",
                   "Inside the loop, one line adds the current item to `total` and another adds 1 to `count`.",
                   "Shape:\n\n```\ntotal = 0\ncount = 0\nfor value in $x:\n    total += ...\n    count += ...\n```\n\nThe two prints come after the loop, not indented."],
            explain="Both variables start at 0 before the loop. Each pass adds the current item to `total` and 1 to `count`; the prints run once, after the loop has finished.",
            variants=[
                dict(what="daily clicks", x="daily_clicks", xv="[120, 95, 143, 80]", alt=[dict(xv="[5]"), dict(xv="[1, 2, 3, 4, 5, 6]"), dict(xv="[]")]),
                dict(what="order values", x="order_values", xv="[40, 55, 25, 80, 100]", alt=[dict(xv="[7, 7]"), dict(xv="[]"), dict(xv="[1000]")]),
                dict(what="unsubscribes per send", x="unsubscribes", xv="[12, 7, 21]", alt=[dict(xv="[0, 0, 0, 0]"), dict(xv="[3]")]),
                dict(what="weekly leads", x="weekly_leads", xv="[34, 58, 19, 41]", alt=[dict(xv="[1, 1, 1]"), dict(xv="[]"), dict(xv="[10, 20]")]),
            ]),
        debug=dict(variant=1, buggy="for value in $x:\n    total = 0\n    count = 0\n    total += value\n    count += 1\nprint(total)\nprint(count)"))

    a.comp("filter", "Decide inside a loop: count matches and find the largest", prereqs=["s6.accumulate", "s5.ifelse"],
        recap="Put an `if` inside a loop to act only on some items. To count matches: start a counter at 0 and add 1 inside the `if`. To find the largest: remember the best value so far and replace it whenever the current item is bigger.",
        recap_code="rates = [18, 25, 31, 12]\nabove = 0\nfor rate in rates:\n    if rate >= 20:\n        above += 1\nprint(above)",
        pages=[
            ("concept", "A loop with a decision inside", """
An `if` inside a loop is checked once per item. Its block is indented twice: once for the loop, once for the `if`.

**Count-if pattern:** counter at 0 before the loop, `+= 1` inside the `if`. In SQL terms this is `COUNT(*)` with a `WHERE`.

Step through and watch `above` change only on some passes.""",
             "open_rates = [18, 25, 31, 12, 22]\nabove = 0\nfor rate in open_rates:\n    if rate >= 20:\n        above += 1\nprint(above)"),
            ("example", "Worked example: find the largest", """
The **running maximum pattern**: start with the first item (`daily_revenue[0]`) as the best so far, then replace it whenever a bigger item appears.""",
             "daily_revenue = [420, 380, 910, 640]\nbest = daily_revenue[0]\nfor amount in daily_revenue:\n    if amount > best:\n        best = amount\nprint(best)"),
        ],
        predicts=["nums = [3, 8, 1, 9, 4]\ncount = 0\nfor n in nums:\n    if n > 3:\n        count += 1\nprint(count)",
                  'vals = [5, 2, 7, 4]\nlow = vals[0]\nfor v in vals:\n    if v < low:\n        low = v\n        print("new low", low)\nprint(low)'],
        fam=dict(
            title="$what", data="$x = $xv\n$t = $tv",
            prompt="Loop over `$x`.\n\n- Count how many values are $cmpword `$t` and store the count in `$cnt`.\n- Find the $extword value and store it in `$ext`.\n\nPrint `$cnt`, then `$ext`. Do not use `max()`, `min()` or `sum()`.",
            solution="$cnt = 0\n$ext = $x[0]\nfor value in $x:\n    if value $cmp $t:\n        $cnt += 1\n    if value $ecmp $ext:\n        $ext = value\nprint($cnt)\nprint($ext)",
            guided="$cnt = 0\n$ext = $x[0]\nfor value in $x:\n    if value ____ $t:\n        $cnt += 1\n    if value $ecmp $ext:\n        ____\nprint($cnt)\nprint($ext)",
            check="both", vars=["$cnt", "$ext"],
            require=[("For", "Use a for loop over the list."), ("If", "Use an if inside the loop.")], forbid_calls=NO_BUILTIN("max", "min", "sum"),
            hints=["You need two things before the loop: a counter at 0 and a starting value for the $extword (the first item works).",
                   "Inside the loop use two separate `if` statements: one that adds to the counter, one that replaces the best-so-far value.",
                   "Shape:\n\n```\n$cnt = 0\n$ext = $x[0]\nfor value in $x:\n    if value ... $t:\n        $cnt += 1\n    if value ... $ext:\n        $ext = value\n```"],
            explain="Two independent `if`s run on every pass: one counts values that are $cmpword the limit, the other keeps the $extword value seen so far.",
            variants=[
                dict(what="Days on target", x="open_rates", xv="[18, 25, 31, 12, 22]", t="target", tv=20, cmpword="at least", cmp=">=", cnt="on_target", extword="highest", ecmp=">", ext="best",
                     alt=[dict(xv="[20]", tv=20), dict(xv="[5, 4, 3]", tv=10), dict(xv="[30, 30, 40, 10]", tv=30)]),
                dict(what="Slow days", x="daily_orders", xv="[42, 17, 30, 9, 26]", t="minimum", tv=20, cmpword="below", cmp="<", cnt="slow_days", extword="lowest", ecmp="<", ext="worst",
                     alt=[dict(xv="[20]", tv=20), dict(xv="[1, 2, 3]", tv=10), dict(xv="[50, 60]", tv=10)]),
                dict(what="Large orders", x="order_values", xv="[40, 155, 25, 280, 100]", t="threshold", tv=100, cmpword="above", cmp=">", cnt="large_orders", extword="highest", ecmp=">", ext="largest",
                     alt=[dict(xv="[100]", tv=100), dict(xv="[5, 500, 50]", tv=10), dict(xv="[1, 1]", tv=1)]),
                dict(what="Cheap clicks", x="cost_per_click", xv="[0.8, 1.4, 0.5, 2.1]", t="limit", tv=1.0, cmpword="at most", cmp="<=", cnt="cheap", extword="lowest", ecmp="<", ext="cheapest",
                     alt=[dict(xv="[1.0]", tv=1.0), dict(xv="[3.5, 2.5]", tv=1.0), dict(xv="[0.1, 0.2, 0.3]", tv=0.2)]),
            ]))

    a.comp("while", "Repeat until a condition changes with while", prereqs=["s6.range", "s4.compare"],
        recap="`while condition:` repeats its block as long as the condition is True. Something inside the block must change the values in the condition, or the loop never ends. Use `for` when you know how many passes; use `while` when you only know when to stop.",
        recap_code="budget = 100\nsends = 0\nwhile budget >= 30:\n    budget -= 30\n    sends += 1\nprint(sends, budget)",
        pages=[
            ("concept", "Keep going while\u2026", """
A `while` loop checks its condition before every pass and stops the first time it is False.

- The condition usually depends on a variable.
- The block must change that variable, otherwise the loop runs forever.

If you do create an endless loop here, the runner stops it and tells you. Step through and watch `budget` fall until the condition fails.""",
             "budget = 100\nsends = 0\nwhile budget >= 30:\n    budget -= 30\n    sends += 1\nprint(sends, budget)"),
            ("example", "Worked example: how long until the goal?", """
The number of passes is not known in advance, which is exactly when `while` fits. The counter `months` records how many passes were needed.""",
             "subscribers = 1000\ngoal = 1500\nmonths = 0\nwhile subscribers < goal:\n    subscribers += 120\n    months += 1\nprint(months, subscribers)"),
        ],
        predicts=["n = 10\nwhile n > 0:\n    n -= 4\n    print(n)",
                  "x = 1\nsteps = 0\nwhile x < 20:\n    x *= 2\n    steps += 1\nprint(x, steps)"],
        fam=dict(
            title="$what", data="$a = $av\n$b = $bv", prompt="$task", solution="$sol",
            guided="sends = 0\nwhile budget ____ cost_per_send:\n    budget -= ____\n    sends += 1\nprint(sends)\nprint(budget)",
            check="both", vars=["$r1", "$r2"],
            require=[("While", "Use a while loop: the number of passes is not known in advance.")],
            hints=["Decide the condition first: when should the loop keep going? Write it after `while`.",
                   "Inside the loop, change the value the condition depends on, and add 1 to the counter.",
                   "$h3"],
            explain="The loop repeats while `$cond` holds. Each pass moves the value toward the stopping point and counts one more pass, so the loop is guaranteed to end.",
            variants=[
                dict(what="Spend the budget", a="budget", av=500, b="cost_per_send", bv=120, r1="sends", r2="budget", cond="budget >= cost_per_send",
                     alt=[dict(av=120, bv=120), dict(av=100, bv=120), dict(av=1000, bv=250)],
                     task="Each send costs `cost_per_send`. Keep sending while the remaining `budget` can pay for one more.\n\nCount the sends in `sends` and reduce `budget` each time. Print `sends`, then the `budget` that is left.",
                     sol="sends = 0\nwhile budget >= cost_per_send:\n    budget -= cost_per_send\n    sends += 1\nprint(sends)\nprint(budget)",
                     h3="Start with `sends = 0`. The condition is `budget >= cost_per_send`; the block subtracts the cost and adds 1 to `sends`."),
                dict(what="Months to goal", a="subscribers", av=2000, b="goal", bv=2600, r1="months", r2="subscribers", cond="subscribers < goal",
                     alt=[dict(av=2000, bv=2000), dict(av=0, bv=150), dict(av=100, bv=1000)],
                     task="The list gains 150 subscribers a month. Loop until `subscribers` reaches or passes `goal`.\n\nCount the months in `months`. Print `months`, then the final `subscribers`.",
                     sol="months = 0\nwhile subscribers < goal:\n    subscribers += 150\n    months += 1\nprint(months)\nprint(subscribers)",
                     h3="Start with `months = 0`. The condition is `subscribers < goal`; the block adds 150 and adds 1 to `months`."),
                dict(what="Halve the audience", a="audience", av=8000, b="limit", bv=1000, r1="rounds", r2="audience", cond="audience > limit",
                     alt=[dict(av=1000, bv=1000), dict(av=1001, bv=1000), dict(av=50, bv=3)],
                     task="A test keeps the better half of the audience each round. Halve `audience` with `//= 2` while it is still larger than `limit`.\n\nCount the rounds in `rounds`. Print `rounds`, then the final `audience`.",
                     sol="rounds = 0\nwhile audience > limit:\n    audience //= 2\n    rounds += 1\nprint(rounds)\nprint(audience)",
                     h3="Start with `rounds = 0`. The condition is `audience > limit`; the block uses `audience //= 2` and adds 1 to `rounds`."),
                dict(what="Pay down the balance", a="balance", av=950, b="payment", bv=200, r1="payments", r2="balance", cond="balance > 0",
                     alt=[dict(av=200, bv=200), dict(av=0, bv=50), dict(av=1000, bv=300)],
                     task="Each month a `payment` is taken off `balance`. Loop while `balance` is above 0.\n\nCount the payments in `payments`. Print `payments`, then the final `balance` (it may end below zero).",
                     sol="payments = 0\nwhile balance > 0:\n    balance -= payment\n    payments += 1\nprint(payments)\nprint(balance)",
                     h3="Start with `payments = 0`. The condition is `balance > 0`; the block subtracts `payment` and adds 1 to `payments`."),
            ]))

    # ------------------------------------------------------------------ S7
    a.section("Lists", "Keep many values in order and work with them.")

    a.comp("index", "Read items from a list by position", prereqs=["s6.accumulate"],
        recap="Positions start at 0: `items[0]` is the first item. Negative positions count from the end: `items[-1]` is the last. `len(items)` gives the number of items. A slice `items[0:3]` takes positions 0, 1 and 2; the stop position is not included.",
        recap_code='campaigns = ["Welcome", "Spring", "Summer", "Autumn"]\nprint(campaigns[0], campaigns[-1])\nprint(len(campaigns))\nprint(campaigns[0:2])',
        pages=[
            ("concept", "Positions start at zero", """
Each item in a list has a position, called its **index**, counted from 0.

- `campaigns[0]` first item
- `campaigns[-1]` last item
- `len(campaigns)` how many items
- `campaigns[1:3]` a slice: positions 1 and 2

Asking for a position that does not exist raises an `IndexError`.""",
             'campaigns = ["Welcome", "Spring", "Summer", "Autumn"]\nprint(campaigns[0])\nprint(campaigns[-1])\nprint(len(campaigns))\nprint(campaigns[1:3])'),
            ("example", "Worked example: top of a ranked list", """
When a list is already sorted, slices give you the top and bottom. `[:3]` means from the start up to position 3; `[-2:]` means the last two.""",
             "ranked_revenue = [910, 640, 420, 380, 150]\ntop_three = ranked_revenue[:3]\nbottom_two = ranked_revenue[-2:]\nprint(top_three)\nprint(bottom_two)\nprint(ranked_revenue[0] - ranked_revenue[-1])"),
        ],
        predicts=['items = ["a", "b", "c", "d"]\nprint(items[1])\nprint(items[-1])\nprint(len(items))',
                  "nums = [10, 20, 30, 40, 50]\nprint(nums[1:3])\nprint(nums[:2])\nprint(nums[-1] - nums[0])"],
        fam=dict(
            title="Read from $what", data="$x = $xv",
            prompt="From the list `$x`, create four variables:\n\n- `first`: the first item\n- `last`: the last item\n- `count`: the number of items\n- `top_two`: a list of the first two items\n\nPrint all four, one per line. Your code must work for a list of any length (at least two items).",
            solution="first = $x[0]\nlast = $x[-1]\ncount = len($x)\ntop_two = $x[:2]\nprint(first)\nprint(last)\nprint(count)\nprint(top_two)",
            guided="first = $x[____]\nlast = $x[____]\ncount = ____($x)\ntop_two = $x[:____]\nprint(first)\nprint(last)\nprint(count)\nprint(top_two)",
            check="both", vars=["first", "last", "count", "top_two"],
            alts=["first = $x[0]\ncount = len($x)\nlast = $x[count - 1]\ntop_two = [$x[0], $x[1]]\nprint(first)\nprint(last)\nprint(count)\nprint(top_two)"],
            hints=["Positions start at 0, and a negative position counts from the end.",
                   "`len(...)` counts the items. A slice with nothing before the colon starts at the beginning.",
                   "`first` uses position `0`, `last` uses position `-1`, `count` uses `len($x)`, and `top_two` is the slice `$x[:2]`."],
            explain="Index `0` and index `-1` work for any length, which is why they are safer than typing the last position as a number. The slice `[:2]` stops before position 2.",
            variants=[
                dict(what="a campaign list", x="campaigns", xv='["Welcome", "Spring", "Summer", "Autumn"]', alt=[dict(xv='["A", "B"]'), dict(xv='["x", "y", "z", "w", "v", "u"]')]),
                dict(what="ranked revenue", x="ranked_revenue", xv="[910, 640, 420, 380, 150]", alt=[dict(xv="[2, 1]"), dict(xv="[9, 8, 7]")]),
                dict(what="a send queue", x="send_queue", xv='["VIP", "Members", "Leads", "Lapsed", "Test"]', alt=[dict(xv='["a", "b", "c"]'), dict(xv='["only", "two"]')]),
                dict(what="daily sign-ups", x="daily_signups", xv="[18, 25, 9, 31, 22, 14]", alt=[dict(xv="[0, 0]"), dict(xv="[5, 6, 7, 8]")]),
            ]),
        debug=dict(variant=2, buggy="first = $x[1]\nlast = $x[len($x)]\ncount = len($x)\ntop_two = $x[:2]\nprint(first)\nprint(last)\nprint(count)\nprint(top_two)"))

    a.comp("modify", "Change a list: add, remove and check membership", prereqs=["s7.index"],
        recap="`items.append(x)` adds to the end. `items.remove(x)` deletes the first matching item. `items[0] = x` replaces an item. `x in items` is True when the list contains x.",
        recap_code='suppressed = ["a@example.com", "b@example.com"]\nsuppressed.append("c@example.com")\nsuppressed.remove("a@example.com")\nprint(suppressed)\nprint("b@example.com" in suppressed)',
        pages=[
            ("concept", "Lists can change", """
A list is not fixed. Methods are actions that belong to the list, written with a dot:

- `segments.append("VIP")` add to the end
- `segments.remove("Test")` delete that item
- `segments[0] = "New"` replace by position
- `"VIP" in segments` is it there? True or False

`remove` raises a `ValueError` if the item is missing, so check with `in` first when unsure.""",
             'segments = ["Leads", "Members", "Test"]\nsegments.append("VIP")\nsegments.remove("Test")\nsegments[0] = "New leads"\nprint(segments)\nprint("VIP" in segments)'),
            ("example", "Worked example: a suppression list", """
Check before you act. The `if` uses `in` so the same address is never added twice and `remove` is never called on something that is not there.""",
             'suppressed = ["ana@example.com", "raj@example.com"]\nnew_address = "lee@example.com"\nif new_address not in suppressed:\n    suppressed.append(new_address)\nif "ana@example.com" in suppressed:\n    suppressed.remove("ana@example.com")\nprint(suppressed)\nprint(len(suppressed))'),
        ],
        predicts=['tags = ["new", "vip"]\ntags.append("sale")\ntags[0] = "old"\nprint(tags)\nprint(len(tags))',
                  "q = [1, 2, 3]\nq.remove(2)\nq.append(9)\nprint(q)\nprint(2 in q)"],
        fam=dict(
            title="Update $what", data="$x = $xv\n$add = $addv\n$rem = $remv",
            prompt="Update the list `$x` in place:\n\n1. Add `$add` to the end, but only if it is not already in the list.\n2. Remove `$rem`, but only if it is in the list.\n3. Print the list, then its length.",
            solution="if $add not in $x:\n    $x.append($add)\nif $rem in $x:\n    $x.remove($rem)\nprint($x)\nprint(len($x))",
            guided="if $add not in $x:\n    $x.____($add)\nif $rem ____ $x:\n    $x.remove($rem)\nprint($x)\nprint(len($x))",
            check="both", vars=["$x"],
            hints=["Each step is an `if` that checks membership, followed by one list method.",
                   "`value not in my_list` is True when the value is absent. `.append(...)` adds, `.remove(...)` deletes.",
                   "Shape:\n\n```\nif $add not in $x:\n    $x.append(...)\nif $rem in $x:\n    $x. ...\n```"],
            explain="Checking with `in` first makes both steps safe: nothing is added twice and `remove` is never called for a missing item, which would raise a ValueError.",
            variants=[
                dict(what="the suppression list", x="suppressed", xv='["ana@example.com", "raj@example.com"]', add="new_address", addv='"lee@example.com"', rem="resubscribed", remv='"ana@example.com"',
                     alt=[dict(xv='["lee@example.com"]', addv='"lee@example.com"', remv='"zoe@example.com"'), dict(xv="[]", addv='"a@example.com"', remv='"a@example.com"')]),
                dict(what="the active segments", x="segments", xv='["Leads", "Members", "Test"]', add="new_segment", addv='"VIP"', rem="retired", remv='"Test"',
                     alt=[dict(xv='["VIP"]', addv='"VIP"', remv='"Gone"'), dict(xv='["A", "B"]', addv='"C"', remv='"A"')]),
                dict(what="the product tags", x="tags", xv='["sale", "new", "clearance"]', add="tag_to_add", addv='"featured"', rem="tag_to_drop", remv='"clearance"',
                     alt=[dict(xv='["featured"]', addv='"featured"', remv='"none"'), dict(xv="[]", addv='"x"', remv='"y"')]),
                dict(what="the approved senders", x="senders", xv='["news", "offers"]', add="new_sender", addv='"events"', rem="blocked_sender", remv='"offers"',
                     alt=[dict(xv='["events", "offers"]', addv='"events"', remv='"offers"'), dict(xv='["a"]', addv='"b"', remv='"c"')]),
            ]))

    a.comp("build", "Build a new list with a loop", prereqs=["s6.filter", "s7.modify"],
        recap="To make a new list from an old one: create an empty list `[]` before the loop, and `append` to it inside the loop. Add an `if` to keep only some items (filter), or append a calculated value (transform).",
        recap_code="rates = [18, 25, 31, 12]\ngood = []\nfor rate in rates:\n    if rate >= 20:\n        good.append(rate)\nprint(good)",
        pages=[
            ("concept", "Filter and transform", """
Two patterns produce a new list from an existing one. Both start with an empty list and `append` inside a loop.

- **Filter:** append only when an `if` is True. SQL: `WHERE`.
- **Transform:** append a value calculated from each item. SQL: a calculated column.

The original list is left untouched.""",
             "open_rates = [18, 25, 31, 12, 22]\ngood = []\nfor rate in open_rates:\n    if rate >= 20:\n        good.append(rate)\nprint(good)\nprint(open_rates)"),
            ("example", "Worked example: transform", """
Each pass appends one calculated value, so the new list has the same length as the old one.""",
             "prices = [40, 55, 25]\ndiscounted = []\nfor price in prices:\n    discounted.append(price * 0.9)\nprint(discounted)"),
        ],
        predicts=["nums = [1, 2, 3, 4]\nout = []\nfor n in nums:\n    if n % 2 == 0:\n        out.append(n * 10)\nprint(out)",
                  'words = ["a", "bb", "ccc"]\nsizes = []\nfor w in words:\n    sizes.append(len(w))\nprint(sizes)\nprint(len(sizes))'],
        fam=dict(
            title="$what", data="$x = $xv\n$t = $tv", prompt="$task\n\nPrint the new list. Leave `$x` unchanged.", solution="$sol",
            guided="strong = []\nfor value in open_rates:\n    if value ____ target:\n        strong.____(value)\nprint(strong)",
            check="both", vars=["$res", "$x"],
            hints=["Start with an empty list before the loop. Add to it inside the loop.",
                   "`new_list.append(something)` adds one item. For a filter, put the append inside an `if`. For a transform, append the calculated value.",
                   "$h3"],
            explain="The empty list is created once, before the loop. Each pass decides what, if anything, to append, so the result grows one item at a time and the original list is never modified.",
            variants=[
                dict(what="Keep the strong days", x="open_rates", xv="[18, 25, 31, 12, 22]", t="target", tv=20, res="strong",
                     alt=[dict(xv="[1, 2, 3]", tv=10), dict(xv="[20, 20]", tv=20)],
                     task="Create `strong`: a list of the values in `open_rates` that are at least `target`.",
                     sol="strong = []\nfor value in open_rates:\n    if value >= target:\n        strong.append(value)\nprint(strong)",
                     h3="Create `strong = []`, loop over `open_rates`, and append the value when it is `>= target`."),
                dict(what="Apply a discount", x="prices", xv="[40, 55, 25, 80]", t="percent_off", tv=25, res="sale_prices",
                     alt=[dict(xv="[100]", tv=0), dict(xv="[10, 20]", tv=50)],
                     task="Create `sale_prices`: each price in `prices` reduced by `percent_off` percent.",
                     sol="sale_prices = []\nfor price in prices:\n    sale_prices.append(price * (100 - percent_off) / 100)\nprint(sale_prices)",
                     alts=["sale_prices = [p * (100 - percent_off) / 100 for p in prices]\nprint(sale_prices)"],
                     h3="Create `sale_prices = []`. For each price append `price * (100 - percent_off) / 100`."),
                dict(what="Flag large orders", x="order_values", xv="[40, 155, 25, 280, 100]", t="threshold", tv=100, res="large",
                     alt=[dict(xv="[99, 101]", tv=100), dict(xv="[5]", tv=50)],
                     task="Create `large`: the order values above `threshold`, each rounded **down** to the nearest ten with `// 10 * 10`.",
                     sol="large = []\nfor value in order_values:\n    if value > threshold:\n        large.append(value // 10 * 10)\nprint(large)",
                     h3="Create `large = []`. Inside the loop, an `if value > threshold:` guards an append of `value // 10 * 10`."),
                dict(what="Clicks to rates", x="click_counts", xv="[130, 96, 210]", t="sends_each", tv=4000, res="rates",
                     alt=[dict(xv="[0, 50]", tv=100), dict(xv="[1]", tv=3)],
                     task="Create `rates`: for each number in `click_counts`, the click rate as a percentage of `sends_each`, rounded to 2 decimals.",
                     sol="rates = []\nfor clicks in click_counts:\n    rates.append(round(clicks / sends_each * 100, 2))\nprint(rates)",
                     h3="Create `rates = []`. For each count append `round(clicks / sends_each * 100, 2)`."),
            ]))

    # ------------------------------------------------------------------ S8
    a.section("Dictionaries", "Look things up by name instead of by position.")

    a.comp("access", "Look up and update values by key", prereqs=["s7.modify"],
        recap='A dictionary stores pairs: a key and its value, written `{"key": value}`. Read with `d["key"]`, write with `d["key"] = value` (this adds the key if it is new). `d.get("key", default)` reads without failing when the key is missing.',
        recap_code='customer = {"name": "Dana", "plan": "pro"}\ncustomer["seats"] = 12\nprint(customer["plan"])\nprint(customer.get("region", "unknown"))',
        pages=[
            ("concept", "Values with names", """
A list finds items by position. A **dictionary** finds them by **key**, usually a piece of text. One dictionary is like one row of a table: the column names are the keys.

- `customer["plan"]` read
- `customer["plan"] = "pro"` change, or add if new
- `customer.get("region", "unknown")` read with a fallback
- `"plan" in customer` does the key exist?

Reading a missing key with square brackets raises a `KeyError`.""",
             'customer = {"name": "Dana Ortiz", "plan": "basic", "spend": 480}\nprint(customer["name"])\ncustomer["plan"] = "pro"\ncustomer["seats"] = 12\nprint(customer)\nprint(customer.get("region", "unknown"))'),
            ("example", "Worked example: update from a calculation", """
Read a value, calculate with it, and write the result back under the same key or a new one.""",
             'campaign = {"name": "Spring sale", "sends": 4200, "clicks": 130}\ncampaign["sends"] += 300\ncampaign["click_rate"] = round(campaign["clicks"] / campaign["sends"] * 100, 2)\nprint(campaign["sends"])\nprint(campaign["click_rate"])'),
        ],
        predicts=['d = {"a": 1, "b": 2}\nd["a"] = 10\nd["c"] = d["a"] + d["b"]\nprint(d["c"])\nprint(len(d))',
                  'stock = {"pens": 5}\nprint(stock.get("pens", 0))\nprint(stock.get("ink", 0))\nprint("ink" in stock)'],
        fam=dict(
            title="Update $what", data="$x = $xv\n$amt = $amtv", prompt="$task", solution="$sol",
            guided='customer["spend"] += ____\nif customer[____] >= 500:\n    customer["plan"] = "pro"\ncustomer[____] = 1\nprint(customer["name"], customer["plan"])',
            check="both", vars=["$x"],
            hints=['Every step reads or writes one key with square brackets: `record["key"]`.',
                   '`record["key"] += value` updates an existing key. Assigning to a key that does not exist yet creates it.',
                   "$h3"],
            explain="Square brackets with a key work on both sides of `=`: on the right they read the value, on the left they store one. Assigning to a new key adds it to the dictionary.",
            variants=[
                dict(what="a customer record", x="customer", xv='{"name": "Dana Ortiz", "plan": "basic", "spend": 480}', amt="order_value", amtv=120,
                     alt=[dict(xv='{"name": "Lee Park", "plan": "basic", "spend": 100}', amtv=50), dict(xv='{"name": "Ana Silva", "plan": "basic", "spend": 400}', amtv=100)],
                     task='A new order arrived.\n\n1. Add `order_value` to the customer\'s `"spend"`.\n2. If the new spend is at least 500, set `"plan"` to `"pro"`.\n3. Add a new key `"orders"` with the value `1`.\n4. Print the customer\'s name and plan in one `print`, separated by a comma.',
                     sol='customer["spend"] += order_value\nif customer["spend"] >= 500:\n    customer["plan"] = "pro"\ncustomer["orders"] = 1\nprint(customer["name"], customer["plan"])',
                     h3='Line 1: `customer["spend"] += order_value`. Then an `if` on `customer["spend"]`, then `customer["orders"] = 1`, then the print.'),
                dict(what="a campaign record", x="campaign", xv='{"name": "Spring sale", "sends": 4200, "clicks": 130}', amt="extra_sends", amtv=300,
                     alt=[dict(xv='{"name": "Tiny", "sends": 100, "clicks": 50}', amtv=0), dict(xv='{"name": "Edge", "sends": 900, "clicks": 30}', amtv=100)],
                     task='A second batch went out.\n\n1. Add `extra_sends` to the campaign\'s `"sends"`.\n2. Add a key `"click_rate"`: clicks as a percentage of the new sends, rounded to 2 decimals.\n3. If the click rate is below 3, add a key `"flag"` with the value `"review"`.\n4. Print the campaign\'s name and click rate in one `print`, separated by a comma.',
                     sol='campaign["sends"] += extra_sends\ncampaign["click_rate"] = round(campaign["clicks"] / campaign["sends"] * 100, 2)\nif campaign["click_rate"] < 3:\n    campaign["flag"] = "review"\nprint(campaign["name"], campaign["click_rate"])',
                     h3='Line 1: `campaign["sends"] += extra_sends`. Line 2 stores `round(campaign["clicks"] / campaign["sends"] * 100, 2)` under `"click_rate"`. Then the `if`, then the print.'),
                dict(what="a stock record", x="item", xv='{"sku": "MUG-01", "stock": 14, "status": "ok"}', amt="sold", amtv=9,
                     alt=[dict(xv='{"sku": "PEN-02", "stock": 50, "status": "ok"}', amtv=40), dict(xv='{"sku": "CAP-03", "stock": 50, "status": "ok"}', amtv=41)],
                     task='Some units were sold.\n\n1. Subtract `sold` from the item\'s `"stock"`.\n2. If the stock is now below 10, set `"status"` to `"reorder"`.\n3. Add a key `"last_sale"` holding the value of `sold`.\n4. Print the item\'s sku and status in one `print`, separated by a comma.',
                     sol='item["stock"] -= sold\nif item["stock"] < 10:\n    item["status"] = "reorder"\nitem["last_sale"] = sold\nprint(item["sku"], item["status"])',
                     h3='Line 1: `item["stock"] -= sold`. Then an `if` on `item["stock"]`, then `item["last_sale"] = sold`, then the print.'),
                dict(what="a subscription record", x="account", xv='{"company": "Northwind", "seats": 8, "tier": "team"}', amt="added_seats", amtv=5,
                     alt=[dict(xv='{"company": "Acme", "seats": 5, "tier": "team"}', amtv=5), dict(xv='{"company": "Zed", "seats": 1, "tier": "team"}', amtv=0)],
                     task='The account bought more seats.\n\n1. Add `added_seats` to the account\'s `"seats"`.\n2. If the account now has more than 10 seats, set `"tier"` to `"business"`.\n3. Add a key `"monthly_cost"`: seats multiplied by 12.\n4. Print the company and tier in one `print`, separated by a comma.',
                     sol='account["seats"] += added_seats\nif account["seats"] > 10:\n    account["tier"] = "business"\naccount["monthly_cost"] = account["seats"] * 12\nprint(account["company"], account["tier"])',
                     h3='Line 1: `account["seats"] += added_seats`. Then an `if` on `account["seats"]`, then store `account["seats"] * 12` under `"monthly_cost"`, then the print.'),
            ]))

    a.comp("count", "Count and total by group with a dictionary", prereqs=["s8.access", "s6.accumulate"],
        recap="To count by group: start with an empty dictionary. For each item, use `counts[key] = counts.get(key, 0) + 1`. `get(key, 0)` returns 0 the first time a key is seen, so the same line handles new and existing groups. This is `GROUP BY` with `COUNT`.",
        recap_code='channels = ["email", "search", "email"]\ncounts = {}\nfor channel in channels:\n    counts[channel] = counts.get(channel, 0) + 1\nprint(counts)',
        pages=[
            ("concept", "GROUP BY, by hand", """
You know `SELECT channel, COUNT(*) ... GROUP BY channel`. In Python the result is a dictionary: one key per group.

The **group-count pattern**:

- before the loop: `counts = {}`
- inside: `counts[key] = counts.get(key, 0) + 1`

`get(key, 0)` gives 0 for a group not seen yet, so the first order from a channel makes the count 1. Step through and watch the dictionary grow.""",
             'order_channels = ["email", "search", "email", "social", "email"]\ncounts = {}\nfor channel in order_channels:\n    counts[channel] = counts.get(channel, 0) + 1\nprint(counts)\nprint(counts["email"])'),
            ("example", "Worked example: totals by group", """
For `SUM ... GROUP BY`, add the amount instead of 1. Each order here is a small list: the region, then the amount.""",
             'orders = [["north", 120], ["south", 80], ["north", 45]]\ntotals = {}\nfor order in orders:\n    region = order[0]\n    amount = order[1]\n    totals[region] = totals.get(region, 0) + amount\nprint(totals)'),
        ],
        predicts=['letters = ["a", "b", "a", "a"]\nc = {}\nfor x in letters:\n    c[x] = c.get(x, 0) + 1\nprint(c["a"])\nprint(len(c))',
                  'sales = [["x", 5], ["y", 2], ["x", 1]]\nt = {}\nfor s in sales:\n    t[s[0]] = t.get(s[0], 0) + s[1]\nprint(t["x"])\nprint(t.get("z", 0))'],
        fam=dict(
            title="$what", data="$x = $xv", prompt="$task", solution="$sol",
            guided="counts = {}\nfor channel in order_channels:\n    counts[channel] = counts.get(____, 0) + ____\nprint(counts)",
            check="vars", vars=["$res"],
            hints=["Start with an empty dictionary `{}` before the loop. Each pass updates one key.",
                   "`d.get(key, 0)` returns the current value for a key, or 0 if the key is new. Add to that and store it back under the same key.",
                   "$h3"],
            explain="One line does all the grouping: it looks up the running value for the key (0 if new), adds to it and stores it back. The dictionary ends up with one entry per group, like a GROUP BY result.",
            variants=[
                dict(what="Orders per channel", x="order_channels", xv='["email", "search", "email", "social", "email", "search"]', res="counts",
                     alt=[dict(xv='["a"]'), dict(xv="[]"), dict(xv='["x", "y", "x", "x"]')],
                     task="Create a dictionary `counts` with one key per channel and the number of times it appears in `order_channels`.\n\nPrint `counts`.",
                     sol="counts = {}\nfor channel in order_channels:\n    counts[channel] = counts.get(channel, 0) + 1\nprint(counts)",
                     alts=["counts = {}\nfor channel in order_channels:\n    if channel in counts:\n        counts[channel] += 1\n    else:\n        counts[channel] = 1\nprint(counts)"],
                     h3="Inside the loop: `counts[channel] = counts.get(channel, 0) + 1`."),
                dict(what="Revenue per region", x="orders", xv='[["north", 120], ["south", 80], ["north", 45], ["west", 200]]', res="totals",
                     alt=[dict(xv='[["a", 1]]'), dict(xv='[["a", 1], ["a", 2], ["b", 5]]'), dict(xv="[]")],
                     task="Each order is a list: region first, amount second. Create a dictionary `totals` with one key per region and the sum of its amounts.\n\nPrint `totals`.",
                     sol="totals = {}\nfor order in orders:\n    totals[order[0]] = totals.get(order[0], 0) + order[1]\nprint(totals)",
                     h3="Inside the loop the key is `order[0]` and the amount is `order[1]`: `totals[order[0]] = totals.get(order[0], 0) + order[1]`."),
                dict(what="Sign-ups per plan", x="signup_plans", xv='["basic", "pro", "basic", "basic", "team", "pro"]', res="per_plan",
                     alt=[dict(xv='["pro", "pro"]'), dict(xv="[]"), dict(xv='["a", "b", "c"]')],
                     task="Create a dictionary `per_plan` with one key per plan and the number of sign-ups for it.\n\nPrint `per_plan`.",
                     sol="per_plan = {}\nfor plan in signup_plans:\n    per_plan[plan] = per_plan.get(plan, 0) + 1\nprint(per_plan)",
                     h3="Inside the loop: `per_plan[plan] = per_plan.get(plan, 0) + 1`."),
                dict(what="Clicks per campaign", x="click_log", xv='[["spring", 40], ["welcome", 15], ["spring", 22], ["welcome", 5], ["spring", 8]]', res="clicks_by_campaign",
                     alt=[dict(xv='[["a", 0]]'), dict(xv="[]"), dict(xv='[["a", 3], ["b", 3], ["a", 4]]')],
                     task="Each entry is a list: campaign first, clicks second. Create a dictionary `clicks_by_campaign` holding the total clicks per campaign.\n\nPrint `clicks_by_campaign`.",
                     sol="clicks_by_campaign = {}\nfor entry in click_log:\n    clicks_by_campaign[entry[0]] = clicks_by_campaign.get(entry[0], 0) + entry[1]\nprint(clicks_by_campaign)",
                     h3="The key is `entry[0]`, the amount `entry[1]`: add the amount to `clicks_by_campaign.get(entry[0], 0)` and store it back."),
            ]))

    rows_data = "$x = [\n    $r1,\n    $r2,\n    $r3,\n    $r4,\n]\n$t = $tv"
    a.comp("records", "Work with a table as a list of dictionaries", prereqs=["s8.access", "s7.build"],
        recap='A table is a list of rows, and each row is a dictionary with the same keys. Loop over the list to visit each row; use `row["column"]` to read a field. Filtering rows is the filter pattern with a condition on a field.',
        recap_code='customers = [{"name": "Dana", "spend": 480}, {"name": "Lee", "spend": 1200}]\nfor row in customers:\n    if row["spend"] >= 1000:\n        print(row["name"])',
        pages=[
            ("concept", "Rows and columns", """
Query results, CSV files and API responses all arrive in the same shape: a **list of dictionaries**. Each dictionary is a row; its keys are the column names.

- `for row in customers:` visit each row
- `row["spend"]` read one field
- an `if` on a field is your `WHERE`

Every pattern you know (accumulate, count-if, filter, group) works on rows.""",
             'customers = [\n    {"name": "Dana", "plan": "pro", "spend": 480},\n    {"name": "Lee", "plan": "basic", "spend": 1200},\n    {"name": "Ana", "plan": "pro", "spend": 950},\n]\nfor row in customers:\n    if row["plan"] == "pro":\n        print(row["name"], row["spend"])'),
            ("example", "Worked example: filter rows, total a column", """
Two patterns in one loop: collect the names that match, and total a column for the same rows.""",
             'customers = [\n    {"name": "Dana", "plan": "pro", "spend": 480},\n    {"name": "Lee", "plan": "basic", "spend": 1200},\n    {"name": "Ana", "plan": "pro", "spend": 950},\n]\npro_names = []\npro_spend = 0\nfor row in customers:\n    if row["plan"] == "pro":\n        pro_names.append(row["name"])\n        pro_spend += row["spend"]\nprint(pro_names)\nprint(pro_spend)'),
        ],
        predicts=['rows = [{"n": "a", "v": 3}, {"n": "b", "v": 7}]\ntotal = 0\nfor r in rows:\n    total += r["v"]\nprint(total)\nprint(rows[1]["n"])',
                  'rows = [{"k": "x", "ok": True}, {"k": "y", "ok": False}, {"k": "z", "ok": True}]\nkeep = []\nfor r in rows:\n    if r["ok"]:\n        keep.append(r["k"])\nprint(keep)\nprint(len(rows) - len(keep))'],
        fam=dict(
            title="$what", data=rows_data,
            prompt="From `$x`, create:\n\n- `$n1`: $d1\n- `$n2`: $d2\n\nPrint `$n1`, then `$n2`.",
            solution='$n1 = []\n$n2 = 0\nfor row in $x:\n    if row["$f"] $cmp $t:\n        $n1.append(row["$k"])\n        $n2 += row["$s"]\nprint($n1)\nprint($n2)',
            guided='$n1 = []\n$n2 = 0\nfor row in $x:\n    if row[____] $cmp $t:\n        $n1.append(row[____])\n        $n2 += ____\nprint($n1)\nprint($n2)',
            check="both", vars=["$n1", "$n2"],
            hints=["Set up an empty list and a total of 0 before the loop, then visit each row.",
                   "Inside the loop, an `if` tests one field of the row. When it is True, do both things: append one field to the list and add another to the total.",
                   "Shape:\n\n```\nfor row in $x:\n    if row[...] ... $t:\n        $n1.append(row[...])\n        $n2 += row[...]\n```"],
            explain='Each row is a dictionary, so `row["field"]` reads a column. The `if` selects rows like a WHERE clause, and the two lines under it build the list and the total together.',
            variants=[
                dict(what="High-value customers", x="customers", t="minimum", tv=900, n1="names", n2="total", f="spend", cmp=">=", k="name", s="spend",
                     d1="a list of the names of customers whose spend is at least `minimum`", d2="the combined spend of those same customers",
                     r1='{"name": "Dana", "plan": "pro", "spend": 480}', r2='{"name": "Lee", "plan": "basic", "spend": 1200}', r3='{"name": "Ana", "plan": "pro", "spend": 950}', r4='{"name": "Raj", "plan": "basic", "spend": 150}',
                     alt=[dict(tv=5000), dict(tv=0), dict(tv=1200)]),
                dict(what="Underperforming campaigns", x="campaigns", t="min_clicks", tv=100, n1="weak", n2="weak_sends", f="clicks", cmp="<", k="name", s="sends",
                     d1="a list of the names of campaigns with fewer clicks than `min_clicks`", d2="the combined sends of those same campaigns",
                     r1='{"name": "Spring", "sends": 4200, "clicks": 130}', r2='{"name": "Welcome", "sends": 900, "clicks": 72}', r3='{"name": "Summer", "sends": 5100, "clicks": 96}', r4='{"name": "Autumn", "sends": 3000, "clicks": 60}',
                     alt=[dict(tv=0), dict(tv=1000), dict(tv=72)]),
                dict(what="Low stock", x="products", t="reorder_level", tv=5, n1="to_reorder", n2="units_left", f="stock", cmp="<", k="sku", s="stock",
                     d1="a list of the skus of products whose stock is below `reorder_level`", d2="the combined stock of those same products",
                     r1='{"sku": "MUG-01", "stock": 14, "price": 12}', r2='{"sku": "PEN-02", "stock": 3, "price": 2}', r3='{"sku": "CAP-03", "stock": 0, "price": 18}', r4='{"sku": "BAG-04", "stock": 40, "price": 25}',
                     alt=[dict(tv=0), dict(tv=100), dict(tv=14)]),
                dict(what="Overdue invoices", x="invoices", t="grace_days", tv=30, n1="overdue", n2="owed", f="days_late", cmp=">", k="client", s="amount",
                     d1="a list of the clients whose `days_late` is more than `grace_days`", d2="the combined amount of those same invoices",
                     r1='{"client": "Acme", "days_late": 45, "amount": 900}', r2='{"client": "Zed", "days_late": 0, "amount": 300}', r3='{"client": "Orbit", "days_late": 12, "amount": 1500}', r4='{"client": "Kite", "days_late": 31, "amount": 250}',
                     alt=[dict(tv=0), dict(tv=45), dict(tv=11)]),
            ]))

    # ------------------------------------------------------------------ S9
    a.section("Functions", "Package a calculation so it can be reused and tested.")

    a.comp("define", "Write a function with parameters and a return value", prereqs=["s4.arith"],
        recap="`def name(parameters):` starts a function; its indented body runs only when the function is called. `return` sends a value back to the caller. Parameters are names for the inputs; they get their values from the call.",
        recap_code="def click_rate(clicks, sends):\n    return round(clicks / sends * 100, 2)\n\nprint(click_rate(130, 4000))",
        pages=[
            ("concept", "Name a calculation once", """
A function is a named block of code with inputs and an output.

- `def click_rate(clicks, sends):` defines it; nothing runs yet
- `return ...` hands the result back
- `click_rate(130, 4000)` calls it; 130 and 4000 become `clicks` and `sends`

From here on, exercises are tested by calling your function with several different inputs. Step through and watch Python jump into the function and back.""",
             "def click_rate(clicks, sends):\n    return round(clicks / sends * 100, 2)\n\nprint(click_rate(130, 4000))\nprint(click_rate(96, 1200))"),
            ("example", "Worked example: return is not print", """
`return` gives the value back so the caller can keep using it. `print` only shows it. This function returns, and the caller decides what to do with the result.""",
             "def discounted(price, percent_off):\n    return price * (100 - percent_off) / 100\n\nsale_price = discounted(80, 25)\nprint(sale_price)\nprint(sale_price + discounted(40, 50))"),
        ],
        predicts=["def double(n):\n    return n * 2\n\nx = double(4)\nprint(x)\nprint(double(x) + 1)",
                  'def area(w, h):\n    return w * h\n\ndef show(v):\n    print("value", v)\n\nshow(area(2, 5))\nprint(area(3, 3) - 1)'],
        fam=dict(
            title="Function: $fn",
            prompt="Write a function `$fn($params)` that returns $desc.\n\nUse `return`, not `print`. The tests call your function with several different inputs.",
            solution="def $fn($params):\n    return $expr",
            guided="def $fn($params):\n    return ____",
            stub="def $fn($params):\n    ",
            alts=["def $fn($params):\n    result = $expr\n    return result"],
            hints=["The function needs a `def` line with the parameter names and an indented `return` line.",
                   "Inside the function, calculate using the parameter names only. The values arrive when the function is called.",
                   "Shape:\n\n```\ndef $fn($params):\n    return ...\n```\n\nReplace `...` with the calculation described in the task."],
            explain="The parameters stand for whatever values the caller passes in. `return $expr` works the result out and hands it back, so the function can be reused with any inputs.",
            variants=[
                dict(fn="click_rate", params="clicks, sends", desc="clicks as a percentage of sends, rounded to 2 decimal places", expr="round(clicks / sends * 100, 2)",
                     calls=["click_rate(130, 4000)", "click_rate(1, 3)", "click_rate(0, 50)"]),
                dict(fn="discounted", params="price, percent_off", desc="the price after taking `percent_off` percent off", expr="price * (100 - percent_off) / 100",
                     calls=["discounted(80, 25)", "discounted(40, 0)", "discounted(200, 100)"]),
                dict(fn="cost_per_lead", params="spend, leads", desc="the spend divided by the number of leads, rounded to 2 decimal places", expr="round(spend / leads, 2)",
                     calls=["cost_per_lead(500, 40)", "cost_per_lead(1000, 3)", "cost_per_lead(0, 10)"]),
                dict(fn="projected_list", params="current, monthly_gain, months", desc="the list size after `months` months if it grows by `monthly_gain` each month", expr="current + monthly_gain * months",
                     calls=["projected_list(2000, 150, 3)", "projected_list(0, 10, 0)", "projected_list(500, 0, 12)"]),
            ]),
        debug=dict(variant=2, buggy="def $fn($params):\n    print($expr)"))

    a.comp("branch", "Write functions that decide", prereqs=["s9.define", "s5.elif"],
        recap="A function can contain `if` / `elif` / `else`, and each branch can `return` its own value. `return` ends the function immediately, so nothing after it runs.",
        recap_code='def tier(spend):\n    if spend >= 1000:\n        return "Gold"\n    elif spend >= 500:\n        return "Silver"\n    return "Bronze"\n\nprint(tier(650))',
        pages=[
            ("concept", "Return from a branch", """
Any code can go inside a function, including decisions. Each branch can return a different value.

`return` stops the function on the spot. That makes a common shape possible: handle the special cases first and return early, then deal with the normal case.

Step through and watch which `return` is reached for each call.""",
             'def tier(spend):\n    if spend >= 1000:\n        return "Gold"\n    elif spend >= 500:\n        return "Silver"\n    return "Bronze"\n\nprint(tier(1500))\nprint(tier(650))\nprint(tier(20))'),
            ("example", "Worked example: guard against bad input", """
Dividing by zero crashes a program. A guard at the top returns a safe value before the division is attempted.""",
             "def safe_rate(part, whole):\n    if whole == 0:\n        return 0.0\n    return round(part / whole * 100, 2)\n\nprint(safe_rate(130, 4000))\nprint(safe_rate(5, 0))"),
        ],
        predicts=['def label(n):\n    if n < 0:\n        return "neg"\n    if n == 0:\n        return "zero"\n    return "pos"\n\nprint(label(5))\nprint(label(0))\nprint(label(-2))',
                  'def check(x):\n    if x > 10:\n        return "big"\n    print("checked", x)\n    return "small"\n\nprint(check(20))\nprint(check(3))'],
        fam=dict(
            title="Function: $fn",
            prompt="Write a function `$fn($params)` that returns:\n\n$rules\n\nThe tests call it with values on both sides of every boundary.",
            solution="$sol",
            guided='def lifecycle_stage(days_since_purchase):\n    if days_since_purchase <= 30:\n        return "Active"\n    elif ____:\n        return "Lapsing"\n    return ____',
            stub="def $fn($params):\n    ",
            hints=["Write the `def` line, then one `if` per rule, each with its own `return`.",
                   "Check the rules in an order where the first match is the right answer. A final `return` without an `if` covers everything left.",
                   "Shape:\n\n```\ndef $fn($params):\n    if ...:\n        return ...\n    ...\n    return ...\n```\n\nTest the boundary values in your head: which branch should each one reach?"],
            explain="Each rule becomes a branch that returns straight away. Because `return` ends the function, later lines only run for inputs that did not match an earlier rule.",
            variants=[
                dict(fn="lifecycle_stage", params="days_since_purchase", rules='- `"Active"` for 30 days or fewer\n- `"Lapsing"` for 31 to 90 days\n- `"Lost"` for more than 90 days',
                     sol='def lifecycle_stage(days_since_purchase):\n    if days_since_purchase <= 30:\n        return "Active"\n    elif days_since_purchase <= 90:\n        return "Lapsing"\n    return "Lost"',
                     calls=["lifecycle_stage(0)", "lifecycle_stage(30)", "lifecycle_stage(31)", "lifecycle_stage(90)", "lifecycle_stage(91)"]),
                dict(fn="safe_rate", params="part, whole", rules="- `0.0` when `whole` is 0\n- otherwise `part` as a percentage of `whole`, rounded to 2 decimals",
                     sol="def safe_rate(part, whole):\n    if whole == 0:\n        return 0.0\n    return round(part / whole * 100, 2)",
                     calls=["safe_rate(130, 4000)", "safe_rate(5, 0)", "safe_rate(0, 10)", "safe_rate(1, 3)"]),
                dict(fn="shipping_fee", params="order_value, is_member", rules="- `0` for members, whatever the order value\n- `0` for orders of 50 or more\n- `5` for every other order",
                     sol="def shipping_fee(order_value, is_member):\n    if is_member or order_value >= 50:\n        return 0\n    return 5",
                     calls=["shipping_fee(20, True)", "shipping_fee(50, False)", "shipping_fee(49.99, False)", "shipping_fee(500, True)"]),
                dict(fn="lead_grade", params="score, has_budget", rules='- `"A"` when the score is at least 80 and the lead has budget\n- `"B"` when the score is at least 50\n- `"C"` otherwise',
                     sol='def lead_grade(score, has_budget):\n    if score >= 80 and has_budget:\n        return "A"\n    if score >= 50:\n        return "B"\n    return "C"',
                     calls=["lead_grade(90, True)", "lead_grade(90, False)", "lead_grade(50, False)", "lead_grade(49, True)", "lead_grade(80, True)"]),
            ]))

    a.comp("collections", "Write functions that process lists and dictionaries", prereqs=["s9.define", "s8.records", "s8.count"],
        recap="A function can take a list or dictionary as a parameter and loop over it. Build the result inside the function with the patterns you know (accumulate, filter, group) and `return` it after the loop.",
        recap_code='def total_spend(rows):\n    total = 0\n    for row in rows:\n        total += row["spend"]\n    return total\n\nprint(total_spend([{"spend": 10}, {"spend": 5}]))',
        pages=[
            ("concept", "Patterns inside functions", """
Wrap a loop pattern in a function and it works on any table you pass in.

- the list arrives as a parameter
- the result variable is created **inside** the function
- `return` goes **after** the loop, lined up with `for`

A `return` indented inside the loop would end the function on the first pass. That is the most common bug with this shape.""",
             'def names_on_plan(rows, plan):\n    names = []\n    for row in rows:\n        if row["plan"] == plan:\n            names.append(row["name"])\n    return names\n\ncustomers = [\n    {"name": "Dana", "plan": "pro"},\n    {"name": "Lee", "plan": "basic"},\n    {"name": "Ana", "plan": "pro"},\n]\nprint(names_on_plan(customers, "pro"))\nprint(names_on_plan(customers, "team"))'),
            ("example", "Worked example: functions calling functions", """
Small functions combine. `average_spend` reuses `total_spend` instead of repeating its loop, and guards against an empty table.""",
             'def total_spend(rows):\n    total = 0\n    for row in rows:\n        total += row["spend"]\n    return total\n\ndef average_spend(rows):\n    if len(rows) == 0:\n        return 0\n    return total_spend(rows) / len(rows)\n\ndata = [{"spend": 480}, {"spend": 1200}, {"spend": 120}]\nprint(total_spend(data))\nprint(average_spend(data))\nprint(average_spend([]))'),
        ],
        predicts=["def count_big(nums, limit):\n    n = 0\n    for x in nums:\n        if x > limit:\n            n += 1\n    return n\n\nprint(count_big([5, 12, 8, 20], 7))\nprint(count_big([], 7))",
                  "def first_big(nums):\n    for x in nums:\n        if x > 10:\n            return x\n    return None\n\nprint(first_big([3, 15, 40]))\nprint(first_big([1, 2]))"],
        fam=dict(
            title="Function: $fn",
            prompt="Write a function `$fn($params)`.\n\n$desc\n\nExample: `$ex` returns `$exout`.",
            solution="$sol",
            guided='def high_value(customers, minimum):\n    names = []\n    for row in customers:\n        if row["spend"] >= ____:\n            names.append(____)\n    return names',
            stub="def $fn($params):\n    ",
            hints=["Decide which pattern this is: filter, accumulate, group or running maximum. Create its result variable at the top of the function.",
                   'Loop over the list parameter. Each item is a dictionary, so read fields with `row["field"]`. Put `return` after the loop, not inside it.',
                   "$h3"],
            explain="The loop pattern is unchanged; the function simply wraps it. The result is built in a local variable and returned once, after the loop has seen every row.",
            variants=[
                dict(fn="high_value", params="customers, minimum",
                     desc='`customers` is a list of dictionaries with the keys `"name"` and `"spend"`. Return a list of the names of customers whose spend is at least `minimum`, in their original order.',
                     ex='high_value([{"name": "Lee", "spend": 1200}], 900)', exout='["Lee"]',
                     sol='def high_value(customers, minimum):\n    names = []\n    for row in customers:\n        if row["spend"] >= minimum:\n            names.append(row["name"])\n    return names',
                     alts=['def high_value(customers, minimum):\n    return [c["name"] for c in customers if c["spend"] >= minimum]'],
                     calls=['high_value([{"name": "Dana", "spend": 480}, {"name": "Lee", "spend": 1200}, {"name": "Ana", "spend": 950}], 900)', 'high_value([{"name": "Dana", "spend": 480}], 900)', "high_value([], 10)", 'high_value([{"name": "Raj", "spend": 900}], 900)'],
                     h3='Filter pattern: `names = []`, then append `row["name"]` when `row["spend"] >= minimum`, then `return names` lined up with `for`.'),
                dict(fn="count_by", params="rows, key",
                     desc="`rows` is a list of dictionaries. Return a dictionary that counts how many rows have each value of the field named by `key`.",
                     ex='count_by([{"plan": "pro"}, {"plan": "pro"}], "plan")', exout='{"pro": 2}',
                     sol="def count_by(rows, key):\n    counts = {}\n    for row in rows:\n        counts[row[key]] = counts.get(row[key], 0) + 1\n    return counts",
                     calls=['count_by([{"plan": "pro"}, {"plan": "basic"}, {"plan": "pro"}], "plan")', 'count_by([], "plan")', 'count_by([{"region": "north", "plan": "pro"}, {"region": "south", "plan": "pro"}], "region")'],
                     h3="Group-count pattern: `counts = {}`, and inside the loop `counts[row[key]] = counts.get(row[key], 0) + 1`. Note that `key` is a variable, so no quotes around it."),
                dict(fn="total_for", params="orders, region",
                     desc='`orders` is a list of dictionaries with the keys `"region"` and `"amount"`. Return the sum of the amounts for the given region. Return `0` when there are none.',
                     ex='total_for([{"region": "north", "amount": 120}], "north")', exout="120",
                     sol='def total_for(orders, region):\n    total = 0\n    for order in orders:\n        if order["region"] == region:\n            total += order["amount"]\n    return total',
                     calls=['total_for([{"region": "north", "amount": 120}, {"region": "south", "amount": 80}, {"region": "north", "amount": 45}], "north")', 'total_for([{"region": "south", "amount": 80}], "north")', 'total_for([], "west")'],
                     h3='Accumulate with a condition: `total = 0`, add `order["amount"]` only when `order["region"] == region`, then `return total`.'),
                dict(fn="best_campaign", params="campaigns",
                     desc='`campaigns` is a list of dictionaries with the keys `"name"` and `"clicks"`. Return the name of the campaign with the most clicks. Return `None` for an empty list.',
                     ex='best_campaign([{"name": "Spring", "clicks": 130}])', exout='"Spring"',
                     sol='def best_campaign(campaigns):\n    if len(campaigns) == 0:\n        return None\n    best = campaigns[0]\n    for row in campaigns:\n        if row["clicks"] > best["clicks"]:\n            best = row\n    return best["name"]',
                     calls=['best_campaign([{"name": "Spring", "clicks": 130}, {"name": "Welcome", "clicks": 72}, {"name": "Summer", "clicks": 196}])', "best_campaign([])", 'best_campaign([{"name": "Solo", "clicks": 0}])'],
                     h3='Running-maximum pattern on rows: return `None` first if the list is empty; otherwise start with `best = campaigns[0]`, replace it when a row has more clicks, and return `best["name"]`.'),
            ]))

    # ----------------------------------------------------------------- S10
    a.section("Debugging", "Find and fix problems methodically instead of guessing.")

    dbg = dict(role="debug", solution="$fix", guided="$bug", stub="$bug", explain="$e")
    a.comp("crash", "Read a traceback and fix a crash", prereqs=["s9.collections"],
        recap="A crash message has three useful parts: the error type, the message, and the line number. Go to that line and ask which value is not what the code expects. `TypeError` usually means the wrong type of value, `KeyError` a missing dictionary key, `IndexError` a position past the end, `ZeroDivisionError` a zero divisor.",
        recap_code='row = {"name": "Dana", "spend": "480"}\nspend = int(row["spend"])\nprint(spend + 20)',
        pages=[
            ("error-demo", "A method, not a guess", """
When a program crashes, do the same four things every time:

- Read the **last line** of the message: the type and what it says.
- Go to the **line number**.
- Ask which value on this line is not what the code assumes. Use **Step** to look at the variables just before it fails.
- Change one thing and run again.

Run this program. It stops with a `TypeError`. Step to the failing line and read the Type column for `spend`. Then fix it.""",
             'row = {"name": "Dana", "spend": "480"}\nbonus = 20\nspend = row["spend"]\nprint(spend + bonus)'),
            ("example", "Worked example: three common crashes, fixed", """
Each fix below matches one error type: convert text before arithmetic (`TypeError`), use `.get` for a key that may be missing (`KeyError`), and check the length before using position 0 (`IndexError`).""",
             'row = {"name": "Dana", "spend": "480"}\nprint(int(row["spend"]) + 20)\nprint(row.get("region", "unknown"))\norders = []\nif len(orders) > 0:\n    print(orders[0])\nelse:\n    print("no orders")'),
        ],
        predicts=["values = [4, 8]\ntotal = 0\nfor v in values:\n    total += v\naverage = total / len(values)\nprint(average)\nprint(total)",
                  'row = {"clicks": "12"}\nclicks = int(row["clicks"])\nprint(clicks * 2)\nprint(row["clicks"] * 2)'],
        fam=dict(dbg,
            title="Fix the crash: $fn",
            prompt="The function `$fn` should $desc.\n\nIt crashes for at least one of the test inputs. Find the cause and fix it without changing what the function is meant to do.",
            hints=["Run the tests and read which input crashes and what the error type is.",
                   "Go to the line in the message. Which value is different from what that line assumes: its type, a missing key, or an empty list?",
                   "$h3"],
            variants=[
                dict(fn="average_order", desc="return the average of a list of order values, or `0` for an empty list",
                     bug="def average_order(values):\n    total = 0\n    for value in values:\n        total += value\n    return total / len(values)",
                     fix="def average_order(values):\n    if len(values) == 0:\n        return 0\n    total = 0\n    for value in values:\n        total += value\n    return total / len(values)",
                     calls=["average_order([40, 60])", "average_order([])", "average_order([5])"],
                     h3="`len(values)` is 0 for an empty list, so the division fails. Return 0 before the loop when the list is empty.",
                     e="The guard handles the one input the original code did not consider. Everything else is unchanged."),
                dict(fn="total_spend", desc="return the combined spend of all rows; the spend values arrive as text",
                     bug='def total_spend(rows):\n    total = 0\n    for row in rows:\n        total += row["spend"]\n    return total',
                     fix='def total_spend(rows):\n    total = 0\n    for row in rows:\n        total += int(row["spend"])\n    return total',
                     calls=['total_spend([{"spend": "480"}, {"spend": "20"}])', "total_spend([])", 'total_spend([{"spend": "7"}])'],
                     h3='Each `row["spend"]` is text. Convert it with `int(...)` before adding.',
                     e="A number cannot be added to text. Converting each value as it is read keeps the accumulate pattern intact."),
                dict(fn="region_of", desc='return a customer\'s region, or `"unknown"` when the row has no `"region"` key',
                     bug='def region_of(row):\n    return row["region"]',
                     fix='def region_of(row):\n    return row.get("region", "unknown")',
                     calls=['region_of({"name": "Dana", "region": "north"})', 'region_of({"name": "Lee"})'],
                     h3='Square brackets fail on a missing key. `row.get("region", "unknown")` returns the fallback instead.',
                     e="`.get` with a default never raises a KeyError, which makes it the right tool for fields that may be absent."),
                dict(fn="last_three", desc="return the sum of the last three daily totals; when there are fewer than three days, the sum of all of them",
                     bug="def last_three(days):\n    return days[-1] + days[-2] + days[-3]",
                     fix="def last_three(days):\n    total = 0\n    for value in days[-3:]:\n        total += value\n    return total",
                     calls=["last_three([5, 10, 20, 30])", "last_three([4, 6])", "last_three([])", "last_three([7])"],
                     h3="Positions -2 and -3 do not exist in a short list. A slice `days[-3:]` never fails; loop over it and add.",
                     e="Indexing a missing position raises an IndexError, but a slice simply returns what is there. Looping over the slice works for any length."),
            ]))

    a.comp("logic", "Find a logic error by tracing values", prereqs=["s10.crash"],
        recap="A logic error does not crash; it gives the wrong answer. Pick a small input where you know the right answer, step through, and compare each variable with what you expect. The first line where they differ is where the bug is.",
        recap_code="values = [3, 4]\ntotal = 0\nfor value in values:\n    total += value\nprint(total)",
        pages=[
            ("concept", "Wrong answer, no error", """
The hardest bugs produce no message. The method:

- Choose a tiny input and work out the correct answer by hand.
- **Step** through the program.
- After each line, ask: is this variable what I expect?
- The first surprise is the bug.

This program should print the total of the list, 60. Step through it, find the first line where `total` is not what it should be, and fix it.""",
             "daily = [10, 20, 30]\nfor amount in daily:\n    total = 0\n    total += amount\nprint(total)"),
            ("example", "Worked example: an off-by-one", """
The goal is the sum of 1 to `n`. With `n = 4` the answer should be 10. A loop over `range(1, n)` stops at 3 and gives 6.

The fix is `range(1, n + 1)`, shown here.""",
             "n = 4\ntotal = 0\nfor number in range(1, n + 1):\n    total += number\nprint(total)"),
        ],
        predicts=["total = 0\nfor n in range(1, 4):\n    total += n\nprint(total)\nfor n in range(4):\n    total += n\nprint(total)",
                  "best = 0\nfor v in [-5, -2, -9]:\n    if v > best:\n        best = v\nprint(best)"],
        fam=dict(dbg,
            title="Fix the logic: $fn",
            prompt="The function `$fn` should $desc.\n\nIt runs without errors but returns wrong answers for some inputs. Step through it with a small input, find the first wrong value, and fix it.",
            hints=["Pick the failing test with the smallest input and work out the right answer by hand.",
                   "Step through with that input. Watch the variables after each line and stop at the first value you did not expect.",
                   "$h3"],
            variants=[
                dict(fn="count_on_target", desc="return how many values in the list are at least `target`",
                     bug="def count_on_target(values, target):\n    count = 0\n    for value in values:\n        if value > target:\n            count += 1\n    return count",
                     fix="def count_on_target(values, target):\n    count = 0\n    for value in values:\n        if value >= target:\n            count += 1\n    return count",
                     calls=["count_on_target([18, 20, 25], 20)", "count_on_target([20], 20)", "count_on_target([], 5)", "count_on_target([1, 2], 5)"],
                     h3="A value equal to the target should count. Check the comparison operator.",
                     e="*At least* includes the boundary, so the test must be `>=`. Boundary values are where comparison bugs show up."),
                dict(fn="total_until", desc="return the sum of the whole numbers from 1 up to and including `n`",
                     bug="def total_until(n):\n    total = 0\n    for number in range(1, n):\n        total += number\n    return total",
                     fix="def total_until(n):\n    total = 0\n    for number in range(1, n + 1):\n        total += number\n    return total",
                     calls=["total_until(4)", "total_until(1)", "total_until(10)"],
                     h3="`range(1, n)` stops before `n`. The last number is never added.",
                     e="`range` excludes its stop value, so reaching `n` needs `n + 1`. This off-by-one is the most common loop bug."),
                dict(fn="lowest", desc="return the smallest value in a non-empty list",
                     bug="def lowest(values):\n    smallest = 0\n    for value in values:\n        if value < smallest:\n            smallest = value\n    return smallest",
                     fix="def lowest(values):\n    smallest = values[0]\n    for value in values:\n        if value < smallest:\n            smallest = value\n    return smallest",
                     calls=["lowest([5, 3, 8])", "lowest([12])", "lowest([-4, 2])"],
                     h3="Starting `smallest` at 0 fails whenever every value is above 0. Start from the first item instead.",
                     e="A running minimum must start from a real value in the data. An arbitrary starting number can beat every item."),
                dict(fn="names_over", desc='return the names of all rows whose `"spend"` is over `limit`',
                     bug='def names_over(rows, limit):\n    names = []\n    for row in rows:\n        if row["spend"] > limit:\n            names.append(row["name"])\n        return names',
                     fix='def names_over(rows, limit):\n    names = []\n    for row in rows:\n        if row["spend"] > limit:\n            names.append(row["name"])\n    return names',
                     calls=['names_over([{"name": "A", "spend": 5}, {"name": "B", "spend": 50}, {"name": "C", "spend": 70}], 10)', 'names_over([{"name": "A", "spend": 50}, {"name": "B", "spend": 60}], 10)', "names_over([], 10)"],
                     h3="Look at the indentation of `return`. It is inside the loop, so the function ends after the first row.",
                     e="Indentation decides what belongs to the loop. With `return` one level in, the function stopped after a single pass."),
            ]))

    a.comp("cases", "Check a function against edge cases", prereqs=["s10.logic"],
        recap="Before trusting a function, try it on the awkward inputs: an empty list, zero, a value exactly on a boundary, a single item. Write the expected answer first, then run. Most bugs live at the edges.",
        recap_code="def share(part, whole):\n    if whole == 0:\n        return 0\n    return part / whole\n\nprint(share(1, 4), share(0, 4), share(3, 0))",
        pages=[
            ("concept", "Test the edges", """
A function that works on the example in the brief can still fail in production. Before you call it done, list the awkward inputs and what each should return:

- empty list or empty text
- zero, especially as a divisor
- a value exactly on a boundary
- one single item

The checks at the bottom of this program compare each result with the expected answer. `True` means that case passes.""",
             "def share(part, whole):\n    if whole == 0:\n        return 0\n    return part / whole\n\nprint(share(1, 4) == 0.25)\nprint(share(0, 4) == 0)\nprint(share(3, 0) == 0)"),
            ("example", "Worked example: a table of cases", """
Listing the cases as data keeps testing quick. Each case is a list: the input, then the expected result. The loop reports any mismatch.""",
             'def tier(spend):\n    if spend >= 1000:\n        return "Gold"\n    if spend >= 500:\n        return "Silver"\n    return "Bronze"\n\ncases = [[1000, "Gold"], [999, "Silver"], [500, "Silver"], [499, "Bronze"], [0, "Bronze"]]\nfor case in cases:\n    result = tier(case[0])\n    print(case[0], result, result == case[1])'),
        ],
        predicts=["def clamp(n):\n    if n > 10:\n        return 10\n    return n\n\nprint(clamp(10) == 10)\nprint(clamp(11) == 11)\nprint(clamp(-3))",
                  "def avg(nums):\n    if len(nums) == 0:\n        return 0\n    return sum(nums) / len(nums)\n\nprint(avg([]))\nprint(avg([4]))\nprint(avg([1, 2]) == 1.5)"],
        fam=dict(dbg,
            title="Harden: $fn",
            prompt="The function `$fn` should $desc.\n\nIt works for ordinary inputs but fails on some edge cases. Make it pass every test. Expect more than one problem.",
            hints=["Run the tests and list which inputs fail. Each failing input points to one missing case.",
                   "Handle the special inputs first, at the top of the function, and return early. Then let the normal calculation run.",
                   "$h3"],
            variants=[
                dict(fn="open_rate", desc="return opens as a percentage of delivered, rounded to 1 decimal. When delivered is 0, return `0.0`. The result must never be above `100.0`",
                     bug="def open_rate(opens, delivered):\n    return round(opens / delivered * 100, 1)",
                     fix="def open_rate(opens, delivered):\n    if delivered == 0:\n        return 0.0\n    rate = round(opens / delivered * 100, 1)\n    if rate > 100:\n        return 100.0\n    return rate",
                     calls=["open_rate(1344, 4140)", "open_rate(0, 0)", "open_rate(120, 100)", "open_rate(50, 50)"],
                     h3="Two cases are missing: `delivered == 0` (return 0.0 before dividing) and a rate above 100 (return 100.0).",
                     e="Each edge case gets its own guard. The ordinary calculation stays as it was."),
                dict(fn="top_spender", desc='return the name of the row with the highest `"spend"`. For an empty list return `None`. Spend can be 0',
                     bug='def top_spender(rows):\n    best_name = ""\n    best = 0\n    for row in rows:\n        if row["spend"] > best:\n            best = row["spend"]\n            best_name = row["name"]\n    return best_name',
                     fix='def top_spender(rows):\n    if len(rows) == 0:\n        return None\n    best = rows[0]\n    for row in rows:\n        if row["spend"] > best["spend"]:\n            best = row\n    return best["name"]',
                     calls=['top_spender([{"name": "A", "spend": 5}, {"name": "B", "spend": 50}])', "top_spender([])", 'top_spender([{"name": "Z", "spend": 0}])'],
                     h3="Return `None` for an empty list. For the rest, start from the first row instead of 0, so a spend of 0 can still win.",
                     e="Starting the running maximum from the first row removes the assumption that spend is above 0, and the guard covers the empty table."),
                dict(fn="batch_count", desc="return how many batches are needed to send to `contacts` people with at most `batch_size` per batch. Zero contacts need 0 batches. A partly filled last batch still counts",
                     bug="def batch_count(contacts, batch_size):\n    return contacts // batch_size",
                     fix="def batch_count(contacts, batch_size):\n    batches = contacts // batch_size\n    if contacts % batch_size != 0:\n        batches += 1\n    return batches",
                     calls=["batch_count(1000, 200)", "batch_count(1001, 200)", "batch_count(0, 200)", "batch_count(199, 200)"],
                     h3="`//` drops the leftover contacts. If `contacts % batch_size` is not 0, one more batch is needed.",
                     e="Whole-number division counts only full batches. The remainder check adds the final partial batch when there is one."),
                dict(fn="clean_scores", desc="return a new list with every score converted to a whole number. Scores arrive as text. Skip entries that are empty text",
                     bug="def clean_scores(raw):\n    scores = []\n    for item in raw:\n        scores.append(item)\n    return scores",
                     fix='def clean_scores(raw):\n    scores = []\n    for item in raw:\n        if item != "":\n            scores.append(int(item))\n    return scores',
                     calls=['clean_scores(["7", "10"])', 'clean_scores(["3", "", "8"])', "clean_scores([])", 'clean_scores([""])'],
                     h3='Two things are missing: convert each item with `int(...)`, and skip items equal to `""` with an `if`.',
                     e="Filtering out the empty entries before converting avoids a ValueError, and `int()` gives the numbers the caller expects."),
            ]))

    # ------------------------------------------------------------ Project 2
    seg = 'def segment(customer):\n    if customer["spend"] >= 1000 and customer["days_since_order"] <= 60:\n        return "VIP"\n    if customer["days_since_order"] > 90:\n        return "At risk"\n    return "Regular"\n'
    cnt = "\ndef segment_counts(customers):\n    counts = {}\n    for customer in customers:\n        name = segment(customer)\n        counts[name] = counts.get(name, 0) + 1\n    return counts\n"
    wb = '\ndef winback_list(customers, min_spend):\n    names = []\n    for customer in customers:\n        if segment(customer) == "At risk" and customer["spend"] >= min_spend:\n            names.append(customer["name"])\n    return names\n'
    c1, c2, c3, c4 = ('{"name": "Dana", "spend": 1500, "days_since_order": 12}', '{"name": "Lee", "spend": 300, "days_since_order": 140}',
                      '{"name": "Ana", "spend": 2200, "days_since_order": 95}', '{"name": "Raj", "spend": 80, "days_since_order": 30}')
    table = "[%s, %s, %s, %s]" % (c1, c2, c3, c4)
    a.project("segmentation", "Customer segmentation script", """
Build a segmentation tool as three functions. Each stage starts from your own code from the stage before, and later functions should call the earlier ones.

Hints are available, but there is no solution to reveal. Everything you need was covered in Sections 6 to 10.""", [
        dict(title="Stage 1: segment one customer", stub="def segment(customer):\n    ",
             prompt='Write `segment(customer)`. A customer is a dictionary with the keys `"name"`, `"spend"` and `"days_since_order"`. Return:\n\n- `"VIP"` when spend is at least 1000 **and** the last order was 60 days ago or less\n- `"At risk"` when the last order was more than 90 days ago\n- `"Regular"` otherwise\n\nCheck the rules in that order.',
             solution=seg,
             calls=["segment(%s)" % c1, "segment(%s)" % c2, "segment(%s)" % c3, "segment(%s)" % c4,
                    'segment({"name": "Edge", "spend": 1000, "days_since_order": 60})', 'segment({"name": "Edge2", "spend": 999, "days_since_order": 90})'],
             hints=['Read fields with `customer["spend"]` and `customer["days_since_order"]`.', "Three outcomes, checked in order, each with its own `return`.", 'The first test is `customer["spend"] >= 1000 and customer["days_since_order"] <= 60`.'],
             explain="Each rule returns as soon as it matches, so a high spender who has gone quiet falls through to the At risk rule."),
        dict(title="Stage 2: count the segments", stub="def segment_counts(customers):\n    ",
             prompt="Keep `segment`. Add `segment_counts(customers)`: given a list of customers, return a dictionary with the number of customers in each segment. Segments with no customers do not appear.\n\nCall your `segment` function instead of repeating its rules.",
             solution=seg + cnt,
             calls=["segment_counts(%s)" % table, "segment_counts([])", "segment_counts([%s, %s])" % (c1, c1)],
             hints=["This is the group-count pattern, with the group name coming from `segment(customer)`.", "Start with `counts = {}` and loop over `customers`.", "Inside the loop: `name = segment(customer)` then `counts[name] = counts.get(name, 0) + 1`."],
             explain="The grouping key is computed by calling `segment`, so the rules live in one place and the counting function stays short."),
        dict(title="Stage 3: the win-back list", stub="def winback_list(customers, min_spend):\n    ",
             prompt='Keep both functions. Add `winback_list(customers, min_spend)`: return the names of customers who are in the `"At risk"` segment **and** whose spend is at least `min_spend`, in their original order.',
             solution=seg + cnt + wb,
             calls=["winback_list(%s, 250)" % table, "winback_list(%s, 5000)" % table, "winback_list([], 0)", "winback_list(%s, 0)" % table],
             hints=["This is the filter pattern on rows.", 'The condition has two parts joined with `and`: the segment is `"At risk"`, and the spend is high enough.', 'Append `customer["name"]` when `segment(customer) == "At risk" and customer["spend"] >= min_spend`.'],
             explain="Reusing `segment` keeps the definition of At risk consistent between the counts and the win-back list."),
    ])
