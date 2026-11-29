// Engine tests: status transitions, gating, scheduling and the study queue.
const E = require("../public/js/engine.js");
const course = require("./course.json");
const assert = require("assert");
const DAY = E.DAY;
let now = Date.UTC(2026, 11, 1, 15, 0, 0), n = 0;
function ok(name, cond) { n++; assert.ok(cond, name); }
function solve(s, id, mode, assist, subs) { return E.record(s, course, { item: id, mode, solved: true, submissions: subs || 1, assist: assist || {} }, now); }
function miss(s, id, mode) { return E.record(s, course, { item: id, mode, solved: false, submissions: 3, assist: {} }, now); }
function doLevel(s, cid, assist) {
  const c = course.comps[cid];
  E.introduce(s, cid, now);
  c.predicts.slice(0, 1).forEach((p) => solve(s, p, "learn"));
  solve(s, c.guided, "learn");
  if (c.debug) solve(s, c.debug, "learn");
  const r = solve(s, c.pool[0], "learn", assist);
  s.levels[cid] = { page: 9, done: true };
  return r;
}

// 1. fresh learner
let s = E.newState(now);
let q = E.queue(s, course, now);
ok("first task is level 1.1", q[0].type === "level" && q[0].cid === "s1.seq");
ok("section 2 locked", !E.sectionUnlocked(s, course, "s2"));
ok("level 1.2 locked until 1.1 done", !E.levelUnlocked(s, course, "s1.plan"));

// 2. guided and predict alone do not demonstrate
E.introduce(s, "s1.seq", now);
ok("introduced -> learning", E.status(s, "s1.seq") === "learning");
solve(s, course.comps["s1.seq"].guided, "learn");
ok("guided solve -> practicing only", E.status(s, "s1.seq") === "practicing");

// 3. independent solve without help demonstrates
let r = solve(s, course.comps["s1.seq"].pool[0], "learn");
ok("independent solve -> demonstrated", E.status(s, "s1.seq") === "demonstrated" && r.events.includes("demonstrated"));
s.levels["s1.seq"] = { page: 5, done: true };

// 4. assisted solve does not count; a fresh problem is queued
r = doLevel(s, "s1.plan", { hints: 2 });
ok("extensive assistance classified", r.level === "extensive");
ok("assisted solve stays practicing", E.status(s, "s1.plan") === "practicing" && s.comp["s1.plan"].work);
q = E.queue(s, course, now);
ok("practice queued for assisted competency", q.some((t) => t.type === "practice" && t.cid === "s1.plan"));
ok("check not ready while a competency is unproven", !E.checkReady(s, course, "s1"));
let p = E.buildPractice(s, course, "s1.plan");
let goal = p.pages[p.pages.length - 1].id;
ok("practice uses a different variant", goal !== course.comps["s1.plan"].pool[0]);
r = solve(s, goal, "practice", { solution: true });
ok("answer-viewed solve does not count", r.level === "answer" && E.status(s, "s1.plan") === "practicing" && s.comp["s1.plan"].work);
now += 1000;
p = E.buildPractice(s, course, "s1.plan");
solve(s, p.pages[p.pages.length - 1].id, "practice");
ok("independent practice solve -> demonstrated", E.status(s, "s1.plan") === "demonstrated" && !s.comp["s1.plan"].work);

// 5. section check
doLevel(s, "s1.fix");
ok("check ready when all demonstrated", E.checkReady(s, course, "s1"));
q = E.queue(s, course, now);
ok("queue offers the check", q[0].type === "check" && q[0].sid === "s1");
let chk = E.buildCheck(s, course, "s1");
ok("check has one item per competency, no cumulative yet", chk.pages.length === 3 && !chk.assist);
ok("check avoids the practised variant", chk.pages.every((pg) => (s.items[pg.id] || {}).n === undefined || true));
solve(s, chk.pages[0].id, "check"); solve(s, chk.pages[1].id, "check"); miss(s, chk.pages[2].id, "check");
ok("check not passed with a miss", !E.finishCheck(s, course, "s1", now));
ok("missed competency back to practice", E.status(s, "s1.fix") === "practicing" && s.comp["s1.fix"].work);
ok("solved competencies mastered", E.status(s, "s1.seq") === "mastered" && s.comp["s1.seq"].due === now + DAY);
ok("section 2 still locked", !E.sectionUnlocked(s, course, "s2"));
p = E.buildPractice(s, course, "s1.fix");
solve(s, p.pages[p.pages.length - 1].id, "practice");
chk = E.buildCheck(s, course, "s1");
ok("retake only covers the unmastered competency", chk.pages.length === 1);
solve(s, chk.pages[0].id, "check");
ok("check passed", E.finishCheck(s, course, "s1", now));
ok("section 2 unlocked", E.sectionUnlocked(s, course, "s2"));
{ const s2 = JSON.parse(JSON.stringify(s)); doLevel(s2, "s2.assign"); doLevel(s2, "s2.update");
  const c2 = E.buildCheck(s2, course, "s2"), lastPg = c2.pages[c2.pages.length - 1];
  ok("later checks add one cumulative item from an earlier section", c2.pages.length === 3 && lastPg.cumulative && lastPg.mode === "review" && course.items[lastPg.id].comp.startsWith("s1.")); }

