# 3. Architecture — Static Netlify Site + Netlify Functions + Supabase

## 3.1 Overview

```
 Phone / desktop browser (installed PWA)
 ├─ Static app (HTML/CSS/JS, service worker)        ← served by Netlify CDN
 ├─ supabase-js with URL + PUBLISHABLE key           → Supabase Auth + Postgres (RLS enforced)
 └─ fetch('/api/...')                                → Netlify Functions (server-side secrets)
                                                         ├─ Supabase secret key (admin tasks only)
                                                         ├─ Stripe secret key  → Stripe Connect
                                                         ├─ ANTHROPIC_API_KEY  → Claude API (Agent Console, AI helpers)
                                                         ├─ GITHUB_TOKEN       → GitHub REST (approved commits only)
                                                         └─ Netlify Blobs      (agent jobs, proposals, rate counters)
 GitHub repo (main) ──push──► Netlify build & deploy (functions + static site)
```

**Principle:** the browser talks to Supabase directly for normal reads and writes the user is allowed to make (RLS decides). Anything that needs a secret, touches money, crosses users, or calls a third-party API goes through a Netlify Function.

## 3.2 Repository layout (proposed)

```
/
├─ index.html, app pages, /src (frontend: vanilla TS or a light framework such as Vite + Preact/Svelte)
├─ public/  manifest.webmanifest, icons/, screenshots/, sw.js, offline.html
├─ netlify/functions/
│   ├─ bookings-create.mts      price check, Stripe PaymentIntent, insert booking
│   ├─ stripe-webhook.mts       payment events → booking/payout status
│   ├─ pros-onboard.mts         Stripe Connect onboarding links
│   ├─ ical-sync.mts            scheduled: import Airbnb/Vrbo calendars (30 s limit, batch)
│   ├─ agents-list.mts          Agent Console (see 04)
│   ├─ agent-chat.mts           streaming chat (≤ 60 s)
│   ├─ agent-job.mts            background job (≤ 15 min)
│   ├─ proposals-approve.mts    commit to GitHub after approval
│   └─ console-login.mts
├─ netlify.toml
├─ supabase/migrations/*.sql   schema + RLS policies (human-reviewed only)
├─ supabase/tests/*.sql        RLS tests (pgTAP)
├─ .claude/agents/*.md         agent definitions (shown in the Agent Console)
├─ tests/                      unit, function and Playwright tests
└─ docs/                       this research
```

## 3.3 Netlify facts that shape the design

