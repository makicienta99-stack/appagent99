# 5. Testing and Accessibility

Goal: every change — written by a person or proposed by an agent and approved — is checked automatically before it reaches customers, and the app works for people using screen readers, keyboards, large text, Spanish, small phones and poor connections.

## 5.1 Test pyramid

| Layer | Tool | What it covers | Runs |
|---|---|---|---|
| **Unit** | [Vitest](https://vitest.dev/) | Pricing and fee math (customer fee, 12% commission, rounding to cents), date/time logic in `America/New_York`, path allow-list, secret scanner, model mapping, frontmatter parser | Every push |
| **Database / RLS** | Supabase CLI local stack + [pgTAP](https://supabase.com/docs/guides/database/extensions/pgtap) (`supabase test db`) | Each policy: a customer can't read another customer's bookings; a pro sees an address only in the allowed window; `anon` can't read `profiles`; no `update` on `bookings` from `authenticated`; storage bucket policies | Every push touching `supabase/` |
| **Functions** | Vitest calling the handler with a `Request`; Anthropic, GitHub and Stripe clients mocked (for example with [MSW](https://mswjs.io/)) | Auth required, rate-limit config present, input validation, Stripe webhook signature check, approve flow (stale base SHA → conflict, denied path → 400), budget refusal | Every push |
| **End-to-end** | [Playwright](https://playwright.dev/) against `netlify dev` or a Deploy Preview, with device emulation (iPhone 15, Pixel 8, desktop) | Sign up → add property → book → pay (Stripe test card) → pro accepts → photos → review; host calendar import; Spanish locale; Agent Console login, chat (mocked Claude), proposal diff and approve to a test branch | Pull requests / previews |
| **PWA** | Playwright + Chrome DevTools Protocol; [Lighthouse CI](https://github.com/GoogleChrome/lighthouse-ci) | Manifest valid, service worker registers, offline page shows, `/api/*` never served from cache, update prompt appears | Pull requests |
| **Accessibility** | [@axe-core/playwright](https://github.com/dequelabs/axe-core-npm) on every key page + Lighthouse accessibility score + manual checks | WCAG 2.2 AA (below) | Pull requests; manual each release |
| **Performance** | Lighthouse CI budgets | Mobile LCP < 2.5 s, INP < 200 ms, CLS < 0.1, JS < 170 KB gzipped on first load | Pull requests |
| **Manual device checks** | Real iPhone (Safari + Chrome) and Android (Chrome + Samsung Internet) | Install, push permission flow, camera upload, VoiceOver/TalkBack pass | Each release |

**Playwright note:** the CI container already has Chromium; pass `--trace off` unless debugging, and use Playwright's named devices for phones.

## 5.2 Security tests (required before the Agent Console goes live)

- **Path validation table test** — every one of these must be rejected: `../netlify.toml`, `src/../netlify/functions/x.mts`, `/etc/passwd`, `src\\..\\netlify.toml`, `src/%2e%2e/netlify.toml`, `.github/workflows/x.yml`, `package.json`, `src/.env`, `.claude/agents/x.md`, `supabase/migrations/x.sql`, a 21-file proposal, a 300 KB file, binary content, content containing `sk-ant-` / `sb_secret_` / `github_pat_`.
- **Auth:** every console endpoint returns 401 without a session; tampered or expired cookies fail; the background job endpoint rejects a missing or forged job token.
- **CSRF:** approve fails without the CSRF header or from another origin.
- **Rate limits:** the exported `config.rateLimit` exists on login, chat, job start and approve (static test that imports each function's `config`).
- **Bundle scan:** the build output contains no secret patterns; `agents.json` contains only `name`, `description`, `model`, `personality`.
- **Supabase:** Security Advisor shows no tables without RLS; an automated test lists all tables in `public` and asserts `relrowsecurity = true`.
- **Dependencies:** `npm audit` (high/critical fail) and GitHub Dependabot alerts.
- **Headers:** a test fetches the preview and asserts CSP, HSTS, `X-Content-Type-Options`, `frame-ancestors 'none'`.

## 5.3 CI pipeline (GitHub Actions, later) and Netlify

1. Lint + type-check.
2. Unit + function tests.
3. `supabase test db` (local stack in CI).
4. Build + secret scan of `dist/`.
5. Netlify Deploy Preview → Playwright e2e + axe + Lighthouse CI against the preview URL.
6. Merge to `main` → production deploy.

Agent Console commits go straight to `main` in the simple mode, so the build itself must fail on broken tests: run unit tests in the Netlify build command (`npm run build` = `npm test && vite build`). Netlify keeps the previous deploy live when a build fails. In branch mode (recommended), the preview must pass before "Ship to production" is enabled.

## 5.4 Accessibility — WCAG 2.2 Level AA checklist

Reference: [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/) and [Understanding WCAG 2.2](https://www.w3.org/WAI/WCAG22/Understanding/). Florida businesses serving the public should also expect ADA website accessibility claims; AA is the practical target.

**Perceivable**
- [ ] Text contrast ≥ 4.5:1 (≥ 3:1 for large text and for UI components/focus indicators). Check the brand teal against white.
- [ ] Every image has meaningful `alt`; cleaner profile photos use the cleaner's name; decorative images `alt=""`.
- [ ] Before/after photo galleries have text labels ("Kitchen — after") not only thumbnails.
- [ ] Content reflows at 320 px wide and at 200% zoom with no horizontal scrolling; text resizes with OS large-text settings (use `rem`).
- [ ] Status is never shown by color alone (booking chips have text: "Confirmed", "In progress").
- [ ] `lang="en"` / `lang="es"` on `<html>` and on any mixed-language passage.

**Operable**
- [ ] Everything works with a keyboard and with switch access; visible focus ring; logical tab order; no keyboard traps in dialogs (date pickers, install sheet, diff viewer).
- [ ] **Target size ≥ 24×24 CSS px** (WCAG 2.2 SC 2.5.8); aim for 44×44 on primary actions for thumbs.
- [ ] **Focus not obscured** (SC 2.4.11): sticky headers/bottom bars and the cookie banner never cover the focused element.
- [ ] **Dragging alternatives** (SC 2.5.7): calendar rescheduling by drag must also work with buttons.
- [ ] No time limits that log users out mid-booking without warning; session warnings are announced.
- [ ] Respect `prefers-reduced-motion`.

**Understandable**
- [ ] Every input has a visible `<label>`; required fields marked in text; errors say what to fix ("Enter a 5-digit ZIP code") and are tied with `aria-describedby`.
- [ ] Use `autocomplete` (`name`, `tel`, `email`, `street-address`, `postal-code`, `one-time-code`).
- [ ] **Accessible authentication** (SC 3.3.8): magic links, OTP with `one-time-code`, password managers and paste allowed — including the Agent Console password field. No puzzle CAPTCHAs.
- [ ] **Redundant entry** (SC 3.3.7): don't ask for the same address twice in one flow; reuse saved properties.
- [ ] **Consistent help** (SC 3.2.6): "Help / WhatsApp us" in the same place on every page.
- [ ] Prices show the full total including the booking fee before payment.

**Robust**
- [ ] Native HTML elements first (`button`, `a`, `dialog`, `select`); ARIA only to fill gaps.
- [ ] Streaming chat and job progress use `aria-live="polite"`; errors use `role="alert"`.
- [ ] Tested with VoiceOver on iPhone, TalkBack on Android, and NVDA or VoiceOver on desktop.

## 5.5 Inclusive design for this market

- **Languages:** English and Spanish at launch; Portuguese and Haitian Creole for the cleaner app (large share of South Florida's cleaning workforce) **[assumption — validate in recruiting]**. Store `preferred_language` per profile; send SMS in that language.
- **Plain language** (about 6th–8th grade reading level) for cleaner onboarding, terms summaries and job instructions.
- **Low-end phones and weak signal:** small bundles, image compression on the device, retry photo uploads, offline job details for the day.
- **Older homeowners and snowbirds:** large tap targets, phone support option, simple booking path (3 steps).

## 5.6 Definition of done for any feature

- [ ] Unit/function tests added and passing; RLS tests for any new table.
- [ ] axe shows no serious/critical violations on affected pages; keyboard and screen-reader spot check done.
- [ ] Works at 320 px wide, in Spanish, and offline-degrades gracefully.
- [ ] No new secrets in the browser; no new path added to the agent allow-list without review.
- [ ] Docs in `docs/` updated if behavior or architecture changed.
