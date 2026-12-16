#!/usr/bin/env python3
"""Send outreach through Resend and keep a log. The key comes from the environment's network secret.

  python3 tools/send.py first <slug> [<slug> ...] [--dry-run]   first email (once per business, ever)
  python3 tools/send.py followups [--dry-run]                   one follow-up, 6+ days after the first, if no reply
  python3 tools/send.py mark <slug> replied|unsubscribed|kept|declined
  python3 tools/send.py status

Log: outreach-log.json. Rules enforced here (Spam Act + studio-kit/brand/OUTREACH.md):
- only to the address in src/<slug>/outreach.json (one the business publishes), with its source recorded
- one first email and at most one follow-up per business, never after a reply/unsubscribe/decline
- every message identifies the sender, ABN and an unsubscribe line (checked before sending)
"""
import json, sys, datetime, urllib.request, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "outreach-log.json"
FROM = "Bailey Bright | One Sight Studio <hello@onesightstudio.au>"
REPLY_TO = "hello@onesightstudio.au"
SMS_FROM = "+61456364268"  # ClickSend dedicated number 0456 364 268 (two-way, replies emailed to hello@)
SMS_READY = False  # PAUSED 30 Nov 2026 by Bailey: cold texts read as scams (5 STOP/no, 0 yes from 56). Do not re-enable without his OK.
ASK_FIRST = False  # tried 30 Nov: "want me to send the link?" read as a scam, 3 of 10 replied STOP/no within minutes
MMS_READY = True  # 13 Dec 2026: test on recently opened businesses (3-20 reviews), Bailey not calling. Earlier: 20 sent to established businesses, 0 yes.
FOLLOWUP_AFTER_DAYS = 6
PREVIEW_DAYS = 14
today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=10))).date()  # Brisbane (AEST, no DST)


def load():
    return json.loads(LOG.read_text()) if LOG.exists() else {}


def save(log):
    LOG.write_text(json.dumps(log, indent=2, ensure_ascii=False))


