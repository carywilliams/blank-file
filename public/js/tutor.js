/* AI tutor. The page never holds a model API key: it sends the exercise context to a
   Supabase edge function, which adds the tutoring rules and calls the model with a key
   stored as a server-side secret. Signed-in users only. Every message counts as assistance. */
(function () {
  "use strict";
  var C = App.Cloud, T = { ready: false, note: "" };
  function refresh() {
    T.ready = C.configured && !!C.session && T.down !== true;
    T.note = !C.configured ? "The tutor needs the database connection, which is not configured for this site." : !C.session ? "Sign in (Progress page) to use the tutor." : T.down ? T.downNote : "";
  }
  T.init = function () { C.onChange(refresh); refresh(); return Promise.resolve(T.ready); };
  /* ctx: {task, code, result, competency, status, hintsShown, solution, weak, history:[{q,a}]} */
  T.ask = function (ctx, question, onText) {
    if (!T.ready) return Promise.reject({ code: "not_available", message: T.note });
    if (onText) onText("");
    return C.fn("tutor", { question: String(question).slice(0, 1500), context: { task: ctx.task, competency: ctx.competency, competency_status: ctx.status, hints_already_shown: ctx.hintsShown,
      learner_work: String(ctx.code || "").slice(0, 6000), latest_result: ctx.result, weak_competencies: ctx.weak, reference_solution_private: ctx.solution,
      earlier: (ctx.history || []).slice(-6) } }).then(function (r) { return (r && r.text) || ""; }, function (err) {
      if (err.status === 404 || err.status === 503) { T.down = true; T.downNote = "The tutor function is not set up on the server yet. See docs/DEPLOYING.md."; refresh(); throw { code: "not_granted", message: T.downNote }; }
      throw { code: err.status === 429 ? "rate_limited" : "failed", message: err.message };
    });
  };
  App.Tutor = T;
})();
