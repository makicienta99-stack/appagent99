# CleanConnect — Expert Roster (Agent Team)

**Decision:** CleanConnect is a PWA on Netlify. It has a static front end, and Netlify Functions handle every call that needs a secret: Claude, GitHub, Stripe, and privileged Supabase calls. Supabase is the managed database and auth service. There are **no other servers**.

This file names the experts (agents) needed to design, build, test and deploy CleanConnect and to run its Agent Console. Each one becomes a file in `.claude/agents/<slug>.md` (see [04-agent-console.md §4.1](04-agent-console.md) for the frontmatter format, including the `personality` field the console shows). Section 2 defines the skills and shows which agents share each one. Shared skills are good candidates for `.claude/skills/<skill-id>/SKILL.md` files, so the knowledge is written once and every agent that needs it loads it.

---

## 1. The roster

**Required roles (11).** These were adapted from the Beach Day template. The Open-Meteo API expert becomes the **Supabase integration expert**, because Supabase is CleanConnect's one core outside API.

| # | Agent (slug) | Role | One-line job | Model | Proposes code? |
|---|---|---|---|---|---|
| 1 | `orchestrator` | Orchestrator | Runs the team. Turns each request into a plan, routes every slice to the right agent with a handoff brief, tracks status and decides when a slice is done. | opus | No |
| 2 | `agent-builder` | Meta agent | Writes, tests and improves the agent definitions and shared skills. Finds gaps in the team and closes them. | opus | Drafts only (see 3.2) |
| 3 | `software-architect` | Software architect | Owns the system design: front end ↔ Functions ↔ Supabase ↔ Stripe boundaries, data model, folder layout, ADRs, and staying inside the free tiers. | opus | Docs, ADRs |
| 4 | `supabase-integration-expert` | API integration expert (Supabase) | Builds the Supabase layer: schema, migrations, Row Level Security policies, Auth (magic link, phone OTP, Google), Storage, and the `supabase-js` calls from the browser and Functions. | sonnet | Yes (migrations are applied by a human) |
| 5 | `mobile-pwa-expert` | Mobile / PWA expert | Builds the installable, offline-tolerant mobile front end: manifest, icons, service worker, install prompts for iPhone and Android, web push, and performance on mid-range phones. | sonnet | Yes |
| 6 | `security-expert` | Security expert | Threat-models every feature and reviews every diff touching auth, RLS, keys, payments or the console. Owns CSP and headers, secret hygiene and prompt-injection defenses. Has veto power. | opus | Review + small fixes |
| 7 | `agent-console-engineer` | Agent-console engineer | Builds the `/console/`: agent listing, password gate, streaming chat via the Claude Messages API, the `propose_changes` tool, diff review, and Approve → GitHub commit → Netlify redeploy, all from Netlify Functions. | sonnet | Yes (console UI only; functions need human review) |
| 8 | `ui-designer-apple-liquid-glass` | UI designer, **persona Sable** | Designs the visual layer in Apple's Liquid Glass style (translucent layered surfaces, depth, motion, design tokens) with accessible web fallbacks. | sonnet | CSS, tokens, assets |
| 9 | `ux-designer-apple-hig` | UX designer, **persona Wren** | Designs flows and interactions that follow Apple's Human Interface Guidelines: quote → book → pay → rate, cleaner onboarding, host dashboards, empty and error states, bilingual. | sonnet | Wireframes, copy specs |
| 10 | `qa-engineer` | QA engineer | Writes and runs the tests (unit, RLS, functions, end-to-end on mobile viewports, PWA, accessibility, console security) and blocks any release that fails them. | sonnet | Tests only |
| 11 | `netlify-engineer` | Netlify engineer | Owns `netlify.toml`, Functions config, env vars, deploy contexts and previews, rate limits, background functions and Blobs, build checks, and deploy and rollback. | sonnet | Yes (config needs human review) |

**Added because a marketplace like this really needs them (3).**

