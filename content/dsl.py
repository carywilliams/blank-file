"""Tiny authoring DSL for courses. Content files call section()/comp()/project();
build.py turns the result into the JSON the app loads and validates every item
by really executing it through py/harness.py."""
import os, sys, json, re, sqlite3
from fractions import Fraction
from string import Template

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "py"))
import harness  # noqa: E402

SEP = harness.SEP
ERRORS = []


def T(s, p):
    return Template(s).substitute(p)


def fr(x):
    """A number as the exact text a learner would type: 3, -2, 3/4."""
    x = Fraction(x).limit_denominator(10 ** 9)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def new_course(cid, title, blurb, prefix="", subject="code"):
    """prefix keeps section and competency ids unique across courses (pc.s1.frac)."""
    return {"id": cid, "title": title, "blurb": blurb, "sep": SEP, "prefix": prefix, "subject": subject,
            "units": [], "sections": [], "comps": {}, "items": {}, "projects": {}, "diag": [], "datasets": {}}


class Author:
    def __init__(self, course):
        self.c = course
        self.sec = None

    def unit(self, uid, title):
        self.c["units"].append({"id": uid, "title": title, "sections": []})

    def section(self, title, goal):
        n = len(self.c["sections"]) + 1
        pre = self.c.get("prefix")
        self.sec = {"id": ("%s.s%d" % (pre, n)) if pre else "s%d" % n, "n": n, "title": title, "goal": goal, "comps": [], "project": None}
        self.c["sections"].append(self.sec)
        self.c["units"][-1]["sections"].append(self.sec["id"])

    # -- items -------------------------------------------------------------
    def _tests(self, fam, params, variant):
        chk = {"stdout": fam.get("check", "stdout") in ("stdout", "both"),
               "value": False, "vars": [T(n, params) for n in fam.get("vars") or []]}
        calls = variant.get("calls") or fam.get("calls")
        tests = []
        if calls:
            c2 = {"stdout": bool(fam.get("print")), "value": True, "vars": []}
            for call in calls:
                call = T(call, params)
                tests.append({"name": call, "pre": None, "call": call, "check": c2})
        elif fam.get("data"):
            tests.append({"name": "The data shown", "pre": None, "call": None, "check": chk})
            for k, alt in enumerate(variant.get("alt", []), 1):
                pre = T(fam["data"], {**params, **alt})
                tests.append({"name": "Different data %d" % k, "pre": pre, "call": None, "check": chk})
        else:
            tests.append({"name": "Program output", "pre": None, "call": None, "check": chk})
        return tests

    def _item(self, iid, comp, role, fam, variant, starter_body, where):
        params = {k: v for k, v in variant.items() if k not in ("alt", "calls", "alts", "stub")}
        data = T(fam["data"], params) if fam.get("data") else None
        head = (data + "\n" + SEP + "\n") if data else ""
        solution = head + T(fam["solution"], params).strip("\n")
        tests = self._tests(fam, params, variant)
        if data:
            for t in tests:
                if t["pre"] is not None and t["pre"].count("\n") != data.count("\n"):
                    ERRORS.append("%s: alt data block has a different line count" % iid)
        for t in tests:
            r = harness.run_case(solution, t)
            if r.get("problem") or r["error"]:
                ERRORS.append("%s: reference solution failed on %s: %s" % (iid, t["name"], r.get("error") or r.get("problem")))
                continue
            exp = {}
            if t["check"]["stdout"]:
                exp["stdout"] = harness._norm_out(r["stdout"])
            if t["check"]["value"]:
                exp["value"], exp["value_type"] = r["value"], r.get("value_type")
            if t["check"]["vars"]:
                exp["vars"], exp["types"] = r["vars"], r["types"]
                if r["missing"]:
                    ERRORS.append("%s: solution does not create %s" % (iid, r["missing"]))
            t["expect"] = exp
        spec = {"tests": tests}
        if fam.get("require"):
            spec["require"] = [{"node": n, "msg": m} for n, m in fam["require"]]
        if fam.get("forbid_calls"):
            spec["forbid_calls"] = [{"name": n, "msg": m} for n, m in fam["forbid_calls"]]
        if fam.get("require_calls"):
            spec["require_calls"] = [{"name": n, "msg": m} for n, m in fam["require_calls"]]
        if fam.get("forbid"):
            spec["forbid"] = [{"node": n, "msg": m} for n, m in fam["forbid"]]
        if fam.get("strict"):
            spec["strict_types"] = True
        starter = head + T(starter_body, params).strip("\n")
        if not harness.grade(solution, spec)["passed"]:
            ERRORS.append("%s: reference solution does not pass its own tests" % iid)
        if harness.grade(starter, spec)["passed"]:
            ERRORS.append("%s: starter code already passes (%s)" % (iid, where))
        for a in list(fam.get("alts", [])) + list(variant.get("alts", [])):
            g = harness.grade(head + T(a, params).strip("\n"), spec)
            if not g["passed"]:
                ERRORS.append("%s: alternative solution rejected: %s" % (iid, json.dumps(g)[:300]))
        hints = [T(h, params) for h in fam["hints"]]
        if len(hints) != 3:
            ERRORS.append("%s: needs exactly 3 hints" % iid)
        item = {"id": iid, "comp": comp, "kind": "write", "role": role,
                "title": T(fam["title"], params), "prompt": T(fam["prompt"], params),
                "starter": starter, "solution": solution, "explain": T(fam["explain"], params),
                "hints": hints, "spec": spec}
        self.c["items"][iid] = item
        return item

    def comp(self, key, title, *, prereqs=(), recap, recap_code="", pages, predicts=(), fam, debug=None):
        sec = self.sec
        cid = "%s.%s" % (sec["id"], key)
        n = "%d.%d" % (sec["n"], len(sec["comps"]) + 1)
        for p in prereqs:
            if p not in self.c["comps"]:
                ERRORS.append("%s: unknown prerequisite %s" % (cid, p))
        out_pages = []
        for kind, ptitle, md, code in pages:
            if code:
                r = harness._execute(code)
                if r["error"] and kind != "error-demo":
                    ERRORS.append("%s: page code fails: %s" % (cid, r["error"]))
            out_pages.append({"t": "example" if kind in ("example", "error-demo") else "concept", "title": ptitle, "md": md.strip(), "code": code.strip("\n") if code else ""})
        pids = []
        for i, code in enumerate(predicts):
            code = code.strip("\n")
            r = harness._execute(code)
            if r["error"] or not r["stdout"].strip():
                ERRORS.append("%s: predict %d invalid: %s" % (cid, i, r["error"]))
            pid = "%s.p%d" % (cid, i)
            self.c["items"][pid] = {"id": pid, "comp": cid, "kind": "predict", "role": "predict",
                                    "title": "Predict the output", "code": code,
                                    "prompt": "Read the program. Without running it, type exactly what it prints.",
                                    "explain": "", "hints": []}
            pids.append(pid)
        variants = fam["variants"]
        guided = self._item(cid + ".g", cid, "guided", fam, variants[0], fam["guided"], "guided")["id"]
        pool = []
        for i, v in enumerate(variants[1:], 1):
            stub = v.get("stub", fam.get("stub", ""))
            pool.append(self._item("%s.v%d" % (cid, i), cid, fam.get("role", "independent"), fam, v, stub, "stub")["id"])
        did = None
        if debug:
            did = self._item(cid + ".d", cid, "debug", {**fam, **{k: debug[k] for k in debug if k not in ("variant", "buggy")}},
                             variants[debug.get("variant", 1)], debug["buggy"], "buggy")["id"]
            self.c["items"][did]["title"] = "Fix it: " + self.c["items"][did]["title"]
        self.c["comps"][cid] = {"id": cid, "n": n, "section": sec["id"], "title": title, "prereqs": list(prereqs),
                                "recap": recap.strip(), "recapCode": recap_code.strip("\n"), "pages": out_pages,
                                "predicts": pids, "guided": guided, "debug": did, "pool": pool}
        sec["comps"].append(cid)
        if len(pool) < 3:
            ERRORS.append("%s: needs at least 3 independent variants" % cid)
        return cid

    # -- competencies without code: typed maths answers and concept quizzes -----
    def _register(self, key, title, prereqs, recap, pages, guided, pool, role_check=True):
        sec = self.sec
        cid = "%s.%s" % (sec["id"], key)
        n = "%d.%d" % (sec["n"], len(sec["comps"]) + 1)
        for p in prereqs:
            if p not in self.c["comps"]:
                ERRORS.append("%s: unknown prerequisite %s" % (cid, p))
        out_pages = [{"t": "example" if k == "example" else "concept", "title": t, "md": md.strip(), "code": ""} for k, t, md in pages]
        if len(pool) < 3:
            ERRORS.append("%s: needs at least 3 independent variants" % cid)
        self.c["comps"][cid] = {"id": cid, "n": n, "section": sec["id"], "title": title, "prereqs": list(prereqs),
                                "recap": recap.strip(), "recapCode": "", "pages": out_pages,
                                "predicts": [], "guided": guided, "debug": None, "pool": pool}
        sec["comps"].append(cid)
        return cid

    def mcomp(self, key, title, *, prereqs=(), recap, pages, fam, variants):
        """Maths competency. fam(**variant) returns title, prompt, parts, hints (3), explain and
        optionally method; the first variant becomes the guided item (method shown)."""
        cid = "%s.%s" % (self.sec["id"], key)
        ids = []
        for i, v in enumerate(variants):
            d = fam(**v)
            iid = cid + (".g" if i == 0 else ".v%d" % i)
            if len(d["hints"]) != 3:
                ERRORS.append("%s: needs exactly 3 hints" % iid)
            for part in d["parts"]:
                if part.get("type") not in ("number", "set", "expr", "ineq", "text") or "answer" not in part:
                    ERRORS.append("%s: bad answer part %r" % (iid, part))
            self.c["items"][iid] = {"id": iid, "comp": cid, "kind": "answer", "role": "guided" if i == 0 else "independent",
                                    "title": d["title"], "prompt": d["prompt"].strip(), "parts": d["parts"],
                                    "method": d.get("method", "") if i == 0 else "", "hints": d["hints"],
                                    "explain": d["explain"].strip(), "solution": d["explain"].strip()}
            ids.append(iid)
        return self._register(key, title, prereqs, recap, pages, ids[0], ids[1:])

    def qcomp(self, key, title, *, prereqs=(), recap, pages, questions):
        """Concept competency checked by single-choice questions: (prompt, options, correct index, explanation).
        The first question is the guided one; the rest form the independent pool."""
        cid = "%s.%s" % (self.sec["id"], key)
        ids = []
        for i, (prompt, options, correct, explain) in enumerate(questions):
            iid = cid + (".g" if i == 0 else ".v%d" % i)
            if not (0 <= correct < len(options)) or len(options) < 3 or len(set(options)) != len(options):
                ERRORS.append("%s: bad options" % iid)
            self.c["items"][iid] = {"id": iid, "comp": cid, "kind": "choice", "role": "guided" if i == 0 else "independent",
                                    "title": "Check your understanding" if i == 0 else title, "prompt": prompt.strip(), "options": options,
                                    "correct": correct, "hints": [], "explain": explain.strip(), "solution": options[correct]}
            ids.append(iid)
        return self._register(key, title, prereqs, recap, pages, ids[0], ids[1:])

    # -- SQL competencies: queries graded by their result on shown and hidden data ----
    def dataset(self, name, setup, alt, about):
        """Register a small database. setup and each alt are DROP/CREATE/INSERT scripts with the
        same tables; alt versions are the hidden data used to catch hard-coded answers."""
        tables = re.findall(r"CREATE TABLE (\w+)", setup)
        preview = []
        for t in tables:
            cols, rows = sql_run(setup, "SELECT * FROM " + t)
            preview.append({"table": t, "columns": cols, "rows": rows})
        for a in alt:
            if re.findall(r"CREATE TABLE (\w+)", a) != tables:
                ERRORS.append("dataset %s: hidden data has different tables" % name)
        self.c["datasets"][name] = {"setup": setup.strip(), "alt": [a.strip() for a in alt], "about": about.strip(), "preview": preview}

    def scomp(self, key, title, *, prereqs=(), recap, recap_sql, db, pages, fam):
        cid = "%s.%s" % (self.sec["id"], key)
        data = self.c["datasets"][db]
        out_pages = []
        for kind, ptitle, md, sql in pages:
            try:
                sql_run(data["setup"], sql)
            except Exception as e:
                ERRORS.append("%s: page query fails: %s" % (cid, e))
            out_pages.append({"t": "example" if kind == "example" else "concept", "title": ptitle, "md": md.strip(), "code": sql.strip(), "lang": "sql", "db": db})
        ids = []
        for i, v in enumerate(fam["variants"]):
            iid = cid + (".g" if i == 0 else ".v%d" % i)
            sol = T(fam["solution"], v).strip()
            ordered = bool(v.get("ordered", fam.get("ordered", False)))
            starter = T(fam["guided"], v).strip() if i == 0 else ""
            try:
                main = sql_run(data["setup"], sol)
                if not main[1]:
                    ERRORS.append("%s: reference query returns no rows on the shown data" % iid)
                others = [sql_run(a, sol) for a in data["alt"]]
                if others and all(sql_same(main, o, ordered) for o in others):
                    ERRORS.append("%s: hidden data gives the same result as the shown data" % iid)
            except Exception as e:
                ERRORS.append("%s: reference query fails: %s" % (iid, e))
            if starter:
                try:
                    if sql_same(sql_run(data["setup"], starter), main, ordered):
                        ERRORS.append("%s: starter already correct" % iid)
                except Exception:
                    pass
            hints = [T(h, v) for h in fam["hints"]]
            if len(hints) != 3:
                ERRORS.append("%s: needs exactly 3 hints" % iid)
            self.c["items"][iid] = {"id": iid, "comp": cid, "kind": "sql", "role": "guided" if i == 0 else "independent", "db": db,
                                    "title": T(fam["title"], v), "prompt": T(fam["prompt"], v).strip(), "starter": starter, "solution": sol,
                                    "ordered": ordered, "hints": hints, "explain": T(fam["explain"], v).strip()}
            ids.append(iid)
        cid = self._register(key, title, prereqs, recap, [], ids[0], ids[1:])
        self.c["comps"][cid]["pages"] = out_pages
        self.c["comps"][cid]["recapCode"] = recap_sql.strip()
        self.c["comps"][cid]["lang"] = "sql"
        self.c["comps"][cid]["db"] = db
        return cid

    def project(self, key, title, intro, stages):
        pid = "proj." + key
        ids, prev = [], None
        for i, st in enumerate(stages, 1):
            fam = {"title": st["title"], "prompt": st["prompt"], "data": st.get("data"), "solution": st["solution"],
                   "hints": st["hints"], "explain": st["explain"], "check": st.get("check", "stdout"),
                   "vars": st.get("vars"), "calls": st.get("calls"), "require": st.get("require"), "require_calls": st.get("require_calls")}
            variant = {**st.get("params", {}), "alt": st.get("alt", [])}
            starter = st.get("stub", "")
            if prev is not None and st.get("chain", True):
                prev_body = prev["solution"].split(SEP + "\n", 1)[1] if SEP in prev["solution"] else prev["solution"]
                starter = prev_body.rstrip("\n") + "\n\n" + starter
            it = self._item("%s.%d" % (pid, i), None, "project", fam, variant, starter, "project stub")
            it["project"] = pid
            it["stub"] = st.get("stub", "")
            it["chain"] = prev["id"] if prev is not None and st.get("chain", True) else None
            ids.append(it["id"])
            prev = it
        self.c["projects"][pid] = {"id": pid, "title": title, "intro": intro.strip(), "stages": ids, "section": self.sec["id"]}
        self.sec["project"] = pid

    def finish(self):
        for sec in self.c["sections"]:
            last = self.c["comps"][sec["comps"][-1]]
            self.c["diag"].append({"section": sec["id"], "item": last["pool"][-1]})
        return self.c


def sql_run(setup, query):
    """Run one query against a fresh in-memory database (SQLite at build time; the app uses DuckDB)."""
    con = sqlite3.connect(":memory:")
    try:
        con.executescript(setup)
        cur = con.execute(query.strip().rstrip(";"))
        cols = [d[0] for d in cur.description]
        return cols, [list(r) for r in cur.fetchall()]
    finally:
        con.close()


def sql_same(a, b, ordered):
    norm = lambda rows: [tuple(round(v, 6) if isinstance(v, float) else v for v in r) for r in rows]
    ra, rb = norm(a[1]), norm(b[1])
    if not ordered:
        key = lambda r: tuple((0, "") if v is None else (1, str(v)) for v in r)
        ra, rb = sorted(ra, key=key), sorted(rb, key=key)
    return len(a[0]) == len(b[0]) and ra == rb
