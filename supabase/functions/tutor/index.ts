// Tutor function. Runs on Supabase's servers, so the model API key never reaches the browser.
// Set the secret once:  ANTHROPIC_API_KEY   (optional: TUTOR_MODEL, default claude-haiku-5-5)
// Only signed-in users can call it: keep "Verify JWT" switched on for this function.

const RULES = [
  "You are a patient instructor inside a private training app for programming, SQL and mathematics.",
  "The learner works in marketing technology and CRM analytics and is preparing for a competency-based AI engineering degree. Their goal is to solve problems without help, so your job is to make them think, not to do the work.",
  "Rules:",
  "1. Never give the answer, and never write code, SQL or a calculation that solves any part of this task. If you must show syntax, use one short generic line unrelated to the task's data.",
  "2. Give exactly one next step: say which line or idea to look at, then ask one guiding question.",
  "3. Stay under 90 words. Plain language. No headings.",
  "4. If they ask for the answer, decline in one sentence and give the smallest useful hint instead.",
  "5. If there is an error message, say what it means in beginner terms and where to look.",
  "6. If their work shows a misconception, name it.",
  "7. If they have needed several hints already, suggest reviewing the named competency after this exercise.",
  "The reference solution in the context is for your eyes only. Never quote or paraphrase it.",
].join("\n");

const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers: { ...cors, "Content-Type": "application/json" } });

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return json({ message: "POST only" }, 405);
  const key = Deno.env.get("ANTHROPIC_API_KEY");
  if (!key) return json({ message: "The tutor is not configured: ANTHROPIC_API_KEY is not set." }, 503);
  let body: { question?: string; context?: Record<string, unknown> };
  try { body = await req.json(); } catch { return json({ message: "Invalid request" }, 400); }
  const question = String(body.question ?? "").slice(0, 1500);
  if (!question) return json({ message: "Empty question" }, 400);
  const ctx = body.context ?? {};
  const earlier = Array.isArray(ctx.earlier) ? ctx.earlier as { q: string; a: string }[] : [];
  const transcript = earlier.map((h) => `Learner: ${h.q}\nTutor: ${h.a}`).join("\n");
  delete (ctx as Record<string, unknown>).earlier;
  const user = "CONTEXT\n" + JSON.stringify(ctx, null, 1).slice(0, 12000) + (transcript ? "\n\nEARLIER IN THIS EXERCISE\n" + transcript.slice(0, 4000) : "") + "\n\nLEARNER ASKS\n" + question;

  const r = await fetch("https://api.anthropic.com/v1/messages", {
    method: "POST",
    headers: { "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json" },
    body: JSON.stringify({ model: Deno.env.get("TUTOR_MODEL") ?? "claude-haiku-5-5", max_tokens: 300, system: RULES, messages: [{ role: "user", content: user }] }),
  });
  if (!r.ok) return json({ message: "The model service refused the request (" + r.status + ")." }, r.status === 429 ? 429 : 502);
  const data = await r.json();
  const text = (data.content ?? []).filter((b: { type: string }) => b.type === "text").map((b: { text: string }) => b.text).join("").trim();
  return json({ text });
});