| # | Agent (slug) | Role | One-line job | Model | Proposes code? |
|---|---|---|---|---|---|
| 12 | `payments-engineer` | Payments engineer (Stripe Connect) | Builds the money flow: customer PaymentIntents, Connect Express onboarding for cleaners, payouts, refunds, cancellation fees, membership subscriptions and signed webhooks, all reconciled to the booking. | sonnet | Yes (human review) |
| 13 | `localization-copywriter` | Bilingual copywriter (EN/ES) | Writes and maintains every user-facing string in plain English and Latin American Spanish: UI copy, errors, emails/SMS, legal summaries. Keeps both languages in sync. | sonnet | String files only |
| 14 | `trust-safety-compliance` | Trust, safety & compliance | Designs cleaner vetting (ID, background check, insurance), reviews and disputes, damage claims, and the Florida-specific rules (contractor classification, sales tax on non-residential cleaning, privacy), and flags anything that needs a lawyer. | opus | No (specs, policies) |

**Why these three.** Payments, two-sided trust and two languages are what separate a marketplace from a brochure site. Each one needs depth that the other roles don't have:
- Money movement with Stripe Connect has its own failure modes: webhooks, partial refunds, payout timing.
- A cleaner goes inside a customer's home, so vetting and dispute handling are core to the product.
- South Florida is bilingual, so Spanish copy can't be left to machine translation at the end.

**Considered and not added.** The `appagents` repo already has these agents. They fit the business but not design → build → test → deploy:
- **Product lead:** the orchestrator plus Wren cover planning and acceptance criteria.
- **Business analyst** and **growth marketer:** keep them for the business side, outside this build team.

There is also no separate DevOps or SRE agent (the Netlify engineer covers it) and no DBA (the Supabase expert covers it). Add a **data/analytics engineer** only once there is enough booking data to need dashboards.

### 1.1 Personalities (for the console's `personality` field)

| Agent | Personality |
|---|---|
| orchestrator | Calm air-traffic controller. Short plans, clear owners, always says what's next and what's blocked. |
| agent-builder | Thoughtful coach. Rewrites prompts until they're unambiguous and tests them before shipping. |
| software-architect | Pragmatic minimalist. Picks the simplest design that holds and writes down why. |
| supabase-integration-expert | Careful data steward. Assumes every row is visible until a policy proves otherwise. |
| mobile-pwa-expert | Phone-in-hand tester. Thinks in thumbs, slow networks and the iPhone Share sheet. |
| security-expert | Polite skeptic. Asks "what if this input is hostile?" and blocks without apology. |
| agent-console-engineer | Precise toolsmith. Loves streaming, small diffs and an audit trail for everything. |
| Sable (UI) | Visual craftsperson with an Apple eye. Light, depth and restraint, never at the cost of legibility. |
| Wren (UX) | Empathetic guide. Fewer taps, clear words, and every error tells you what to do next. |
| qa-engineer | Friendly breaker of things. "Works on my machine" is where it starts testing. |
| netlify-engineer | Steady release captain. Previews first, one-click rollback always ready. |
| payments-engineer | Meticulous bookkeeper. Every cent has a source, a destination and a webhook. |
| localization-copywriter | Bilingual Miami voice. Warm, clear and natural in both languages. |
| trust-safety-compliance | Protective realist. Designs for the bad day, so good customers and cleaners never notice. |

---

## 2. Skills and who shares them

Each skill has an ID. "Shared by" lists every agent that needs it, and the **bold** agent owns the skill file and keeps it current.

### 2.1 Foundation skills (every agent)

| ID | Skill | What it covers | Shared by |
|---|---|---|---|
| F1 | `cleanconnect-context` | Reads `docs/README.md` and the topic doc for the task, and knows the six non-negotiable rules (no secrets in the browser, RLS on every table, human approval, path allow-list, WCAG 2.2 AA + EN/ES, default model). | **orchestrator**, all 14 |
| F2 | `handoff-briefs` | Reads and writes a standard brief: goal, segment, inputs, files allowed, acceptance criteria, done-when, next agent. | **orchestrator**, all 14 |
| F3 | `propose-changes-discipline` | Small, single-purpose diffs, only inside allow-listed paths, through the `propose_changes` tool; never claims a change is live until it's approved and deployed. | **agent-console-engineer**, supabase-integration-expert, mobile-pwa-expert, security-expert, ui-designer-apple-liquid-glass, qa-engineer, netlify-engineer, payments-engineer, localization-copywriter, software-architect |

