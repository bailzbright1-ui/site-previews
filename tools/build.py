#!/usr/bin/env python3
"""Build preview sites into docs/ (served by GitHub Pages) or a live site into live/.

Preview (all sites):   python3 tools/build.py
Go live (one site):    python3 tools/build.py --live <slug> --email owner@biz.com.au [--domain biz.com.au] [--phone "0400 000 000"]

Source pages in src/<slug>/index.html use these tokens:
  {{NAME}} {{AGENCY}} {{PHONE_DISPLAY}} {{PHONE_HREF}} {{CALL_LABEL}} {{BOOK_URL}} {{FORM_ENDPOINT}} {{YEAR}}
and these preview-only markers, which the live build strips:
  <!--PREVIEW--> ... <!--/PREVIEW-->      (blocks, e.g. the preview banner)
  any line containing PREVIEW-ONLY         (e.g. the noindex meta tag)
"""
import html as html_mod
import os, argparse, datetime, json, re, shutil, sys, zipfile
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, DOCS, LIVE = ROOT / "src", ROOT / "docs", ROOT / "live"


def load():
    d = json.loads((ROOT / "sites.json").read_text(encoding="utf-8"))
    have = {x["slug"] for x in d["sites"]}
    for f in sorted((ROOT / "src").glob("*/site.json")):   # builder drafts not yet merged by tools/publish.py
        x = json.loads(f.read_text())
        if x["slug"] not in have:
            d["sites"].append(x)
    return d


SOCIAL_ICONS = {
    "facebook": '<path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/>',
    "instagram": '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".6" fill="currentColor"/>',
    "tiktok": '<path d="M21 7.9v4a10 10 0 0 1-5-1.9v4.5a6.5 6.5 0 1 1-8-6.3v4.3a2.5 2.5 0 1 0 4 2V3h4.1A6 6 0 0 0 21 7.9z"/>',
    "youtube": '<rect x="2" y="5" width="20" height="14" rx="4"/><path d="M10 9l5 3-5 3z"/>',
    "linkedin": '<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-4 0v7h-4v-7a6 6 0 0 1 6-6z"/><rect x="2" y="9" width="4" height="12"/><circle cx="4" cy="4" r="2"/>',
}


def social_html(social):
    """Footer icon links for the business's own social pages (only links recorded in brief.md)."""
    if not social:
        return ""
    links = "".join(
        f'<a href="{html_mod.escape(url)}" target="_blank" rel="noopener" aria-label="{k.title()}" title="{k.title()}" '
        'style="display:inline-flex;width:40px;height:40px;border:1px solid currentColor;border-radius:50%;align-items:center;justify-content:center;opacity:.85;color:inherit">'
        f'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{SOCIAL_ICONS[k]}</svg></a>'
        for k, url in social.items() if url and k in SOCIAL_ICONS)
    return f'<div class="os-social" data-social style="display:flex;gap:10px;flex-wrap:wrap">{links}</div>' if links else ""


def on_trial(site, agency):
    """Free-month A/B test: the site's arm (trial_days) only counts once the trial Stripe link exists."""
    return bool(agency.get("trial_days") or (site.get("trial_days") and agency.get("stripe_keep_trial_link")))


def held_until(slug):
    """The real take-down date: preview_until from the outreach log, or 14 days from today if not contacted yet
    (it is contacted the same evening it's published). send.py expire takes it down on that date."""
    log = ROOT / "outreach-log.json"
    e = json.loads(log.read_text()).get(slug) if log.exists() else None
    d = datetime.date.fromisoformat(e["preview_until"]) if e and e.get("preview_until") else datetime.date.today() + datetime.timedelta(days=14)
    return d.strftime("%a %-d %b")


