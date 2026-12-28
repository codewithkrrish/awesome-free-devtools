# awesome-free-devtools

[![Link check](https://github.com/codewithkrrish/awesome-free-devtools/actions/workflows/check-links.yml/badge.svg)](https://github.com/codewithkrrish/awesome-free-devtools/actions/workflows/check-links.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

I build a lot of side projects and I do not put a card down for any of them.
So I keep hitting the same question: which free tiers are actually free, and
where is the wall I am going to walk into?

This is my list. Every entry has the real free-tier limits, whether a card is
asked for, and the one honest catch — the thing the pricing page puts in small
print. If an entry cannot tell you all three, it does not go in.

Limits change quietly, so each section says when I last checked it, and the
repo ships a small checker that keeps the format (and, with `--online`, the
links) honest:

```bash
python3 check_links.py            # validate every entry, offline
python3 check_links.py --online   # also HEAD every link
python3 check_links.py --list     # print the whole list by section
```

## Contents

- [Hosting and deploys](#hosting-and-deploys)
- [Databases and storage](#databases-and-storage)
- [Auth](#auth)
- [Email](#email)
- [Monitoring and analytics](#monitoring-and-analytics)
- [CI](#ci)
- [AI APIs](#ai-apis)
- [Design assets](#design-assets)
- [How I pick what goes in](#how-i-pick-what-goes-in)
- [Contributing](#contributing)

## Hosting and deploys

_Last checked: 2026-12-24_

- [Cloudflare Pages](https://pages.cloudflare.com) — static sites and previews on Cloudflare's network. **Free:** unlimited static requests and bandwidth, 500 builds/month, 1 concurrent build, 20,000 files per site at 25 MiB each. **Card:** No. **Catch:** anything dynamic spends the Workers free allowance (100,000 requests/day, 10 ms CPU per request), and that CPU cap is the wall SSR apps hit first.
- [Vercel](https://vercel.com) — the smoothest deploy flow I have used for Next.js and friends. **Free:** Hobby plan with 100 GB data transfer, 1M function invocations and 4 CPU-hours a month, 200 projects. **Card:** No. **Catch:** Hobby is personal, non-commercial use only — a client site or anything with ads technically needs Pro, and going over a limit pauses the feature instead of billing you.
- [Netlify](https://www.netlify.com) — git-push deploys with forms and functions built in. **Free:** 300 credits a month for new accounts; a production deploy costs 15, bandwidth 20 per GB, so it is at most ~15 GB or 20 deploys, not both. **Card:** No. **Catch:** the old "100 GB bandwidth, 300 build minutes" numbers floating around blogs are the legacy plan — new accounts do not get them, and when credits run out sites pause.
- [GitHub Pages](https://pages.github.com) — static hosting straight from a repo. **Free:** 1 GB published site, soft limits of 100 GB bandwidth/month and 10 builds/hour. **Card:** No. **Catch:** on a free account the repo has to be public, and it is not meant for running a business site.

## Databases and storage

_Last checked: 2026-12-24_

- [Neon](https://neon.tech) — serverless Postgres with branching, my default when a project needs real SQL. **Free:** 100 projects, 1 GB storage and 100 compute-hours per project a month, 10 branches, 5 GB egress. **Card:** No. **Catch:** compute scales to zero after 5 idle minutes and cannot be pinned awake on free, so the first query after a quiet spell pays a wake-up; burn the compute-hours and the project suspends till next month.
- [Supabase](https://supabase.com) — Postgres plus auth, storage and realtime in one dashboard. **Free:** 2 active projects, 500 MB database each, 50,000 monthly active users, 1 GB file storage, 5 GB egress. **Card:** No. **Catch:** a project with low activity for a week gets paused until you resume it from the dashboard, and there are no automatic backups.
- [Turso](https://turso.tech) — hosted SQLite (libSQL), nice when you want one small database per user or tenant. **Free:** 100 databases, 5 GB storage, 500M rows read and 10M rows written a month. **Card:** No. **Catch:** rows read counts every row scanned, so one unindexed query in a loop can eat the month; cross any single limit and the databases block.
- [Cloudflare D1 and R2](https://developers.cloudflare.com/d1) — SQLite at the edge plus S3-style object storage with no egress fees. **Free:** D1 gives 5 GB total storage, 5M rows read and 100K rows written a day; R2 gives 10 GB-month storage, 1M write-class and 10M read-class operations a month. **Card:** No. **Catch:** D1 writes are the tight one — 100K a day sounds like a lot until a cron job gets chatty.
- [Upstash Redis](https://upstash.com) — serverless Redis over REST, good for rate limits and caches from edge functions. **Free:** 1 database, 250 MB data, 500K commands and 10 GB bandwidth a month. **Card:** No. **Catch:** one database for the whole account, and a polling loop will burn 500K commands faster than you expect.

## Auth

_Last checked: 2026-12-24_

- [Clerk](https://clerk.com) — drop-in sign-in screens and user management for React/Next.js. **Free:** 50,000 monthly retained users per app, unlimited apps. **Card:** No. **Catch:** Clerk branding stays on the free plan, and MFA/passkeys are paid features.
- [Auth0](https://auth0.com) — the older, enterprise-flavoured option. **Free:** 25,000 monthly active users, up to 5 organisations. **Card:** No. **Catch:** the free tier is fine until you need the enterprise bits (SSO connections, custom domains in some flows), which is exactly where the pricing jumps.

## Email

_Last checked: 2026-12-24_

- [Resend](https://resend.com) — transactional email with a clean API and React templates. **Free:** 3,000 emails a month, 3 custom domains. **Card:** No. **Catch:** hard cap of 100 emails a day — the monthly number is not the one that will stop your launch-day signup mail.
- [Brevo](https://www.brevo.com) — email plus basic marketing automation. **Free:** 300 emails a day with unlimited contacts. **Card:** No. **Catch:** Brevo branding on free-plan mail, and deliverability on a shared pool is what it is — warm up your domain properly.

## Monitoring and analytics

_Last checked: 2026-12-24_

- [Sentry](https://sentry.io) — error tracking with proper stack traces and release health. **Free:** 5,000 errors, 5M spans and 50 session replays a month, 30-day lookback. **Card:** No. **Catch:** one user seat — the moment a second dev needs access you are on a paid plan, and error 5,001 in a month is simply dropped.
- [PostHog](https://posthog.com) — product analytics, session replay and feature flags in one place. **Free:** 1M analytics events, 5,000 session recordings, 1M feature-flag requests and 100K exceptions a month, 1 project. **Card:** No. **Catch:** past the limit events are dropped, not queued, so a viral day leaves a hole in your data instead of a bill.
- [UptimeRobot](https://uptimerobot.com) — "is it up" checks and a status page. **Free:** 50 monitors at a 5-minute interval, 1 basic status page; personal and commercial use both allowed. **Card:** No. **Catch:** 5 minutes between checks means a short outage can start and end without ever being seen.

## CI

_Last checked: 2026-12-27_

- [GitHub Actions](https://github.com/features/actions) — CI that lives where the code already is. **Free:** standard runners are free and unlimited on public repos; private repos get 2,000 Linux minutes a month (stated as $12 of compute since Oct 2026). **Card:** No. **Catch:** macOS and Windows minutes spend the private allowance several times faster than Linux, and larger runners are never free.
- [Zipline](https://zipline.fast) — hosted Linux runners for GitHub Actions; the workflow stays on GitHub and `runs-on: zipline` moves a job. **Free:** 12,000 vCPU-minutes a month (6,000 minutes on 2 vCPU, 750 on 16) and 500 GiB of Actions cache; at the cap jobs wait until you add a card, then it is $0.001 per vCPU-minute. **Card:** No. **Catch:** Linux x86-64 only, so macOS, Windows and Arm jobs stay on GitHub's runners, and public repos already get GitHub's standard ones free.

## AI APIs

_Last checked: 2026-12-24_

- [Google Gemini API](https://aistudio.google.com) — strong Flash-class models with a real free tier. **Free:** per-model daily request caps (Flash-Lite class models are the roomy ones, flagship-class are demo-sized), reset at midnight Pacific. **Card:** No. **Catch:** Google does not publish the text-model numbers any more — your AI Studio dashboard is the only source — and free-tier content may be used to improve Google's products, so keep private data out.
- [Groq](https://groq.com) — very fast inference for open-weight models, OpenAI-compatible API. **Free:** per main chat model, 10 requests/minute, 100 requests/day, 8,000 tokens/minute, 200,000 tokens/day. **Card:** No. **Catch:** those limits were cut hard in December 2026 (from 1,000 requests/day), which tells you how fast this category moves — re-check before you build on it.

## Design assets

_Last checked: 2026-12-24_

- [Unsplash API](https://unsplash.com/developers) — good-looking stock photos you can search from code. **Free:** 50 requests/hour in demo mode, 1,000/hour after production approval. **Card:** No. **Catch:** you must hotlink the image URLs they return and credit the photographer — no downloading and re-hosting the library.
- [Pexels API](https://www.pexels.com/api) — stock photos and videos with a generous default quota. **Free:** 200 requests/hour and 20,000/month for existing keys. **Card:** No. **Catch:** new API key issuance was paused when I checked (Dec 2026), so if you do not already hold a key, start with Unsplash.

## How I pick what goes in

- **No card, no trial countdown.** If the "free" plan needs a card or quietly
  converts to paid, it is not on this list.
- **Limits in numbers.** "Generous free tier" is marketing. An entry needs the
  actual caps, and what happens when you hit them — pause, drop, or bill.
- **The catch is mandatory.** Every service here has one. Naming it is the
  whole point of the list.
- **Things I would actually start a project on.** Not a scrape of every free
  tier on the internet.

## Contributing

Found a limit that changed, or a service that belongs here? Open a PR — see
[CONTRIBUTING.md](CONTRIBUTING.md). The short version: every entry needs
**Free:**, **Card:** and **Catch:** fields, and `python3 check_links.py` must
pass.

## Licence

MIT — see [LICENSE](LICENSE). The list itself is mine to share; each service
belongs to its owners, and their terms are theirs.

Built and maintained by [Krrish](https://github.com/codewithkrrish) ·
Instagram [@espreesio](https://www.instagram.com/espreesio)
