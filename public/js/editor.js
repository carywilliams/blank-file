/* A small code editor: a transparent textarea over a highlighted copy of the
   text. No external library, so it cannot fail to load. Tab indents, Shift+Tab
   outdents, Enter keeps indentation, Escape leaves the editor. */
(function () {
  "use strict";
  var KW = "False|None|True|and|as|assert|break|class|continue|def|del|elif|else|except|finally|for|from|global|if|import|in|is|lambda|nonlocal|not|or|pass|raise|return|try|while|with|yield";
  var BI = "print|len|range|int|float|str|bool|list|dict|round|sum|min|max|type|input|sorted|abs";
  var RE = new RegExp("([fFrRbB]{0,2}\"(?:\\\\.|[^\"\\\\])*\"?|[fFrRbB]{0,2}'(?:\\\\.|[^'\\\\])*'?)|(#.*$)|\\b(\\d+(?:\\.\\d+)?)\\b|\\b(" + KW + ")\\b|\\b(" + BI + ")\\b(?=\\()|(____)", "g");
  function esc(s) { return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
  function hlLine(line) {
    var out = "", last = 0, m;
    RE.lastIndex = 0;
    while ((m = RE.exec(line))) {
      if (m[0] === "") { RE.lastIndex++; continue; }
      out += esc(line.slice(last, m.index));
      var cls = m[1] ? "s" : m[2] ? "c" : m[3] ? "n" : m[4] ? "k" : m[5] ? "b" : "blank";
      out += '<span class="t-' + cls + '">' + esc(m[0]) + "</span>";
      last = m.index + m[0].length;
    }
    return out + esc(line.slice(last));
  }

  function create(host, opts) {
    opts = opts || {};
    var marks = { cur: null, err: null };
    host.classList.add("ed");
    host.innerHTML = '<div class="ed-gutter" aria-hidden="true"></div><div class="ed-scroll"><div class="ed-inner"><pre class="ed-hl" aria-hidden="true"></pre><textarea class="ed-ta" spellcheck="false" autocapitalize="off" autocomplete="off" autocorrect="off" wrap="off"></textarea></div></div>';
    var gutter = host.firstChild, pre = host.querySelector(".ed-hl"), ta = host.querySelector(".ed-ta");
    ta.id = opts.id || "code-" + Math.random().toString(36).slice(2, 8);
    ta.setAttribute("aria-label", opts.label || "Code editor");
    if (opts.readOnly) { ta.readOnly = true; host.classList.add("ed-ro"); }

    function render() {
      var lines = ta.value.split("\n"), n = Math.max(lines.length, opts.minLines || 3), h = "", g = "";
      for (var i = 0; i < n; i++) {
        var cls = (marks.cur === i + 1 ? " cur" : "") + (marks.err === i + 1 ? " err" : "");
        h += '<span class="ln' + cls + '">' + (i < lines.length ? hlLine(lines[i]) : "") + "\n</span>";
        g += '<span class="' + cls.trim() + '">' + (i + 1) + "</span>";
      }
      pre.innerHTML = h; gutter.innerHTML = g;
    }
    function insert(text) {
      ta.focus();
      var ok = false;
      try { ok = text === "" ? document.execCommand("delete") : document.execCommand("insertText", false, text); } catch (e) {}
      if (!ok) { ta.setRangeText(text, ta.selectionStart, ta.selectionEnd, "end"); changed(); }
    }
    function changed() { marks.cur = null; marks.err = null; render(); if (opts.onChange) opts.onChange(ta.value); }
    ta.addEventListener("input", changed);
    ta.addEventListener("keydown", function (e) {
      if (ta.readOnly) return;
      var v = ta.value, a = ta.selectionStart, b = ta.selectionEnd;
      if (e.key === "Escape") { ta.blur(); return; }
      if (e.key === "Tab") {
        e.preventDefault();
        var ls = v.lastIndexOf("\n", a - 1) + 1;
        if (a !== b || e.shiftKey) {
          var block = v.slice(ls, b), repl = e.shiftKey ? block.replace(/^ {1,4}/gm, "") : block.replace(/^/gm, "    ");
          ta.setSelectionRange(ls, b); insert(repl); ta.setSelectionRange(ls, ls + repl.length);
        } else insert("    ".slice((a - ls) % 4));
      } else if (e.key === "Enter" && !e.ctrlKey && !e.metaKey) {
        e.preventDefault();
        var start = v.lastIndexOf("\n", a - 1) + 1, line = v.slice(start, a), ind = (line.match(/^ */) || [""])[0];
        if (/:\s*(#.*)?$/.test(line)) ind += "    ";
        insert("\n" + ind);
      } else if (e.key === "Backspace" && a === b) {
        var st = v.lastIndexOf("\n", a - 1) + 1, before = v.slice(st, a);
        if (before.length && /^ +$/.test(before)) {
          e.preventDefault();
          var k = before.length % 4 || 4;
          ta.setSelectionRange(a - k, a); insert("");
        }
      }
    });
    ta.value = opts.value || "";
    render();
    return {
      el: host, textarea: ta,
      getValue: function () { return ta.value; },
      setValue: function (v) { ta.value = v; marks.cur = null; marks.err = null; render(); },
      mark: function (m) { marks.cur = m.cur || null; marks.err = m.err || null; render(); },
      focus: function () { ta.focus(); },
      setReadOnly: function (ro) { ta.readOnly = !!ro; host.classList.toggle("ed-ro", !!ro); }
    };
  }
  App.Editor = { create: create, highlight: function (code) { return code.split("\n").map(hlLine).join("\n"); } };
})();