def phone_tokens(phone):
    if phone:
        digits = re.sub(r"[^\d+]", "", phone)
        return {"PHONE_DISPLAY": phone, "PHONE_HREF": f"tel:{digits}", "CALL_LABEL": f"Call {phone}"}
    # No published number yet: call buttons become "request a call back" and scroll to the form.
    return {"PHONE_DISPLAY": "Request a call back", "PHONE_HREF": "#quote", "CALL_LABEL": "Request a call back"}


def render(html, site, agency, live=False, endpoint=""):
    toks = {
        "PREVIEW_BAR": (ROOT / "tools/snippet_previewbar.html").read_text(encoding="utf-8"),
        "CLAIM_LINK": f"../keep/?site={site['slug']}",
        "STUDIO_EMAIL": agency.get("email", ""), "STUDIO_MOBILE": agency.get("mobile", ""),
        "STUDIO_MOBILE_HREF": re.sub(r"[^0-9+]", "", agency.get("mobile", "")),
        "YOUR_FIRST": (agency.get("your_name") or "us").split()[0],
        "BAR_OFFER": "free for 30 days" if on_trial(site, agency) else agency.get("price_keep", "$29") + "/mo",
        "BAR_OFFER_S": "30 days free" if on_trial(site, agency) else agency.get("price_keep", "$29") + "/mo",
        "BAR_NOTE": (f'<span class="l"> Free for 30 days, then {agency.get("price_keep", "$29")} a month if you want to keep it.</span>' if on_trial(site, agency) else ""),
        "STUDIO_SITE": agency.get("studio_site") or "../",
        "NAME": site["name"], "AGENCY": agency["name"], "BOOK_URL": site.get("book_url") or "#contact",
        "FORM_ENDPOINT": endpoint, "SOCIAL": social_html(site.get("social")), "HELD_UNTIL": held_until(site["slug"]), "YEAR": str(datetime.date.today().year),
        **phone_tokens(site.get("phone", "")),
    }
    for k in ("PREVIEW_BAR",):  # snippets first, they contain tokens
        html = html.replace("{{" + k + "}}", toks.pop(k))
    if "{{SOCIAL}}" not in html and toks["SOCIAL"]:   # hand-built pages: add a row at the end of the footer
        html = html.replace("</footer>", '<div style="max-width:1200px;margin:0 auto;padding:14px 24px 0">' + toks["SOCIAL"] + "</div></footer>", 1)
    if live:
        credit = (ROOT / "tools/snippet_builtby.html").read_text(encoding="utf-8")
        html = html.replace("</footer>", '<div style="padding:8px 0">' + credit + "</div></footer>", 1)
    for k, v in toks.items():
        html = html.replace("{{" + k + "}}", v)
    if live:
        html = re.sub(r"<!--PREVIEW-->.*?<!--/PREVIEW-->", "", html, flags=re.S)
        html = "\n".join(l for l in html.splitlines() if "PREVIEW-ONLY" not in l)
    from motion import HEAD as MH, BODY as MB
    if "data-no-motion" not in html:
        html = html.replace("</head>", MH + "\n</head>", 1).replace("</body>", MB + "\n</body>", 1)
    left = re.findall(r"\{\{[A-Z_]+\}\}", html)
    if left:
        sys.exit(f"{site['slug']}: unresolved tokens {sorted(set(left))}")
    return html


def build_previews(data):
    # docs/CNAME tells GitHub Pages to serve on the custom domain (onesightstudio.au).
    # Keep it across rebuilds, or the custom domain gets switched off.
    cname = (DOCS / "CNAME").read_text() if (DOCS / "CNAME").exists() else ""
    if DOCS.exists():
        shutil.rmtree(DOCS)
    DOCS.mkdir()
    (DOCS / ".nojekyll").write_text("")
    if cname:
        (DOCS / "CNAME").write_text(cname)
    for s in data["sites"]:
        src = SRC / s["slug"] / "index.html"
        st = SRC / s["slug"] / "STATUS"
        stv = st.read_text().strip() if st.exists() else ""
        if stv == "archived" or (stv in ("draft", "ready") and not os.environ.get("PREVIEW_DRAFTS")):
            print(f"skip {s['slug']} ({stv})")
            continue
        if not src.exists():
            print(f"skip {s['slug']} (no source yet)")
            continue
        out = DOCS / s["slug"]
        out.mkdir(parents=True)
        out.joinpath("index.html").write_text(render(src.read_text(encoding="utf-8"), s, data["agency"]), encoding="utf-8")
        for extra in (SRC / s["slug"]).iterdir():  # copy any images/assets
            if extra.name not in ("index.html", "design.md", "src-img", "brief.md", "STATUS", "outreach.md"):
                (shutil.copytree if extra.is_dir() else shutil.copy2)(extra, out / extra.name)
        print(f"built docs/{s['slug']}/")


