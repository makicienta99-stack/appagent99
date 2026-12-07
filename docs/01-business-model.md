# 1. Business Model — A Profitable South Florida Cleaning Marketplace

> Figures labelled **[source]** come from the linked research. Figures labelled **[assumption]** are planning estimates to test in the pilot. Re-check every sourced figure before it goes into an investor deck; several came from search summaries rather than full reports (see the README).

## 1.1 The opportunity

- **Market size.** U.S. residential cleaning is roughly a **$17–19 billion** industry. IBISWorld puts residential cleaning services at **$18.8 billion** (most likely a 2024 figure) growing about **3.2% a year** from 2019 to 2024; Marketdata/ISSA puts residential maid services near **$17 billion**. **[source]** ([IBISWorld](https://www.ibisworld.com/united-states/market-size/residential-cleaning-services/6542/), [ISSA](https://www.issa.com/industry-news/17-billion-u-s-residential-maid-services-industry-continues-to-grow/))
- **South Florida demand drivers.**
  - **Short-term rentals.** AirDNA snapshots show roughly **18,000–23,000 active STR listings in Miami** (for example 22,807 in May 2026 and 18,450 in September 2026) and about **12,300 in Fort Lauderdale**. Every listing needs a turnover clean after every stay. **[source]** ([AirDNA Miami](https://www.airdna.co/vacation-rental-data/app/us/florida/miami/supply), [AirDNA Fort Lauderdale](https://airdna.co/vacation-rental-data/app/us/florida/fort-lauderdale/overview)). Miami and Fort Lauderdale STRs earned **$203.7 million** in the six weeks of the 2026 World Cup alone. **[source]** ([Hotel Online / Miami Herald](https://www.hotel-online.com/news/during-world-cup-miami-airbnb-vrbo-hosts-cashed-in-thanks-to-rate-hikes))
  - **Long-term rentals and investors**: move-in/move-out cleans, make-ready cleans between tenants, post-renovation cleans.
  - **Homeowners**: recurring weekly/biweekly cleans, deep cleans, seasonal "snowbird" open-up and close-down cleans.
- **The pain.** Hosts and property managers need reliability (a missed turnover means a refund and a bad review), proof of work (photos), and scheduling that follows the booking calendar. Homeowners want trust (background checks, insurance, reviews) and transparent prices. Cleaners want steady jobs without paying for leads that don't convert.

## 1.2 Customer segments (priority order)

| Segment | Job to be done | Frequency | Why they pay | Beachhead? |
|---|---|---|---|---|
| **STR hosts and co-hosts** (1–10 units) | Turnover after each checkout, linen change, restock, photo report | 4–12 per unit per month | Reliability and automation save reviews and time | **Yes, launch segment** |
| **Property managers** (10–200 units) | Turnovers + make-ready + inspections across portfolios | High, recurring | One vendor, one invoice, dashboards, SLAs | Year 2 sales focus |
| **Landlords and investors** | Move-out/move-in, make-ready, post-construction | Per vacancy or project | Speed to rent-ready = less vacancy | Yes (high ticket) |
| **Homeowners** | Recurring standard clean, deep clean, move clean | Weekly to one-off | Trust, convenience, price clarity | Secondary; grows via SEO and referrals |
| **Snowbirds / second-home owners** | Open-up/close-down, periodic checks | Seasonal | Remote peace of mind with photo proof | Upsell |

## 1.3 Services and South Florida pricing

**Local price evidence [source]:**
- Hourly rates for cleaners on Care.com: about **$21–23/hour starting** and **$29–30/hour at the top** in Miami and Fort Lauderdale (for example Miami $22.20/hour starting, November 2026; Fort Lauderdale $21.61–$28.99/hour, June 2026). ([Care.com Miami](https://www.care.com/cost/cleaning-lady/miami-fl), [Care.com Fort Lauderdale](https://www.care.com/cost/housekeeping/fort-lauderdale-fl))
- Per-job price for a cleaning service in Miami: **$158–$278** on Thumbtack. ([Thumbtack](https://www.thumbtack.com/p/house-cleaning-prices-miami))
- Airbnb turnover cleaning nationally: **$75–$250**, average about **$150**; studio/1-bed $50–100, 2-bed $100–150. Big-city markets such as Miami run about **20–30% above** national averages. ([HomeGuide](https://homeguide.com/costs/airbnb-cleaning-service-cost), [BNBCalc](https://www.bnbcalc.com/blog/airbnb-business/how-to-start-airbnb/airbnb-cleaning-service-cost-what-top-hosts-actually-spend))
- National average for cleaning tasks on TaskRabbit: about **$33/hour**. ([TaskRabbit](https://www.taskrabbit.com/cost-guides/house-cleaning))

**CleanConnect launch price menu [assumption, based on the evidence above]** — customer-facing prices, with the cleaner's take shown before the platform commission:

| Service | 1 bed/1 bath | 2 bed/2 bath | 3 bed/2 bath | 4 bed+ | Notes |
|---|---|---|---|---|---|
| Standard clean (recurring) | $110 | $140 | $170 | $210+ | 10% off for weekly/biweekly |
| Deep clean | $180 | $230 | $280 | $350+ | Inside appliances, baseboards |
| STR turnover | $85 | $120 | $155 | $195+ | Linen change and restock are add-ons |
| Move-in / move-out / make-ready | $200 | $260 | $320 | $400+ | Investor and landlord focus |
| Post-construction | quote | quote | quote | quote | Usually $0.25–0.50 per sq ft **[assumption]** |
| Add-ons | Laundry/linens $15–25, inside oven/fridge $30 each, windows $5 per window, restock $10 + supplies | | | | Laundry and restock ranges match the $8–25 per turn seen in host guides |

Cleaners set their own rates inside a band (for example ±20% of the guide price) so the marketplace stays competitive without races to the bottom. Instant-book uses the guide price; quotes are allowed for post-construction and large homes.

## 1.4 How CleanConnect makes money

| Stream | Who pays | Launch setting [assumption] | Benchmark |
|---|---|---|---|
| **Service commission** | Cleaner (taken from payout) | **12%** of the job price | Handy reportedly keeps 30–40% ([EarnifyHub](https://www.earnifyhub.com/surveys-tasks/taskrabbit-vs-thumbtack-vs-handy-pay), unofficial) |
| **Booking / trust fee** | Customer | **5%** of the job price, $3 minimum; covers payment protection and the satisfaction guarantee | Turno: fees reported at roughly 10–13% combined host + cleaner ([TIDY](https://www.tidy.com/comparisons/turno/llms.txt), [Rakidzich](https://www.rakidzich.com/articles/how-much-does-turno-cost-2026), unofficial) |
| **Host / PM plan** | Hosts and property managers | **$29/month** for up to 5 units, **+$5 per extra unit**: calendar sync (iCal from Airbnb/Vrbo), auto-scheduling, photo checklists, backup-cleaner guarantee, consolidated invoices | Turno paid plan is about $10 per property per month ([Capterra](https://www.capterra.com/p/166734/Turno/pricing/)) |
| **CleanConnect Plus** | Homeowners | **$9.99/month**: no booking fee, priority booking, rebook guarantee | Common membership pattern |
| **Featured Pro** | Cleaners | **$19/month**: profile boost in search, badge, analytics. Capped share of featured slots so quality still wins | Thumbtack charges pros per lead instead: roughly $15–80+ per lead ([Groupon comparison](https://www.groupon.com/merchant/groupon-vs-thumbtack-vs-angi), unofficial) |
| **Later**: supplies and linens resale, damage protection add-on, B2B invoicing/financing for PMs | | Year 2+ | |

**Blended take rate:** 12% + 5% = **17%** of GMV on a booking with the fee, about **16%** after Plus members' fee waivers. That sits inside the **15–25%** range suggested for new cleaning marketplaces ([Sharetribe](https://www.sharetribe.com/create/how-to-build-marketplace-for-offering-home-cleaning/)) and below the **19.4%** average across 319 internet marketplaces in William Blair's study ([William Blair](https://williamblair.com/-/media/downloads/eqr/2025/williamblair_whats-it-take-proprietary-study.pdf)). Pitch to cleaners: "Keep 88% — no lead fees, no paying for jobs you don't win."

**Payments:** Stripe Connect. Card processing **2.9% + $0.30** per successful charge; when the platform handles pricing, Connect adds **0.25% + $0.25 per payout** and **$2 per monthly active connected account**; Instant Payouts 1% **[source]** ([Stripe Connect pricing](https://stripe.com/connect/pricing), [Stripe pricing](https://stripe.com/pricing)). Check the live page before launch.

## 1.5 Unit economics per booking

**Homeowner standard clean, $170 job [assumption]:**

| Line | Amount | How it's calculated |
|---|---|---|
| Customer pays | $178.50 | $170 + 5% fee |
| Cleaner receives | $149.60 | $170 − 12% |
| **Platform net revenue** | **$28.90** | $8.50 fee + $20.40 commission (17%) |
| Card processing | −$5.48 | 2.9% × $178.50 + $0.30 |
| Payout + active-account cost | −$0.87 | 0.25% × $149.60 + $0.25 + ~$0.25 share of the $2 monthly account fee |
| Damage / guarantee reserve | −$1.70 | 1% of GMV |
| Support | −$1.50 | Mostly automated; human for issues |
| Infrastructure + AI | −$0.10 | Netlify, Supabase, Claude at early scale |
| **Contribution per booking** | **≈ $19.25** | **≈ 67% of net revenue, 11% of GMV** |

**STR turnover, $130 job [assumption]:** net revenue $22.10 − processing $4.26 − payout $0.80 − reserve $1.30 − support $1.00 ≈ **$14.75 contribution**, plus subscription revenue.

## 1.6 Customer lifetime value vs customer acquisition cost

Use **contribution**, not revenue, for lifetime value (LTV). All inputs are **[assumptions]** to measure in the pilot.

| Segment | Monthly contribution | Monthly churn | Lifetime | **LTV** | Target CAC (≥ 3:1) | Main acquisition channels |
|---|---|---|---|---|---|---|
| STR host, 2 units, 8 turnovers/unit/month | 16 × $14.75 + ~$27 plan margin ≈ **$263** | 4% | 25 months | **≈ $6,500** | ≤ $2,000 (≤ $1,000 to be safe) | Host Facebook groups, STR meetups, co-host partnerships, PM software integrations, direct sales |
| Homeowner, biweekly | 2 × $18 ≈ **$36** | 10% | 10 months | **≈ $360** | ≤ $120 | Local SEO (English and Spanish), Google Local Services, referrals ($20/$20), Nextdoor |
| Homeowner, one-off | ≈ $19 per booking, ~1.6 bookings ever | — | — | **≈ $30** | ≤ $10 | Organic/SEO only; convert to recurring with an offer after the first clean |
| Cleaner (supply side) | Commission from their jobs | — | — | — | Referral bonus $50 after 5 completed jobs | Spanish/Portuguese/Haitian Creole community groups, Indeed, cleaning-supply stores |

**Rules of thumb.** Aim for LTV:CAC of at least **3:1** and CAC payback under 12 months; some investors want ≥ 10:1 for marketplaces ([Sharetribe citing an investor rule of thumb](https://www.sharetribe.com/create/how-to-build-marketplace-for-offering-home-cleaning/)). Track the [a16z marketplace metrics](https://a16z.com/13-metrics-for-marketplace-companies/): GMV, take rate, repeat rate, fill rate (share of requests that get booked), time-to-book and cohort retention. The host segment's economics are about 18 times better than one-off homeowners, which is why it is the beachhead.

## 1.7 Three-year projection [assumption]

Footprint: Year 1 Broward + Miami-Dade pilot; Year 2 full Miami-Dade/Broward; Year 3 adds Palm Beach County. Average job $160 → $165 → $170. Blended take rate 16% after Plus waivers. Subscriptions use the average of start-of-year and end-of-year paying accounts.

| | **Year 1** | **Year 2** | **Year 3** |
|---|---|---|---|
| Completed bookings | 6,000 | 30,000 | 85,000 |
| GMV | $960,000 | $4,950,000 | $14,450,000 |
| Transaction revenue (16%) | $153,600 | $792,000 | $2,312,000 |
| Host plans (end of year) | 80 | 350 | 900 |
| Plus members (end of year) | 150 | 900 | 2,500 |
| Featured Pros (end of year) | 30 | 120 | 300 |
| Subscription revenue | $26,331 | $154,857 | $469,176 |
| **Total revenue** | **$179,931** | **$946,857** | **$2,781,176** |
| Variable costs (processing, payouts, reserve, support) | $54,094 | $277,666 | $805,880 |
| **Gross profit** (margin) | **$125,837** (70%) | **$669,191** (71%) | **$1,975,296** (71%) |
| Marketing | $90,000 | $300,000 | $650,000 |
| Team (founder stipend, ops/support, engineer, sales) | $120,000 | $420,000 | $900,000 |
| Tech & tools (Netlify, Supabase Pro, Claude API, Stripe Radar, background checks platform) | $6,000 | $24,000 | $60,000 |
| Insurance, legal, accounting | $25,000 | $50,000 | $90,000 |
| Other G&A | $15,000 | $40,000 | $80,000 |
| **EBITDA** | **−$130,163** | **−$164,809** | **+$195,296** |
| Cumulative EBITDA | −$130,163 | −$294,972 | −$99,676 |

Break-even arrives in Year 3 at about 6,400 bookings a month (Year 3 fixed costs of $1.78 million ÷ about $23 gross profit per booking, subscriptions included). **Sensitivity:** a take rate of 14% instead of 16% removes about $290,000 of Year 3 revenue and pushes break-even into Year 4. Ending Year 3 with 1,500 host-plan accounts instead of 900 adds about $104,000. The numbers come from [`financial-model.py`](financial-model.py); change the inputs there and re-run `python3 docs/financial-model.py`.

## 1.8 Sample investment ask and valuation

- **Ask:** **$750,000 pre-seed** on a **post-money SAFE with a $7.5 million cap** (about 10% dilution).
- **Why that cap:** Carta data shows median post-money caps of about **$10–11 million for $1 million raises** (2025 data), rising through 2026; caps above $35–40 million are for $2.5 million+ rounds. 91% of SAFEs on Carta in Q2 2026 were post-money. **[source]** ([Carta: SAFE caps Q2 2026](https://carta.com/data/safe-valuation-caps-q2-2026/), [Carta: State of Pre-Seed Q3 2026](https://carta.com/data/state-of-pre-seed-q3-2026/), [Carta: caps by amount raised](https://carta.com/data/linkedin-preseed-safe-cap-by-amount-raised/)). A pre-revenue local-services marketplace should price below the median and justify upside with pilot traction.
- **Use of funds (24 months):** marketing and supply acquisition 40% ($300k); team 35% ($262k); insurance, legal, background checks and compliance 12% ($90k); product, AI and tools 8% ($60k); reserve 5% ($38k). This covers the projected ~$295k cumulative burn with a buffer for slower growth.
- **Milestones to unlock a seed round:** $400k+ monthly GMV run rate, 300+ paying host accounts, 60%+ month-3 retention for recurring homeowners, fill rate ≥ 90% within 24 hours, LTV:CAC ≥ 3 in at least the host segment.

## 1.9 Competitors

| Competitor | Model | Strengths | Weaknesses / our angle |
|---|---|---|---|
| **Turno** (formerly TurnoverBnB) | STR turnover scheduling software plus cleaner marketplace; free tiers, paid plan about $10/property/month; marketplace fees reported at ~10–13% combined plus coordination fees **[source, unofficial fee figures]** ([Capterra](https://www.capterra.com/p/166734/Turno/pricing/), [Turno help](https://intercom.help/turnoapp/en/articles/2142069-what-are-the-fees-for-using-turno), [Rakidzich](https://www.rakidzich.com/articles/how-much-does-turno-cost-2026)) | Strong STR brand, calendar sync, national | Cleaners complain about fees ([GetApp reviews](https://www.getapp.com/real-estate-property-software/a/turno/reviews/)); not local; STR only. We are local, bilingual, cover homeowners and investors too, and vet cleaners in person |
| **Handy** (now part of Angi) | Managed marketplace for cleaning and handyman jobs; reportedly keeps 30–40% **[unofficial]** ([EarnifyHub](https://www.earnifyhub.com/surveys-tasks/taskrabbit-vs-thumbtack-vs-handy-pay)) | Brand, national demand from Angi | High cut drives away good cleaners; generic quality. Our 12% commission attracts the best local pros |
| **Thumbtack** | Lead generation: pros pay per lead, roughly $15–80+ depending on market **[unofficial]** ([Groupon comparison](https://www.groupon.com/merchant/groupon-vs-thumbtack-vs-angi), [Contrary Research](https://research.contrary.com/reports/thumbtack)) | Huge demand, many categories | Pros pay for leads they don't win; no booking management or guarantee. We charge only on completed jobs |
| **TaskRabbit** | Tasker marketplace with hourly pricing | Brand, IKEA partnership | Not specialised in cleaning or STR |
| **Care.com** | Directory and job board | Large supply pool | No booking guarantee or turnover workflow |
| **TIDY, Breezeway, Properly** (STR operations software) | Operations and task software for hosts/PMs | Automation | Software, not a local supply network. **Not verified in this research pass** — check before citing |
| **Local cleaning companies and independent cleaners** (Facebook, Nextdoor, word of mouth) | Direct | Price, relationships | No guarantee, no backup when someone is sick, no photo proof. We can **recruit** them as pros |

## 1.10 Key risks and mitigations

| Risk | Why it matters | Mitigation |
|---|---|---|
| **Disintermediation** (host and cleaner go off-platform after the first job) | Kills repeat revenue | Value that stays on-platform: guarantee and backup cleaner, calendar automation, photo reports, insurance only for platform jobs, instant payouts, lower commission for repeat pairs (for example 12% → 8% after 10 jobs) |
| **Worker classification** (independent contractor vs employee) | Legal exposure, as seen across gig platforms | Cleaners set their own rates and schedules and can decline jobs; no mandatory uniforms; get Florida employment counsel to review the terms |
| **Trust and safety** (theft, damage, injury) | One incident hurts the brand | Background checks under FCRA rules, ID verification, ratings, platform liability policy plus pros' own insurance where possible, 1% damage reserve, clear claims process |
| **Supply shortage in peak season** | South Florida peaks in winter, spring break, big events | Recruit ahead of season, surge pricing for same-day turnovers, standby pool, partnerships with small cleaning companies |
| **Seasonality and hurricanes** | Summer slowdown; storms cancel stays | Snowbird and post-storm cleaning services; build cash reserve; diversify into long-term rental make-ready |
| **STR regulation** (Miami-Dade, Miami Beach, Broward city rules) | Fewer STR listings means fewer turnovers | Serve all segments, not only STR |
| **Sales tax** | Florida taxes **nonresidential** cleaning services; residential is generally exempt **[verify with the Florida Department of Revenue]** | Tag every booking as residential or commercial; collect tax on commercial jobs |
| **Payment fraud and chargebacks** | Margin loss | Stripe Radar, card holds before the job, photo proof at checkout |
| **Competition from well-funded platforms** | Price pressure | Local density, bilingual service, best cleaner economics, host-focused workflow |
| **Platform dependency** (Supabase Free pausing, Netlify limits, Claude API costs) | Outages and surprises | Move to Supabase Pro ($25/month) before real customers; spend limits and rate limits on AI features (see `03` and `04`) |

## 1.11 Go-to-market (first 6 months) [assumption]

1. **Supply first:** recruit 40–60 vetted cleaners in Broward and Miami-Dade through community groups and referrals; in-person onboarding and a quality checklist.
2. **Host beachhead:** offer the first month of the Host plan free plus a "no-show guarantee" to 100 hosts from local Facebook/WhatsApp groups and co-host networks.
3. **Homeowner SEO:** bilingual pages per city and service ("limpieza de casas Fort Lauderdale", "Airbnb turnover cleaning Miami Beach").
4. **Referral loops:** $20/$20 customer referrals; $50 cleaner referral bonus after 5 jobs.
5. **Measure weekly:** fill rate, time-to-book, cancellations, repeat rate, NPS for both sides, CAC by channel.