Source: [Netlify function configuration](https://docs.netlify.com/build/functions/configuration/), [Functions API](https://docs.netlify.com/build/functions/api/), [Background Functions](https://docs.netlify.com/build/functions/background-functions/), [Netlify Blobs](https://docs.netlify.com/build/data-and-storage/netlify-blobs/).

| Setting | Value | Design consequence |
|---|---|---|
| Default region | `cmh` (US East, Ohio), configurable via `config.region` | Fine for Florida users; keep the Supabase project in a US East region too |
| Memory | 1024 MB default (or set `vcpu` 0.5–2) | Enough for SDK calls |
| Synchronous limit | **60 s**, not configurable | Normal API calls and short AI replies |
| Streaming | **60 s**, **20 MB** response | Chat replies stream token by token |
| Scheduled | **30 s** | iCal sync must be batched (or a scheduled function kicks off a background function) |
| Background | **15 min**, returns `202` immediately, retried twice on error, no streaming | Long agent jobs, report generation; results go to Blobs/Supabase |
| Payload | 6 MB buffered request/response | Upload photos straight to Supabase Storage from the browser, not through functions |
| `context.waitUntil()` | Finish work after responding, within the time limit | Logging, analytics |
| `rateLimit` in `config` | `windowLimit`, `windowSize` (seconds), `aggregateBy: "ip"` | Protect login, chat, booking endpoints |
| Netlify Blobs | Key/value store, last write wins, eventual consistency (≤ 60 s) unless strong consistency is requested | Use `consistency: "strong"` for job status and proposals |

Modern function shape (TypeScript, `.mts`):

```ts
import type { Config, Context } from "@netlify/functions";

export default async (req: Request, context: Context) => {
  return Response.json({ ok: true });
};

export const config: Config = {
  path: "/api/health",
  method: "GET",
  rateLimit: { windowLimit: 60, windowSize: 60, aggregateBy: ["ip"] },
};
```

### Environment variables

Set in **Netlify → Site configuration → Environment variables**, scoped to **Functions** (not Builds/Runtime for the browser bundle):

| Variable | Used by | Secret? |
|---|---|---|
| `SUPABASE_URL` | browser + functions | No |
| `SUPABASE_PUBLISHABLE_KEY` | browser + functions | No (safe because of RLS) |
| `SUPABASE_SECRET_KEY` | functions only (admin jobs, webhooks) | **Yes** |
| `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET` | functions only | **Yes** |
| `ANTHROPIC_API_KEY` | functions only | **Yes** |
| `GITHUB_TOKEN`, `GITHUB_OWNER`, `GITHUB_REPO`, `GITHUB_BRANCH` | approve function only | Token **yes** |
| `CONSOLE_PASSWORD_HASH`, `SESSION_SECRET` | console login | **Yes** |

Only variables the browser needs (URL + publishable key) are injected into the static build, for example through a build step that writes `public/config.js`. Never use a bundler's "expose all env vars" option.

### `netlify.toml` (security headers and caching)

```toml
[build]
  publish = "dist"
  command = "npm run build"

[functions]
  node_bundler = "esbuild"
  included_files = [".claude/agents/*.md"]   # agent prompts read server-side by the console

[[headers]]
  for = "/*"
  [headers.values]
    Content-Security-Policy = "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob: https://*.supabase.co; connect-src 'self' https://*.supabase.co wss://*.supabase.co https://api.stripe.com; frame-src https://js.stripe.com https://hooks.stripe.com; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
    Strict-Transport-Security = "max-age=63072000; includeSubDomains; preload"
    X-Content-Type-Options = "nosniff"
    Referrer-Policy = "strict-origin-when-cross-origin"
    Permissions-Policy = "geolocation=(self), camera=(self), microphone=()"

[[headers]]
  for = "/sw.js"
  [headers.values]
    Cache-Control = "no-cache"

[[headers]]
  for = "/manifest.webmanifest"
  [headers.values]
    Content-Type = "application/manifest+json"
```

(Stripe.js needs `https://js.stripe.com` in `script-src` on checkout pages; adjust the CSP when payments are added.)

## 3.4 Supabase

Sources: [Supabase pricing](https://supabase.com/pricing), [API keys](https://supabase.com/docs/guides/api/api-keys), [Row Level Security](https://supabase.com/docs/guides/database/postgres/row-level-security), [Auth](https://supabase.com/docs/guides/auth).

### Keys

| Key | Where | What it can do |
|---|---|---|
| Publishable `sb_publishable_...` | Browser, PWA, scripts | Acts as role `anon` (or `authenticated` with a user session); **only reaches what RLS allows** |
| Secret `sb_secret_...` | Netlify Functions only | Role `service_role`, which has `BYPASSRLS` — full access. Never in the browser, logs, or the repo |

Legacy `anon`/`service_role` JWT keys are being deprecated in **early 2027**: use the new key types from day one. Postgres checks table **grants** first, then RLS; a missing grant gives a permission error, a policy that matches nothing gives an empty result.

### Free plan limits and what they mean

$0/month: **50,000 monthly active users, 500 MB database (shared CPU, 500 MB RAM), 5 GB egress, 5 GB cached egress, 1 GB file storage, 2 active projects, community support. Free projects pause after 1 week of inactivity.** Pro is from **$25/month** (100,000 MAU, 8 GB disk, 250 GB egress, 100 GB storage, daily backups kept 7 days).

Consequences:
- Free is right for **development and the pilot**. Pausing after a quiet week and having no backups make it unsuitable once paying customers depend on it — plan the **$25/month Pro upgrade before public launch** (already in the Year 1 budget).
- **1 GB storage** fills fast with checkout photos: compress on the device (for example 1600 px JPEG at ~200 KB), and delete or archive photos after 90 days.
- Keep a second free project as **staging**.

### Data model (first version)

```
profiles        id (= auth.users.id), role ('customer'|'pro'|'admin'), full_name, phone, preferred_language ('en'|'es'|'pt'|'ht'), created_at
pros            id (= profiles.id), bio, service_zip_codes text[], rate_band, rating_avg, jobs_completed,
                background_check_status, id_verified_at, insurance_doc_path, stripe_account_id, is_active
properties      id, owner_id → profiles, type ('home'|'str'|'rental'|'commercial'), address (private), zip, bedrooms, bathrooms,
                sq_ft, access_notes (private), ical_url (private)
services        id, code ('standard'|'deep'|'turnover'|'move'|'post_construction'), name_en, name_es, base_prices jsonb
bookings        id, customer_id, pro_id (nullable until accepted), property_id, service_id, scheduled_start, duration_min,
                price_cents, customer_fee_cents, commission_cents, status ('requested'|'accepted'|'in_progress'|'completed'|'cancelled'|'disputed'),
                is_residential, stripe_payment_intent_id, created_at
booking_photos  id, booking_id, uploaded_by, storage_path, kind ('before'|'after'|'issue'), created_at
reviews         id, booking_id (unique per direction), author_id, subject_id, rating 1–5, comment, created_at
messages        id, booking_id, sender_id, body, created_at
subscriptions   id, profile_id, plan ('host'|'plus'|'featured_pro'), stripe_subscription_id, status, units
payouts         id, pro_id, booking_id, amount_cents, stripe_transfer_id, status
audit_log       id, actor_id, action, entity, entity_id, at   (written by functions with the secret key)
```

### RLS patterns (examples)

```sql
alter table public.bookings enable row level security;

-- Customers see their own bookings; pros see bookings assigned to them.
create policy "bookings: read own" on public.bookings
  for select to authenticated
  using ((select auth.uid()) = customer_id or (select auth.uid()) = pro_id);

-- Customers create bookings only for themselves and their own properties, and only in 'requested' status.
create policy "bookings: customer insert" on public.bookings
  for insert to authenticated
  with check (
    (select auth.uid()) = customer_id
    and status = 'requested'
    and exists (select 1 from public.properties p where p.id = property_id and p.owner_id = (select auth.uid()))
  );

-- Status changes (accept, complete, cancel, price) happen only through Netlify Functions using the secret key,
-- so there is deliberately NO update policy for authenticated users on bookings.
```

- Wrap `auth.uid()` in `(select auth.uid())` so Postgres evaluates it once per query (Supabase performance guidance).
- Add indexes on columns used in policies (`customer_id`, `pro_id`, `owner_id`).
- **Private data** (addresses, access codes, iCal URLs) is visible to the assigned pro only from 24 hours before the job until it is completed — implement with a view or a function that checks the booking window.
- Storage buckets: `booking-photos` private; policies allow upload by the assigned pro and read by the booking's customer and pro.
- Run Supabase's **Security Advisor** after each migration; it flags tables without RLS.

### Auth

- Email magic link + phone OTP (cleaners often prefer SMS), Google sign-in for hosts.
- A trigger creates a `profiles` row on sign-up; `role` changes to `pro` or `admin` only through a function using the secret key after vetting.
- Netlify Functions verify the user by passing the user's access token to `supabase.auth.getUser(token)` before acting for them.

## 3.5 Payments (Stripe Connect)

- Pros onboard through **Stripe Connect** (Express accounts) from `pros-onboard.mts`.
- `bookings-create.mts` recomputes the price **server-side** (never trust the browser's price), creates a PaymentIntent with `application_fee_amount` = customer fee + commission, and places a hold at booking time; capture on completion.
- `stripe-webhook.mts` verifies the Stripe signature, updates booking and payout status with the Supabase secret key, and writes to `audit_log`.
- Fees: card 2.9% + $0.30; Connect payouts 0.25% + $0.25 and $2 per monthly active account when the platform sets pricing ([Stripe Connect pricing](https://stripe.com/connect/pricing)).

## 3.6 AI features beyond the Agent Console (later)

All through Netlify Functions with the key on the server: instant quote estimates from photos and home details, bilingual message translation between customer and cleaner, turnover checklist generation from a listing, review summaries. Use `claude-haiku-5-5` for high-volume, low-risk tasks only if the product owner chooses to; the default model for agent work is `claude-opus-5-5`.

## 3.7 Environments and deploys

| Environment | Netlify | Supabase | Stripe |
|---|---|---|---|
| Local | `netlify dev` | Supabase CLI local stack | test mode |
| Preview | Deploy Previews for pull requests / branches | staging project | test mode |
| Production | `main` branch | production project (Pro before launch) | live mode |

Every push to `main` — including commits made by the Agent Console after approval — triggers a production build. Netlify keeps previous deploys, so a bad change can be rolled back instantly from the Deploys page.

## 3.8 Cost at launch

| Item | Cost |
|---|---|
| Netlify | Free plan to start (credit-based); upgrade when function usage grows |
| Supabase | Free during development → **$25/month Pro** before launch |
| Claude API | Pay per token; Opus 5.5 is $4 input / $20 output per million tokens. Cap with rate limits and a daily budget (see `04`) |
| Stripe | Per transaction only |
| Domain | ~$15/year |
