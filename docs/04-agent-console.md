# 4. Agent Console — Chat With Agents, Approve Their Code, Redeploy

A password-protected page inside the deployed app (for example `/console`) that:

1. **Lists every agent** in `.claude/agents/` with its name, model and personality.
2. **Lets the user chat** with any agent. The Claude API is called **only from a Netlify Function**; the key lives in a Netlify environment variable.
3. **Lets an agent propose code changes.** Nothing is committed until the user reviews the diff and clicks **Approve**. Approval makes a Netlify Function commit to GitHub, and the push triggers a Netlify redeploy.

Sources: Claude API docs (Messages API, models, streaming, tool use), [Netlify Functions API](https://docs.netlify.com/build/functions/api/), [function limits](https://docs.netlify.com/build/functions/configuration/), [Background Functions](https://docs.netlify.com/build/functions/background-functions/), [Netlify Blobs](https://docs.netlify.com/build/data-and-storage/netlify-blobs/), [Netlify rate limiting](https://docs.netlify.com/manage/security/secure-access-to-sites/rate-limiting/), [GitHub REST: repository contents](https://docs.github.com/en/rest/repos/contents), [GitHub REST: Git database](https://docs.github.com/en/rest/git), [GitHub: fine-grained personal access tokens](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens).

## 4.1 Agent definitions

Each agent is a Markdown file with YAML frontmatter in `.claude/agents/` (the Claude Code subagent format) plus one CleanConnect field, `personality`:

```markdown
---
name: frontend-engineer
description: Builds accessible, mobile-first PWA screens for CleanConnect.
model: opus            # opus | sonnet | haiku | inherit | a full model ID
personality: Calm, precise, explains trade-offs in plain English; bilingual EN/ES.
tools: Read, Grep, Glob, Edit
---
You are the frontend engineer for CleanConnect... (system prompt)
```

**Model mapping** (done server-side):

| Frontmatter `model` | Claude API model ID |
|---|---|
| missing, `inherit`, `opus` | `claude-opus-5-5` (default) |
| `sonnet` | `claude-sonnet-5-5` |
| `haiku` | `claude-haiku-5-5` |
| a full ID such as `claude-fable-5-2` | used as-is if it is on an allow-list of model IDs |

**Listing:** a build step (`scripts/build-agents-manifest.mjs`) parses the frontmatter and writes `public/agents.json` with only `name`, `description`, `model` and `personality` — no system prompts in the browser. The full prompts are bundled with the functions via `included_files = [".claude/agents/*.md"]` in `netlify.toml` and read on the server. If `personality` is missing, show the `description`.

## 4.2 Request flow

```
Browser (/console)                       Netlify Functions                         External
──────────────────                       ─────────────────                         ────────
POST /api/console/login  ───────────►  console-login: verify password, set
                                        signed HttpOnly session cookie
GET  /agents.json (static)
POST /api/agent/chat  ──────────────►  agent-chat (streaming, ≤ 60 s):
  {agent, messages}                     check session + rate limit + daily budget
                                        load agent prompt, call Claude (stream)  ───►  Claude Messages API
  ◄── token stream (SSE) ────────────   if the agent calls propose_changes:
                                        validate → save proposal in Blobs
POST /api/agent/job  ───────────────►  agent-job-start (sync): auth, create job,
  (long tasks)                          invoke agent-job (background, ≤ 15 min) ───►  Claude Messages API
GET  /api/agent/job/:id (poll) ─────►  read job status/events from Blobs
GET  /api/proposals/:id  ───────────►  return files + diff vs current main
POST /api/proposals/:id/approve ────►  proposals-approve: re-auth, CSRF, re-validate,
                                        check base commit, create ONE commit     ───►  GitHub REST API
                                                                                       │ push to main
                                                                                       ▼
                                                                               Netlify build & deploy
```

## 4.3 Calling Claude from the chat function

- **SDK:** the official TypeScript SDK `@anthropic-ai/sdk`. Key from `process.env.ANTHROPIC_API_KEY`.
- **Streaming:** use `client.messages.stream(...)` and forward text deltas to the browser as Server-Sent Events. Streaming functions run up to **60 s** and return up to **20 MB**.
- **Thinking and effort:** `claude-opus-5-5` always uses adaptive thinking (omit `thinking` or send `{type: "adaptive"}`; `disabled` and `budget_tokens` return 400). Its effort default is `medium`; set `output_config: { effort: "medium" }` explicitly for chat and `"high"` for code-writing jobs.
- **Tool use:** give agents one client tool, `propose_changes`, with `strict: true`. Forced `tool_choice` (`any`/`tool`) returns 400 on Opus 5.5 and Sonnet 5.5 — use `tool_choice: auto` and tell the agent in the system prompt to call `propose_changes` when it wants to change code. Agents get **no** tools that touch the network, the database or secrets.
- **Refusals:** check `stop_reason` before reading content. Opus 5.5 and Sonnet 5.5 support server-side fallbacks (`betas: ["server-side-fallback-2026-07-01"]`, `fallbacks: "default"`); enable it and handle `stop_reason: "refusal"` gracefully in the UI.
- **Prompt caching:** keep the agent's system prompt and the tool list stable and first, so repeated chats reuse the cache.

Sketch (not production code — the platform agent must finish validation and error handling):

```ts
// netlify/functions/agent-chat.mts
import Anthropic from "@anthropic-ai/sdk";
import type { Config, Context } from "@netlify/functions";
import { requireSession, checkDailyBudget, loadAgent, saveProposal, validateProposal } from "./lib/console.mts";

const client = new Anthropic(); // reads ANTHROPIC_API_KEY

const proposeChanges = {
  name: "propose_changes",
  description: "Propose file changes for human review. Nothing is committed until a human approves.",
  strict: true,
  input_schema: {
    type: "object",
    additionalProperties: false,
    required: ["summary", "files"],
    properties: {
      summary: { type: "string" },
      files: {
        type: "array",
        items: {
          type: "object",
          additionalProperties: false,
          required: ["path", "action", "content"],
          properties: {
            path: { type: "string" },
            action: { type: "string", enum: ["create", "update", "delete"] },
            content: { type: "string" },
          },
        },
      },
    },
  },
};

export default async (req: Request, context: Context) => {
  const session = await requireSession(req);            // 401 if no valid console session
  await checkDailyBudget();                              // 429 if today's AI budget is spent
  const { agentName, messages } = await req.json();
  const agent = await loadAgent(agentName);              // reads .claude/agents/<name>.md server-side

  const stream = client.messages.stream({
    model: agent.modelId,                                // e.g. "claude-opus-5-5"
    max_tokens: 16000,
    system: agent.systemPrompt,
    output_config: { effort: "medium" },
    tools: [proposeChanges],
    messages,                                            // validated: roles, length, max turns
  });

  const encoder = new TextEncoder();
  const body = new ReadableStream({
    async start(controller) {
      const send = (event: string, data: unknown) =>
        controller.enqueue(encoder.encode(`event: ${event}\ndata: ${JSON.stringify(data)}\n\n`));
      stream.on("text", (text) => send("text", text));
      const final = await stream.finalMessage();
      for (const block of final.content) {
        if (block.type === "tool_use" && block.name === "propose_changes") {
          const result = validateProposal(block.input);  // allow-list, size, secret scan
          if (result.ok) send("proposal", { id: await saveProposal(agentName, block.input, session) });
          else send("proposal_rejected", result.errors);
        }
      }
      send("done", { stop_reason: final.stop_reason, usage: final.usage });
      controller.close();
    },
  });
  return new Response(body, { headers: { "content-type": "text/event-stream" } });
};

export const config: Config = {
  path: "/api/agent/chat",
  method: "POST",
  rateLimit: { windowLimit: 20, windowSize: 60, aggregateBy: ["ip"] },
};
```

## 4.4 Approve → commit → redeploy

1. The proposal is saved in Netlify Blobs (store `proposals`, **strong consistency**) with: id, agent, summary, files, **base commit SHA of `main` at proposal time**, status `pending`, creator session, created time, expiry (24 h).
2. The UI shows a **full diff** per file (fetch current file contents from GitHub server-side), the agent's summary, and warnings (for example "touches 9 files").
3. **Approve** (`POST /api/proposals/:id/approve`) — the function:
   - re-checks the session and a **CSRF token** (double-submit cookie or `SameSite=Strict` cookie + custom header);
   - re-runs **all** validation (never trust the earlier result);
   - checks `main` still points at the base SHA; if not, marks the proposal `stale` and asks the agent to re-propose (prevents overwriting someone else's change);
   - creates **one commit** with all files using the Git database API: create blobs → create a tree with `base_tree` = base commit's tree → create a commit with the agent name in the message (`agent(frontend-engineer): <summary>` + `Approved-by: console`) → update `refs/heads/main` with `force: false`;
   - marks the proposal `committed` with the commit SHA and writes an audit entry.
   - For a single-file change, `PUT /repos/{owner}/{repo}/contents/{path}` (with the file's current blob `sha`) also works, but those calls must run **one at a time** and each makes its own commit and deploy, so prefer the Git database API.
4. GitHub push → Netlify builds and deploys automatically (the repo is linked to the Netlify site). The console can show deploy status by polling the Netlify API with a read-only token, or simply link to the Deploys page.
5. **Reject** marks it `rejected`. Proposals are never auto-approved, including by other agents.

**Safer variant (recommended once there are real customers):** commit to a branch `agent/<proposal-id>` instead of `main`; Netlify builds a **branch deploy / Deploy Preview** to check on a phone; a second button **"Ship to production"** fast-forwards `main`. Same token permissions.

## 4.5 Security model

### Threats

| Threat | Example | Control |
|---|---|---|
| Stranger uses the console | Finds `/console` and burns the Claude budget or pushes code | Password gate + rate limits + daily budget |
| Stolen secrets | Key leaked in the JS bundle or logs | Secrets only in Function env vars; never logged; CSP; secret scanning |
| Over-powered token | Token can change other repos or settings | Fine-grained PAT, one repo, Contents only |
| Malicious or mistaken agent change | Agent edits the console's own security code, adds a dependency, exfiltrates data via new code | Path allow-list, human diff review, no auto-approve, CSP limits where new code can send data |
| Prompt injection | Text in a file or user message tells the agent to "also add this script" | Agents have no network tools; every change is a reviewed proposal; reviewer sees full diff |
| Replay / CSRF | Another site triggers Approve | SameSite=Strict cookie + CSRF token + POST only |

### Password gate

- Store only a **hash**: `CONSOLE_PASSWORD_HASH` = scrypt (Node `crypto.scrypt`) with a random salt; compare with `crypto.timingSafeEqual`. Use a long passphrase (16+ characters) and allow paste/password managers (WCAG 3.3.8).
- On success issue a session cookie: `HttpOnly; Secure; SameSite=Strict; Path=/; Max-Age=28800` (8 h), value = random session id + expiry, **HMAC-signed** with `SESSION_SECRET`. Every console function verifies it.
- **Rate-limit login** (for example 5 attempts per minute per IP with Netlify `rateLimit`) and add a growing delay after failures stored in Blobs.
- Optional extra layers: Netlify site password / team login protection on a separate console site (plan-dependent), or Supabase Auth with an `admin` role check in the function. A password gate is the minimum.

### GitHub token (fine-grained PAT)

Create at GitHub → Settings → Developer settings → Fine-grained tokens:
- **Resource owner:** the account that owns the repo. **Repository access:** *Only select repositories* → **this repository only**.
- **Permissions:** **Contents: Read and write** (required to create commits); **Metadata: Read** (automatically included). **Nothing else** — in particular **no Workflows** permission, so GitHub itself refuses any change under `.github/workflows`, and no Administration, Secrets or Actions permissions.
- **Expiration:** 90 days; put a calendar reminder to rotate. Store as `GITHUB_TOKEN` in Netlify env vars scoped to Functions.
- Use the token only in `proposals-approve` (and read-only diff fetching). Optionally enable **branch protection** on `main` that still allows this token's pushes, and require signed/linear history if desired.
- Upgrade path: a GitHub App installed on this one repo gives short-lived installation tokens instead of a long-lived PAT.

### Path allow-list (enforced server-side, twice: at proposal and at approval)

```ts
const ALLOW = [/^src\/.+/, /^public\/(?!_headers$|_redirects$).+/, /^docs\/.+\.md$/, /^tests\/.+/, /^index\.html$/, /^[a-z-]+\.html$/];
const DENY  = [/^netlify\//, /^netlify\.toml$/, /^\.github\//, /^\.claude\//, /^supabase\//, /^scripts\//,
               /(^|\/)package(-lock)?\.json$/, /(^|\/)pnpm-lock\.yaml$/, /(^|\/)yarn\.lock$/, /(^|\/)\.env/, /(^|\/)\.git\//];
```

Plus:
- Normalise and reject paths with `..`, leading `/`, backslashes, NUL, `%2e`, or that differ after normalisation.
- DENY wins over ALLOW. Default is deny.
- Limits: ≤ 20 files and ≤ 200 KB per file, ≤ 1 MB per proposal; text files only (UTF-8, no binary).
- **Secret scan** the content: reject anything matching `sb_secret_`, `sk-ant-`, `ghp_`, `github_pat_`, `sk_live_`, `rk_live_`, `whsec_`, private-key headers.
- Warn (don't block) on new external URLs, `<script src=`, `eval(`, `innerHTML =`, `fetch('http` so the reviewer looks twice.
- Changes to `.claude/agents/` (an agent changing its own or another agent's instructions) and to `supabase/migrations/` are **not** made through the console; a human edits those directly.

### Rate limits and spend limits

- Netlify `rateLimit` in each function's `config`: login 5/min/IP, chat 20/min/IP, job start 5/min/IP, approve 10/min/IP.
- **Daily budget** in the app: after each Claude response add `usage.input_tokens`/`output_tokens` × price to a counter in Blobs (key `budget/YYYY-MM-DD`); refuse new chats when it passes, for example, $5/day. Prices: Opus 5.5 $4/$20, Sonnet 5.5 $2/$10, Haiku 5.5 $0.10/$0.50 per million input/output tokens.
- Cap request size: max conversation turns, max characters per message, `max_tokens` per call.
- Set a **monthly spend limit** on the Anthropic workspace in the Claude Console as a last line of defence.

### No secrets in the browser — checklist

- [ ] `public/agents.json` has no prompts or keys.
- [ ] The build fails if the output bundle contains `sk-ant-`, `sb_secret_`, `github_pat_`, `sk_live_` (a grep step in CI).
- [ ] Function errors return generic messages; details go to function logs without request bodies or headers.
- [ ] The background function URL is public, so it **verifies a signed job token** too (see below).

## 4.6 Long agent jobs within Netlify's time limits

| Job length | Pattern |
|---|---|
| < ~50 s (most chats) | **Streaming sync function** (60 s). Stop politely near 50 s and offer "Continue" (send the conversation back for another turn). |
| 1–15 min (multi-step coding task, many files, several tool rounds) | **Background function** (15 min). `agent-job-start` (sync) authenticates, creates `jobs/<id>` in Blobs with status `queued`, signs a job token (HMAC of job id + expiry with `SESSION_SECRET`), then calls the background function URL with that token. The background function verifies the token, runs the Claude tool loop, appends progress events to `jobs/<id>/events`, and stores the final proposal. The browser polls `GET /api/agent/job/:id` every 2–3 s (strong-consistency reads). |
| > 15 min | **Checkpoint and chain:** save the conversation and step counter to Blobs every turn; when ~13 minutes have passed, enqueue the next background invocation that resumes from the checkpoint. Cap total steps (for example 3 chains) and require the user to click "Keep going" after that. |
| Scheduled maintenance (nightly report, dependency check) | Scheduled function (30 s) that only **starts** a background job. |

Notes:
- Background functions are **retried after 1 and then 2 more minutes on error** — make jobs **idempotent** (check the job status before starting; don't create duplicate proposals).
- Background functions **can't stream**; progress goes through Blobs (or Supabase Realtime if preferred).
- Inside a job use streaming Claude calls (`client.messages.stream(...).finalMessage()`) so large `max_tokens` don't hit HTTP timeouts; give the job a token ceiling (Claude **task budgets** beta on Opus 5.5, or count `usage` yourself).
- Netlify Blobs is last-write-wins: write each event to its own key (`jobs/<id>/events/<seq>`) instead of rewriting one big document from two places.
- Show the user clear states: queued → running (step 3 of ~8) → proposal ready → approved → deploying → live.

## 4.7 UI outline (mobile-first)

- **Agents tab:** cards with avatar initial, name, model badge (Opus/Sonnet/Haiku), personality line, "Chat" button.
- **Chat view:** streaming messages, "Stop" button, token/cost meter for the session, "Run as background job" toggle for big tasks.
- **Proposals tab:** list with status chips; detail page with per-file diff (additions/deletions, collapsible), warnings, **Approve** (primary) and **Reject**; disabled while validating; confirmation dialog naming the branch it will commit to.
- **Activity tab:** audit log (who approved what, commit SHA link, deploy link).
- Accessible: everything keyboard-operable, live regions announce streaming status politely, diffs readable by screen readers (prefix lines with "added"/"removed" text, not only color).

## 4.8 Build order for the platform agent

1. `console-login` + session helper + rate limits.
2. Agent manifest build step and the Agents tab.
3. `agent-chat` streaming with budget tracking (no tools yet).
4. `propose_changes` tool + validation library + unit tests (path traversal, deny list, secret scan).
5. Proposals storage, diff view, `proposals-approve` with Git database API, branch mode first.
6. Background jobs with polling.
7. Security review (see `05-testing-accessibility.md` → security tests) before giving the console URL to anyone.
