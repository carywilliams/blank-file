/* A small client for Supabase's HTTP interfaces: email-and-password sign-in, table reads
   and upserts, and calls to edge functions. It uses fetch only, so the app has no
   third-party script dependency for its database. */
(function () {
  "use strict";
  var cfg = window.BLANKFILE_CONFIG || {}, KEY = "blankfile.v1.session";
  var base = String(cfg.supabaseUrl || "").replace(/\/+$/, ""), apikey = cfg.supabaseKey || "";
  var C = { configured: !!(base && apikey), session: null, listeners: [] }, refreshing = null;
  try { C.session = JSON.parse(window.localStorage.getItem(KEY) || "null"); } catch (e) {}
  function emit() { C.listeners.forEach(function (f) { try { f(C); } catch (e) {} }); }
  function keep(s) { C.session = s; try { if (s) window.localStorage.setItem(KEY, JSON.stringify(s)); else window.localStorage.removeItem(KEY); } catch (e) {} emit(); }
  C.onChange = function (f) { C.listeners.push(f); };
  Object.defineProperty(C, "user", { get: function () { return C.session ? C.session.user : null; } });

  function call(path, opts, token) {
    var headers = { apikey: apikey, Authorization: "Bearer " + (token || apikey) };
    if (opts.body !== undefined) headers["Content-Type"] = "application/json";
    Object.keys(opts.headers || {}).forEach(function (k) { headers[k] = opts.headers[k]; });
    return fetch(base + path, { method: opts.method || "GET", headers: headers, body: opts.body !== undefined ? JSON.stringify(opts.body) : undefined }).then(function (r) {
      return r.text().then(function (t) {
        var data = null; try { data = t ? JSON.parse(t) : null; } catch (e) { data = { message: t }; }
        if (!r.ok) { var err = new Error((data && (data.error_description || data.msg || data.message || data.error)) || ("Request failed (" + r.status + ")")); err.status = r.status; throw err; }
        return data;
      });
    });
  }
  function adopt(d) {
    if (!d || !d.access_token) return null;
    keep({ access_token: d.access_token, refresh_token: d.refresh_token, expires_at: Date.now() + (d.expires_in || 3600) * 1000, user: { id: d.user.id, email: d.user.email } });
    return C.session;
  }
  C.signUp = function (email, password) {
    return call("/auth/v1/signup", { method: "POST", body: { email: email, password: password } }).then(function (d) {
      return adopt(d) ? { signedIn: true } : { signedIn: false, message: "Account created. Confirm it from the email Supabase sent you, then sign in." };
    });
  };
  C.signIn = function (email, password) { return call("/auth/v1/token?grant_type=password", { method: "POST", body: { email: email, password: password } }).then(adopt); };
  C.signOut = function () {
    var t = C.session && C.session.access_token; keep(null);
    return t ? call("/auth/v1/logout", { method: "POST", body: {} }, t).catch(function () {}) : Promise.resolve();
  };
  /* A valid access token, refreshed when it is within a minute of expiring. */
  C.token = function () {
    if (!C.session) return Promise.reject(new Error("Not signed in"));
    if (C.session.expires_at - Date.now() > 60000) return Promise.resolve(C.session.access_token);
    if (!refreshing) {
      refreshing = call("/auth/v1/token?grant_type=refresh_token", { method: "POST", body: { refresh_token: C.session.refresh_token } }).then(function (d) { refreshing = null; return adopt(d).access_token; },
        function (err) { refreshing = null; if (err.status === 400 || err.status === 401) keep(null); throw err; });
    }
    return refreshing;
  };
  C.select = function (table, query) { return C.token().then(function (t) { return call("/rest/v1/" + table + "?" + query, {}, t); }); };
  C.upsert = function (table, rows, onConflict) {
    return C.token().then(function (t) {
      return call("/rest/v1/" + table + "?on_conflict=" + encodeURIComponent(onConflict), { method: "POST", body: rows, headers: { Prefer: "resolution=merge-duplicates,return=minimal" } }, t);
    });
  };
  C.remove = function (table, query) { return C.token().then(function (t) { return call("/rest/v1/" + table + "?" + query, { method: "DELETE", headers: { Prefer: "return=minimal" } }, t); }); };
  C.fn = function (name, body) { return C.token().then(function (t) { return call("/functions/v1/" + name, { method: "POST", body: body }, t); }); };
  App.Cloud = C;
})();
