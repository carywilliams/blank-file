"""Execution and grading harness.

The same file runs in two places:
  - in the browser, inside Pyodide (loaded by the app's worker)
  - under CPython at build time, to compute expected results and validate
    every exercise against its reference solution

Entry point: api(json_string) -> json_string
"""
import sys, io, ast, json

SEP = "# ----- your code below this line -----"
FILE = "<your code>"
MAX_STEPS = 200000
MAX_TRACE = 400
MAX_OUT = 20000


class StepLimit(Exception):
    pass


def _no_input(*args):
    raise RuntimeError("input() is not used in this course. Use the variables provided instead.")


def _short(v, n=90):
    try:
        s = repr(v)
    except Exception:
        s = "<unprintable>"
    return s if len(s) <= n else s[: n - 1] + "…"


def _jsonable(v, depth=0):
    if depth > 8:
        return repr(v)
    if v is None or isinstance(v, (bool, int, str)):
        return v
    if isinstance(v, float):
        if v != v or v in (float("inf"), float("-inf")):
            return repr(v)
        return v
    if isinstance(v, (list, tuple)):
        return [_jsonable(x, depth + 1) for x in v]
    if isinstance(v, (set, frozenset)):
        try:
            return [_jsonable(x, depth + 1) for x in sorted(v)]
        except Exception:
            return sorted(repr(x) for x in v)
    if isinstance(v, dict):
        return {str(k): _jsonable(x, depth + 1) for k, x in v.items()}
    return repr(v)


def _eq(got, exp):
    if isinstance(exp, bool) or isinstance(got, bool):
        return type(got) is type(exp) and got == exp
    if isinstance(exp, (int, float)) and isinstance(got, (int, float)):
        return abs(got - exp) <= 1e-6 * max(1.0, abs(exp))
    if isinstance(exp, list) and isinstance(got, list):
        return len(got) == len(exp) and all(_eq(g, e) for g, e in zip(got, exp))
    if isinstance(exp, dict) and isinstance(got, dict):
        return got.keys() == exp.keys() and all(_eq(got[k], exp[k]) for k in exp)
    return type(got) is type(exp) and got == exp


def _norm_out(s):
    lines = [ln.rstrip() for ln in s.replace("\r\n", "\n").split("\n")]
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)


def _visible(name, value):
    if name.startswith("__") or name == "input":
        return False
    if isinstance(value, type(sys)):
        return False
    return True


def _snap(frame, out):
    scope = frame.f_code.co_name
    src = frame.f_globals if scope == "<module>" else frame.f_locals
    rows = []
    for k, v in list(src.items()):
        if not _visible(k, v):
            continue
        if callable(v) and not isinstance(v, type):
            rows.append([k, "function", "def " + k + "(...)"])
        else:
            rows.append([k, type(v).__name__, _short(v)])
    return {
        "line": frame.f_lineno,
        "scope": "main program" if scope == "<module>" else scope + "()",
        "vars": rows,
        "out": len(out.getvalue()),
    }


def _execute(code, call=None, trace=False, names=None):
    res = {"stdout": "", "error": None, "has_value": False, "value": None,
           "vars": {}, "types": {}, "missing": [], "steps": None}
    out = io.StringIO()
    env = {"__name__": "__main__", "input": _no_input}
    steps = []
    st = {"n": 0, "line": None}

    def tracer(frame, event, arg):
        if frame.f_code.co_filename != FILE:
            return None
        if event == "line":
            st["n"] += 1
            st["line"] = frame.f_lineno
            if st["n"] > MAX_STEPS:
                raise StepLimit()
            if trace and len(steps) < MAX_TRACE:
                steps.append(_snap(frame, out))
        return tracer

    try:
        compiled = compile(code, FILE, "exec")
    except SyntaxError as e:
        res["error"] = {"type": type(e).__name__, "msg": e.msg, "line": e.lineno,
                        "col": e.offset, "text": (e.text or "").rstrip("\n"), "phase": "syntax"}
        return res

    old = sys.stdout
    sys.stdout = out
    sys.settrace(tracer)
    try:
        exec(compiled, env)
        if call is not None:
            steps = call.strip().split("\n")          # setup statements, then the expression whose value is checked
            if len(steps) > 1:
                exec(compile("\n".join(steps[:-1]), "<test>", "exec"), env)
            v = eval(compile(steps[-1], "<test>", "eval"), env)
            res["value"] = _jsonable(v)
            res["value_type"] = type(v).__name__
            res["has_value"] = True
    except StepLimit:
        res["error"] = {"type": "StepLimit", "line": st["line"], "phase": "run",
                        "msg": "The program ran more than %d steps without finishing." % MAX_STEPS}
    except BaseException as e:  # includes SystemExit, KeyboardInterrupt
        line = None
        tb = e.__traceback__
        while tb is not None:
            if tb.tb_frame.f_code.co_filename == FILE:
                line = tb.tb_lineno
            tb = tb.tb_next
        msg = str(e)
        if isinstance(e, KeyError):
            msg = repr(e.args[0]) if e.args else msg
        res["error"] = {"type": type(e).__name__, "msg": msg, "line": line, "phase": "run"}
    finally:
        sys.settrace(None)
        sys.stdout = old

    text = out.getvalue()
    if len(text) > MAX_OUT:
        text = text[:MAX_OUT] + "\n... output cut off ..."
    res["stdout"] = text
    for name in names or []:
        if name in env:
            res["vars"][name] = _jsonable(env[name])
            res["types"][name] = type(env[name]).__name__
        else:
            res["missing"].append(name)
    if trace:
        rows = []
        for k, v in list(env.items()):
            if not _visible(k, v):
                continue
            if callable(v) and not isinstance(v, type):
                rows.append([k, "function", "def " + k + "(...)"])
            else:
                rows.append([k, type(v).__name__, _short(v)])
        steps.append({"line": None, "scope": "main program", "vars": rows, "out": len(out.getvalue())})
        res["steps"] = steps
        res["truncated"] = st["n"] > MAX_TRACE
    return res