def build_studio(data):
    """One Sight Studio's own pages (home + keep/claim flow) into docs/ root."""
    a = data["agency"]
    sites = {s["slug"]: {"name": s["name"], **({"trial": 1} if on_trial(s, a) else {})} for s in data["sites"] if (SRC / s["slug"] / "index.html").exists() and not ((SRC / s["slug"] / "STATUS").exists() and (SRC / s["slug"] / "STATUS").read_text().strip() in ("archived", "draft", "ready"))}
    dl = ""
    for label, key, href in (("Name", "your_name", None), ("Email", "email", "mailto:"), ("Mobile", "mobile", "tel:")):
        if a.get(key):
            v = a[key]
            val = f'<a href="{href}{re.sub(r"[^0-9+@a-zA-Z._-]", "", v)}">{v}</a>' if href else v
            dl += f"<div><dt class=\"small\">{label}</dt><dd>{val}</dd></div>"
    if not dl:
        dl = '<div><dd class="small" style="color:var(--ink-muted)">Contact details coming soon.</dd></div>'
    toks = {
        "PRICE_KEEP": a.get("price_keep", "$29"), "PRICE_GROW": a.get("price_grow", "$59"),
        "YEAR": str(datetime.date.today().year), "CONTACT_DL": dl,
        "YOUR_FIRST": (a.get("your_name") or "us").split()[0], "MOBILE": a.get("mobile", ""),
        "MOBILE_HREF": re.sub(r"[^0-9+]", "", a.get("mobile", "")),
        "ABN_LINE": f" · ABN {a['abn']}" if a.get("abn") else "",
        "STUDIO_ROBOTS": "" if a.get("email") and a.get("abn") else '<meta name="robots" content="noindex, nofollow">',
        "SITES_JSON": json.dumps(sites),
        "DOMAIN_FEE": f"{a['domain_price']} for a .com.au" if a.get("domain_price") else "the registrar's fee, at cost",
        **(lambda t, pk: {
            "OFFER_LINE": f"your first month is free, then it's {pk} a month." if t else f"it goes live for {pk} a month.",
            "COMPARE_LINE": f"First month free, then {pk} a month." if t else f"then {pk} a month.",
            "TRIAL_NOTE": " Your first month is free on Keep and Grow. We remind you before your first payment." if t else "",
            "TRIAL_FAQ": f'<details><summary>How does the free month work?</summary><p>Your site goes live and you pay nothing for the first {t} days. We email you before your first payment. If you cancel before then, you are not charged.</p></details>' if t else "",
            "KEEP_FINE": f"Your first month is free. You enter your card on a secure Stripe page, and you are not charged until day {t + 1}. We remind you before then, and you can cancel before then at no cost." if t else "You'll pay by card on a secure Stripe page.",
            "TODAY_ROW": '<div><span>Due today</span><span>$0</span></div>' if t else "",
            "MONTHLY_LABEL": f"Monthly, after {t} days free" if t else "Monthly",
            "GO_LABEL": "Start my free month" if t else "Continue to secure payment",
        })(a.get("trial_days"), a.get("price_keep", "$29")),
        # Online sign-up on but no Grow payment link yet: show Keep only
        **(lambda grow: {
            "GROW_HIDDEN": "" if grow else ' hidden style="display:none"',
            "TOP_PLAN": "Grow" if grow else "Keep",
            "PLANS_MONTHLY": "Keep and Grow are" if grow else "Keep is",
            "CHANGES_LINE": "Keep includes 1 change a month, Grow up to 3." if grow else "Keep includes 1 change a month.",
        })(bool(a.get("stripe_grow_link")) or not a.get("stripe_keep_link")),
        "PORTAL_LINE": (f'\n  <p style="color:var(--ink-muted)">Need to update your card or cancel? <a href="{a["stripe_portal_link"]}">Manage your plan</a>.</p>'
                        if a.get("stripe_portal_link") else ""),
        "KEEP_CFG": json.dumps({"email": a.get("email", ""), "price": a.get("price_keep", "$29"), "stripe_keep": a.get("stripe_keep_link", ""), "stripe_grow": a.get("stripe_grow_link", ""), "stripe_keep_trial": a.get("stripe_keep_trial_link", ""),
                                "mobile": a.get("mobile", ""), "first": (a.get("your_name") or "").split()[0] if a.get("your_name") else ""}),
    }
    studio = ROOT / "studio"
    for page in studio.rglob("index.html"):
        html = page.read_text(encoding="utf-8")
        for k, v in toks.items():
            html = html.replace("{{" + k + "}}", v)
        left = re.findall(r"\{\{[A-Z_]+\}\}", html)
        if left:
            sys.exit(f"studio {page}: unresolved tokens {sorted(set(left))}")
        out = DOCS / page.relative_to(studio)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
    shutil.copytree(studio / "assets", DOCS / "assets", dirs_exist_ok=True)
    if (studio / "mail").exists():   # outreach email pictures, /mail/<slug>.jpg
        shutil.copytree(studio / "mail", DOCS / "mail", dirs_exist_ok=True)
    if (studio / "keep" / "shots").exists():
        shutil.copytree(studio / "keep" / "shots", DOCS / "keep" / "shots", dirs_exist_ok=True)
    print("built studio pages (docs/index.html, docs/keep/)")