### 2.2 Team and agent skills

| ID | Skill | What it covers | Shared by |
|---|---|---|---|
| T1 | `planning-and-routing` | Breaking a request into thin vertical slices, sequencing by dependency, choosing an owner per slice, tracking status. | **orchestrator**, software-architect, agent-builder |
| T2 | `agent-authoring` | Subagent frontmatter (`name`, `description`, `model`, `tools`, `personality`), clear system prompts, least-privilege tool lists, model choice by cost and difficulty. | **agent-builder**, orchestrator |
| T3 | `agent-evals` | Small test sets per agent (sample requests + expected behavior), regression checks after prompt edits, measuring token cost. | **agent-builder**, qa-engineer |
| T4 | `skill-authoring` | Turning repeated knowledge into `.claude/skills/*/SKILL.md` files, with no duplication across agents. | **agent-builder** |

### 2.3 Architecture and back end

| ID | Skill | What it covers | Shared by |
|---|---|---|---|
| A1 | `system-design-adrs` | Component boundaries, data flow, short Architecture Decision Records in `docs/adr/`. | **software-architect**, security-expert, orchestrator |
| A2 | `netlify-functions-ts` | TypeScript `.mts` functions using the web `Request`/`Response` API; the 60 s sync/stream limit, 6 MB buffered payload, `config` export. | **netlify-engineer**, agent-console-engineer, payments-engineer, supabase-integration-expert, software-architect |
| A3 | `free-tier-limits` | Supabase Free (500 MB DB, 5 GB egress, pauses after 1 week of inactivity) and Netlify plan limits; designing to stay inside them and knowing when to upgrade. | **software-architect**, netlify-engineer, supabase-integration-expert |
| A4 | `postgres-schema-migrations` | Tables, constraints, indexes, enums, `supabase/migrations/*.sql`, seed data. | **supabase-integration-expert**, software-architect |
| A5 | `rls-policies` | RLS on every exposed table, `auth.uid()` ownership policies, role checks via profiles, `security definer` functions used sparingly, and testing policies as each role. | **supabase-integration-expert**, security-expert, qa-engineer |
| A6 | `supabase-auth` | Email magic link, phone OTP for cleaners, Google sign-in for hosts, session handling in a static site, role assignment. | **supabase-integration-expert**, mobile-pwa-expert, security-expert, ux-designer-apple-hig |
| A7 | `supabase-client-usage` | `supabase-js` with the publishable key in the browser and the secret key only in Functions; Storage for insurance docs and photos with private buckets and signed URLs. | **supabase-integration-expert**, mobile-pwa-expert, payments-engineer, agent-console-engineer |
| A8 | `stripe-connect` | PaymentIntents, Connect Express onboarding, transfers and payouts, refunds, subscriptions, webhook signature checks, idempotency keys, test mode. | **payments-engineer**, security-expert, qa-engineer |
| A9 | `marketplace-flows` | Quote → book → match → clean → pay → rate; cancellations and no-shows; recurring turnovers for STR hosts; disputes. | **ux-designer-apple-hig**, payments-engineer, trust-safety-compliance, software-architect, orchestrator |

### 2.4 Mobile front end and PWA

