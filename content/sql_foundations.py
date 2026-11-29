"""SQL foundations: reading one table, combining tables, and how tables are keyed and
normalised. Queries are graded by comparing their result with a reference query on the
data shown and on hidden data. Original content on a small customers-and-orders database."""
import dsl


def script(tables):
    out = ["DROP TABLE IF EXISTS %s;" % name for name, _, _ in reversed(tables)]
    for name, cols, rows in tables:
        out.append("CREATE TABLE %s (%s);" % (name, ", ".join(cols)))
        vals = ", ".join("(" + ", ".join("NULL" if v is None else str(v) if isinstance(v, (int, float)) else "'%s'" % v for v in r) + ")" for r in rows)
        out.append("INSERT INTO %s VALUES %s;" % (name, vals))
    return "\n".join(out)


CUST = ["id INTEGER", "name VARCHAR", "city VARCHAR", "plan VARCHAR", "signup_month INTEGER"]
ORD = ["id INTEGER", "customer_id INTEGER", "amount INTEGER", "status VARCHAR", "month INTEGER"]
SHOWN = script([
    ("customers", CUST, [(1, "Ana", "Austin", "pro", 2), (2, "Bo", "Denver", "free", 5), (3, "Cy", "Austin", "team", 7), (4, "Dee", "Miami", "pro", 9), (5, "Eli", "Denver", "team", 11), (6, "Fay", "Miami", "free", 12)]),
    ("orders", ORD, [(101, 1, 120, "paid", 3), (102, 1, 80, "paid", 4), (103, 2, 45, "refunded", 6), (104, 3, 300, "paid", 8), (105, 3, 150, "refunded", 9),
                     (106, 4, 210, "paid", 10), (107, 5, 95, "paid", 11), (108, 5, 260, "paid", 12), (109, 1, 60, "refunded", 12)])])
HIDDEN = script([
    ("customers", CUST, [(1, "Gus", "Denver", "team", 1), (2, "Hal", "Austin", "pro", 3), (3, "Ivy", "Miami", "free", 6), (4, "Jo", "Austin", "free", 6), (5, "Kit", "Denver", "pro", 8), (6, "Lu", "Austin", "team", 10), (7, "Mo", "Miami", "pro", 12)]),
    ("orders", ORD, [(201, 2, 400, "paid", 3), (202, 2, 35, "refunded", 4), (203, 5, 110, "paid", 9), (204, 6, 75, "paid", 10), (205, 6, 500, "paid", 11),
                     (206, 6, 20, "refunded", 12), (207, 7, 130, "paid", 12), (208, 1, 90, "refunded", 2), (209, 1, 250, "paid", 5), (210, 5, 65, "paid", 10), (211, 3, 180, "refunded", 7)])])
ABOUT = """
Two tables from a small subscription business.

- `customers`: one row per customer. `plan` is `free`, `pro` or `team`. `signup_month` is 1 to 12.
- `orders`: one row per order. `customer_id` points at `customers.id`. `amount` is whole dollars. `status` is `paid` or `refunded`.

Your query is also run on a second set of rows with the same columns, so an answer that only fits the rows you can see will not pass."""


def tip(variants, key):
    """Third-tier hint text built from the clause each variant adds after the join."""
    for v in variants:
        clause = " ".join(v[key].split())
        v["h3"] = "No further clause is needed after the join." if not clause else "After the join add: `%s`." % clause
    return variants


