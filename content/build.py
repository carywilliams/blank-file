"""Build every course bundle, the degree map and the embedded harness source.

    python3 -I content/build.py

Writes public/curriculum/*.json and the manifest index.json that the app loads at start-up.
Fails (exit 1) if any code exercise's reference solution does not pass, any starter
already passes, any example does not run, any typed-answer item is rejected by the
app's own grader, or the degree map points at a lesson that does not exist."""
import os, sys, json, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dsl  # noqa: E402

ROOT = dsl.ROOT
MODULES = ["precalc", "python_fundamentals", "oop", "ai_intro", "sql_foundations"]


def js(obj):
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def main():
    courses = {}
    for name in MODULES:
        if not os.path.exists(os.path.join(HERE, name + ".py")):
            continue
        course = __import__(name).build()
        courses[course["id"]] = course
    wgu = None
    if os.path.exists(os.path.join(HERE, "wgu.py")):
        import wgu as wgu_mod
        wgu = wgu_mod.build(courses, dsl.ERRORS)
    if dsl.ERRORS:
        print("BUILD FAILED: %d problem(s)" % len(dsl.ERRORS))
        for e in dsl.ERRORS[:40]:
            print(" -", e)
        sys.exit(1)
    out = os.path.join(ROOT, "public", "curriculum")
    for cid, course in courses.items():
        with open(os.path.join(out, cid + ".json"), "w") as f:
            json.dump(course, f, ensure_ascii=False)
    with open(os.path.join(out, "wgu-bsaie.json"), "w") as f:
        json.dump(wgu, f, ensure_ascii=False)
    # The manifest is what the app reads at start-up. Adding a course means adding a file and one line here.
    order = [c for c in wgu["track"] if c in courses] + [c for c in courses if c not in wgu["track"]]
    with open(os.path.join(out, "index.json"), "w") as f:
        json.dump({"version": 1, "courses": [{"id": cid, "file": cid + ".json", "title": courses[cid]["title"]} for cid in order],
                   "degree": "wgu-bsaie.json"}, f, indent=1)
    with open(os.path.join(ROOT, "py", "harness.py")) as f:
        src = f.read()
    with open(os.path.join(ROOT, "public", "js", "harness-src.js"), "w") as f:
        f.write("App.HARNESS = " + js(src) + ";\n")
    merged = os.path.join(ROOT, "tests", ".courses.json")
    with open(merged, "w") as f:
        json.dump(courses, f)
    r = subprocess.run(["node", os.path.join(HERE, "check_answers.js"), merged], capture_output=True, text=True)
    os.remove(merged)
    print(r.stdout.strip() or r.stderr.strip())
    if r.returncode:
        sys.exit(1)
    for cid, course in courses.items():
        kinds = {}
        for i in course["items"].values():
            kinds[i["kind"]] = kinds.get(i["kind"], 0) + 1
        print("OK  %-10s sections=%d competencies=%d items=%d %s projects=%d" % (
            cid, len(course["sections"]), len(course["comps"]), len(course["items"]),
            " ".join("%s=%d" % kv for kv in sorted(kinds.items())), len(course["projects"])))


if __name__ == "__main__":
    main()