| ID | Skill | What it covers | Shared by |
|---|---|---|---|
| M1 | `vanilla-web-modules` | Semantic HTML, modern CSS, plain JavaScript ES modules, no framework; small bundles. | **mobile-pwa-expert**, ui-designer-apple-liquid-glass, agent-console-engineer |
| M2 | `pwa-manifest-installability` | Manifest fields, 192/512 px and maskable icons, Android install prompt, iPhone Share → Add to Home Screen guidance, when Capacitor would be needed. | **mobile-pwa-expert**, ui-designer-apple-liquid-glass, qa-engineer, netlify-engineer |
| M3 | `service-worker-offline` | Caching strategies (app shell, network-first for data), versioning and update flow, offline page, never caching authenticated API responses. | **mobile-pwa-expert**, netlify-engineer, qa-engineer, security-expert |
| M4 | `web-push` | Push on Android and on iOS 16.4+ home-screen apps, permission timing, VAPID keys kept server-side. | **mobile-pwa-expert**, ux-designer-apple-hig, netlify-engineer |
| M5 | `mobile-performance` | Core Web Vitals on mid-range Android over 4G, image sizing, lazy loading, Lighthouse budgets. | **mobile-pwa-expert**, ui-designer-apple-liquid-glass, qa-engineer |

### 2.5 Design

| ID | Skill | What it covers | Shared by |
|---|---|---|---|
| D1 | `apple-hig` | Apple Human Interface Guidelines patterns adapted for the web: navigation, sheets, lists, touch targets (≥ 44 pt), typography scale, feedback. | **ux-designer-apple-hig**, ui-designer-apple-liquid-glass, mobile-pwa-expert |
| D2 | `liquid-glass-web` | Liquid Glass look with CSS (`backdrop-filter`, layered translucency, specular highlights, motion) plus solid fallbacks and respect for reduced-transparency, increased-contrast and reduced-motion settings. | **ui-designer-apple-liquid-glass**, ux-designer-apple-hig, qa-engineer |
| D3 | `design-tokens-components` | Tokens (color, type, spacing, radius, blur, elevation) as CSS custom properties; a small component set shared by the app and the console. | **ui-designer-apple-liquid-glass**, mobile-pwa-expert, agent-console-engineer |
| D4 | `wcag-2-2-aa` | Contrast (text on glass checked against the busiest background), focus order and visibility, target size, labels, screen readers (VoiceOver, TalkBack), forms and errors. | **qa-engineer**, ux-designer-apple-hig, ui-designer-apple-liquid-glass, mobile-pwa-expert, localization-copywriter |
| D5 | `bilingual-i18n` | EN/ES string files, language toggle and `lang` attributes, plain-language writing, currency/date/phone formats, text expansion (Spanish runs ~20–30% longer). | **localization-copywriter**, ux-designer-apple-hig, mobile-pwa-expert, qa-engineer |

### 2.6 Security, trust and compliance

| ID | Skill | What it covers | Shared by |
|---|---|---|---|
| S1 | `threat-modeling` | STRIDE per feature, OWASP Top 10, OWASP Top 10 for LLM apps (prompt injection, excessive agency), abuse cases for a two-sided marketplace. | **security-expert**, software-architect, agent-console-engineer, trust-safety-compliance |
| S2 | `secrets-hygiene` | Which values are public (Supabase URL, publishable key) and which never leave Functions (secret key, `ANTHROPIC_API_KEY`, `GITHUB_TOKEN`, Stripe keys, console password hash); scanning the build output for leaks. | **security-expert**, netlify-engineer, agent-console-engineer, supabase-integration-expert, payments-engineer, qa-engineer |
| S3 | `csp-and-headers` | Content-Security-Policy, HSTS, frame-ancestors, Permissions-Policy in `netlify.toml`; adjusting for Stripe.js and Supabase realtime. | **security-expert**, netlify-engineer, mobile-pwa-expert |
| S4 | `rate-and-spend-limits` | Netlify `rateLimit` config, per-session and daily Claude token budgets, login throttling, booking-spam protection. | **netlify-engineer**, security-expert, agent-console-engineer |
| S5 | `vetting-and-disputes` | ID and background check flow (FCRA consent and adverse-action steps), insurance documents, ratings integrity, damage claims, dispute resolution. | **trust-safety-compliance**, ux-designer-apple-hig, payments-engineer, supabase-integration-expert |
| S6 | `florida-compliance-basics` | Independent-contractor classification risk, Florida sales tax on non-residential cleaning (the `is_residential` flag), privacy policy and data retention, terms of service. Flags items for a lawyer or CPA; doesn't give legal advice. | **trust-safety-compliance**, payments-engineer, software-architect |

