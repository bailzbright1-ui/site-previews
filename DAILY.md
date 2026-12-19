# Daily automation (target: up to 50 new previews a day)

> **19 Dec 2026: EVERYTHING PAUSED by Bailey.** Both scheduled runs are disabled; all texting and outreach is off. Results to date: 91 businesses contacted (56 SMS, 30 picture texts, 5 emails), 0 yes, 11 STOP/no. Don't restart outreach without Bailey choosing a new approach.

> **2 Dec 2026: ALL cold texting is OFF (plain and picture).** Picture-text trial: 2 STOP, 0 yes from 10. First contact is email only (with the picture of their site).
> **30 Nov 2026: cold SMS is PAUSED** (`SMS_READY = False` in tools/send.py). 5 STOP/no and 0 yes from 56 texts. Do not text anyone new until Bailey agrees a new approach. Replies to earlier texts are still handled.

Bailey approved fully automatic outreach (28 Nov 2026): send first emails/SMS, follow-ups and replies yourself, then report to him. **Ask him first (in the report, then wait) before anything involving money, refunds, or a customer's domain/DNS.** Follow CLAUDE.md and studio-kit/ throughout. Quality beats volume: a thin or wrong site is worse than none.

## 1. Morning: coordinator (this persistent session, ~7:47am, has Gmail)
1. `git pull --rebase origin main`.
2. **Inbox** (Gmail, `to:hello@onesightstudio.au newer_than:2d` + `from:stripe.com newer_than:2d` + `from:sms.clicksend.com newer_than:2d` (subject "SMS reply from …": match the sender's number to `outreach-log.json`)): read threads in full.
   - **Ask-first texts** (log status `asked`): the first SMS has no link. Any reply that isn't STOP/no (yes, sure, ok, send it, who is this?) gets `python3 tools/send.py link <slug>` (sends the preview link with the offer for their test group); answer a question first if they asked one. No reply = no further texts.
   - SMS replies are answered by text, not email: `python3 tools/send.py sms <slug> "…"` (short, Bailey's voice, sign "Bailey, One Sight Studio"). ClickSend opts out STOP replies automatically; still `mark <slug> unsubscribed` and archive.
   - Owner reply: answer it (Gmail `reply`, Bailey's voice, signed "Bailey · One Sight Studio"), then `python3 tools/send.py mark <slug> replied`.
   - Unsubscribe / no / STOP: `mark <slug> unsubscribed`, STATUS `archived`, one-line confirmation, never contact again.
   - Change request: make it (facts from the owner or brief.md), rebuild, check, push, email or text the new link.
   - Keep form / Stripe payment: `mark <slug> kept`, welcome email asking for enquiry email, domain (or register one in their name at $21.95/yr, **they pay**), photos, and Google Business Profile access (add hello@onesightstudio.au as manager). Domain/DNS steps wait for Bailey's OK.
   - **Inbound lead** (subject starts "Lead:", Bailey forwarding an Airtasker task or Facebook post; see INBOUND.md): build the site first from what they have published (task text, their Facebook/Instagram/Google, photos), same rules as any site, publish it, then email Bailey the link plus a ready-to-paste reply (he posts it; we never message on Airtasker or Facebook). They asked for a website, so it isn't cold outreach. sites.json `"found_on": "airtasker"` / `"facebook"`.
3. `python3 tools/send.py followups && python3 tools/send.py expire` (expire archives previews past their "held for you until" date that got no reply; then rebuild so they come down). The date shown in the preview bar is a promise: keep it.
4. Commit and push.
5. **Start 1 builder session** with `create_session` (environment site-previews, repo bailzbright1-ui/site-previews), titled "One Sight builder <date>", prompt: *"Read CLAUDE.md and DAILY.md, then do section 2 (Builder session) as shard K of 5, day number D."* (D = days since 2026-11-29, K = D mod 5, so each region gets a turn.) **Budget mode until Bailey says otherwise:** one builder, `--n 6`, no money spent beyond Google's free monthly allowance (see "Costs" below).

## 2. Builder session (one of 5, no Gmail needed)
1. `git pull --rebase origin main`, then `LEADS_FILE=leads.d/shard-K.json python3 tools/auto_batch.py --shard K --shards 5 --n 6 --day D`. Shard K owns one region (0 Sunshine Coast, 1 Brisbane North/Moreton Bay, 2 Brisbane South/Logan/Ipswich/Redlands, 3 Gold Coast/Toowoomba, 4 regional QLD) and only drafts businesses with a postcode in it, so builders never collide. It uses cached leads first (free) and only searches Google if the cache runs dry (max 10 searches).
2. For **each** DRAFT:
   - Look at every `img/g-*` photo. Remove any that are stock-looking, blurry, people-focused stock or not their work; if fewer than 3 good ones remain, `rm -rf src/<slug>` and move on.
   - Check the address: if it looks like a home (no shop/unit, residential street), set `address` and `map_query` to null (suburb only).
   - Rewrite `headline`, `sub`, `kicker`, `gallery_title` in the spirit of the business (from their name, category, photos and Google data), with no invented facts. Add `services` only if their photos or Google category clearly show them. Add `faq`, `steps`, `band` only when there's something real to say (see CLAUDE.md). Pick a layout, palette and fonts that suit them; vary from the last few sites.
   - Delete the `_DRAFT` key, `python3 tools/gen_site.py <slug>`, `PREVIEW_DRAFTS=1 python3 tools/build.py`, then screenshot `docs/<slug>/index.html` at 1440 and 390 (`node tools/shots.js <slug>`) and look at both. Fix and repeat until it's genuinely good.
   - Social links: if Google's website, their Fresha/booking page or their own site links to the business's own Facebook / Instagram / TikTok, record each in brief.md (with where you found it) and in `site.json` as `"social": {"facebook": url, "instagram": url}`. They show as icons in the footer. Never guess a page from a name search.
   - Set `src/<slug>/STATUS` to `ready`.
3. `git checkout -- docs qa`, then `git add src leads.d` (includes `shard-K.searched.json`) and commit "Builder K: N drafts ready". Run `git pull --rebase` and push, retrying up to 3 times. If a rebase conflicts on a slug another builder also took, drop yours (`git rm -r src/<slug>`), then continue.
4. Finish with a short final message listing ready slugs and skipped leads with reasons.

## 3. Evening: publisher + report (this persistent session, ~5:47pm)
1. `git pull --rebase origin main`, then `python3 tools/publish.py` (merges builder sites, `ready` → `preview`, builds).
2. `node tools/check.js`. Any FAIL: set that slug back to `ready`, rebuild, and note it in the report.
3. Commit and push, wait about 90 seconds, then confirm each promoted URL returns 200 on https://onesightstudio.au/<slug>/.
4. `python3 tools/outreach.py && python3 tools/send.py first $(python3 tools/publish.py --list)` (email if a published email is recorded, else SMS to the published mobile).
5. Check Gmail again for replies since the morning and handle them as in 1.2.
6. Commit the logs and push.
7. **Report to Bailey** (Resend → bailzbright1@gmail.com, subject "One Sight daily: <date>"): new previews with links, who was emailed or texted, replies and how they were handled, change requests done, sign-ups and payments, follow-ups sent, take-downs, skipped leads count, anything waiting on his OK, and running totals (previews live, contacted, replied, kept). **Free-month test:** contacted / replied / kept for each `arm` in outreach-log.json (trial vs control), plus the keep rate of each.

## Costs (budget mode, 29 Nov 2026: Bailey has no spare money for a few weeks)
- Google Places: stay inside the free monthly allowance. Cached leads first; photo check uses the cheap photos-only lookup; full details + photo downloads only for businesses with 3+ own HD photos; max 8 photos per site; max 10 new searches a day. Hard daily quotas are set in Google Cloud as the backstop.
- ClickSend: texts must fit one 160-char segment (send.py does this). Email instead of SMS whenever a published email exists. Auto-recharge stays OFF. Report the balance in the daily report; warn Bailey when it's under $5.
- Builder sessions: 1 a day.
- Everything else (GitHub Pages, Resend, FormSubmit, Cloudflare) is free.