def _swap(code, pre):
    """Replace the data block above SEP with another one of the same length."""
    if pre is None:
        return code, None
    if SEP not in code:
        return None, "missing_marker"
    head, tail = code.split(SEP, 1)
    want = head.count("\n")
    block = pre.rstrip("\n").split("\n")
    while len(block) < want:
        block.append("")
    return "\n".join(block) + "\n" + SEP + tail, None


def run_case(code, test):
    src, problem = _swap(code, test.get("pre"))
    if problem:
        return {"problem": problem}
    chk = test.get("check", {})
    return _execute(src, call=test.get("call"), names=chk.get("vars") or [])


def _static(code, spec):
    msgs = []
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return msgs
    nodes = {type(n).__name__ for n in ast.walk(tree)}
    calls = {n.func.id for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
    for r in spec.get("require", []):
        if r["node"] not in nodes:
            msgs.append(r["msg"])
    for r in spec.get("forbid", []):
        if r["node"] in nodes:
            msgs.append(r["msg"])
    for r in spec.get("forbid_calls", []):
        if r["name"] in calls:
            msgs.append(r["msg"])
    for r in spec.get("require_calls", []):
        if r["name"] not in calls:
            msgs.append(r["msg"])
    return msgs


def grade(code, spec):
    result = {"passed": False, "syntax": None, "static": [], "tests": [], "marker_missing": False}
    probe = _execute(code) if not spec.get("tests") else None
    if probe and probe["error"] and probe["error"].get("phase") == "syntax":
        result["syntax"] = probe["error"]
        return result
    result["static"] = _static(code, spec)
    strict = bool(spec.get("strict_types"))
    all_ok = True
    for t in spec.get("tests", []):
        r = run_case(code, t)
        if r.get("problem") == "missing_marker":
            result["marker_missing"] = True
            return result
        if r["error"] and r["error"].get("phase") == "syntax":
            result["syntax"] = r["error"]
            return result
        chk, exp = t.get("check", {}), t.get("expect", {})
        diffs = []
        if not r["error"]:
            if chk.get("stdout"):
                g, e = _norm_out(r["stdout"]), _norm_out(exp.get("stdout", ""))
                if g != e:
                    close = "".join(g.lower().split()) == "".join(e.lower().split())
                    diffs.append({"what": "output", "expected": e, "got": g, "close": close})
            if chk.get("value"):
                if not r["has_value"] or not _eq(r["value"], exp.get("value")):
                    diffs.append({"what": "return value", "expected": exp.get("value"), "got": r["value"]})
                elif strict and r.get("value_type") != exp.get("value_type"):
                    diffs.append({"what": "type of return value", "expected": exp.get("value_type"), "got": r.get("value_type")})
            for name in chk.get("vars") or []:
                if name in r["missing"]:
                    diffs.append({"what": "variable " + name, "expected": exp["vars"].get(name), "got": None, "missing": True})
                elif not _eq(r["vars"][name], exp["vars"].get(name)):
                    diffs.append({"what": "variable " + name, "expected": exp["vars"].get(name), "got": r["vars"][name]})
                elif strict and r["types"][name] != exp.get("types", {}).get(name):
                    diffs.append({"what": "type of " + name, "expected": exp["types"].get(name), "got": r["types"][name]})
        ok = not r["error"] and not diffs
        all_ok = all_ok and ok
        result["tests"].append({"name": t.get("name", ""), "ok": ok, "pre": t.get("pre"), "call": t.get("call"),
                                "diffs": diffs, "error": r["error"], "stdout": r["stdout"]})
    result["passed"] = all_ok and not result["static"] and bool(spec.get("tests"))
    return result


def api(payload):
    req = json.loads(payload)
    fn = req.get("fn")
    if fn == "run":
        out = _execute(req.get("code", ""), trace=bool(req.get("trace")))
    elif fn == "grade":
        out = grade(req.get("code", ""), req.get("spec", {}))
    elif fn == "ping":
        out = {"ok": True, "python": sys.version.split()[0]}
    else:
        out = {"error": {"type": "HarnessError", "msg": "unknown request"}}
    return json.dumps(out)