def build_live(data, slug, email, domain, phone):
    site = next((s for s in data["sites"] if s["slug"] == slug), None)
    if not site:
        sys.exit(f"unknown slug {slug}")
    if phone:
        site["phone"] = phone
    out = LIVE / slug
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    endpoint = f"https://formsubmit.co/ajax/{email}"
    html = render((SRC / slug / "index.html").read_text(encoding="utf-8"), site, data["agency"], live=True, endpoint=endpoint)
    out.joinpath("index.html").write_text(html, encoding="utf-8")
    for extra in (SRC / slug).iterdir():
        if extra.name not in ("index.html", "design.md", "src-img", "brief.md", "STATUS", "outreach.md"):
            (shutil.copytree if extra.is_dir() else shutil.copy2)(extra, out / extra.name)
    if domain:
        out.joinpath("CNAME").write_text(domain + "\n")
        out.joinpath("robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: https://{domain}/sitemap.xml\n")
        out.joinpath("sitemap.xml").write_text(
            f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            f'<url><loc>https://{domain}/</loc></url></urlset>\n')
    zpath = LIVE / f"{slug}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in out.rglob("*"):
            z.write(f, f.relative_to(out))
    print(f"live site ready: live/{slug}/  (zip: live/{slug}.zip)")
    print(f"form enquiries -> {email} (FormSubmit sends them a one-time 'activate' email on the first enquiry)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--live", metavar="SLUG")
    ap.add_argument("--email", help="owner's email for enquiry forms (required with --live)")
    ap.add_argument("--domain", default="")
    ap.add_argument("--phone", default="")
    a = ap.parse_args()
    d = load()
    if a.live:
        if not a.email:
            sys.exit("--email is required with --live")
        build_live(d, a.live, a.email, a.domain, a.phone)
    else:
        build_previews(d)
        build_studio(d)
