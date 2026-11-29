/* Build check: the app's own grader must accept every reference answer and reject a wrong one. */
const fs = require("fs"), M = require("../public/js/mathcheck.js");
const courses = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
let n = 0, bad = [];
for (const c of Object.values(courses)) for (const it of Object.values(c.items)) {
  if (it.kind !== "answer") continue; n++;
  const ref = it.parts.map(p => p.type === "set" ? (p.answer.length ? p.answer.join(", ") : "none") : String(p.answer));
  const g = M.grade(it, ref);
  if (!g.passed) bad.push(it.id + ": reference answer rejected " + JSON.stringify(g.parts));
  it.parts.forEach((p, i) => {
    const wrong = ref.slice();
    wrong[i] = p.type === "number" ? "(" + p.answer + ")+1" + (p.exact ? "" : "") : p.type === "set" ? p.answer.concat(["977"]).join(", ") : p.type === "expr" ? "(" + p.answer + ")+1" : p.type === "ineq" ? p.answer.replace(/[<>]=?/, m => m[0] === "<" ? ">" : "<") : "zzz";
    if (M.grade(it, wrong).passed) bad.push(it.id + ": wrong answer accepted for part " + i);
  });
  if (/\[\[[^\]]*$/.test(it.prompt)) bad.push(it.id + ": unclosed [[ in prompt");
}
if (bad.length) { console.log(bad.join("\n")); process.exit(1); }
console.log("answers: " + n + " items checked by the app grader");