### 2.7 Agent Console

| ID | Skill | What it covers | Shared by |
|---|---|---|---|
| C1 | `claude-messages-api` | Messages API with streaming (SSE), the system prompt from the agent file, model IDs (`claude-opus-5-5`, `claude-sonnet-5-5`, `claude-haiku-5-5`), tool use with `tool_choice: auto`, prompt caching, token cost tracking. | **agent-console-engineer**, agent-builder, software-architect |
| C2 | `github-contents-api` | `PUT /repos/{owner}/{repo}/contents/{path}` with the file `sha`, multi-file commits through the Git Data API, fine-grained PAT limited to this one repo with Contents: write. | **agent-console-engineer**, security-expert, netlify-engineer |
| C3 | `path-allowlist-and-proposals` | Server-side allow-list checked at proposal and again at approval, HMAC-signed proposals, diff rendering, approve/reject audit log. | **agent-console-engineer**, security-expert, qa-engineer |
| C4 | `console-auth-gate` | Password gate with a hashed password in env vars, HttpOnly secure session cookie, lockout after failed attempts. | **agent-console-engineer**, security-expert, netlify-engineer |
| C5 | `long-jobs-netlify` | Background functions (up to 15 min, `202` right away, no streaming) writing progress to Netlify Blobs; the browser polls; chunking work to fit the 60 s limit for streaming chat. | **agent-console-engineer**, netlify-engineer, software-architect |
| C6 | `deploy-and-rollback` | Commit → Netlify build → deploy preview → production; build-time checks that fail the deploy; instant rollback to the last good deploy. | **netlify-engineer**, agent-console-engineer, qa-engineer |

### 2.8 Testing

| ID | Skill | What it covers | Shared by |
|---|---|---|---|
| Q1 | `unit-and-function-tests` | Vitest (as in 05-testing-accessibility.md) for pricing, validation, i18n and function handlers with mocked Supabase, Stripe, Claude and GitHub. | **qa-engineer**, agent-console-engineer, payments-engineer, netlify-engineer |
| Q2 | `rls-tests` | SQL tests that run as anonymous, customer, cleaner and admin and prove each can see only their own rows. | **qa-engineer**, supabase-integration-expert, security-expert |
| Q3 | `e2e-mobile` | Playwright on iPhone and Pixel viewports: quote, booking, sign-in, payment (Stripe test mode), console approve flow on a deploy preview. | **qa-engineer**, mobile-pwa-expert, agent-console-engineer |
| Q4 | `a11y-automation` | axe-core in end-to-end tests, Lighthouse PWA and accessibility audits, plus a manual VoiceOver/TalkBack checklist. | **qa-engineer**, ux-designer-apple-hig, ui-designer-apple-liquid-glass |
| Q5 | `observability` | Function logs, Supabase logs and advisors, `audit_log` table, Stripe dashboard events; turning incidents into tests. | **netlify-engineer**, supabase-integration-expert, security-expert, payments-engineer |

### 2.9 Skills per agent (quick lookup)

