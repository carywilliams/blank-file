"""Local test server. Serves public/ and stands in for the three outside services so the
whole app can be exercised offline:
  /api/exec      the real grading harness under CPython (stand-in for Pyodide)
  /api/sql       SQLite (stand-in for DuckDB-Wasm, which loads from a CDN)
  /auth/v1, /rest/v1, /functions/v1    a small in-memory imitation of Supabase
  /fakepy/       a stand-in for pyodide.js, used to test worker start-up and the kill timer"""
import os, sys, json, re, sqlite3, uuid
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "py"))
import harness  # noqa: E402

FAKE = """
self.loadPyodide = function (opts) {
  return Promise.resolve({
    runPython: function (src) { return /sys.version/.test(src) ? "stand-in" : undefined; },
    globals: { get: function () { return function (payload) {
      if (/HANG_FOREVER/.test(payload)) { for (;;) {} }
      var x = new XMLHttpRequest(); x.open('POST', '/api/exec', false); x.send(payload); return x.responseText;
    }; } }
  });
};
"""
KEYS = {"learner_state": ["user_id"], "competencies": ["user_id", "comp_id"], "drafts": ["user_id", "item_id"]}
DB = {"users": {}, "tables": {}, "tutor": [], "fail_writes": False}


def run_sql(setup, sql):
    con = sqlite3.connect(":memory:")
    try:
        con.executescript(setup)
        cur = con.execute(sql)
        return {"columns": [d[0] for d in cur.description], "rows": [list(r) for r in cur.fetchall()]}
    except Exception as e:
        return {"error": str(e)}
    finally:
        con.close()


class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=os.path.join(ROOT, "public"), **k)

    def log_message(self, *a):
        pass

    def send(self, obj, status=200):
        out = b"" if obj is None else json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def uid(self):
        m = re.match(r"Bearer tok-(.+)", self.headers.get("Authorization", ""))
        return m.group(1) if m and m.group(1) in {u["id"] for u in DB["users"].values()} else None

    def session(self, user):
        return {"access_token": "tok-" + user["id"], "refresh_token": "ref-" + user["id"], "expires_in": 3600, "user": {"id": user["id"], "email": user["email"]}}

    def do_GET(self):
        u = urlparse(self.path)
        if u.path.startswith("/fakepy/"):
            out = FAKE.encode()
            self.send_response(200); self.send_header("Content-Type", "text/javascript"); self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)
            return
        if u.path == "/_fake/state":
            return self.send(DB)
        if u.path.startswith("/rest/v1/"):
            uid = self.uid()
            if not uid:
                return self.send({"message": "JWT missing or invalid"}, 401)
            q = parse_qs(u.query)
            rows = [r for r in DB["tables"].get(u.path.split("/")[-1], []) if r.get("user_id") == uid]
            if "order" in q:
                rows = sorted(rows, key=lambda r: r.get(q["order"][0].split(".")[0]) or "", reverse=q["order"][0].endswith(".desc"))
            if "limit" in q:
                rows = rows[:int(q["limit"][0])]
            return self.send(rows)
        return super().do_GET()

    def do_DELETE(self):
        u = urlparse(self.path); uid = self.uid()
        if not uid:
            return self.send({"message": "JWT missing or invalid"}, 401)
        t = u.path.split("/")[-1]; q = parse_qs(u.query)
        ids = re.findall(r'"([^"]+)"', q.get("item_id", [""])[0])
        DB["tables"][t] = [r for r in DB["tables"].get(t, []) if not (r.get("user_id") == uid and (not ids or r.get("item_id") in ids))]
        self.send(None, 204)

    def do_POST(self):
        u = urlparse(self.path)
        raw = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode()
        if u.path == "/api/exec":
            out = harness.api(raw).encode()
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)
            return
        body = json.loads(raw) if raw else {}
        if u.path == "/api/sql":
            return self.send(run_sql(body["setup"], body["sql"]))
        if u.path == "/_fake/set":
            DB.update(body); return self.send({"ok": True})
        if u.path == "/auth/v1/signup":
            if body["email"] in DB["users"]:
                return self.send({"msg": "User already registered"}, 422)
            DB["users"][body["email"]] = {"id": str(uuid.uuid4()), "email": body["email"], "password": body["password"]}
            return self.send(self.session(DB["users"][body["email"]]))
        if u.path == "/auth/v1/token":
            grant = parse_qs(u.query).get("grant_type", [""])[0]
            if grant == "password":
                user = DB["users"].get(body.get("email"))
                if not user or user["password"] != body.get("password"):
                    return self.send({"error_description": "Invalid login credentials"}, 400)
                return self.send(self.session(user))
            user = next((x for x in DB["users"].values() if "ref-" + x["id"] == body.get("refresh_token")), None)
            return self.send(self.session(user)) if user else self.send({"error_description": "Invalid Refresh Token"}, 400)
        if u.path == "/auth/v1/logout":
            return self.send(None, 204)
        uid = self.uid()
        if not uid:
            return self.send({"message": "JWT missing or invalid"}, 401)
        if u.path == "/functions/v1/tutor":
            DB["tutor"].append(body)
            return self.send({"text": "Which rows does your condition keep right now, and which should it keep?"})
        if u.path.startswith("/rest/v1/"):
            if DB["fail_writes"]:
                return self.send({"message": "service unavailable"}, 503)
            t = u.path.split("/")[-1]
            keys = KEYS.get(t, ["id"])
            table = DB["tables"].setdefault(t, [])
            for row in body:
                row.setdefault("user_id", uid)
                if row["user_id"] != uid:
                    return self.send({"message": "new row violates row-level security policy"}, 403)
                old = next((r for r in table if all(r.get(k) == row.get(k) for k in keys)), None)
                if old:
                    old.update(row)
                else:
                    table.append(row)
            return self.send(None, 201)
        self.send({"message": "not found"}, 404)


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1]) if len(sys.argv) > 1 else 8765), H).serve_forever()