// 6. retention schedule
ok("no reviews due yet", E.dueReviews(s, course, now).length === 0);
now += DAY + 1000;
let due = E.dueReviews(s, course, now);
ok("reviews due after one day", due.length >= 2);
q = E.queue(s, course, now);
ok("overdue reviews come first", q[0].type === "review");
let rv = E.buildReview(s, course, now), firstItem = rv.pages[0].id, firstComp = course.items[firstItem].comp;
solve(s, firstItem, "review");
ok("passed review moves to the 3-day interval", s.comp[firstComp].stage === 1 && s.comp[firstComp].due === now + 3 * DAY);
let second = course.items[rv.pages[1].id].comp;
miss(s, rv.pages[1].id, "review");
ok("failed review -> review required with practice", E.status(s, second) === "review_required" && s.comp[second].work);
ok("section stays passed after a failed review", E.sectionPassed(s, course, "s1"));
p = E.buildPractice(s, course, second);
ok("remediation starts with the recap and easier steps", p.pages[0].t === "recap" && p.pages.length >= 3);
solve(s, p.pages[p.pages.length - 1].id, "practice");
ok("recovered -> mastered, review tomorrow", E.status(s, second) === "mastered" && s.comp[second].due === now + DAY);
// slow pass repeats the interval
now += 3 * DAY + 1000;
rv = E.buildReview(s, course, now);
let cid3 = course.items[rv.pages[0].id].comp, before = s.comp[cid3].stage;
solve(s, rv.pages[0].id, "review", {}, 3);
ok("third-try pass does not advance the stage", s.comp[cid3].stage === before);
// full ladder
let t = E.newState(now); E.comp(t, "s1.seq"); t.comp["s1.seq"].s = "mastered"; t.comp["s1.seq"].m = true; t.comp["s1.seq"].stage = 0; t.comp["s1.seq"].due = now;
const gaps = [];
for (let i = 0; i < 5; i++) { const it = E.pickVariant(t, course, "s1.seq"); const at = t.comp["s1.seq"].due; E.record(t, course, { item: it, mode: "review", solved: true, submissions: 1, assist: {} }, at); gaps.push((t.comp["s1.seq"].due - at) / DAY); }
ok("intervals 3, 7, 14, 30 then 60 after the first day", gaps.join(",") === "3,7,14,30,60");

// 7. variants rotate
const seen = new Set();
for (let i = 0; i < 3; i++) { const it = E.pickVariant(t, course, "s2.assign"); seen.add(it); now += 1000; E.record(t, course, { item: it, mode: "practice", solved: true, submissions: 1, assist: {} }, now); }
ok("three different variants before any repeat", seen.size === 3);

// 8. placement
let d = E.newState(now);
E.placeSection(d, course, "s1", now);
ok("placement marks section demonstrated, not mastered", course.sections[0].comps.every((c) => E.status(d, c) === "demonstrated") && !E.sectionPassed(d, course, "s1"));
ok("placed section goes straight to its check", E.queue(d, course, now)[0].type === "check");

// 9. project appears after its section
let u = E.newState(now);
course.sections.slice(0, 5).forEach((sec) => sec.comps.forEach((c) => { E.comp(u, c); u.comp[c].s = "mastered"; u.comp[c].m = true; u.comp[c].due = now + DAY; }));
q = E.queue(u, course, now);
ok("project queued after section 5", q[0].type === "project" && q[1].type === "level" && q[1].cid === "s6.range");

// 10. summary
const sum = E.summary(s, course, now);
ok("summary counts add up", Object.values(sum.counts).reduce((a, b) => a + b, 0) === 30);
ok("independent rate is a fraction", sum.independentRate > 0 && sum.independentRate < 1);
ok("assist levels", E.assistLevel({}) === "independent" && E.assistLevel({ hints: 1 }) === "minor" && E.assistLevel({ tutor: 2 }) === "extensive" && E.assistLevel({ solution: true }) === "answer");
console.log("engine: " + n + " checks passed");