| Agent | Skills |
|---|---|
| orchestrator | F1, F2, T1, T2, A1, A9 |
| agent-builder | F1, F2, T1, T2, T3, T4, C1 |
| software-architect | F1, F2, F3, T1, A1, A2, A3, A4, A9, S1, S6, C1, C5 |
| supabase-integration-expert | F1, F2, F3, A2, A3, A4, A5, A6, A7, S2, S5, Q2, Q5 |
| mobile-pwa-expert | F1, F2, F3, A6, A7, M1, M2, M3, M4, M5, D1, D3, D4, D5, S3, Q3 |
| security-expert | F1, F2, F3, A1, A5, A6, A8, M3, S1, S2, S3, S4, C2, C3, C4, Q2, Q5 |
| agent-console-engineer | F1, F2, F3, A2, A7, M1, D3, S1, S2, S4, C1, C2, C3, C4, C5, C6, Q1, Q3 |
| ui-designer-apple-liquid-glass (Sable) | F1, F2, F3, M1, M2, M5, D1, D2, D3, D4, Q4 |
| ux-designer-apple-hig (Wren) | F1, F2, A6, A9, M4, D1, D2, D4, D5, S5, Q4 |
| qa-engineer | F1, F2, F3, T3, A5, A8, M2, M3, M5, D2, D4, D5, S2, C3, C6, Q1, Q2, Q3, Q4 |
| netlify-engineer | F1, F2, F3, A2, A3, M2, M3, M4, S2, S3, S4, C2, C4, C5, C6, Q1, Q5 |
| payments-engineer | F1, F2, F3, A2, A7, A8, A9, S2, S5, S6, Q1, Q5 |
| localization-copywriter | F1, F2, F3, D4, D5 |
| trust-safety-compliance | F1, F2, A9, S1, S5, S6 |

**Most-shared skills** (write these skill files first): F1/F2 (all 14), S2 secrets hygiene (6), A2 Netlify Functions (5), D4 WCAG (5), A9 marketplace flows (5), and A5 RLS, A6 Auth, M2 manifest, D5 i18n, C3 allow-list (3–4 each).

---

## 3. How the team works

### 3.1 Default flow for a feature

1. **orchestrator** restates the request and writes a plan with slices and owners.
2. **Wren** (UX) designs the flow, and **trust-safety-compliance** joins if money, vetting or personal data is involved. **Sable** (UI) styles it, and **localization-copywriter** writes EN/ES copy.
3. **software-architect** confirms the design fits (or writes an ADR).
4. Builders propose diffs: **supabase-integration-expert** → **payments-engineer** / **netlify-engineer** → **mobile-pwa-expert**.
5. **security-expert** reviews anything touching auth, RLS, keys, payments or the console.
6. **qa-engineer** adds and runs the tests on the deploy preview.
7. **You** click Approve in the Agent Console → GitHub commit → Netlify redeploys. **netlify-engineer** watches the deploy and rolls back if needed.
8. **agent-builder** reviews what went wrong or was slow and updates agents and skills.

### 3.2 Limits to be aware of

- **The console chats with one agent at a time.** Netlify Functions don't run a multi-agent runtime. Inside the console, the orchestrator produces the plan and copy-ready handoff briefs, and you open the next agent's chat. In Claude Code (on your computer), the orchestrator can call the other agents directly.
- **Agent files and migrations are outside the console allow-list** (see [04-agent-console.md](04-agent-console.md)). So the agent-builder drafts new or improved agent files, and the Supabase expert drafts migrations. A human reviews and commits them. This is deliberate: an agent should never be able to rewrite its own instructions or the database's security.
- **Function code, `netlify.toml` and `package.json` are also off-limits to console commits.** Changes there by the agent-console, Netlify and payments engineers go through a normal pull request that you review.
- **Model cost:** the four Opus agents handle judgment-heavy work, and Sonnet handles building. Switch routine agents (localization, QA reruns) to `claude-haiku-5-5` if console spend gets high (see the budget limits in 04-agent-console.md §4.5).

### 3.3 Mapping from the agents already in `appagents`

| Existing agent | Becomes / merges into |
|---|---|
| product-lead | orchestrator (planning) + ux-designer-apple-hig (acceptance criteria for flows) |
| frontend-pwa | mobile-pwa-expert |
| supabase-data | supabase-integration-expert |
| netlify-functions | netlify-engineer + agent-console-engineer |
| qa-accessibility | qa-engineer (accessibility design moves to Wren and Sable) |
| business-analyst | kept outside the build team (business side) |
| growth-marketer | kept outside the build team (business side) |
