#!/usr/bin/env python3
"""Regenerate src/<slug>/outreach.md for every site from sites.json (studio-kit/brand/OUTREACH.md template).
Run after changing your details, domain price, preview base URL or a site's contact info:  python3 tools/outreach.py"""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
c = json.loads((ROOT / "sites.json").read_text())
a = c["agency"]
v = lambda k, ph: a.get(k) or ph
trial = a.get("trial_days")
offer = (f"free for 30 days, then {a.get('price_keep','$29')} a month if you want to keep it" if trial else f"for {a.get('price_keep','$29')} a month")
sms_offer = (f"Free for 30 days, then {a.get('price_keep','$29')}/mo if you want to keep it" if trial else f"Live for {a.get('price_keep','$29')}/mo if you like it")
sig = f"{v('your_name','[YOUR NAME]')}\nOne Sight Studio · ABN {v('abn','[ABN]')} · {v('mobile','[MOBILE]')} · {v('email','[EMAIL]')}"
first = v('your_name', '[YOUR NAME]').split()[0]
for s in c["sites"]:
    trial = a.get("trial_days") or (s.get("trial_days") and a.get("stripe_keep_trial_link"))
    offer = (f"free for 30 days, then {a.get('price_keep','$29')} a month if you want to keep it" if trial else f"for {a.get('price_keep','$29')} a month")
    sms_offer = (f"Free for 30 days, then {a.get('price_keep','$29')}/mo if you want to keep it" if trial else f"Live for {a.get('price_keep','$29')}/mo if you like it")
    n, slug = s["name"], s["slug"]
    if not (ROOT / "src" / slug / "index.html").exists():
        continue
    link = f"{a['preview_base'].rstrip('/')}/{slug}/"
    dom = (f"We'd connect it to your existing domain, {s['existing_domain']}." if s.get("existing_domain") else
           f"If you don't have a domain yet, we can register one in your name. The registration fee is {a.get('domain_price') or '[DOMAIN PRICE]'} a year, paid by you and separate from the monthly fee.")
    to = s.get("outreach_email") or "(not found yet: only use an email or mobile they publish for customers)"
    src = s.get("outreach_source") or "(record where you found it)"
    t = f"""# Outreach: {n}

**Preview:** {link}
**Send to:** {to}
**Found at:** {src}

---

**Subject:** I built a website for {n}

Hi {s.get('owner_first') or s.get('short') or n},

I'm {v('your_name','[YOUR NAME]')} from One Sight Studio in {v('suburb','[YOUR SUBURB]')}. I came across {n} on {s.get('found_on') or '[WHERE]'} and put together a website for you. It's already built. Have a look:

{link}

If you like it, it can be live on your own domain this week, {offer}. No setup fee, no lock-in, and changes are included. Want something changed first? There's a "Request changes" button at the top of the preview.

{dom}

Once it's live, we can also add it to your Google Business Profile so it shows when people search for you on Google and Maps.

If it's not for you, no worries. The preview comes down in 14 days.

{sig}

Don't want emails from us? Reply "unsubscribe" and you won't hear from us again.

---

**Follow-up (once, 5–7 days later, only if no reply)**
**Subject:** Re: I built a website for {n}

Hi there, just checking the link came through: {link}. Happy to change anything: photos, wording, colours. The preview is up until [DATE: 14 days after first email].

{first} · One Sight Studio
Reply "unsubscribe" to stop these emails.
"""
    ph = re.sub(r"\s", "", s.get("phone", ""))
    if ph.startswith("04"):
        t += f"""
---

**SMS** (this mobile is published for customers: {s['phone']})

Hi, {first} from One Sight Studio here. I built a website for {n}, have a look: {link}. {sms_offer}, no setup fee. Reply STOP to opt out.
"""
    (ROOT / "src" / slug / "outreach.md").write_text(t)
    # machine-readable copy for tools/send.py
    body1 = t.split("**Subject:** I built a website for")[1].split("\n", 1)[1].split("\n---")[0].strip()
    body2 = t.split(f"**Subject:** Re: I built a website for {n}")[1].split("\n---")[0].strip()
    img = f"{a['preview_base'].rstrip('/')}/mail/{slug}.jpg"
    E = lambda x: x.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    P = lambda x: f'<p style="margin:0 0 16px;font-size:16px;line-height:1.55;color:#1d2023">{x}</p>'
    html = f"""<!DOCTYPE html><html><body style="margin:0;padding:0;background:#ffffff">
<div style="max-width:600px;margin:0 auto;padding:24px 20px;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif">
{P(f"Hi {E(s.get('owner_first') or (s.get('short') or n))},")}
{P(f"I'm {E(v('your_name','Bailey'))}, a web designer in {E(v('suburb','Brisbane'))}. I came across {E(n)} on Google and made you a new website from your own Google photos, hours and reviews. Here's how it looks:")}
<a href="{link}" style="display:block;margin:8px 0 18px;text-decoration:none"><img src="{img}" width="560" alt="The website built for {E(n)}, on a laptop and a phone" style="display:block;width:100%;max-width:560px;height:auto;border:0;border-radius:8px"></a>
<p style="margin:0 0 22px"><a href="{link}" style="display:inline-block;background:#1d2023;color:#ffffff;text-decoration:none;font-weight:600;font-size:16px;padding:12px 22px;border-radius:999px">See the full site</a></p>
{P(f"If you like it, it can be live on your own domain this week, {E(offer)}. No setup fee, no lock-in, and changes are included. Want something changed first? Just reply to this email.")}
{P(E(dom))}
{P("If it's not for you, no worries. The preview comes down in 14 days.")}
<p style="margin:24px 0 0;font-size:15px;line-height:1.5;color:#1d2023">{E(v('your_name','Bailey'))}<br>One Sight Studio &middot; ABN {E(v('abn',''))}<br>{E(v('mobile',''))} &middot; <a href="https://onesightstudio.au" style="color:#0b7a7c">onesightstudio.au</a></p>
<p style="margin:28px 0 0;font-size:13px;line-height:1.5;color:#6b7176">Don't want emails from us? Reply "unsubscribe" and you won't hear from us again.</p>
</div></body></html>"""
    (ROOT / "src" / slug / "outreach.json").write_text(json.dumps({
        "to": s.get("outreach_email", ""), "source": s.get("outreach_source", ""), "phone": s.get("phone", ""),
        "first": {"subject": f"I built a website for {n}", "body": body1, "html": html, "img": img},
        "followup": {"subject": f"Re: I built a website for {n}", "body": body2},
        "preview": link}, indent=2, ensure_ascii=False))
    print("wrote", slug)
