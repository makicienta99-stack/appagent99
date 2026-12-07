# CleanConnect — Research & Design Docs

CleanConnect is a South Florida (Miami-Dade, Broward, Palm Beach) marketplace where homeowners, Airbnb/short-term-rental hosts, landlords, property managers and real estate investors find, book and pay vetted cleaning professionals. It ships as an installable **Progressive Web App (PWA)** on **Netlify** (static site + Netlify Functions) with **Supabase** (Postgres + Auth, Free plan) and an in-app **Agent Console** powered by the Claude API.

These docs are the shared context for the team of expert agents that will be defined in `.claude/agents/`. Read this index first, then the topic file for your task.

| # | File | What it covers | Primary readers |
|---|------|----------------|-----------------|
| 1 | [01-business-model.md](01-business-model.md) | Market, services, South Florida pricing, commissions and fees, memberships, unit economics, LTV vs CAC, 3-year projection, investment ask and valuation, competitors, risks | Strategy, finance, marketing, product agents |
| 2 | [02-pwa-installability.md](02-pwa-installability.md) | What makes a PWA installable on iPhone and Android, manifest and service worker checklists, iOS caveats, when to use Capacitor | Frontend and mobile agents |
| 3 | [03-architecture.md](03-architecture.md) | Static Netlify site + Netlify Functions + Supabase: layout, data model, RLS, keys, payments, limits of the free tiers | Backend, database, DevOps agents |
| 4 | [04-agent-console.md](04-agent-console.md) | The in-app Agent Console: agent listing, chat via a Netlify Function, propose → approve → commit → redeploy, security model, long jobs within Netlify time limits | Platform, security agents |
| 5 | [05-testing-accessibility.md](05-testing-accessibility.md) | Test strategy (unit, RLS, functions, end-to-end, PWA), WCAG 2.2 AA checklist, CI gates | QA, accessibility agents |
| 6 | [expert-roster.md](expert-roster.md) | The 14 agents (11 required + payments, EN/ES copy, trust & safety), one-line jobs, personalities, and the shared-skills matrix | Orchestrator, agent-builder, everyone |
| — | [financial-model.py](financial-model.py) | The 3-year projection as a runnable script (`python3 docs/financial-model.py`) | Finance agent |

## Non-negotiable rules (all agents)

1. **No secrets in the browser.** The browser only gets the Supabase **project URL** and **publishable key** (`sb_publishable_...`). The Supabase secret key (`sb_secret_...`), `ANTHROPIC_API_KEY`, `GITHUB_TOKEN`, Stripe secret key and console password hash exist only as Netlify environment variables read by Netlify Functions.
2. **Row Level Security (RLS) on every table** in exposed schemas, with explicit policies. A table without RLS is a data leak because the publishable key is public.
3. **Agents never commit on their own.** Code changes are proposals; a human clicks **Approve** in the Agent Console. Only then does a Netlify Function commit to GitHub, which triggers a Netlify redeploy.
4. **Agents may only change allow-listed paths** (see `04-agent-console.md`). They can never change functions, `netlify.toml`, `.github/`, `package.json`, lockfiles, migrations or env files.
5. **Mobile-first and accessible**: WCAG 2.2 AA, English and Spanish from day one (South Florida is bilingual).
6. **Default Claude model** is `claude-opus-5-5` unless an agent's frontmatter names another model.

## Key facts at a glance (verified December 2026)

| Topic | Fact | Source |
|---|---|---|
| Netlify sync functions | 60 s execution limit (not configurable); 6 MB buffered payload | [Netlify: function configuration](https://docs.netlify.com/build/functions/configuration/) |
| Netlify streaming | 60 s execution limit, 20 MB streamed response | [Netlify: Functions API](https://docs.netlify.com/build/functions/api/) |
| Netlify background functions | Up to 15 minutes; client gets `202` right away; retried after 1 and 2 more minutes on error; no streaming | [Netlify: Background Functions](https://docs.netlify.com/build/functions/background-functions/) |
| Netlify scheduled functions | 30 s execution limit | [Netlify: function configuration](https://docs.netlify.com/build/functions/configuration/) |
| Netlify Blobs | Last write wins; eventual consistency (≤ 60 s) by default, strong consistency is opt-in | [Netlify Blobs](https://docs.netlify.com/build/data-and-storage/netlify-blobs/) |
| Netlify rate limiting | `rateLimit` in a function's exported `config` (`windowLimit`, `windowSize`, `aggregateBy`) | [Netlify: Functions API](https://docs.netlify.com/build/functions/api/), [Rate limiting](https://docs.netlify.com/manage/security/secure-access-to-sites/rate-limiting/) |
| Supabase Free plan | $0; 50,000 monthly active users; 500 MB database; 5 GB egress; 1 GB file storage; 2 active projects; **paused after 1 week of inactivity** | [Supabase pricing](https://supabase.com/pricing) |
| Supabase keys | Publishable key is safe in the browser and limited by RLS; secret key bypasses RLS; legacy `anon`/`service_role` keys are being deprecated in early 2027 | [Supabase: API keys](https://supabase.com/docs/guides/api/api-keys) |
| GitHub contents API | `PUT /repos/{owner}/{repo}/contents/{path}`; fine-grained token needs **Contents: write**; changing `.github/workflows` also needs **Workflows: write**; don't run in parallel with deletes | [GitHub REST: repository contents](https://docs.github.com/en/rest/repos/contents) |
| PWA install (Chromium) | Manifest with `name`/`short_name`, 192 px and 512 px icons, `start_url`, `display`; served over HTTPS | [MDN: Making PWAs installable](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable) |
| PWA install (iOS) | Share menu → Add to Home Screen (Safari; also Chrome, Edge, Firefox, Orion on iOS 16.4+); no `beforeinstallprompt` on iOS | [MDN: Making PWAs installable](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable) |
| Claude models | `claude-opus-5-5` (default, $4/$20 per million input/output tokens), `claude-sonnet-5-5` ($2/$10), `claude-haiku-5-5` ($0.10/$0.50) | Claude API docs (model overview), cached 2026-11-03 |

## How this research was done

- **Read directly** (full page): Netlify Functions overview, Functions API reference, function configuration and default values, Background Functions, Netlify Blobs; Supabase pricing and API keys; GitHub REST repository-contents; MDN "Making PWAs installable"; Claude API reference material (Messages API, models, streaming, tool use) from Anthropic's official SDK docs.
- **From web search summaries** (not every page opened): South Florida cleaning prices, short-term-rental listing counts, competitor fees, market size, Stripe Connect pricing, iOS web push, Carta pre-seed valuation data. These are marked in the text and should be re-checked before they go into a pitch deck.
- **Assumptions** (clearly labelled) fill the gaps, especially in the financial model. Change them in one place (`01-business-model.md` → Assumptions) and re-run the numbers.

## Glossary

- **GMV**: gross merchandise value, the total customers pay for cleanings.
- **Take rate**: the share of GMV the platform keeps (fees + commissions).
- **Contribution margin**: revenue per booking minus the costs caused by that booking (payment processing, payouts, damage reserve, support).
- **LTV / CAC**: customer lifetime value (contribution, not revenue) vs the cost to acquire that customer.
- **STR**: short-term rental (Airbnb, Vrbo). **Turnover**: the clean between two guest stays.
- **RLS**: Postgres Row Level Security. **PAT**: GitHub personal access token.
