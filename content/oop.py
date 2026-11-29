"""Object-oriented programming in Python. Classes, encapsulation, inheritance,
polymorphism, abstraction and recursion, on CRM and campaign objects. Original content.
Every solution is executed against its tests by the build."""
import dsl

INIT2 = "class $cls:\n    def __init__(self, $a1, $a2):\n        self.$a1 = $a1\n        self.$a2 = $a2\n"


def build():
    c = dsl.new_course("py-oop", "Object-oriented programming in Python",
                       "Classes, inheritance, polymorphism and recursion, built on CRM and campaign objects.", prefix="oo")
    a = dsl.Author(c)
    S = lambda k: "oo.s%s" % k
    a.unit("oo1", "Objects")

    # ------------------------------------------------------------------ S1
    a.section("Classes and objects", "Define your own types that carry data and behaviour together.")

    a.comp("cls", "Define a class with __init__ and attributes",
        recap="A class is a template. `__init__` runs when you create an object and stores the starting values on `self`. Each object keeps its own copy.",
        recap_code='class Lead:\n    def __init__(self, name):\n        self.name = name\n\nfirst = Lead("Ana")\nprint(first.name)',
        pages=[("concept", "A class bundles related values", """
A dictionary can hold a contact's name and email, but nothing stops a typo in a key. A **class** defines the shape once.

`__init__` is called automatically when you write `Contact(...)`. Its first parameter, `self`, is the new object. `self.name = name` stores a value on it.

Run the code, then **Step** through it and watch `self` appear in the variables table.""",
             'class Contact:\n    def __init__(self, name, email):\n        self.name = name\n        self.email = email\n\nc = Contact("Ana", "ana@example.com")\nprint(c.name)\nprint(c.email)'),
            ("example", "Worked example: two objects, one class", """
Each call to the class makes a separate object with its own attributes. Changing one does not touch the other.""",
             'class Campaign:\n    def __init__(self, name, budget):\n        self.name = name\n        self.budget = budget\n\nspring = Campaign("Spring", 500)\nfall = Campaign("Fall", 800)\nspring.budget = 650\nprint(spring.name, spring.budget)\nprint(fall.name, fall.budget)')],
        predicts=['class Deal:\n    def __init__(self, company, value):\n        self.company = company\n        self.value = value\n\nd = Deal("Acme", 1200)\ne = Deal("Birch", 300)\nd.value = d.value + e.value\nprint(d.value)\nprint(e.value)'],
        fam=dict(title="Define a $cls class",
            prompt="Write a class `$cls` whose `__init__` takes `$a1` and `$a2` and stores them as attributes with the same names.\n\n`$cls($v1, $v2).$a1` must be `$v1`.",
            solution=INIT2, guided="class $cls:\n    def __init__(self, $a1, $a2):\n        self.$a1 = ____\n        ____\n",
            calls=["x = $cls($v1, $v2)\nx.$a1", "x = $cls($v1, $v2)\nx.$a2", "x = $cls($w1, $w2)\n(x.$a1, x.$a2)"],
            require=[("ClassDef", "Define a class with the `class` keyword.")],
            hints=["Start with `class $cls:` and put a method named `__init__` inside it.",
                   "`__init__` needs three parameters: `self`, `$a1` and `$a2`.",
                   "Inside `__init__`, store each value: `self.$a1 = $a1`, and the same for `$a2`."],
            explain="`__init__` receives the new object as `self` and copies each argument onto it. After that, `obj.$a1` reads it back.",
            variants=[dict(cls="Contact", a1="name", a2="email", v1='"Ana"', v2='"ana@example.com"', w1='"Bo"', w2='"bo@example.com"'),
                      dict(cls="Campaign", a1="name", a2="budget", v1='"Spring"', v2="500", w1='"Fall"', w2="800"),
                      dict(cls="Deal", a1="company", a2="value", v1='"Acme"', v2="1200", w1='"Birch"', w2="300"),
                      dict(cls="Ticket", a1="subject", a2="priority", v1='"Login fails"', v2="2", w1='"Refund"', w2="1")]))

    a.comp("meth", "Write methods that use self", prereqs=[S("1.cls")],
        recap="A method is a function defined inside a class. Its first parameter is `self`, the object it was called on, so it can read that object's attributes.",
        recap_code='class Order:\n    def __init__(self, price, qty):\n        self.price = price\n        self.qty = qty\n\n    def total(self):\n        return self.price * self.qty\n\nprint(Order(20, 3).total())',
        pages=[("concept", "Behaviour lives with the data", """
A **method** is a function that belongs to a class. You call it on an object: `c.cost_per_lead()`. Python passes that object in as `self`.

Inside the method, reach the object's data through `self.` Without `self.` Python looks for an ordinary variable and fails with a `NameError`.""",
             'class Campaign:\n    def __init__(self, spend, leads):\n        self.spend = spend\n        self.leads = leads\n\n    def cost_per_lead(self):\n        return self.spend / self.leads\n\nc = Campaign(900, 30)\nprint(c.cost_per_lead())'),
            ("example", "Worked example: a method with a parameter", """
Methods can take extra arguments after `self`. Here the discount is supplied by the caller, and the price comes from the object.""",
             'class Plan:\n    def __init__(self, name, monthly):\n        self.name = name\n        self.monthly = monthly\n\n    def annual(self):\n        return self.monthly * 12\n\n    def discounted(self, percent):\n        return self.monthly * (100 - percent) / 100\n\np = Plan("Team", 40)\nprint(p.annual())\nprint(p.discounted(25))')],
        predicts=['class Rep:\n    def __init__(self, name, closed):\n        self.name = name\n        self.closed = closed\n\n    def bonus(self):\n        return self.closed * 50\n\nr = Rep("Kim", 4)\nprint(r.bonus())\nr.closed = 6\nprint(r.bonus())'],
        fam=dict(title="$cls.$m()",
            prompt="Write a class `$cls` with attributes `$a1` and `$a2` (set in `__init__`, in that order) and a method `$m()` that returns $what.",
            solution=INIT2 + "\n    def $m(self):\n        return $expr\n",
            guided=INIT2 + "\n    def $m(____):\n        return ____\n",
            calls=["$cls($v1, $v2).$m()", "$cls($w1, $w2).$m()", "x = $cls($v1, $v2)\nx.$a2 = $w2\nx.$m()"],
            require=[("ClassDef", "Define a class with the `class` keyword.")],
            hints=["Write `__init__` first, exactly as in the previous level, then add a second method below it.",
                   "The method is `def $m(self):`. It needs no other parameters because the values are already on the object.",
                   "Return `$expr`. Every attribute needs `self.` in front."],
            explain="The method reads the object's own attributes through `self`, so the result follows the object if an attribute changes later.",
            variants=[dict(cls="Campaign", a1="spend", a2="leads", m="cost_per_lead", what="spend divided by leads", expr="self.spend / self.leads", v1="900", v2="30", w1="1200", w2="48"),
                      dict(cls="Deal", a1="value", a2="probability", m="weighted", what="value times probability", expr="self.value * self.probability", v1="2000", v2="0.5", w1="800", w2="0.25"),
                      dict(cls="Order", a1="price", a2="quantity", m="total", what="price times quantity", expr="self.price * self.quantity", v1="25", v2="4", w1="12", w2="10"),
                      dict(cls="Send", a1="delivered", a2="opened", m="open_rate", what="opened divided by delivered, times 100", expr="self.opened / self.delivered * 100", v1="2000", v2="500", w1="800", w2="100")]))

    a.comp("state", "Change an object's state with methods", prereqs=[S("1.meth")],
        recap="Methods can change the object they are called on. Create per-object data such as lists inside `__init__`, on `self`, so each object gets its own.",
        recap_code='class Inbox:\n    def __init__(self):\n        self.messages = []\n\n    def add(self, text):\n        self.messages.append(text)\n\nbox = Inbox()\nbox.add("hi")\nprint(len(box.messages))',
        pages=[("concept", "Objects remember", """
A method can change `self`. The change is still there on the next call, because the object lives on between calls.

Anything each object should own must be created in `__init__` as `self.something`. A list written directly under `class` is shared by every object of that class, which is almost never what you want.""",
             'class Segment:\n    def __init__(self, name):\n        self.name = name\n        self.members = []\n\n    def add(self, email):\n        self.members.append(email)\n\n    def size(self):\n        return len(self.members)\n\nvip = Segment("VIP")\nvip.add("ana@example.com")\nvip.add("bo@example.com")\nprint(vip.size())'),
            ("example", "Worked example: the shared-list bug", """
`emails` here is written at class level, so both lists are the same list. Step through it and watch one `add` change both objects. Moving the list into `__init__` fixes it.""",
             'class Broken:\n    emails = []\n\n    def add(self, email):\n        self.emails.append(email)\n\na = Broken()\nb = Broken()\na.add("ana@example.com")\nprint(len(a.emails), len(b.emails))')],
        predicts=['class Counter:\n    def __init__(self):\n        self.n = 0\n\n    def hit(self):\n        self.n += 1\n        return self.n\n\na = Counter()\nb = Counter()\na.hit()\na.hit()\nprint(a.n, b.n)\nprint(b.hit())'],
        fam=dict(title="A $cls that collects $things",
            prompt="Write a class `$cls`. `$cls()` starts empty. `$add(x)` stores one $thing. `$count()` returns how many have been stored. Two `$cls` objects must not share their contents.",
            solution="class $cls:\n    def __init__(self):\n        self.$items = []\n\n    def $add(self, x):\n        self.$items.append(x)\n\n    def $count(self):\n        return len(self.$items)\n",
            guided="class $cls:\n    def __init__(self):\n        self.$items = ____\n\n    def $add(self, x):\n        ____\n\n    def $count(self):\n        return ____\n",
            calls=["b = $cls()\nb.$count()", "b = $cls()\nb.$add($v1)\nb.$add($v2)\nb.$count()", "a = $cls()\nb = $cls()\na.$add($v1)\nb.$count()"],
            alts=["class $cls:\n    def __init__(self):\n        self.n = 0\n\n    def $add(self, x):\n        self.n += 1\n\n    def $count(self):\n        return self.n\n"],
            hints=["The object needs somewhere to keep what it is given. Create that in `__init__`.",
                   "`self.$items = []` inside `__init__` gives every object its own list.",
                   "`$add` appends to `self.$items`. `$count` returns `len(self.$items)`."],
            explain="The list is created in `__init__`, once per object, so objects do not share it. The third test creates two objects to check exactly that.",
            variants=[dict(cls="Segment", items="members", add="add", count="size", thing="email address", things="members", v1='"ana@example.com"', v2='"bo@example.com"'),
                      dict(cls="Cart", items="lines", add="add", count="count", thing="product name", things="products", v1='"Report"', v2='"Template"'),
                      dict(cls="CallLog", items="calls", add="record", count="total", thing="call duration", things="calls", v1="120", v2="45"),
                      dict(cls="Shortlist", items="leads", add="add", count="size", thing="lead name", things="leads", v1='"Acme"', v2='"Birch"')]),
        debug=dict(variant=1, buggy="class $cls:\n    $items = []\n\n    def $add(self, x):\n        self.$items.append(x)\n\n    def $count(self):\n        return len(self.$items)\n",
                   prompt="This program passes when only one `$cls` exists. With two, they share their contents. Find out why and fix it."))

    # ------------------------------------------------------------------ S2
    a.section("Encapsulation", "Keep an object's data consistent by controlling how it changes.")

    a.comp("guard", "Protect an object's data with validating methods", prereqs=[S("1.state")],
        recap="Encapsulation means the object decides how its data may change. Keep the value in an attribute named with a leading underscore and change it only through methods that check the request first.",
        recap_code='class Budget:\n    def __init__(self, total):\n        self._left = total\n\n    def spend(self, amount):\n        if amount > self._left:\n            return False\n        self._left -= amount\n        return True\n\nb = Budget(100)\nprint(b.spend(150), b.spend(40))',
        pages=[("concept", "The object guards its own rules", """
If any code can write `budget.left = -500`, the rule "never overspend" lives nowhere. **Encapsulation** puts the rule inside the class.

By convention an attribute starting with an underscore, such as `_left`, is internal: other code should not touch it. Changes go through a method that validates first and reports whether it worked.""",
             'class Budget:\n    def __init__(self, total):\n        self._left = total\n\n    def spend(self, amount):\n        if amount <= 0 or amount > self._left:\n            return False\n        self._left -= amount\n        return True\n\n    def remaining(self):\n        return self._left\n\nb = Budget(1000)\nprint(b.spend(300))\nprint(b.spend(900))\nprint(b.remaining())'),
            ("example", "Worked example: a capped list", """
The same idea protects a collection. The method refuses once the cap is reached, so the object can never hold more than it should.""",
             'class Webinar:\n    def __init__(self, seats):\n        self._seats = seats\n        self._names = []\n\n    def register(self, name):\n        if len(self._names) >= self._seats:\n            return False\n        self._names.append(name)\n        return True\n\nw = Webinar(2)\nprint(w.register("Ana"), w.register("Bo"), w.register("Cy"))')],
        predicts=['class Quota:\n    def __init__(self, limit):\n        self._used = 0\n        self._limit = limit\n\n    def use(self, n):\n        if self._used + n > self._limit:\n            return False\n        self._used += n\n        return True\n\nq = Quota(10)\nprint(q.use(6))\nprint(q.use(5))\nprint(q.use(4))'],
        fam=dict(title="A guarded $cls",
            prompt="Write a class `$cls`. `$cls(n)` starts with `n` $unit. `$use(amount)` removes `amount` and returns `True`, unless `amount` is zero or negative or more than what is left; then it changes nothing and returns `False`. `$left()` returns what is left.",
            solution="class $cls:\n    def __init__(self, n):\n        self._n = n\n\n    def $use(self, amount):\n        if amount <= 0 or amount > self._n:\n            return False\n        self._n -= amount\n        return True\n\n    def $left(self):\n        return self._n\n",
            guided="class $cls:\n    def __init__(self, n):\n        self._n = n\n\n    def $use(self, amount):\n        if ____:\n            return False\n        self._n -= amount\n        return ____\n\n    def $left(self):\n        return ____\n",
            calls=["b = $cls(100)\nb.$use(30)", "b = $cls(100)\nb.$use(30)\nb.$left()", "b = $cls(100)\nb.$use(130)", "b = $cls(100)\nb.$use(130)\nb.$left()", "b = $cls(50)\n(b.$use(0), b.$use(-5), b.$use(50), b.$left())"],
            hints=["There are two ways a request can be invalid. Check both before changing anything.",
                   "The check is `amount <= 0 or amount > self._n`. Return `False` straight away in that case.",
                   "Only after the check: subtract, then `return True`. `$left` just returns the stored number."],
            explain="The check comes before the change, so a refused request leaves the object exactly as it was. Using the full remaining amount is allowed, which is why the comparison is `>` and not `>=`.",
            variants=[dict(cls="Budget", use="spend", left="remaining", unit="dollars"),
                      dict(cls="SmsCredits", use="send", left="balance", unit="credits"),
                      dict(cls="Stock", use="ship", left="on_hand", unit="units"),
                      dict(cls="ApiQuota", use="call", left="remaining", unit="requests")]))

    a.comp("prop", "Expose computed values with @property", prereqs=[S("2.guard")],
        recap="`@property` turns a method into something read like an attribute: `obj.rate`, no brackets. Use it for values worked out from other attributes so they can never go stale.",
        recap_code='class Send:\n    def __init__(self, delivered, opened):\n        self.delivered = delivered\n        self.opened = opened\n\n    @property\n    def open_rate(self):\n        return self.opened / self.delivered\n\nprint(Send(200, 50).open_rate)',
        pages=[("concept", "Attributes that calculate themselves", """
Storing `open_rate` as a plain attribute invites it to disagree with `opened` and `delivered`. A **property** computes it every time it is read.

Put `@property` on the line above a method that takes only `self`. Callers then write `s.open_rate` with no brackets. Trying to assign to it raises an error, which protects it.""",
             'class Send:\n    def __init__(self, delivered, opened):\n        self.delivered = delivered\n        self.opened = opened\n\n    @property\n    def open_rate(self):\n        return self.opened / self.delivered * 100\n\ns = Send(400, 100)\nprint(s.open_rate)\ns.opened = 200\nprint(s.open_rate)'),
            ("example", "Worked example: a status that follows the data", """
A property can return anything, including text decided by an `if`. The status below can never be out of step with the balance.""",
             'class Account:\n    def __init__(self, balance):\n        self.balance = balance\n\n    @property\n    def status(self):\n        if self.balance < 0:\n            return "overdue"\n        return "ok"\n\na = Account(50)\nprint(a.status)\na.balance = -10\nprint(a.status)')],
        predicts=['class Box:\n    def __init__(self, w, h):\n        self.w = w\n        self.h = h\n\n    @property\n    def area(self):\n        return self.w * self.h\n\nb = Box(2, 3)\nprint(b.area)\nb.w = 10\nprint(b.area)'],
        fam=dict(title="$cls.$p as a property",
            prompt="Write a class `$cls` with attributes `$a1` and `$a2` (set in `__init__`, in that order) and a **property** `$p` that returns $what. It must be read without brackets: `$cls($v1, $v2).$p`.",
            solution=INIT2 + "\n    @property\n    def $p(self):\n        return $expr\n",
            guided=INIT2 + "\n    ____\n    def $p(self):\n        return ____\n",
            calls=["$cls($v1, $v2).$p", "x = $cls($v1, $v2)\nx.$a1 = $w1\nx.$p", "isinstance(vars($cls)['$p'], property)"],
            hints=["Write it as an ordinary method first, then change how it is declared.",
                   "Put `@property` on its own line directly above `def $p(self):`.",
                   "The body is `return $expr`. Callers read it as `obj.$p`, with no brackets."],
            explain="`@property` makes `$p` look like data to callers while it is recalculated from `$a1` and `$a2` on every read.",
            variants=[dict(cls="Send", a1="delivered", a2="clicked", p="click_rate", what="clicked divided by delivered, times 100", expr="self.clicked / self.delivered * 100", v1="500", v2="25", w1="250"),
                      dict(cls="Deal", a1="value", a2="cost", p="margin", what="value minus cost", expr="self.value - self.cost", v1="900", v2="350", w1="1000"),
                      dict(cls="Subscription", a1="monthly", a2="months", p="lifetime_value", what="monthly times months", expr="self.monthly * self.months", v1="30", v2="18", w1="45"),
                      dict(cls="Funnel", a1="visits", a2="signups", p="conversion", what="signups divided by visits", expr="self.signups / self.visits", v1="400", v2="20", w1="200")]))

    # ------------------------------------------------------------------ S3
    a.unit("oo2", "Hierarchies")
    a.section("Inheritance", "Build a new class on top of an existing one instead of copying it.")

    BASE = 'class $base:\n    def __init__(self, name):\n        self.name = name\n\n    def label(self):\n        return "$tag: " + self.name'
    a.comp("sub", "Create a subclass that inherits and extends", prereqs=[S("1.meth")],
        recap="`class Child(Parent):` gives Child everything Parent has. Add only what is new. An object of the child class is also an instance of the parent class.",
        recap_code='class Channel:\n    def __init__(self, name):\n        self.name = name\n\nclass Email(Channel):\n    def kind(self):\n        return "email"\n\ne = Email("Welcome")\nprint(e.name, e.kind())',
        pages=[("concept", "Is-a", """
An email campaign **is a** campaign. Inheritance says that in code: `class EmailCampaign(Campaign):`.

The subclass gets every attribute and method of the parent for free, including `__init__`. You write only what the subclass adds.

`isinstance(obj, Campaign)` is `True` for objects of the subclass too.""",
             'class Campaign:\n    def __init__(self, name):\n        self.name = name\n\n    def label(self):\n        return "Campaign: " + self.name\n\nclass EmailCampaign(Campaign):\n    def channel(self):\n        return "email"\n\ne = EmailCampaign("Welcome")\nprint(e.label())\nprint(e.channel())\nprint(isinstance(e, Campaign))'),
            ("example", "Worked example: two children of one parent", """
Both subclasses reuse `label` from the parent. Each adds one method of its own. Nothing is copied.""",
             'class Contact:\n    def __init__(self, name):\n        self.name = name\n\n    def label(self):\n        return "Contact: " + self.name\n\nclass Lead(Contact):\n    def stage(self):\n        return "new"\n\nclass Customer(Contact):\n    def stage(self):\n        return "won"\n\nfor person in [Lead("Ana"), Customer("Bo")]:\n    print(person.label(), person.stage())')],
        predicts=['class A:\n    def hello(self):\n        return "A"\n\nclass B(A):\n    def extra(self):\n        return "B"\n\nb = B()\nprint(b.hello() + b.extra())\nprint(isinstance(b, A), isinstance(A(), B))'],
        fam=dict(title="$sub inherits from $base", data=BASE,
            prompt="The class `$base` is given. Below the marked line, write a subclass `$sub` that inherits from it and adds one method, `$m()`, which returns `$ret`. Do not copy `__init__` or `label` into the subclass.",
            solution="class $sub($base):\n    def $m(self):\n        return $ret\n",
            guided="class $sub(____):\n    def $m(self):\n        return ____\n",
            calls=['$sub("X").label()', '$sub("X").$m()', "issubclass($sub, $base)", '"label" in vars($sub) or "__init__" in vars($sub)'],
            hints=["The parent goes in brackets after the new class name.",
                   "`class $sub($base):` is the whole first line. `__init__` and `label` then come from `$base`.",
                   "Inside, define `$m(self)` and return `$ret`. Nothing else is needed."],
            explain="`$sub` names `$base` as its parent, so `label()` and `__init__` are inherited. The last test checks that they were not copied.",
            variants=[dict(base="Campaign", tag="Campaign", sub="EmailCampaign", m="channel", ret='"email"'),
                      dict(base="Contact", tag="Contact", sub="Lead", m="stage", ret='"new"'),
                      dict(base="Product", tag="Product", sub="Addon", m="billing", ret='"monthly"'),
                      dict(base="Report", tag="Report", sub="WeeklyReport", m="days", ret="7")]))

    a.comp("super", "Override a method and call super()", prereqs=[S("3.sub")],
        recap="A subclass can redefine a parent's method. Inside it, `super().method(...)` runs the parent's version so you extend it without copying it.",
        recap_code='class Base:\n    def label(self):\n        return "base"\n\nclass Child(Base):\n    def label(self):\n        return super().label() + "+child"\n\nprint(Child().label())',
        pages=[("concept", "Extend, do not replace", """
When a subclass defines a method the parent already has, the subclass version wins. That is **overriding**.

Usually you still want the parent's work done. `super()` gives you the parent: `super().__init__(name)` lets the parent store `name`, then the subclass stores what is new.""",
             'class Campaign:\n    def __init__(self, name):\n        self.name = name\n\n    def label(self):\n        return "Campaign: " + self.name\n\nclass PaidCampaign(Campaign):\n    def __init__(self, name, budget):\n        super().__init__(name)\n        self.budget = budget\n\n    def label(self):\n        return super().label() + " ($" + str(self.budget) + ")"\n\nprint(PaidCampaign("Search", 500).label())'),
            ("error-demo", "Worked example: what breaks without super()", """
`Renewal.__init__` replaces the parent's and never stores `name`. The error appears later, on a different line from the mistake. Calling `super().__init__(name)` first is the fix.""",
             'class Deal:\n    def __init__(self, name):\n        self.name = name\n\nclass Renewal(Deal):\n    def __init__(self, name, years):\n        self.years = years\n\nr = Renewal("Acme", 2)\nprint(r.years)\nprint(r.name)')],
        predicts=['class P:\n    def __init__(self):\n        self.tags = ["p"]\n\n    def show(self):\n        return "-".join(self.tags)\n\nclass Q(P):\n    def __init__(self):\n        super().__init__()\n        self.tags.append("q")\n\nprint(P().show())\nprint(Q().show())'],
        fam=dict(title="$sub extends $base", data=BASE,
            prompt="The class `$base` is given. Below the marked line, write a subclass `$sub` whose `__init__` takes `name` and `$x`. It must let `$base` store the name by calling `super().__init__`, store `$x` itself, and override `label()` to return the parent's label followed by ` [$x=` the value `]`.\n\n`$sub(\"Q4\", $v).label()` must be `\"$tag: Q4 [$x=$v]\"`.",
            solution='class $sub($base):\n    def __init__(self, name, $x):\n        super().__init__(name)\n        self.$x = $x\n\n    def label(self):\n        return super().label() + " [$x=" + str(self.$x) + "]"\n',
            guided='class $sub($base):\n    def __init__(self, name, $x):\n        ____.__init__(name)\n        self.$x = $x\n\n    def label(self):\n        return ____ + " [$x=" + str(self.$x) + "]"\n',
            calls=['$sub("Q4", $v).label()', 's = $sub("Ana", $w)\n(s.name, s.$x)', '$sub("Z", $w).label()'],
            require_calls=[("super", "Call `super()` so the parent class does its part.")],
            alts=['class $sub($base):\n    def __init__(self, name, $x):\n        super().__init__(name)\n        self.$x = $x\n\n    def label(self):\n        return f"{super().label()} [$x={self.$x}]"\n'],
            hints=["Two methods are overridden: `__init__` and `label`. Each should start from the parent's version.",
                   "In `__init__`: `super().__init__(name)`, then `self.$x = $x`.",
                   "In `label`: `super().label()` returns the parent's text. Add ` [$x=`, the value as text, and `]`."],
            explain="`super().__init__(name)` lets the parent store the name. `super().label()` reuses the parent's text, so if the parent's format changes the subclass follows.",
            variants=[dict(base="Campaign", tag="Campaign", sub="PaidCampaign", x="budget", v="500", w="120"),
                      dict(base="Contact", tag="Contact", sub="ScoredContact", x="score", v="80", w="35"),
                      dict(base="Product", tag="Product", sub="TieredProduct", x="tier", v="3", w="1"),
                      dict(base="Report", tag="Report", sub="PagedReport", x="pages", v="12", w="4")]),
        debug=dict(variant=1, buggy='class $sub($base):\n    def __init__(self, name, $x):\n        self.$x = $x\n\n    def label(self):\n        return super().label() + " [$x=" + str(self.$x) + "]"\n',
                   prompt="This subclass crashes with an `AttributeError` when `label()` is called. Read the traceback, find what was never stored, and fix it."))

    # ------------------------------------------------------------------ S4
    a.section("Polymorphism and abstraction", "Write code that works on any object with the right methods, and define what those methods must be.")

    a.comp("poly", "Call the same method on different classes", prereqs=[S("3.sub")],
        recap="Polymorphism: different classes answer the same method name in their own way, so one loop can handle all of them without asking what type each is.",
        recap_code='class Email:\n    def cost(self):\n        return 1\n\nclass Sms:\n    def cost(self):\n        return 5\n\nprint(sum(ch.cost() for ch in [Email(), Sms(), Sms()]))',
        pages=[("concept", "One call, many behaviours", """
If every channel class has a `cost()` method, code that totals costs does not need to know which channel it holds. It just calls `cost()`.

That is **polymorphism**. Adding a new channel later means writing one new class. The totalling code does not change, and there is no growing chain of `if kind == ...`.""",
             'class Email:\n    def __init__(self, sends):\n        self.sends = sends\n\n    def cost(self):\n        return self.sends * 0.001\n\nclass Sms:\n    def __init__(self, sends):\n        self.sends = sends\n\n    def cost(self):\n        return self.sends * 0.02\n\ntotal = 0\nfor channel in [Email(5000), Sms(300)]:\n    total += channel.cost()\nprint(total)'),
            ("example", "Worked example: a function that accepts any of them", """
`describe` works for any object with a `name` attribute and a `reach()` method. It never checks the type.""",
             'class Newsletter:\n    def __init__(self, name, subscribers):\n        self.name = name\n        self.subscribers = subscribers\n\n    def reach(self):\n        return self.subscribers\n\nclass Podcast:\n    def __init__(self, name, downloads):\n        self.name = name\n        self.downloads = downloads\n\n    def reach(self):\n        return self.downloads // 2\n\ndef describe(item):\n    return item.name + " reaches " + str(item.reach())\n\nprint(describe(Newsletter("Weekly", 1200)))\nprint(describe(Podcast("Growth Talk", 900)))')],
        predicts=['class Flat:\n    def fee(self, amount):\n        return 10\n\nclass Percent:\n    def fee(self, amount):\n        return amount // 10\n\nfor rule in [Flat(), Percent(), Flat()]:\n    print(rule.fee(250))'],
        fam=dict(title="$fn over $c1 and $c2",
            prompt="Write two classes, `$c1` and `$c2`. Each takes one number `n` in `__init__` and has a method `$m()`. `$c1(n).$m()` returns `n * $k1`. `$c2(n).$m()` returns `n * $k2`.\n\nThen write a function `$fn(items)` that returns the sum of `$m()` over a list containing any mix of the two. It must not check which class each item is.",
            solution="class $c1:\n    def __init__(self, n):\n        self.n = n\n\n    def $m(self):\n        return self.n * $k1\n\n\nclass $c2:\n    def __init__(self, n):\n        self.n = n\n\n    def $m(self):\n        return self.n * $k2\n\n\ndef $fn(items):\n    total = 0\n    for item in items:\n        total += item.$m()\n    return total\n",
            guided="class $c1:\n    def __init__(self, n):\n        self.n = n\n\n    def $m(self):\n        return self.n * $k1\n\n\nclass $c2:\n    def __init__(self, n):\n        self.n = n\n\n    def $m(self):\n        return ____\n\n\ndef $fn(items):\n    total = 0\n    for item in items:\n        total += ____\n    return total\n",
            calls=["$c1(10).$m()", "$c2(10).$m()", "$fn([$c1(10), $c2(10)])", "$fn([$c2(3), $c2(4), $c1(5)])", "$fn([])"],
            forbid_calls=[("isinstance", "Do not check the type. Call the method and let each object answer."), ("type", "Do not check the type. Call the method and let each object answer.")],
            hints=["The two classes are nearly identical. Only the number in `$m` differs.",
                   "`$fn` is the accumulator pattern from loops: start at 0, add `item.$m()` for each item.",
                   "Inside the loop, `total += item.$m()`. The same line works whichever class `item` is."],
            explain="Both classes answer `$m()`, so `$fn` calls it without knowing the class. A third class with a `$m()` method would work with no change to `$fn`.",
            variants=[dict(c1="Email", c2="Sms", m="cost", fn="total_cost", k1="2", k2="5"),
                      dict(c1="Monthly", c2="Annual", m="revenue", fn="total_revenue", k1="30", k2="300"),
                      dict(c1="Webinar", c2="Workshop", m="seats", fn="total_seats", k1="50", k2="12"),
                      dict(c1="Basic", c2="Premium", m="points", fn="total_points", k1="1", k2="4")]))

    a.comp("abc", "Define an abstract base class", prereqs=[S("4.poly"), S("3.super")],
        recap="An abstract base class states which methods every subclass must provide. Mark them with `@abstractmethod`. Python then refuses to create the base class itself, or any subclass that left one out.",
        recap_code='from abc import ABC, abstractmethod\n\nclass Channel(ABC):\n    @abstractmethod\n    def cost(self):\n        pass\n\nclass Email(Channel):\n    def cost(self):\n        return 1\n\nprint(Email().cost())',
        pages=[("concept", "A contract for subclasses", """
Polymorphism relies on every class having the method. An **abstract base class** makes that a rule.

Inherit from `ABC`, and put `@abstractmethod` above each method subclasses must write. `Channel()` then raises `TypeError`, and so does any subclass that forgot `cost`. The mistake is caught when the object is created, not later in a report.

The base class can still hold ordinary methods that all subclasses share.""",
             'from abc import ABC, abstractmethod\n\nclass Channel(ABC):\n    def __init__(self, sends):\n        self.sends = sends\n\n    @abstractmethod\n    def cost(self):\n        pass\n\n    def summary(self):\n        return str(self.sends) + " sends, cost " + str(self.cost())\n\nclass Email(Channel):\n    def cost(self):\n        return self.sends * 2\n\nprint(Email(100).summary())'),
            ("example", "Worked example: the contract being enforced", """
`Push` forgot to define `cost`. Creating one fails immediately with a message that names the missing method.""",
             'from abc import ABC, abstractmethod\n\nclass Channel(ABC):\n    @abstractmethod\n    def cost(self):\n        pass\n\nclass Push(Channel):\n    pass\n\ntry:\n    Push()\nexcept TypeError as problem:\n    print("refused:", problem)')],
        predicts=['from abc import ABC, abstractmethod\n\nclass Shape(ABC):\n    @abstractmethod\n    def area(self):\n        pass\n\n    def double(self):\n        return self.area() * 2\n\nclass Square(Shape):\n    def __init__(self, s):\n        self.s = s\n\n    def area(self):\n        return self.s * self.s\n\nprint(Square(3).double())'],
        fam=dict(title="Abstract $base with $sub",
            prompt="Write an abstract base class `$base` (inherit from `ABC`) whose `__init__` takes `n` and stores it as `self.n`, with an abstract method `$m()`. Give it an ordinary method `report()` that returns the text `\"$word: \"` followed by the result of `$m()`.\n\nThen write a subclass `$sub` whose `$m()` returns `self.n * $k`.\n\n`$base(1)` must raise `TypeError`.",
            solution='from abc import ABC, abstractmethod\n\n\nclass $base(ABC):\n    def __init__(self, n):\n        self.n = n\n\n    @abstractmethod\n    def $m(self):\n        pass\n\n    def report(self):\n        return "$word: " + str(self.$m())\n\n\nclass $sub($base):\n    def $m(self):\n        return self.n * $k\n',
            guided='from abc import ABC, abstractmethod\n\n\nclass $base(____):\n    def __init__(self, n):\n        self.n = n\n\n    ____\n    def $m(self):\n        pass\n\n    def report(self):\n        return "$word: " + str(self.$m())\n\n\nclass $sub($base):\n    def $m(self):\n        return ____\n',
            stub="from abc import ABC, abstractmethod\n\n",
            calls=["$sub(4).$m()", "$sub(4).report()", "ok = False\ntry:\n    $base(1)\nexcept TypeError:\n    ok = True\nok", "issubclass($sub, $base)"],
            hints=["The base class inherits from `ABC`. The method subclasses must write gets `@abstractmethod` on the line above it.",
                   "`report` is an ordinary method in the base class. It calls `self.$m()`, which will be the subclass's version.",
                   "`$sub` only needs `$m`, returning `self.n * $k`. It inherits `__init__` and `report`."],
            explain="`$base` cannot be created because `$m` is abstract. `$sub` supplies `$m`, so it can. `report` lives once in the base class and works for every subclass.",
            variants=[dict(base="Channel", sub="Email", m="cost", word="cost", k="2"),
                      dict(base="Plan", sub="TeamPlan", m="price", word="price", k="15"),
                      dict(base="Scorer", sub="EngagementScorer", m="score", word="score", k="3"),
                      dict(base="Estimator", sub="SeatEstimator", m="estimate", word="estimate", k="40")]))

    a.comp("holds", "Build an object that holds other objects and traverse them", prereqs=[S("4.poly"), S("1.state")],
        recap="Composition: an object keeps a list of other objects and answers questions by looping over them and calling their methods.",
        recap_code='class Rep:\n    def __init__(self, quota):\n        self.quota = quota\n\nclass Team:\n    def __init__(self):\n        self.reps = []\n\n    def total(self):\n        return sum(r.quota for r in self.reps)\n\nt = Team()\nt.reps.append(Rep(10))\nt.reps.append(Rep(15))\nprint(t.total())',
        pages=[("concept", "Has-a", """
A team **has** reps. A plan **has** channels. That is **composition**: one object stores others in an attribute, usually a list.

The container's methods **traverse** that list: loop over it, ask each element something, and combine the answers. This is the same loop-and-accumulate work you did with lists of dictionaries, now with objects.""",
             'class Rep:\n    def __init__(self, name, quota):\n        self.name = name\n        self.quota = quota\n\nclass Team:\n    def __init__(self):\n        self.reps = []\n\n    def add(self, rep):\n        self.reps.append(rep)\n\n    def total_quota(self):\n        total = 0\n        for rep in self.reps:\n            total += rep.quota\n        return total\n\nt = Team()\nt.add(Rep("Ana", 40))\nt.add(Rep("Bo", 55))\nprint(t.total_quota())'),
            ("example", "Worked example: filtering while traversing", """
A second method walks the same list and keeps only the elements that pass a test, returning their names in order.""",
             'class Rep:\n    def __init__(self, name, quota):\n        self.name = name\n        self.quota = quota\n\nclass Team:\n    def __init__(self):\n        self.reps = []\n\n    def add(self, rep):\n        self.reps.append(rep)\n\n    def names_over(self, limit):\n        found = []\n        for rep in self.reps:\n            if rep.quota > limit:\n                found.append(rep.name)\n        return found\n\nt = Team()\nt.add(Rep("Ana", 40))\nt.add(Rep("Bo", 55))\nt.add(Rep("Cy", 70))\nprint(t.names_over(50))')],
        predicts=['class Item:\n    def __init__(self, price):\n        self.price = price\n\nclass Basket:\n    def __init__(self):\n        self.items = []\n\n    def add(self, item):\n        self.items.append(item)\n        return len(self.items)\n\nb = Basket()\nprint(b.add(Item(5)))\nprint(b.add(Item(7)))\nprint(b.items[1].price - b.items[0].price)'],
        fam=dict(title="A $box of $part objects",
            prompt="Write a class `$part` with attributes `name` and `$num` (set in `__init__`, in that order).\n\nWrite a class `$box` that starts empty and has three methods: `add(x)` stores one `$part`; `total()` returns the sum of `$num` over everything stored; `names_over(limit)` returns a list of the names whose `$num` is greater than `limit`, in the order they were added.",
            solution="class $part:\n    def __init__(self, name, $num):\n        self.name = name\n        self.$num = $num\n\n\nclass $box:\n    def __init__(self):\n        self.items = []\n\n    def add(self, x):\n        self.items.append(x)\n\n    def total(self):\n        total = 0\n        for x in self.items:\n            total += x.$num\n        return total\n\n    def names_over(self, limit):\n        found = []\n        for x in self.items:\n            if x.$num > limit:\n                found.append(x.name)\n        return found\n",
            guided="class $part:\n    def __init__(self, name, $num):\n        self.name = name\n        self.$num = $num\n\n\nclass $box:\n    def __init__(self):\n        self.items = []\n\n    def add(self, x):\n        self.items.append(x)\n\n    def total(self):\n        total = 0\n        for x in self.items:\n            total += ____\n        return total\n\n    def names_over(self, limit):\n        found = []\n        for x in self.items:\n            if ____:\n                found.append(____)\n        return found\n",
            calls=["b = $box()\nb.total()", 'b = $box()\nb.add($part("A", 40))\nb.add($part("B", 55))\nb.add($part("C", 70))\nb.total()', 'b = $box()\nb.add($part("A", 40))\nb.add($part("B", 55))\nb.add($part("C", 70))\nb.names_over(50)', 'b = $box()\nb.add($part("A", 40))\nb.names_over(40)', 'a = $box()\nb = $box()\na.add($part("A", 1))\nb.total()'],
            hints=["Two classes. `$part` is the small one from Section 1. `$box` owns a list created in `__init__`.",
                   "`total` is an accumulator over `self.items`, adding each element's `$num`.",
                   "`names_over` builds a new list: for each element, if its `$num` is greater than `limit`, append its `name`."],
            explain="`$box` holds `$part` objects and answers by traversing them. `names_over(40)` excludes a value of exactly 40 because the rule is greater than, not at least.",
            variants=[dict(box="Team", part="Rep", num="quota"), dict(box="Pipeline", part="Deal", num="value"),
                      dict(box="MediaPlan", part="Placement", num="spend"), dict(box="Portfolio", part="Account", num="revenue")]))

    # ------------------------------------------------------------------ S5
    a.section("Recursion", "Solve a problem by having a function call itself on a smaller piece of it.")

    a.comp("rec", "Write a recursive function with a base case", prereqs=[S("1.meth")],
        recap="A recursive function calls itself on a smaller input. It needs a base case that answers directly, and every call must move towards that base case.",
        recap_code='def total(xs):\n    if xs == []:\n        return 0\n    return xs[0] + total(xs[1:])\n\nprint(total([4, 5, 6]))',
        pages=[("concept", "Smaller version of the same problem", """
The total of a list is its first item plus the total of the rest. "The rest" is a shorter list, so the same function can handle it.

Every recursive function has two parts:

- a **base case**: the smallest input, answered without recursing
- a **recursive case**: do one piece, call yourself on what remains

Without a base case the calls never stop and Python raises `RecursionError`. **Step** through this one and watch the calls stack up, then return.""",
             'def total(xs):\n    if xs == []:\n        return 0\n    return xs[0] + total(xs[1:])\n\nprint(total([300, 120, 80]))'),
            ("example", "Worked example: counting down", """
Compound growth, recursively: the value after `n` months is the value after `n - 1` months, times the factor. The base case is month 0.""",
             'def grow(start, factor, months):\n    if months == 0:\n        return start\n    return grow(start, factor, months - 1) * factor\n\nprint(grow(1000, 2, 3))')],
        predicts=['def count(n):\n    if n == 0:\n        return 0\n    return 1 + count(n - 1)\n\nprint(count(4))\nprint(count(0))',
                  'def show(n):\n    if n == 0:\n        return\n    print(n)\n    show(n - 1)\n\nshow(3)'],
        fam=dict(title="Recursive $fn",
            prompt="Write a **recursive** function `$fn($args)` that returns $what. Do not use a loop$extra.\n\n$ex",
            solution="$sol", guided="$gui", calls=["$t1", "$t2", "$t3", "$t4"],
            forbid=[("For", "Use recursion, not a `for` loop."), ("While", "Use recursion, not a `while` loop."), ("Pow", "Do not use `**`. Let the function call itself.")],
            forbid_calls=[("sum", "Do not use `sum`. Let the function call itself."), ("len", "Do not use `len`. Let the function call itself."), ("max", "Do not use `max`. Let the function call itself.")],
            hints=["Decide the base case first: for which input is the answer known without any work?",
                   "$h2", "$h3"],
            explain="$exp",
            variants=[dict(fn="total", args="xs", what="the sum of a list of numbers", extra=" or `sum`", ex="`total([3, 4, 5])` is `12`. `total([])` is `0`.",
                           sol="def total(xs):\n    if xs == []:\n        return 0\n    return xs[0] + total(xs[1:])\n",
                           gui="def total(xs):\n    if xs == []:\n        return ____\n    return xs[0] + ____\n",
                           t1="total([3, 4, 5])", t2="total([])", t3="total([10])", t4="total([1, -1, 2, -2, 7])",
                           h2="An empty list totals 0.", h3="Otherwise return `xs[0] + total(xs[1:])`. `xs[1:]` is the list without its first item.",
                           exp="The base case is the empty list. Each call handles one item and passes a shorter list on."),
                      dict(fn="count_items", args="xs", what="how many items a list has", extra=" or `len`", ex="`count_items([\"a\", \"b\"])` is `2`. `count_items([])` is `0`.",
                           sol="def count_items(xs):\n    if xs == []:\n        return 0\n    return 1 + count_items(xs[1:])\n", gui="",
                           t1='count_items(["a", "b"])', t2="count_items([])", t3="count_items([0])", t4="count_items([5, 5, 5, 5, 5, 5])",
                           h2="An empty list has 0 items.", h3="Otherwise the count is 1 plus the count of `xs[1:]`.",
                           exp="One item is counted per call. The slice `xs[1:]` shrinks the list until it is empty."),
                      dict(fn="power", args="base, n", what="`base` raised to the whole number `n` (0 or more)", extra=" or `**`", ex="`power(2, 5)` is `32`. `power(7, 0)` is `1`.",
                           sol="def power(base, n):\n    if n == 0:\n        return 1\n    return base * power(base, n - 1)\n", gui="",
                           t1="power(2, 5)", t2="power(7, 0)", t3="power(3, 1)", t4="power(10, 4)",
                           h2="Anything to the power 0 is 1.", h3="Otherwise return `base * power(base, n - 1)`.",
                           exp="Each call multiplies once and lowers `n` by one, so it reaches the base case `n == 0`."),
                      dict(fn="largest", args="xs", what="the largest number in a non-empty list", extra=" or `max`", ex="`largest([4, 9, 2])` is `9`. `largest([5])` is `5`.",
                           sol="def largest(xs):\n    if xs[1:] == []:\n        return xs[0]\n    rest = largest(xs[1:])\n    if xs[0] > rest:\n        return xs[0]\n    return rest\n", gui="",
                           t1="largest([4, 9, 2])", t2="largest([5])", t3="largest([-3, -8, -1])", t4="largest([7, 7, 1, 6])",
                           h2="A list with one item has that item as its largest. Test for it with `xs[1:] == []`.", h3="Otherwise find the largest of `xs[1:]` recursively, then return whichever is bigger: that or `xs[0]`.",
                           exp="The base case is a one-item list. Each call compares its first item with the best of the rest.")]))

    a.comp("nest", "Recurse through nested data", prereqs=[S("5.rec")],
        recap="Nested data has no fixed depth, so a loop alone cannot reach everything. Handle one level, and when an element is itself a list, call the function on it.",
        recap_code='def total(items):\n    result = 0\n    for item in items:\n        if isinstance(item, list):\n            result += total(item)\n        else:\n            result += item\n    return result\n\nprint(total([1, [2, [3]]]))',
        pages=[("concept", "When the data is nested", """
A budget list might contain numbers and also sub-lists for sub-teams, which contain their own sub-lists. You cannot know the depth in advance.

Recursion fits because the structure repeats: a list is made of numbers and smaller lists. Loop over one level. For a number, use it. For a list, call the same function on it.

`isinstance(item, list)` tells you which kind you have. This is tree traversal, and it comes back in data structures courses.""",
             'def total(items):\n    result = 0\n    for item in items:\n        if isinstance(item, list):\n            result += total(item)\n        else:\n            result += item\n    return result\n\nbudget = [500, [200, 150, [75, 25]], 50]\nprint(total(budget))'),
            ("example", "Worked example: nested dictionaries", """
Folders that contain campaigns and more folders. A value that is a dictionary is a sub-folder, so recurse into it. Anything else counts as one campaign.""",
             'def count_campaigns(folder):\n    count = 0\n    for name in folder:\n        if isinstance(folder[name], dict):\n            count += count_campaigns(folder[name])\n        else:\n            count += 1\n    return count\n\ntree = {"2026": {"Q1": {"welcome": 1, "winback": 1}, "Q2": {"launch": 1}}, "evergreen": 1}\nprint(count_campaigns(tree))')],
        predicts=['def depth(x):\n    if not isinstance(x, list):\n        return 0\n    best = 0\n    for item in x:\n        d = depth(item)\n        if d > best:\n            best = d\n    return best + 1\n\nprint(depth(5))\nprint(depth([1, 2]))\nprint(depth([1, [2, [3]]]))'],
        fam=dict(title="$fn over nested lists",
            prompt="Write a function `$fn(items)` that takes a list which may contain $things and other lists nested to any depth, and returns $what.\n\n$ex",
            solution="$sol", guided="$gui", calls=["$t1", "$t2", "$t3", "$t4"],
            hints=["Loop over one level. Each element is either a list or not.",
                   "When `isinstance(item, list)` is true, the answer for that element is `$fn(item)`.",
                   "$h3"],
            explain="$exp",
            variants=[dict(fn="total", things="numbers", what="the sum of every number at every depth", ex="`total([1, [2, [3, 4]], 5])` is `15`.",
                           sol="def total(items):\n    result = 0\n    for item in items:\n        if isinstance(item, list):\n            result += total(item)\n        else:\n            result += item\n    return result\n",
                           gui="def total(items):\n    result = 0\n    for item in items:\n        if isinstance(item, list):\n            result += ____\n        else:\n            result += ____\n    return result\n",
                           t1="total([1, [2, [3, 4]], 5])", t2="total([])", t3="total([[[[7]]]])", t4="total([10, [20, [30, [40, [50]]]], [], 5])",
                           h3="For a list add `total(item)`. For a number add `item`.", exp="Each call sums one level and hands every sub-list back to itself."),
                      dict(fn="count_all", things="values", what="how many non-list values there are at every depth", ex='`count_all(["a", ["b", ["c"]]])` is `3`.',
                           sol="def count_all(items):\n    count = 0\n    for item in items:\n        if isinstance(item, list):\n            count += count_all(item)\n        else:\n            count += 1\n    return count\n", gui="",
                           t1='count_all(["a", ["b", ["c"]]])', t2="count_all([])", t3="count_all([[], [[]], 1])", t4="count_all([1, [2, 3, [4, 5, [6]]], 7])",
                           h3="For a list add `count_all(item)`. For anything else add 1.", exp="Empty lists contribute nothing because their loop never runs."),
                      dict(fn="flatten", things="values", what="a single flat list of every non-list value, in order", ex="`flatten([1, [2, [3]], 4])` is `[1, 2, 3, 4]`.",
                           sol="def flatten(items):\n    flat = []\n    for item in items:\n        if isinstance(item, list):\n            flat += flatten(item)\n        else:\n            flat.append(item)\n    return flat\n", gui="",
                           t1="flatten([1, [2, [3]], 4])", t2="flatten([])", t3='flatten([["a"], [["b"]], "c"])', t4="flatten([[1, [2]], [[3, [4, [5]]]]])",
                           h3="For a list, extend your result with `flatten(item)`. For anything else, append it.", exp="The recursive call returns a flat list for the sub-list, which is joined on in order."),
                      dict(fn="biggest", things="numbers", what="the largest number at any depth. The input always contains at least one number", ex="`biggest([3, [9, [4]], 2])` is `9`.",
                           sol="def biggest(items):\n    best = None\n    for item in items:\n        if isinstance(item, list):\n            value = biggest(item)\n        else:\n            value = item\n        if value is not None and (best is None or value > best):\n            best = value\n    return best\n", gui="",
                           t1="biggest([3, [9, [4]], 2])", t2="biggest([[[-5]]])", t3="biggest([1, [2, [3, [40]]], 5])", t4="biggest([-3, [-1, []], -2])",
                           h3="Get one candidate per element: `biggest(item)` for a list, `item` otherwise. Keep the largest seen so far, starting from `None`.", exp="Starting from `None` instead of 0 keeps it correct when every number is negative, and an empty sub-list simply returns `None`.")]))

    a.comp("tree", "Use recursion inside a class to walk a tree of objects", prereqs=[S("5.nest"), S("4.holds")],
        recap="A tree node is an object that holds child nodes of the same class. A method answers for the whole subtree by combining its own value with the same method called on each child.",
        recap_code='class Node:\n    def __init__(self, value):\n        self.value = value\n        self.children = []\n\n    def total(self):\n        return self.value + sum(c.total() for c in self.children)\n\nroot = Node(1)\nroot.children.append(Node(2))\nprint(root.total())',
        pages=[("concept", "Objects that contain their own kind", """
An org chart, a folder tree, a category tree: each node holds children that are nodes too.

Composition and recursion meet here. `headcount()` on a manager is 1 plus `headcount()` of each report. A person with no reports has an empty list, the loop does nothing, and that is the base case. No `if` is needed.""",
             'class Person:\n    def __init__(self, name):\n        self.name = name\n        self.reports = []\n\n    def add(self, person):\n        self.reports.append(person)\n\n    def headcount(self):\n        count = 1\n        for person in self.reports:\n            count += person.headcount()\n        return count\n\nvp = Person("Vi")\nlead = Person("Lee")\nvp.add(lead)\nvp.add(Person("Mo"))\nlead.add(Person("Ana"))\nprint(vp.headcount())\nprint(lead.headcount())'),
            ("example", "Worked example: rolling numbers up a tree", """
Each category has its own spend and sub-categories. `total()` rolls the whole subtree up.""",
             'class Category:\n    def __init__(self, name, spend):\n        self.name = name\n        self.spend = spend\n        self.children = []\n\n    def add(self, child):\n        self.children.append(child)\n\n    def total(self):\n        amount = self.spend\n        for child in self.children:\n            amount += child.total()\n        return amount\n\npaid = Category("Paid", 100)\nsearch = Category("Search", 400)\npaid.add(search)\nsearch.add(Category("Brand", 150))\nprint(paid.total())')],
        predicts=['class N:\n    def __init__(self, v):\n        self.v = v\n        self.kids = []\n\n    def size(self):\n        n = 1\n        for k in self.kids:\n            n += k.size()\n        return n\n\na = N(1)\nb = N(2)\nc = N(3)\na.kids.append(b)\nb.kids.append(c)\nprint(a.size(), b.size(), c.size())'],
        fam=dict(title="A $cls tree",
            prompt="Write a class `$cls`. `$cls(name, $num)` stores both and starts with no children. `add(child)` attaches another `$cls` beneath it. `$m()` returns this node's `$num` plus the `$m()` of every child, to any depth. `count()` returns the number of nodes in the subtree, including this one.",
            solution="class $cls:\n    def __init__(self, name, $num):\n        self.name = name\n        self.$num = $num\n        self.children = []\n\n    def add(self, child):\n        self.children.append(child)\n\n    def $m(self):\n        amount = self.$num\n        for child in self.children:\n            amount += child.$m()\n        return amount\n\n    def count(self):\n        n = 1\n        for child in self.children:\n            n += child.count()\n        return n\n",
            guided="class $cls:\n    def __init__(self, name, $num):\n        self.name = name\n        self.$num = $num\n        self.children = []\n\n    def add(self, child):\n        self.children.append(child)\n\n    def $m(self):\n        amount = self.$num\n        for child in self.children:\n            amount += ____\n        return amount\n\n    def count(self):\n        n = ____\n        for child in self.children:\n            n += ____\n        return n\n",
            calls=['$cls("a", 5).$m()', '$cls("a", 5).count()', 'r = $cls("r", 10)\nb = $cls("b", 20)\nr.add(b)\nr.add($cls("c", 30))\nb.add($cls("d", 40))\nr.$m()', 'r = $cls("r", 10)\nb = $cls("b", 20)\nr.add(b)\nr.add($cls("c", 30))\nb.add($cls("d", 40))\n(r.count(), b.count())', 'r = $cls("r", 1)\nx = r\nfor i in range(6):\n    y = $cls("n", 1)\n    x.add(y)\n    x = y\nr.$m()'],
            hints=["Each node needs its own `children` list, created in `__init__`.",
                   "`$m` starts from the node's own `$num` and adds `child.$m()` for each child. That call is the recursion.",
                   "`count` has the same shape: start at 1 for this node, add `child.count()` for each child."],
            explain="A node with no children returns its own value because the loop body never runs. That empty loop is the base case.",
            variants=[dict(cls="Category", num="spend", m="total"), dict(cls="Territory", num="revenue", m="rollup"),
                      dict(cls="Folder", num="size", m="total_size"), dict(cls="Manager", num="quota", m="team_quota")]))

    a.project("pipeline", "Deal pipeline", """
You will build a small sales pipeline model in three stages: a base class, a subclass that changes one behaviour, and a container that traverses both kinds of deal.

Each stage starts from your own previous stage. Hints and the tutor are available. No reference solution is shown.""", [
        dict(title="Stage 1: a Deal", prompt="Write a class `Deal`. `Deal(company, value, probability)` stores all three. `weighted()` returns `value * probability`. `label()` returns the company, a colon and a space, then the weighted value: `\"Acme: 500.0\"`.",
             solution='class Deal:\n    def __init__(self, company, value, probability):\n        self.company = company\n        self.value = value\n        self.probability = probability\n\n    def weighted(self):\n        return self.value * self.probability\n\n    def label(self):\n        return self.company + ": " + str(self.weighted())\n',
             calls=['Deal("Acme", 1000, 0.5).weighted()', 'Deal("Acme", 1000, 0.5).label()', 'd = Deal("Birch", 400, 0.25)\n(d.company, d.value, d.probability, d.label())'],
             hints=["Three attributes set in `__init__`, then two methods.", "`weighted` returns `self.value * self.probability`.", "`label` should call `self.weighted()` and turn the result into text with `str(...)`."],
             explain="`label` reuses `weighted` instead of repeating the multiplication."),
        dict(title="Stage 2: a renewal is a deal", prompt="Keep `Deal`. Add a subclass `Renewal`. `Renewal(company, value, probability, years)` must use `super().__init__` for the first three and store `years`. Its `weighted()` returns the parent's weighted value multiplied by `years`. `label()` must not be redefined: the inherited one should already give the right text.",
             solution='class Deal:\n    def __init__(self, company, value, probability):\n        self.company = company\n        self.value = value\n        self.probability = probability\n\n    def weighted(self):\n        return self.value * self.probability\n\n    def label(self):\n        return self.company + ": " + str(self.weighted())\n\n\nclass Renewal(Deal):\n    def __init__(self, company, value, probability, years):\n        super().__init__(company, value, probability)\n        self.years = years\n\n    def weighted(self):\n        return super().weighted() * self.years\n',
             calls=['Renewal("Cedar", 1000, 0.5, 3).weighted()', 'Renewal("Cedar", 1000, 0.5, 3).label()', 'Deal("Acme", 1000, 0.5).label()', '"label" in vars(Renewal)', "issubclass(Renewal, Deal)"],
             require_calls=[("super", "Use `super()` so `Deal` does its part.")],
             hints=["`class Renewal(Deal):` and an `__init__` with four parameters after `self`.", "`super().__init__(company, value, probability)` then `self.years = years`.", "Override only `weighted`: `return super().weighted() * self.years`. The inherited `label` calls `self.weighted()`, which is now yours."],
             explain="`label` is inherited and calls `self.weighted()`. For a `Renewal` that is the overriding version, so the label changes without `label` being touched. That is polymorphism working through inheritance."),
        dict(title="Stage 3: the pipeline", prompt="Keep both classes. Add a class `Pipeline` that starts empty. `add(deal)` stores a deal. `forecast()` returns the sum of `weighted()` over all deals. `labels()` returns a list of every deal's `label()` in the order added. `best()` returns the company name of the deal with the highest weighted value (the pipeline will not be empty when it is called).",
             solution='class Deal:\n    def __init__(self, company, value, probability):\n        self.company = company\n        self.value = value\n        self.probability = probability\n\n    def weighted(self):\n        return self.value * self.probability\n\n    def label(self):\n        return self.company + ": " + str(self.weighted())\n\n\nclass Renewal(Deal):\n    def __init__(self, company, value, probability, years):\n        super().__init__(company, value, probability)\n        self.years = years\n\n    def weighted(self):\n        return super().weighted() * self.years\n\n\nclass Pipeline:\n    def __init__(self):\n        self.deals = []\n\n    def add(self, deal):\n        self.deals.append(deal)\n\n    def forecast(self):\n        total = 0\n        for deal in self.deals:\n            total += deal.weighted()\n        return total\n\n    def labels(self):\n        return [deal.label() for deal in self.deals]\n\n    def best(self):\n        top = self.deals[0]\n        for deal in self.deals:\n            if deal.weighted() > top.weighted():\n                top = deal\n        return top.company\n',
             calls=['p = Pipeline()\np.forecast()', 'p = Pipeline()\np.add(Deal("Acme", 1000, 0.5))\np.add(Renewal("Cedar", 400, 0.5, 3))\np.add(Deal("Birch", 800, 0.25))\np.forecast()', 'p = Pipeline()\np.add(Deal("Acme", 1000, 0.5))\np.add(Renewal("Cedar", 400, 0.5, 3))\np.labels()', 'p = Pipeline()\np.add(Deal("Acme", 1000, 0.5))\np.add(Renewal("Cedar", 400, 0.5, 3))\np.add(Deal("Birch", 800, 0.25))\np.best()', 'a = Pipeline()\nb = Pipeline()\na.add(Deal("Acme", 10, 1))\nb.forecast()'],
             hints=["`Pipeline` owns a list created in `__init__`.", "`forecast` and `labels` both loop over the deals and call a method on each. Neither needs to know whether a deal is a `Renewal`.", "`best`: keep the deal with the highest `weighted()` seen so far, starting from the first, and return its `company` at the end."],
             explain="`Pipeline` never checks a deal's class. It calls `weighted()` and `label()` and each object answers in its own way."),
    ])
    c["projects"]["proj.pipeline"]["detail"] = "Classes, inheritance and composition in one program"
    return a.finish()