def build():
    c = dsl.new_course("sql-found", "SQL foundations", "Query one table, combine tables, and reason about keys and table design.", prefix="sq", subject="sql")
    a = dsl.Author(c)
    S = lambda k: "sq.s%s" % k
    a.dataset("shop", SHOWN, [HIDDEN], ABOUT)
    a.unit("sq1", "Queries")

    # ------------------------------------------------------------------ S1
    a.section("Reading one table", "Choose columns, filter rows, sort, and summarise.")

    a.scomp("filter", "Select columns and filter rows", db="shop",
        recap="`SELECT` lists the columns you want, `FROM` names the table, `WHERE` keeps only the rows that pass a test. Text values go in single quotes.",
        recap_sql="SELECT name, plan\nFROM customers\nWHERE city = 'Austin'",
        pages=[("concept", "Columns, table, condition", """
A query describes the result you want, not the steps to get it.

- `SELECT` names the columns, in the order you want them.
- `FROM` names the table.
- `WHERE` is a test applied to each row. Rows that fail are dropped.

Text is compared with single quotes: `city = 'Austin'`. Numbers have none: `amount > 100`. Combine tests with `AND` and `OR`.

Press **Run** to see the result. Change the city and run it again.""", "SELECT name, plan\nFROM customers\nWHERE city = 'Austin'"),
               ("example", "Worked example: two conditions", """
Paid orders of at least $100. Both tests must hold, so they are joined with `AND`. With `OR`, an order passing either test would be kept.""", "SELECT id, amount\nFROM orders\nWHERE status = 'paid' AND amount >= 100")],
        fam=dict(title="Filter $table", prompt="Return `$cols` (in that order) from `$table` for $desc.",
            solution="SELECT $cols\nFROM $table\nWHERE $cond", guided="SELECT $cols\nFROM $table\nWHERE ____",
            hints=["Three clauses, in this order: `SELECT`, `FROM`, `WHERE`.", "The table is `$table` and the columns are `$cols`. What must be true of a row for it to be kept?", "The condition is `$cond`."],
            explain="`WHERE $cond` is checked for every row of `$table`; only the rows that pass are returned, with the columns `$cols`.",
            variants=[dict(table="customers", cols="name, city", cond="plan = 'pro'", desc="customers on the `pro` plan"),
                      dict(table="orders", cols="id, amount", cond="status = 'paid' AND amount > 100", desc="paid orders over $100"),
                      dict(table="customers", cols="name, plan", cond="city = 'Austin' OR city = 'Denver'", desc="customers in Austin or Denver"),
                      dict(table="orders", cols="id, customer_id", cond="status = 'refunded'", desc="refunded orders"),
                      dict(table="customers", cols="name, signup_month", cond="signup_month >= 6 AND plan <> 'free'", desc="customers who signed up in month 6 or later and are not on the `free` plan")]))

    a.scomp("sort", "Sort results and keep the top rows", db="shop", prereqs=[S("1.filter")],
        recap="`ORDER BY` sorts the result, ascending unless you add `DESC`. `LIMIT n` keeps the first n rows after sorting. Both come after `WHERE`.",
        recap_sql="SELECT id, amount\nFROM orders\nORDER BY amount DESC\nLIMIT 3",
        pages=[("concept", "Order is not guaranteed unless you ask", """
Without `ORDER BY`, a database may return rows in any order. If order matters, say so.

- `ORDER BY amount` sorts smallest first.
- `ORDER BY amount DESC` sorts largest first.
- `LIMIT 3` keeps the first three rows of the sorted result.

Clause order is fixed: `SELECT`, `FROM`, `WHERE`, `ORDER BY`, `LIMIT`. In these exercises the order of your rows is checked.""", "SELECT id, amount\nFROM orders\nORDER BY amount DESC\nLIMIT 3"),
               ("example", "Worked example: filter, then sort", """
The two cheapest paid orders. `WHERE` runs first, so refunded orders are gone before sorting and limiting.""", "SELECT id, amount\nFROM orders\nWHERE status = 'paid'\nORDER BY amount\nLIMIT 2")],
        fam=dict(title="Sort $table", ordered=True, prompt="Return `$cols` from `$table` for $desc. Row order is checked.",
            solution="SELECT $cols\nFROM $table\n$body", guided="SELECT $cols\nFROM $table\n$gbody",
            hints=["Decide which rows qualify first, then how to sort them, then how many to keep.", "Sorting is `ORDER BY` followed by the column. Add `DESC` for largest first.", "The clauses after `FROM $table` are: `$flat`."],
            explain="`$flat` filters first where there is a `WHERE`, then sorts, then keeps the leading rows.",
            variants=[dict(table="orders", cols="id, amount", desc="the three largest orders, largest first", body="ORDER BY amount DESC\nLIMIT 3", gbody="ORDER BY ____\nLIMIT ____", flat="ORDER BY amount DESC LIMIT 3"),
                      dict(table="customers", cols="name, city", desc="every customer, in alphabetical order of name", body="ORDER BY name", gbody="", flat="ORDER BY name"),
                      dict(table="orders", cols="id, amount", desc="the two smallest paid orders, smallest first", body="WHERE status = 'paid'\nORDER BY amount\nLIMIT 2", gbody="", flat="WHERE status = 'paid' ORDER BY amount LIMIT 2"),
                      dict(table="orders", cols="id, month, amount", desc="the four most recent orders: latest month first, and within a month the larger amount first", body="ORDER BY month DESC, amount DESC\nLIMIT 4", gbody="", flat="ORDER BY month DESC, amount DESC LIMIT 4"),
                      dict(table="customers", cols="name, signup_month", desc="the two customers who signed up earliest in the year, earliest first", body="ORDER BY signup_month\nLIMIT 2", gbody="", flat="ORDER BY signup_month LIMIT 2")]))

    a.scomp("group", "Summarise rows with GROUP BY", db="shop", prereqs=[S("1.filter")],
        recap="`GROUP BY` collapses rows that share a value into one row per group. `COUNT(*)`, `SUM`, `AVG`, `MIN` and `MAX` then describe each group. `HAVING` filters groups after they are formed.",
        recap_sql="SELECT status, COUNT(*), SUM(amount)\nFROM orders\nGROUP BY status",
        pages=[("concept", "One row per group", """
`GROUP BY plan` puts customers into piles by plan. Each pile becomes one row of the result, and an aggregate function says something about the pile: how many (`COUNT(*)`), the total (`SUM`), the average (`AVG`).

Every column in `SELECT` must either be in `GROUP BY` or be inside an aggregate.

`WHERE` filters rows before grouping. `HAVING` filters groups afterwards, and can use aggregates: `HAVING COUNT(*) >= 2`.""", "SELECT plan, COUNT(*)\nFROM customers\nGROUP BY plan"),
               ("example", "Worked example: WHERE and HAVING together", """
Customers with at least $200 of paid orders. `WHERE` removes refunded orders first. `HAVING` then keeps only the groups whose total is large enough.""", "SELECT customer_id, SUM(amount)\nFROM orders\nWHERE status = 'paid'\nGROUP BY customer_id\nHAVING SUM(amount) >= 200")],
        fam=dict(title="Group $table", prompt="From `$table`, return $desc. Columns in this order: `$cols`.",
            solution="SELECT $cols\nFROM $table\n$body", guided="SELECT $cols\nFROM $table\n$gbody",
            hints=["What defines a group here? That column goes in `GROUP BY` and in `SELECT`.", "The aggregate you need is `$agg`.", "After `FROM $table`: `$flat`."],
            explain="`$flat` forms one group per value and `$agg` summarises each group.",
            variants=[dict(table="customers", cols="plan, COUNT(*)", agg="COUNT(*)", desc="each plan with the number of customers on it", body="GROUP BY plan", gbody="GROUP BY ____", flat="GROUP BY plan"),
                      dict(table="orders", cols="status, SUM(amount)", agg="SUM(amount)", desc="each status with the total amount of its orders", body="GROUP BY status", gbody="", flat="GROUP BY status"),
                      dict(table="orders", cols="customer_id, COUNT(*)", agg="COUNT(*)", desc="each customer id that has two or more orders, with the number of orders", body="GROUP BY customer_id\nHAVING COUNT(*) >= 2", gbody="", flat="GROUP BY customer_id HAVING COUNT(*) >= 2"),
                      dict(table="orders", cols="month, MAX(amount)", agg="MAX(amount)", desc="each month that has paid orders, with the largest paid amount in that month", body="WHERE status = 'paid'\nGROUP BY month", gbody="", flat="WHERE status = 'paid' GROUP BY month"),
                      dict(table="customers", cols="city, MIN(signup_month)", agg="MIN(signup_month)", desc="each city with its earliest signup month", body="GROUP BY city", gbody="", flat="GROUP BY city")]))

    # ------------------------------------------------------------------ S2
    a.section("Combining tables", "Join related tables and summarise across them.")

    a.scomp("join", "Join two tables on a key", db="shop", prereqs=[S("1.filter")],
        recap="A join pairs each row of one table with the matching rows of another. `ON` states what matching means, normally a foreign key equal to a primary key. Short aliases keep column names unambiguous.",
        recap_sql="SELECT c.name, o.amount\nFROM orders o\nJOIN customers c ON o.customer_id = c.id",
        pages=[("concept", "Following a reference", """
`orders.customer_id` holds a customer's `id`. A **join** follows that reference so one result row can show the order and the customer's details together.

`FROM orders o JOIN customers c ON o.customer_id = c.id` reads: for each order, attach the customer whose id matches.

`o` and `c` are aliases. Write `c.name` and `o.amount` so it is clear which table a column comes from. A plain `JOIN` keeps only rows that have a match on both sides.""", "SELECT c.name, o.amount, o.status\nFROM orders o\nJOIN customers c ON o.customer_id = c.id"),
               ("example", "Worked example: join, then filter", """
After the join, columns of both tables are available to `WHERE`. This lists refunded orders with the customer's name and city.""", "SELECT c.name, c.city, o.amount\nFROM orders o\nJOIN customers c ON o.customer_id = c.id\nWHERE o.status = 'refunded'")],
        fam=dict(title="Join orders to customers", prompt="Return `$cols` (in that order) for $desc. Join `orders` to `customers`.",
            solution="SELECT $cols\nFROM orders o\nJOIN customers c ON o.customer_id = c.id$where", guided="SELECT $cols\nFROM orders o\nJOIN customers c ON ____$where",
            hints=["Start from `orders o` and join `customers c`.", "The matching rule is `o.customer_id = c.id`.", "$h3"],
            explain="Each order is paired with its customer through `o.customer_id = c.id`, then filtered.",
            variants=tip([dict(cols="c.name, o.amount", desc="every order: the customer's name and the order amount", where=""),
                      dict(cols="c.name, o.amount", desc="refunded orders only", where="\nWHERE o.status = 'refunded'"),
                      dict(cols="c.city, o.month", desc="orders over $100: the customer's city and the order month", where="\nWHERE o.amount > 100"),
                      dict(cols="c.name, c.plan, o.status", desc="orders placed by customers on the `pro` plan", where="\nWHERE c.plan = 'pro'"),
                      dict(cols="o.id, c.name", desc="paid orders placed in month 10 or later", where="\nWHERE o.status = 'paid' AND o.month >= 10")], "where")))

    a.scomp("left", "Keep unmatched rows with LEFT JOIN", db="shop", prereqs=[S("2.join")],
        recap="`LEFT JOIN` keeps every row of the left table. Where the right table has no match, its columns are `NULL`. Testing `IS NULL` on a right-table column finds the rows with no match.",
        recap_sql="SELECT c.name, o.id\nFROM customers c\nLEFT JOIN orders o ON o.customer_id = c.id",
        pages=[("concept", "The rows a plain join drops", """
A plain `JOIN` drops customers who have no orders, because there is nothing to pair them with. Often those are exactly the rows you want.

`FROM customers c LEFT JOIN orders o ON o.customer_id = c.id` keeps every customer. A customer with no orders appears once, with `NULL` in every `orders` column.

`NULL` means "no value". It is tested with `IS NULL`, never with `= NULL`.""", "SELECT c.name, o.id, o.amount\nFROM customers c\nLEFT JOIN orders o ON o.customer_id = c.id"),
               ("example", "Worked example: counting including zero", """
`COUNT(o.id)` counts only non-NULL values, so a customer with no orders gets 0. `COUNT(*)` would give 1, because the customer's own row is still there.""", "SELECT c.name, COUNT(o.id)\nFROM customers c\nLEFT JOIN orders o ON o.customer_id = c.id\nGROUP BY c.name")],
        fam=dict(title="LEFT JOIN from customers", prompt="Return $desc. Columns in this order: `$cols`. Start from `customers` so that no customer is lost.",
            solution="SELECT $cols\nFROM customers c\nLEFT JOIN orders o ON $on$tail", guided="SELECT $cols\nFROM customers c\n____ orders o ON $on$tail",
            hints=["`customers` must be the left table: `FROM customers c LEFT JOIN orders o ON ...`.", "The join condition is `$on`.", "$h3"],
            explain="The left join keeps every customer; unmatched ones carry `NULL` in the `orders` columns, which `IS NULL` and `COUNT(o.id)` both rely on.",
            variants=tip([dict(cols="c.name, o.id", desc="every customer with each of their order ids; customers without orders must still appear", on="o.customer_id = c.id", tail=""),
                      dict(cols="c.name", desc="the names of customers who have no orders at all", on="o.customer_id = c.id", tail="\nWHERE o.id IS NULL"),
                      dict(cols="c.name, COUNT(o.id)", desc="every customer with their number of orders, including customers with zero", on="o.customer_id = c.id", tail="\nGROUP BY c.name"),
                      dict(cols="c.name", desc="the names of customers who have no **paid** order (they may have refunded ones or none)", on="o.customer_id = c.id AND o.status = 'paid'", tail="\nWHERE o.id IS NULL"),
                      dict(cols="c.city, COUNT(o.id)", desc="every city with the number of orders placed by its customers, including cities with zero", on="o.customer_id = c.id", tail="\nGROUP BY c.city")], "tail")))

    a.scomp("joinagg", "Summarise across joined tables", db="shop", prereqs=[S("2.join"), S("1.group")],
        recap="Join first, then group. The grouping column can come from one table and the aggregated column from the other.",
        recap_sql="SELECT c.city, SUM(o.amount)\nFROM orders o\nJOIN customers c ON o.customer_id = c.id\nGROUP BY c.city",
        pages=[("concept", "Group by a column from the other table", """
Revenue by city needs both tables: `amount` lives in `orders`, `city` in `customers`.

Join them, then group the joined rows by `c.city` and total `o.amount`. The order of work is: `FROM` and `JOIN` build the rows, `WHERE` filters them, `GROUP BY` forms groups, `HAVING` filters groups, `ORDER BY` sorts.""", "SELECT c.city, SUM(o.amount)\nFROM orders o\nJOIN customers c ON o.customer_id = c.id\nGROUP BY c.city"),
               ("example", "Worked example: paid revenue by plan", """
The filter on `status` applies to the joined rows before grouping, so refunded orders never reach the totals.""", "SELECT c.plan, SUM(o.amount), COUNT(*)\nFROM orders o\nJOIN customers c ON o.customer_id = c.id\nWHERE o.status = 'paid'\nGROUP BY c.plan")],
        fam=dict(title="Summarise orders by customer attribute", prompt="Return $desc. Columns in this order: `$cols`.$note",
            solution="SELECT $cols\nFROM orders o\nJOIN customers c ON o.customer_id = c.id$tail", guided="SELECT $cols\nFROM orders o\nJOIN customers c ON o.customer_id = c.id\n____ BY ____",
            hints=["Join `orders` to `customers` first, exactly as in the join level.", "The grouping column is the first one in the required output.", "$h3"],
            explain="The join supplies the attribute to group by; the aggregate runs over the order rows in each group.",
            variants=tip([dict(cols="c.city, SUM(o.amount)", desc="each city with the total amount of all orders from its customers", tail="\nGROUP BY c.city", note=""),
                      dict(cols="c.plan, COUNT(*)", desc="each plan with the number of orders placed by customers on it", tail="\nGROUP BY c.plan", note=""),
                      dict(cols="c.name, SUM(o.amount)", desc="each customer whose paid orders total at least $200, with that total", tail="\nWHERE o.status = 'paid'\nGROUP BY c.name\nHAVING SUM(o.amount) >= 200", note=""),
                      dict(cols="c.name, SUM(o.amount)", desc="the one customer with the highest total of paid orders, with that total", tail="\nWHERE o.status = 'paid'\nGROUP BY c.name\nORDER BY SUM(o.amount) DESC\nLIMIT 1", note="", ordered=True),
                      dict(cols="c.city, MAX(o.amount)", desc="each city with its largest refunded order", tail="\nWHERE o.status = 'refunded'\nGROUP BY c.city", note="")], "tail")))

    # ------------------------------------------------------------------ S3
    a.unit("sq2", "Table design")
    a.section("Keys and normalisation", "Say what identifies a row, how tables refer to each other, and why data is split across tables.")

    a.qcomp("keys", "Identify primary and foreign keys",
        recap="A primary key is the column (or columns) whose value identifies exactly one row: unique and never empty. A foreign key is a column that holds another table's primary key value, linking the two.",
        pages=[("concept", "What identifies a row, and what points at one", """
- A **primary key** identifies each row of a table. No two rows share it and it is never `NULL`. In `customers` it is `id`.
- A **foreign key** is a column whose values are primary key values of another table. `orders.customer_id` is a foreign key to `customers.id`.

Names make poor keys: two customers can be called Ana. A key should be stable and meaningless, which is why generated ids are common.

A foreign key is what makes a join possible, and a database can enforce it: with the constraint in place, an order cannot refer to a customer that does not exist."""),
               ("example", "Worked example: reading a schema", """
`campaigns(id, name, channel)` and `sends(id, campaign_id, contact_id, sent_at)`.

- `campaigns.id` and `sends.id` are primary keys.
- `sends.campaign_id` is a foreign key to `campaigns.id`. `sends.contact_id` is a foreign key to a contacts table.
- One campaign has many sends. The "many" side holds the foreign key.

If `sends` used the pair `(campaign_id, contact_id)` as its key instead of `id`, that would be a **composite** primary key: two columns that identify a row together.""")],
        questions=[
            ("In `orders(id, customer_id, amount, status)`, which column is a foreign key?", ["`customer_id`", "`id`", "`amount`", "`status`"], 0, "`customer_id` holds values of `customers.id`. `id` is the table's own primary key."),
            ("Which property must a primary key have?", ["Each value appears in at most one row and is never NULL", "It must be a number", "It must be the first column", "It must be meaningful to people"], 0, "Uniqueness and non-null are the requirements. Type, position and meaning are not."),
            ("One customer can have many support tickets. Where does the foreign key go?", ["In `tickets`, pointing at `customers`", "In `customers`, pointing at `tickets`", "In both tables", "In neither; names are enough"], 0, "The many side carries the reference: each ticket row stores its customer's id."),
            ("Why is `email` a risky choice of primary key for a contacts table?", ["People change email addresses, and a key should be stable", "Emails are too long to store", "Text cannot be a key", "Emails are always NULL"], 0, "Other tables store the key as a foreign key. If it changes, every reference must change with it."),
            ("A table `enrolments(student_id, course_id, enrolled_on)` allows one row per student per course. Its natural primary key is:", ["The pair `(student_id, course_id)`", "`enrolled_on`", "`student_id` alone", "`course_id` alone"], 0, "Neither column is unique alone, but the combination is. That is a composite key."),
            ("What does a foreign key constraint prevent?", ["A row referring to a parent row that does not exist", "Two rows having the same amount", "Slow queries", "NULL in every column"], 0, "It enforces referential integrity: every reference must point at a real row."),
        ])

    a.qcomp("norm", "Explain why tables are normalised", prereqs=[S("3.keys")],
        recap="Normalisation stores each fact once. Repeating groups are split into rows (first normal form), facts about part of a key are moved out (second), and facts about a non-key column are moved out (third). The pay-off is that an update happens in one place.",
        pages=[("concept", "Each fact in one place", """
A single wide table that repeats the customer's city on every order invites trouble: change the city in one row and the data now disagrees with itself.

Normalisation removes that repetition in steps.

- **First normal form**: one value per cell, no repeating columns such as `phone1`, `phone2`.
- **Second normal form**: with a composite key, every other column depends on the whole key, not part of it.
- **Third normal form**: non-key columns depend on the key only, not on each other. If `city` determines `region`, `region` belongs in a table keyed by city.

The result is more tables linked by foreign keys, and joins to bring them back together."""),
               ("example", "Worked example: splitting a wide table", """
`orders_wide(order_id, customer_name, customer_city, product, amount)`.

The customer's city is repeated on every one of their orders. Split it:

- `customers(id, name, city)`
- `orders(id, customer_id, product, amount)`

Now a customer's city is stored once. Moving cities is one update, and a customer can exist before placing any order.""")],
        questions=[
            ("A table has columns `phone1`, `phone2`, `phone3`. Which normal form does this break?", ["First normal form", "Second normal form", "Third normal form", "None"], 0, "Repeating columns for the same kind of value break first normal form. The fix is one row per phone number in a separate table."),
            ("`orders(order_id, customer_id, customer_city)` stores the customer's city on each order. The main risk is:", ["The same city is stored many times and can become inconsistent", "The table has too few columns", "Queries become impossible", "Primary keys stop working"], 0, "Duplicated facts can be updated in one row and not another. This is an update anomaly."),
            ("In `order_lines(order_id, product_id, quantity, product_name)` with key `(order_id, product_id)`, `product_name` depends only on `product_id`. This breaks:", ["Second normal form", "First normal form", "Nothing", "The foreign key"], 0, "A non-key column depends on part of a composite key. Move `product_name` to a products table."),
            ("`customers(id, city, region)` where the city always determines the region breaks:", ["Third normal form", "First normal form", "Second normal form", "Nothing"], 0, "`region` depends on `city`, a non-key column. That transitive dependency is what third normal form removes."),
            ("What is the usual cost of normalising?", ["More joins are needed to read related data together", "Data is duplicated more", "Updates must be repeated in many rows", "Keys are no longer needed"], 0, "Facts live in separate tables, so reading them together means joining. Reporting systems sometimes denormalise for that reason."),
        ])
    return a.finish()
