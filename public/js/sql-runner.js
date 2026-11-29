/* SQL execution and grading. Queries run in DuckDB compiled to WebAssembly, inside a
   worker in the browser. Grading is deterministic: the learner's query and the reference
   query are both run on the data shown and on hidden data, and the results are compared. */
(function () {
  "use strict";
  var VERSION = "1.29.0";
  var CDN = "https://cdn.jsdelivr.net/npm/@duckdb/duckdb-wasm@" + VERSION + "/+esm";
  var S = { status: "idle", detail: "", listeners: [] }, readyP = null, conn = null, chain = Promise.resolve();
  function set(status, detail) { S.status = status; S.detail = detail || ""; S.listeners.forEach(function (f) { try { f(S); } catch (e) {} }); }
  S.onChange = function (f) { S.listeners.push(f); };

  function start() {
    if (readyP) return readyP;
    if (window.__SQL_ENDPOINT__) { set("ready", "test endpoint"); return (readyP = Promise.resolve()); }
    set("loading", "Starting the SQL engine. The first start downloads about 35 MB and is cached after that.");
    readyP = import(CDN).then(function (duckdb) {
      return duckdb.selectBundle(duckdb.getJsDelivrBundles()).then(function (bundle) {
        var url = URL.createObjectURL(new Blob(['importScripts("' + bundle.mainWorker + '");'], { type: "text/javascript" }));
        var db = new duckdb.AsyncDuckDB(new duckdb.VoidLogger(), new Worker(url));
        return db.instantiate(bundle.mainModule, bundle.pthreadWorker).then(function () {
          URL.revokeObjectURL(url);
          return db.open({ query: { castBigIntToDouble: true, castDecimalToDouble: true } });
        }).then(function () { return db.connect(); });
      });
    }).then(function (c) { conn = c; set("ready", "DuckDB " + VERSION); }, function (err) {
      readyP = null; set("failed", "The SQL engine could not start (" + ((err && err.message) || err) + "). Check your connection and try again."); throw err;
    });
    return readyP;
  }
  S.start = function () { return start().catch(function () {}); };

  /* One value from an Arrow result as plain JSON: number, string or null. */
  function plain(v) {
    if (v === null || v === undefined) return null;
    if (typeof v === "number") return v;
    if (typeof v === "bigint") return Number(v);
    if (typeof v === "boolean") return v ? "true" : "false";
    if (v instanceof Date) return v.toISOString();
    var s = String(v);
    return s !== "" && !isNaN(Number(s)) && typeof v !== "string" ? Number(s) : s;
  }
  /* Only a single read-only statement is accepted, so a query cannot change the data. */
  function vet(sql) {
    var body = String(sql).replace(/--[^\n]*/g, " ").replace(/\/\*[\s\S]*?\*\//g, " ").replace(/'(?:[^']|'')*'/g, "''").trim().replace(/;\s*$/, "");
    if (!body) return "Write a query first.";
    if (body.indexOf(";") >= 0) return "Write one statement only. Remove the extra semicolon and anything after it.";
    if (!/^(select|with)\b/i.test(body)) return "The query must start with SELECT (or WITH). Statements that change data are not run here.";
    if (/____/.test(body)) return "Replace every ____ blank with your own SQL first.";
    return null;
  }
  function clean(sql) { return String(sql).trim().replace(/;\s*$/, ""); }

  function execNow(setup, sql) {
    if (window.__SQL_ENDPOINT__) {
      return fetch(window.__SQL_ENDPOINT__, { method: "POST", body: JSON.stringify({ setup: setup, sql: clean(sql) }) }).then(function (r) { return r.json(); });
    }
    return conn.query(setup).then(function () { return conn.query(clean(sql)); }).then(function (table) {
      var columns = table.schema.fields.map(function (f) { return f.name; });
      var rows = table.toArray().map(function (row) { var o = row.toJSON(); return columns.map(function (_, i) { return plain(Object.values(o)[i]); }); });
      return { columns: columns, rows: rows };
    }, function (err) { return { error: String((err && err.message) || err).replace(/^Error:\s*/, "") }; });
  }
  /* run(setup, sql) -> {columns, rows} or {error} or {unavailable}. Calls are serialised. */
  S.run = function (setup, sql) {
    var bad = vet(sql);
    if (bad) return Promise.resolve({ error: bad, rejected: true });
    var go = function () { return start().then(function () { return execNow(setup, sql); }, function () { return { unavailable: true, error: S.detail }; }); };
    chain = chain.then(go, go);
    return chain;
  };

  function key(v) { return v === null ? "\u0000null" : typeof v === "number" ? "n" + (Math.round(v * 1e6) / 1e6) : "s" + v; }
  function same(a, b, ordered) {
    if (a.columns.length !== b.columns.length) return "Your result has " + b.columns.length + " column" + (b.columns.length === 1 ? "" : "s") + "; " + a.columns.length + " " + (a.columns.length === 1 ? "is" : "are") + " expected.";
    if (a.rows.length !== b.rows.length) return "Your result has " + b.rows.length + " row" + (b.rows.length === 1 ? "" : "s") + "; " + a.rows.length + " " + (a.rows.length === 1 ? "is" : "are") + " expected.";
    var ra = a.rows.map(function (r) { return r.map(key).join("\u0001"); }), rb = b.rows.map(function (r) { return r.map(key).join("\u0001"); });
    if (ordered) { for (var i = 0; i < ra.length; i++) if (ra[i] !== rb[i]) return ra.slice().sort().join("\u0002") === rb.slice().sort().join("\u0002") ? "The right rows, in the wrong order. Row " + (i + 1) + " is the first out of place." : "Row " + (i + 1) + " does not match."; return null; }
    ra.sort(); rb.sort();
    for (var j = 0; j < ra.length; j++) if (ra[j] !== rb[j]) return "The rows do not match the expected result. Check the columns, their order, and the condition.";
    return null;
  }
  S.same = same; S.vet = vet;

  /* grade(item, dataset, sql) -> {passed, rejected?, tests:[{name, ok, error?, note?, expected?, got?}]} */
  S.grade = function (item, data, sql) {
    var bad = vet(sql);
    if (bad) return Promise.resolve({ passed: false, rejected: bad, tests: [] });
    var sets = [data.setup].concat(data.alt || []), tests = [];
    var step = function (i) {
      if (i >= sets.length) return Promise.resolve();
      var name = i === 0 ? "The rows shown" : "Other rows, same columns";
      return S.run(sets[i], item.solution).then(function (ref) {
        if (ref.unavailable) { tests.unavailable = ref.error; return; }
        if (ref.error) { tests.push({ name: name, ok: false, error: "The reference query failed: " + ref.error }); return step(i + 1); }
        return S.run(sets[i], sql).then(function (got) {
          if (got.unavailable) { tests.unavailable = got.error; return; }
          if (got.error) tests.push({ name: name, ok: false, error: got.error });
          else { var why = same(ref, got, item.ordered); tests.push({ name: name, ok: !why, note: why || "", expected: ref, got: got, hidden: i > 0 }); }
          return step(i + 1);
        });
      });
    };
    return step(0).then(function () {
      if (tests.unavailable) return { unavailable: true, error: tests.unavailable, tests: [] };
      return { passed: tests.length > 0 && tests.every(function (t) { return t.ok; }), tests: tests };
    });
  };
  App.Sql = S;
})();
