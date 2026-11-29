/* Deterministic grading for typed maths answers and quiz choices. No language model
   is involved: numbers are compared numerically, expressions are compared by value at
   fixed sample points, sets ignore order. Works in the browser and in node (build). */
(function (root) {
  "use strict";
  var FUNCS = { sqrt: Math.sqrt, sin: Math.sin, cos: Math.cos, tan: Math.tan, ln: Math.log, exp: Math.exp, abs: Math.abs,
    log: function (v) { return Math.log(v) / Math.LN10; }, asin: Math.asin, acos: Math.acos, atan: Math.atan };
  var NAMES = Object.keys(FUNCS).concat(["pi"]).sort(function (a, b) { return b.length - a.length; });

  function clean(s) {
    return String(s).replace(/[−–—]/g, "-").replace(/[·×]/g, "*").replace(/÷/g, "/").replace(/π/g, "pi").replace(/√/g, "sqrt")
      .replace(/²/g, "^2").replace(/³/g, "^3").replace(/\*\*/g, "^").replace(/[$%\s]/g, "");
  }
  function tokenize(src) {
    if (/\d\s+\d/.test(String(src))) throw new Error("Write a mixed number as one fraction or a decimal, with no space inside it.");
    var s = clean(src), out = [], i = 0, m;
    while (i < s.length) {
      var ch = s[i];
      if ((m = /^(\d+\.?\d*|\.\d+)/.exec(s.slice(i)))) { out.push({ t: "num", v: parseFloat(m[1]) }); i += m[1].length; continue; }
      if (/[a-zA-Z]/.test(ch)) {
        var rest = s.slice(i).toLowerCase(), hit = null;
        for (var k = 0; k < NAMES.length; k++) if (rest.indexOf(NAMES[k]) === 0) { hit = NAMES[k]; break; }
        if (hit) { out.push(hit === "pi" ? { t: "num", v: Math.PI } : { t: "fn", v: hit }); i += hit.length; }
        else { out.push({ t: "var", v: ch }); i += 1; }
        continue;
      }
      if ("+-*/^()|".indexOf(ch) >= 0) { out.push({ t: ch }); i += 1; continue; }
      throw new Error("I cannot read the character “" + ch + "”.");
    }
    return out;
  }
  /* Recursive descent with implicit multiplication (2x, 3(x+1), x sqrt(2)). */
  function parse(src) {
    var tk = tokenize(src), p = 0;
    if (!tk.length) throw new Error("Nothing to read.");
    function peek() { return tk[p]; }
    function startsPrimary(t) { return t && (t.t === "num" || t.t === "var" || t.t === "fn" || t.t === "("); }
    function expr() { var n = term(); while (peek() && (peek().t === "+" || peek().t === "-")) { var op = tk[p++].t; n = { op: op, a: n, b: term() }; } return n; }
    function term() {
      var n = unary();
      for (;;) {
        var t = peek();
        if (t && (t.t === "*" || t.t === "/")) { p++; n = { op: t.t, a: n, b: unary() }; }
        else if (startsPrimary(t)) n = { op: "*", a: n, b: power() };
        else return n;
      }
    }
    function unary() { if (peek() && peek().t === "-") { p++; return { op: "neg", a: unary() }; } if (peek() && peek().t === "+") { p++; return unary(); } return power(); }
    function power() { var b = primary(); if (peek() && peek().t === "^") { p++; return { op: "^", a: b, b: unary() }; } return b; }
    function primary() {
      var t = tk[p++];
      if (!t) throw new Error("The expression ends too early.");
      if (t.t === "num") return { num: t.v };
      if (t.t === "var") return { v: t.v };
      if (t.t === "fn") { if (!peek() || peek().t !== "(") throw new Error("Put brackets after " + t.v + ", like " + t.v + "(…)."); p++; var a = expr(); close(")"); return { fn: t.v, a: a }; }
      if (t.t === "(") { var e = expr(); close(")"); return e; }
      if (t.t === "|") { var m = expr(); close("|"); return { fn: "abs", a: m }; }
      throw new Error("Unexpected “" + t.t + "”.");
    }
    function close(c) { if (!peek() || peek().t !== c) throw new Error("A bracket is not closed."); p++; }
    var tree = expr();
    if (p < tk.length) throw new Error("Unexpected “" + (tk[p].t === "var" || tk[p].t === "fn" ? tk[p].v : tk[p].t) + "”.");
    return tree;
  }
  function ev(n, env) {
    if ("num" in n) return n.num;
    if ("v" in n) { if (n.v === "e" && !(env && "e" in env)) return Math.E; if (!env || !(n.v in env)) throw new Error("The letter “" + n.v + "” does not belong in this answer."); return env[n.v]; }
    if (n.fn) return FUNCS[n.fn](ev(n.a, env));
    if (n.op === "neg") return -ev(n.a, env);
    var a = ev(n.a, env), b = ev(n.b, env);
    return n.op === "+" ? a + b : n.op === "-" ? a - b : n.op === "*" ? a * b : n.op === "/" ? a / b : Math.pow(a, b);
  }
  function value(src, env) { return ev(parse(src), env || null); }
  function near(a, b, tol) { return isFinite(a) && isFinite(b) && Math.abs(a - b) <= (tol != null ? tol : 1e-6 * Math.max(1, Math.abs(b))); }

  var SAMPLES = [0.7, 1.3, 2.1, -0.6, 3.4, -1.7, 0.25, 5.2];
  function sameExpr(got, want, vars) {
    var g = parse(got), w = parse(want), hits = 0;
    for (var i = 0; i < SAMPLES.length; i++) {
      var env = {};
      vars.forEach(function (name, k) { env[name] = SAMPLES[(i + 3 * k) % SAMPLES.length] + 0.11 * k; });
      var wv = ev(w, env), gv = ev(g, env);
      if (!isFinite(wv)) continue;
      if (!near(gv, wv, 1e-6 * Math.max(1, Math.abs(wv)))) return false;
      hits += 1;
    }
    return hits >= 3;
  }
  function ineq(src) {
    var s = String(src).replace(/≤/g, "<=").replace(/≥/g, ">=").replace(/=</g, "<=").replace(/=>/g, ">=");
    var m = /^(.+?)(<=|>=|<|>)(.+)$/.exec(s.replace(/\s/g, ""));
    if (!m) throw new Error("Write an inequality such as x > 3.");
    var left = m[1], op = m[2], right = m[3], flip = { "<": ">", ">": "<", "<=": ">=", ">=": "<=" };
    if (/^[a-zA-Z]$/.test(left)) return { v: left, op: op, c: value(right) };
    if (/^[a-zA-Z]$/.test(right)) return { v: right, op: flip[op], c: value(left) };
    throw new Error("Put the variable alone on one side, such as x > 3.");
  }

  /* part: {type, answer, tol?, exact?, vars?, accept?}. Returns {ok, error?, note?}; error means "could not read it". */
  function checkPart(part, input) {
    var raw = String(input == null ? "" : input).trim();
    if (!raw) return { ok: false, error: "Type an answer." };
    try {
      if (part.type === "number") {
        if (part.exact && /\d\.\d|\.\d/.test(raw)) return { ok: false, error: "Give an exact answer (a fraction, root or π), not a decimal." };
        if (/\d,\d/.test(raw)) return { ok: false, error: "Leave out thousands separators." };
        var got = value(raw), want = value(part.answer);
        if (near(got, want, part.tol)) return { ok: true };
        if (near(got, -want, part.tol) && want !== 0) return { ok: false, note: "Check the sign." };
        if (part.pct && (near(got * 100, want, part.tol) || near(got, want * 100, part.tol))) return { ok: false, note: "Right digits, wrong scale. Check whether a percentage or a decimal is wanted." };
        if (Math.abs(got - want) <= 0.02 * Math.max(1, Math.abs(want))) return { ok: false, note: "Close. Check the arithmetic or the rounding." };
        return { ok: false };
      }
      if (part.type === "set") {
        var wantList = part.answer.map(function (a) { return value(a); }).sort(function (a, b) { return a - b; });
        if (/^(none|nosolution|norealsolutions?|∅)$/i.test(raw.replace(/\s/g, ""))) return { ok: wantList.length === 0 };
        var gotList = raw.replace(/[a-zA-Z]\s*=/g, "").replace(/\band\b|\bor\b|;/gi, ",").split(",").filter(function (s) { return s.trim(); }).map(function (s) { return value(s); }).sort(function (a, b) { return a - b; });
        if (gotList.length !== wantList.length) return { ok: false, note: wantList.length ? "There " + (wantList.length === 1 ? "is 1 value" : "are " + wantList.length + " values") + " to find. Separate them with commas." : "" };
        return { ok: gotList.every(function (g, i) { return near(g, wantList[i], part.tol); }) };
      }
      if (part.type === "expr") {
        var body = raw.replace(/\s/g, "").replace(/^[a-zA-Z]\([a-zA-Z]\)=|^[a-zA-Z]=/, "");
        if (part.forbid && new RegExp(part.forbid).test(body.replace(/\s/g, ""))) return { ok: false, error: part.forbidMsg || "Simplify further." };
        return { ok: sameExpr(body, part.answer, part.vars || ["x"]) };
      }
      if (part.type === "ineq") {
        var gi = ineq(raw), wi = ineq(part.answer);
        if (gi.op === wi.op && near(gi.c, wi.c, part.tol)) return { ok: true };
        if (near(gi.c, wi.c, part.tol)) return { ok: false, note: "Right boundary. Check the direction of the sign, and whether the boundary itself is included." };
        return { ok: false };
      }
      if (part.type === "text") {
        var norm = raw.toLowerCase().replace(/[\s.]/g, "");
        return { ok: [part.answer].concat(part.accept || []).some(function (a) { return String(a).toLowerCase().replace(/[\s.]/g, "") === norm; }) };
      }
    } catch (e) { return { ok: false, error: e.message }; }
    return { ok: false, error: "Unknown answer type." };
  }
  /* inputs: array of strings, one per part. unreadable: nothing is counted as a submission. */
  function grade(item, inputs) {
    var parts = item.parts.map(function (p, i) { return checkPart(p, inputs[i]); });
    return { parts: parts, unreadable: parts.some(function (p) { return p.error; }), passed: parts.every(function (p) { return p.ok; }) };
  }

  /* Plain-text maths to HTML: x^2, x^(n+1), sqrt(…), pi, <=, >=, !=, ->, *, +-, inf. */
  function pretty(s) {
    var t = String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    t = t.replace(/&lt;=/g, "≤").replace(/&gt;=/g, "≥").replace(/!=/g, "≠").replace(/-&gt;/g, "→").replace(/\+-/g, "±")
      .replace(/\bsqrt\b/g, "√").replace(/\bpi\b/g, "π").replace(/\binf\b/g, "∞").replace(/\btheta\b/g, "θ").replace(/\bDelta\b/g, "Δ")
      .replace(/\s*\*\s*/g, "·");
    t = t.replace(/\^\(([^()]*(?:\([^()]*\)[^()]*)*)\)/g, "<sup>$1</sup>").replace(/\^(-?[A-Za-z0-9.π]+)/g, "<sup>$1</sup>")
      .replace(/_\(([^()]*)\)/g, "<sub>$1</sub>").replace(/_([A-Za-z0-9]+)/g, "<sub>$1</sub>");
    return t.replace(/-/g, "−");
  }

  var api = { parse: parse, value: value, sameExpr: sameExpr, checkPart: checkPart, grade: grade, pretty: pretty };
  root.App = root.App || {};
  root.App.MathCheck = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})(typeof window !== "undefined" ? window : globalThis);