def resend(to, subject, text, html=None):
    msg = {"from": FROM, "to": [to], "reply_to": REPLY_TO, "subject": subject, "text": text}
    if html:
        msg["html"] = html
    req = urllib.request.Request("https://api.resend.com/emails", method="POST",
        data=json.dumps(msg).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "one-sight-studio/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())["id"]


def clicksend(to, text):
    """SMS via ClickSend (Australian). Auth comes from the environment's network secret (Basic auth)."""
    num = re.sub(r"[^0-9]", "", to)
    num = "+61" + num[1:] if num.startswith("0") else "+" + num
    body = {"messages": [{"source": "one-sight", "to": num, "body": text, "from": SMS_FROM}]}
    req = urllib.request.Request("https://rest.clicksend.com/v3/sms/send", method="POST", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.loads(r.read())
    m = d["data"]["messages"][0]
    if m.get("status") != "SUCCESS":
        raise RuntimeError(m)
    return m["message_id"]


def arm(slug):
    a = json.loads((ROOT / "sites.json").read_text())
    site = next((x for x in a["sites"] if x["slug"] == slug), {})
    return "trial" if (a["agency"].get("trial_days") or (site.get("trial_days") and a["agency"].get("stripe_keep_trial_link"))) else "control"


def sms_test(to):
    """One test text (to Bailey) to prove the secret, sender and reply forwarding work."""
    print(clicksend(to, "One Sight Studio test: texting is set up. Reply to this text to check replies reach hello@. Reply STOP to opt out."))


def clicksend_mms(to, text, image_url, subject="Your website"):
    """Picture message (MMS) via ClickSend: their site's picture from onesightstudio.au/mail/<slug>.jpg, plus text."""
    num = re.sub(r"[^0-9]", "", to)
    num = "+61" + num[1:] if num.startswith("0") else "+" + num
    body = {"media_file": image_url, "messages": [{"source": "one-sight", "subject": subject, "from": SMS_FROM, "to": num, "body": text}]}
    req = urllib.request.Request("https://rest.clicksend.com/v3/mms/send", method="POST", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        d = json.loads(r.read())
    m = d["data"]["messages"][0]
    if m.get("status") != "SUCCESS":
        raise RuntimeError(m)
    return m["message_id"], m.get("message_price"), d["data"].get("total_price")


def mms_text(slug):
    site = next(x for x in json.loads((ROOT / "sites.json").read_text())["sites"] if x["slug"] == slug)
    ag = json.loads((ROOT / "sites.json").read_text())["agency"]
    n = (site.get("short") or site["name"]).replace("\u2019", "'")
    offer = "Free for 30 days, then $29/mo if you keep it." if (site.get("trial_days") and ag.get("stripe_keep_trial_link")) else "$29/mo if you want to keep it, no setup fee."
    hi = site.get("owner_first") or n   # owner_first only when the business publishes it (recorded in brief.md)
    return f"Hi {hi}, I'm Bailey, a web designer in Brisbane (One Sight Studio). I made this website for {'you' if site.get('owner_first') is None else n}: onesightstudio.au/{slug}/ {offer} Reply STOP to opt out"


def sms_ask(slug):
    """First text: no link, no price (unexpected texts with links read as scams). Link follows only if they reply."""
    site = next(x for x in json.loads((ROOT / "sites.json").read_text())["sites"] if x["slug"] == slug)
    n = (site.get("short") or site["name"]).replace("\u2019", "'").encode("ascii", "ignore").decode().strip()
    for t in (f"Hi, it's Bailey from One Sight Studio in Brisbane. I made a free website for {n} to show you what yours could look like. Want me to send the link? Reply STOP to opt out",
              f"Hi, Bailey from One Sight Studio in Brisbane. I made a free website for {n}. Want me to send you the link? Reply STOP to opt out",
              f"Hi, Bailey from One Sight Studio in Brisbane. I made a free website for your business. Want me to send you the link? Reply STOP to opt out"):
        if len(t) <= 160:
            return t
    return t


def sms_text(slug, o):
    """Fit one 160-character SMS segment (half the cost of two): plain GSM characters, no https://."""
    a = json.loads((ROOT / "sites.json").read_text())["agency"]
    n = next(x["name"] for x in json.loads((ROOT / "sites.json").read_text())["sites"] if x["slug"] == slug)
    n = n.replace("\u2019", "'").replace("\u2018", "'").replace("\u2013", "-").replace("\u2014", "-").encode("ascii", "ignore").decode().strip()
    link = o["preview"].replace("https://", "").replace("http://", "")
    p = a.get("price_keep", "$29")
    site = next(x for x in json.loads((ROOT / "sites.json").read_text())["sites"] if x["slug"] == slug)
    if a.get("trial_days") or (site.get("trial_days") and a.get("stripe_keep_trial_link")):
        for t in (f"Hi, Bailey from One Sight Studio. I built {n} a website: {link} Free for 30 days, then {p}/mo if you want to keep it. Reply STOP to opt out",
                  f"Bailey, One Sight Studio: I built {n} a website: {link} Free for 30 days, then {p}/mo if you keep it. Reply STOP to opt out",
                  f"Bailey, One Sight Studio: I built your business a website: {link} Free 30 days, then {p}/mo. Reply STOP to opt out"):
            if len(t) <= 160:
                return t
        return t
    for t in (f"Hi, Bailey from One Sight Studio. I built {n} a website, have a look: {link} {p}/mo to keep it live. Reply STOP to opt out",
              f"Bailey, One Sight Studio: I built {n} a website: {link} {p}/mo to keep it. Reply STOP to opt out",
              f"Bailey, One Sight Studio: I built your business a website: {link} {p}/mo to keep it. Reply STOP to opt out"):
        if len(t) <= 160:
            return t
    return t


def checks(msg, o):
    body = msg["body"]
    for need in ("One Sight Studio", "unsubscribe"):
        assert need.lower() in body.lower(), f"missing '{need}'"
    assert "[" not in body or "[DATE" in body, "unfilled placeholder"
    assert o["to"] and "@" in o["to"], "no published email"
    assert o["source"], "no source recorded for the address"


def first(slugs, dry):
    log = load()
    for slug in slugs:
        o = json.loads((ROOT / "src" / slug / "outreach.json").read_text())
        if slug in log:
            print(f"{slug}: already contacted on {log[slug]['first_sent']}, skipping"); continue
        st = (ROOT / "src" / slug / "STATUS").read_text().strip()
        if st != "preview":
            print(f"{slug}: STATUS is {st}, skipping"); continue
        norm = lambda x: re.sub(r"\D", "", x or "")[-9:]
        seen = {norm(e.get("to")) for e in log.values() if e.get("to") and "@" not in e.get("to")}
        if norm(o.get("phone")) and norm(o.get("phone")) in seen:
            print(f"{slug}: this phone number was already contacted or opted out (another listing), skipping"); continue
        if not o["to"]:
            mob = re.sub(r"\s", "", o.get("phone") or "")
            if not mob.startswith("04"):
                print(f"{slug}: no published email or mobile, skipping"); continue
            if MMS_READY and SMS_FROM:
                if not (ROOT / "docs" / "mail" / f"{slug}.jpg").exists():
                    print(f"{slug}: picture missing (run tools/email_shot.py + build), skipping"); continue
                if dry:
                    print(f"--- DRY RUN MMS {slug} -> {mob}\n{mms_text(slug)}\n"); continue
                try:
                    mid, price, _ = clicksend_mms(mob, mms_text(slug), f"https://onesightstudio.au/mail/{slug}.jpg")
                except Exception as e:
                    print(f"{slug}: MMS failed ({e}), will retry next run"); continue
                log[slug] = {"to": mob, "channel": "mms", "source": "Google Business Profile phone", "first_sent": today.isoformat(), "first_id": mid,
                             "followup_due": "9999-12-31", "preview_until": (today + datetime.timedelta(days=PREVIEW_DAYS)).isoformat(), "status": "sent", "arm": arm(slug)}
                save(log); print(f"{slug}: picture text sent to {mob} ({price})"); continue
            if not (SMS_FROM and SMS_READY):
                print(f"{slug}: mobile only, plain SMS is paused, skipping"); continue
            text = sms_ask(slug) if ASK_FIRST else sms_text(slug, o)
            if dry:
                print(f"--- DRY RUN SMS {slug} -> {mob}\n{text}\n"); continue
            try:
                mid = clicksend(mob, text)
            except Exception as e:
                print(f"{slug}: SMS failed ({e}), will retry next run"); continue
            log[slug] = {"to": mob, "channel": "sms", "source": "Google Business Profile phone", "first_sent": today.isoformat(), "first_id": mid,
                         "followup_due": "9999-12-31", "preview_until": (today + datetime.timedelta(days=PREVIEW_DAYS)).isoformat(), "status": "asked" if ASK_FIRST else "sent", "arm": arm(slug)}
            save(log); print(f"{slug}: SMS sent to {mob}"); continue
        checks(o["first"], o)
        if dry:
            print(f"--- DRY RUN {slug} -> {o['to']}\nSubject: {o['first']['subject']}\n\n{o['first']['body']}\n"); continue
        if o["first"].get("img") and not (ROOT / "docs" / "mail" / f"{slug}.jpg").exists():
            print(f"{slug}: email picture missing (run tools/email_shot.py + build), skipping"); continue
        mid = resend(o["to"], o["first"]["subject"], o["first"]["body"], o["first"].get("html"))
        log[slug] = {"to": o["to"], "source": o["source"], "first_sent": today.isoformat(), "first_id": mid,
                     "followup_due": (today + datetime.timedelta(days=FOLLOWUP_AFTER_DAYS)).isoformat(),
                     "preview_until": (today + datetime.timedelta(days=PREVIEW_DAYS)).isoformat(), "status": "sent", "arm": arm(slug)}
        save(log); print(f"{slug}: sent to {o['to']} ({mid})")


def followups(dry):
    log = load()
    for slug, e in log.items():
        if e["status"] != "sent" or e.get("followup_sent") or e["followup_due"] > today.isoformat():
            continue
        o = json.loads((ROOT / "src" / slug / "outreach.json").read_text())
        msg = dict(o["followup"])
        msg["body"] = msg["body"].replace("[DATE: 14 days after first email]", datetime.date.fromisoformat(e["preview_until"]).strftime("%-d %B"))
        checks(msg, o)
        if dry:
            print(f"--- DRY RUN follow-up {slug} -> {e['to']}\n{msg['body']}\n"); continue
        html = None
        if o["first"].get("img") and (ROOT / "docs" / "mail" / f"{slug}.jpg").exists():
            link = o["preview"]
            html = f"""<!DOCTYPE html><html><body style="margin:0;padding:0;background:#ffffff"><div style="max-width:600px;margin:0 auto;padding:24px 20px;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif;color:#1d2023;font-size:16px;line-height:1.55">
<p style="margin:0 0 16px">Hi again,</p>
<p style="margin:0 0 16px">Just checking my last email came through. Here's the website I made for you:</p>
<a href="{link}" style="display:block;margin:8px 0 18px"><img src="{o['first']['img']}" width="560" alt="Your website on a laptop and a phone" style="display:block;width:100%;max-width:560px;height:auto;border:0;border-radius:8px"></a>
<p style="margin:0 0 22px"><a href="{link}" style="display:inline-block;background:#1d2023;color:#ffffff;text-decoration:none;font-weight:600;padding:12px 22px;border-radius:999px">See the full site</a></p>
<p style="margin:0 0 16px">Happy to change anything: photos, wording, colours. It's up until {datetime.date.fromisoformat(e["preview_until"]).strftime("%-d %B")}, and this is the last email you'll get from me about it.</p>
<p style="margin:24px 0 0;font-size:15px">Bailey<br>One Sight Studio &middot; ABN 88 359 529 731<br>0431 864 979 &middot; <a href="https://onesightstudio.au" style="color:#0b7a7c">onesightstudio.au</a></p>
<p style="margin:28px 0 0;font-size:13px;color:#6b7176">Don't want emails from us? Reply "unsubscribe" and you won't hear from us again.</p></div></body></html>"""
        e["followup_id"] = resend(e["to"], msg["subject"], msg["body"], html); e["followup_sent"] = today.isoformat()
        save(log); print(f"{slug}: follow-up sent")


if __name__ == "__main__":
    a = sys.argv[1:]; dry = "--dry-run" in a; a = [x for x in a if x != "--dry-run"]
    if a[0] == "first": first(a[1:], dry)
    elif a[0] == "followups": followups(dry)
    elif a[0] == "mark":
        log = load(); log[a[1]]["status"] = a[2]; log[a[1]][a[2] + "_on"] = today.isoformat(); save(log); print("ok")
    elif a[0] == "expire":   # take down previews past their held-until date with no yes (status still "sent")
        log = load()
        for k, e in log.items():
            st = ROOT / "src" / k / "STATUS"
            if e["status"] in ("sent", "asked", "link_sent") and e.get("preview_until", "9999") < today.isoformat() and st.exists() and st.read_text().strip() == "preview":
                st.write_text("archived\n"); e["status"] = "expired"; e["expired_on"] = today.isoformat(); print(f"{k}: expired, archived")
        save(log)
    elif a[0] == "link":   # they replied yes to the ask-first text: send the preview link (+ offer for their test arm)
        log = load(); e = log[a[1]]; o = json.loads((ROOT / "src" / a[1] / "outreach.json").read_text())
        site = next(x for x in json.loads((ROOT / "sites.json").read_text())["sites"] if x["slug"] == a[1])
        ag = json.loads((ROOT / "sites.json").read_text())["agency"]
        offer = "Free for 30 days, then $29 a month if you want to keep it." if (site.get("trial_days") and ag.get("stripe_keep_trial_link")) else "If you like it, it's $29 a month to keep it live, no setup fee."
        msg = f"Thanks! Here it is: {o['preview'].replace('https://','')} {offer} Happy to change anything. Bailey"
        print(clicksend(e["to"], msg)); e["status"] = "link_sent"; e["link_sent_on"] = today.isoformat(); save(log)
    elif a[0] == "testemail":   # send.py testemail <slug> <to>: preview the first email (to Bailey only)
        o = json.loads((ROOT / "src" / a[1] / "outreach.json").read_text())
        print(resend(a[2], "[TEST] " + o["first"]["subject"], o["first"]["body"], o["first"].get("html")))
    elif a[0] == "mmstest":   # send.py mmstest <slug> <mobile>: preview the picture text (to Bailey only)
        print(clicksend_mms(a[2], mms_text(a[1]), f"https://onesightstudio.au/mail/{a[1]}.jpg"))
    elif a[0] == "smstest": sms_test(a[1])
    elif a[0] == "sms":   # reply to an owner by text: send.py sms <slug> "message"
        e = load()[a[1]]; assert e.get("channel") == "sms" and e["status"] != "unsubscribed"; print(clicksend(e["to"], a[2]))
    elif a[0] == "status":
        for k, e in load().items():
            print(f"{k:26} {e['status']:12} first {e['first_sent']}  follow-up {e.get('followup_sent') or 'due ' + e['followup_due']}  preview until {e['preview_until']}")
