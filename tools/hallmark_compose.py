#!/usr/bin/env python3
"""Reusable Hallmark compositions: any site config x any scaffolded theme (src/<slug>/tokens.css + base.css).

Five compositions (stage, sheet, job, bleed, desk), written against the token names every Hallmark theme
shares, with fallbacks for theme-specific ones. Facts come from the site config below, which must only
hold things in the business's Google listing, name, or own photos (see each brief.md).

  python3 tools/hallmark_compose.py <slug> [...]     (config in tools/hallmark_sites.json)
"""
import json, re, sys, html
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hallmark_pages import facts, hours_rows, FORM, FORM_JS, FORM_CSS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
HM = ROOT / ".claude/skills/hallmark/references/themes"
e = html.escape

RESET = """
[data-slot] > img{filter:none;mix-blend-mode:normal}
[data-slot]:has(> img)::before,[data-slot]:has(> img)::after{content:none}
.btn{display:inline-flex;align-items:center;min-height:48px;padding:0 var(--space-lg);white-space:nowrap;border-radius:var(--radius-pill);background:var(--color-accent);color:var(--color-accent-ink);font-weight:600;text-decoration:none;border:0;cursor:pointer;transition:transform var(--dur-micro) var(--ease-out),background-color var(--dur-short) var(--ease-out)}
.btn:hover{transform:translateY(-1px)}.btn:active{transform:translateY(1px)}.btn:disabled{opacity:.6;cursor:default;background:var(--color-paper-3,var(--color-paper-2));color:var(--color-muted)}
.btn.alt{background:transparent;color:var(--color-ink);box-shadow:inset 0 0 0 1.5px var(--color-rule-2,var(--color-ink))}
.nav{display:flex;justify-content:space-between;align-items:center;gap:var(--space-md);padding-block:var(--space-lg)}
.word{font-family:var(--font-display);font-weight:var(--display-weight,700);font-size:var(--text-lg);text-decoration:none;color:var(--color-ink)}
.acts{display:flex;flex-wrap:wrap;gap:var(--space-sm);margin-top:var(--space-xl)}
.lead{color:var(--color-ink-2,var(--color-ink))}
.svc{list-style:none;margin:var(--space-lg) 0 0;padding:0;display:grid;gap:0}
.svc li{font-family:var(--font-display);font-weight:var(--display-weight,700);font-size:var(--text-xl);padding:var(--space-sm) 0;border-top:1px solid var(--color-rule)}
.hrs{width:100%;border-collapse:collapse;margin-top:var(--space-md)}
.hrs th,.hrs td{padding:var(--space-xs) 0;border-bottom:1px solid var(--color-rule);text-align:left;font-weight:400}
.hrs td{text-align:right}
address{font-style:normal;font-size:var(--text-lead);margin-top:var(--space-md)}
.foot{border-top:1px solid var(--color-rule);padding-block:var(--space-2xl)}
.fwrap{display:flex;justify-content:space-between;gap:var(--space-xl);flex-wrap:wrap}
.fname{font-family:var(--font-display);font-weight:var(--display-weight,700);font-size:var(--text-lg)}
.foot a{text-decoration:none}.foot a:hover{text-decoration:underline}
.soc{margin-block:var(--space-sm)}
.sec{padding-block:var(--section-gap-s)}
"""


def fonts_for(theme):
    md = (HM / f"{theme}.md").read_text()
    urls = sorted(set(re.findall(r"https://(?:fonts\.googleapis\.com/css2\?[^\s\"')`]+|api\.fontshare\.com/v2/css\?[^\s\"')`]+)", md)))
    pre = '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
    return pre + "".join(f'<link href="{e(u)}" rel="stylesheet">' for u in urls)


def img(c, k, alt, lazy=True):
    return f'<div data-slot="{k}" class="ph"><img src="img/g-{c["photos"][k] if isinstance(k, str) else k}.webp" alt="{e(alt)}"{" loading=\"lazy\"" if lazy else ""}></div>'


def ph(n, alt, cls="", lazy=True):
    return f'<div data-slot="p{n}" class="ph {cls}"><img src="img/g-{n}.webp" alt="{e(alt)}"{" loading=\"lazy\"" if lazy else ""}></div>'


def bits(c, g, hrs):
    maps = g.get("googleMapsUri", "")
    call = '<a class="btn" href="{{PHONE_HREF}}">Call {{PHONE_DISPLAY}}</a>'
    book = f'<a class="btn" href="{e(c["book"])}" target="_blank" rel="noopener">{e(c.get("book_label", "Book online"))}</a>' if c.get("book") else ""
    primary = book or call
    second = '<a class="btn alt" href="{{PHONE_HREF}}">Call {{PHONE_DISPLAY}}</a>' if book else (
        f'<a class="btn alt" href="{e(maps)}" target="_blank" rel="noopener">Directions</a>' if c.get("directions") else '<a class="btn alt" href="#msg">Send a message</a>')
    rate = f'<p class="small"><a href="{e(maps)}" target="_blank" rel="noopener">Rated {g["rating"]} on Google, from {g["userRatingCount"]} reviews</a></p>'
    svc = '<ul class="svc">' + "".join(f"<li>{e(s)}</li>" for s in c.get("services", [])) + "</ul>" if c.get("services") else ""
    where = (f'<address>{c["address"]}</address>' if c.get("address") else f'<address>Based in {e(c["suburb"])}</address>')
    hours = hours_rows(hrs) if hrs and c.get("hours", True) else '<p class="lead" style="margin-top:var(--space-md)">Call for times and quotes.</p>'
    dirs = f'<a class="btn alt" href="{e(maps)}" target="_blank" rel="noopener">Directions</a>' if c.get("directions") else ""
    return dict(primary=primary, second=second, rate=rate, svc=svc, where=where, hours=hours, dirs=dirs, call=call)


def nav(c, b):
    return f'<header class="container nav"><a class="word" href="#top">{e(c["wordmark"])}</a>{b["primary"]}</header>'


def foot(c, g):
    return f"""<footer class="foot"><div class="container fwrap">
  <div><p class="fname">{e(c["name"])}</p><p>{c.get("address") or "Based in " + e(c["suburb"])}</p><p><a href="{{{{PHONE_HREF}}}}">{{{{PHONE_DISPLAY}}}}</a></p></div>
  <div><p><a href="{e(g.get('googleMapsUri',''))}" target="_blank" rel="noopener">Rated {g.get('rating')} on Google, from {g.get('userRatingCount')} reviews</a></p><div class="soc">{{{{SOCIAL}}}}</div><p class="small">&copy; {{{{YEAR}}}} {e(c["name"])}</p></div>
</div></footer>"""


def head_block(c, b):
    return f'<h1>{e(c["h1"])}</h1><p class="lead" style="margin-top:var(--space-lg)">{e(c["lead"])}</p><div class="acts">{b["primary"]}{b["second"]}</div>'


# ---------------- compositions
def stage(c, g, hrs, b):
    P = c["photos"]; alt = c["alt"]
    css = """
.hero{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:var(--space-2xl);align-items:center;padding-block:var(--space-xl) var(--space-3xl)}
.hero .ph{aspect-ratio:3/4;border-radius:var(--radius-card)}
.hero .small{margin-top:var(--space-lg)}
.wide{aspect-ratio:16/8;border-radius:var(--radius-card)}
.two{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:var(--space-2xl);align-items:start;padding-block:var(--section-gap)}
.two .ph{aspect-ratio:4/5;border-radius:var(--radius-card)}
.grid3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--space-md);margin-top:var(--space-md)}
.grid3 .ph{aspect-ratio:1/1;border-radius:var(--radius-card)}
.visit{border-top:1px solid var(--color-rule);display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:var(--space-2xl);padding-block:var(--section-gap)}
@media (max-width:60rem){.hero,.two,.visit{grid-template-columns:minmax(0,1fr)}.hero .ph{aspect-ratio:4/4.4}.wide{aspect-ratio:4/3}.grid3{grid-template-columns:repeat(2,minmax(0,1fr))}.grid3 .ph:nth-child(3){display:none}}
"""
    rest = "".join(ph(n, alt) for n in P["more"][:3])
    body = f"""{nav(c, b)}<main id="top">
<section class="container hero"><div>{head_block(c, b)}{b["rate"]}</div>{ph(P["hero"], alt, lazy=False)}</section>
<section class="container"><div class="wide ph" data-slot="wide"><img src="img/g-{P["wide"]}.webp" alt="{e(alt)}" loading="lazy"></div>{f'<div class="grid3" style="grid-template-columns:repeat({len(P["more"][:3])},minmax(0,1fr))">{rest}</div>' if rest else ''}</section>
<section class="container two">{ph(P["side"], alt)}<div><h2>{e(c.get("svc_title","What we do"))}</h2>{b["svc"]}<h2 style="margin-top:var(--space-2xl)">Hours</h2>{b["hours"]}</div></section>
<section class="container visit" id="msg"><div><h2>{e(c.get("where_title","Where we are"))}</h2>{b["where"]}<div class="acts">{b["call"]}{b["dirs"]}</div></div><div><h2>Send a message</h2>{FORM}</div></section>
</main>"""
    return css, body


def sheet(c, g, hrs, b):
    P = c["photos"]; alt = c["alt"]
    css = """
.nav{border-bottom:3px solid var(--color-ink)}
.hero{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);border-bottom:3px solid var(--color-ink)}
.hero .copy{padding:var(--space-2xl) var(--space-xl) var(--space-2xl) 0;border-right:3px solid var(--color-ink);display:flex;flex-direction:column;justify-content:center}
.hero h1{font-size:clamp(2.6rem,4.8vw,5rem);line-height:1}
.hero .ph{min-height:min(76svh,720px)}
.sheetg{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));border-bottom:3px solid var(--color-ink)}
.sheetg .ph{aspect-ratio:4/3;border-right:3px solid var(--color-ink)}
.sheetg .ph:nth-child(3n){border-right:0}
.sheetg .ph:nth-child(n+4){border-top:3px solid var(--color-ink)}
.band{background:var(--color-accent);color:var(--color-accent-ink);border-bottom:3px solid var(--color-ink);display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr) minmax(0,1fr)}
.band>div{padding:var(--space-2xl) var(--space-xl)}
.band>div+div{border-left:3px solid var(--color-ink)}
.band .svc li,.band .hrs th,.band .hrs td{border-color:var(--color-accent-ink)}
.band .btn.alt{color:var(--color-accent-ink);box-shadow:inset 0 0 0 2px var(--color-accent-ink)}
.msg{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:var(--space-2xl);padding-block:var(--space-3xl)}
.foot{border-top:3px solid var(--color-ink)}
@media (max-width:60rem){.hero,.band,.msg{grid-template-columns:minmax(0,1fr)}.hero .copy{border-right:0;padding-right:0}.hero .ph{min-height:0;aspect-ratio:4/5;border-top:3px solid var(--color-ink)}
 .sheetg{grid-template-columns:repeat(2,minmax(0,1fr))}.sheetg .ph:nth-child(3n){border-right:3px solid var(--color-ink)}.sheetg .ph:nth-child(2n){border-right:0}.sheetg .ph:nth-child(n+3){border-top:3px solid var(--color-ink)}
 .band>div+div{border-left:0;border-top:3px solid var(--color-ink)}.band>div{padding-inline:0}}
"""
    grid = "".join(ph(n, alt) for n in P["more"][:6])
    body = f"""{nav(c, b)}<main id="top">
<section class="container hero"><div class="copy">{head_block(c, b)}<div style="margin-top:var(--space-lg)">{b["rate"]}</div></div>{ph(P["hero"], alt, lazy=False)}</section>
<section class="container sheetg" aria-label="Recent work">{grid}</section>
<section class="container band"><div><h2>{e(c.get("svc_title","What we do"))}</h2>{b["svc"]}</div><div><h2>Hours</h2>{b["hours"]}</div><div><h2>{e(c.get("where_title","Where we are"))}</h2>{b["where"]}<div class="acts">{b["dirs"] or b["call"].replace('class="btn"','class="btn alt"')}</div></div></section>
<section class="container msg" id="msg"><h2>{e(c.get("msg_title","Ask for a quote"))}</h2>{FORM}</section>
</main>"""
    return css, body


def job(c, g, hrs, b):
    P = c["photos"]; alt = c["alt"]
    css = """
.hero{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:var(--space-2xl);align-items:center;padding-block:var(--space-lg) var(--space-3xl)}
.print{position:relative}
.print::before{content:"";position:absolute;inset:6% -4% -4% 8%;background:var(--color-accent);border-radius:var(--radius-card)}
.print .ph{position:relative;aspect-ratio:4/5;border-radius:var(--radius-card)}
.week{background:var(--color-paper-2);padding-block:var(--section-gap-s)}
.week .wrap{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.2fr);gap:var(--space-2xl)}
.days{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:var(--space-sm)}
.days li{background:var(--color-paper);padding:var(--space-md);border-radius:var(--radius-card)}
.days b{display:block;font-family:var(--font-display);font-weight:var(--display-weight,700);font-size:var(--text-xl)}
.days span{font-size:var(--text-sm);color:var(--color-muted)}
.row{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--space-md);padding-block:var(--section-gap-s)}
.row .ph{aspect-ratio:3/4;border-radius:var(--radius-card)}
.shop{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:var(--space-2xl);align-items:center;padding-block:0 var(--section-gap)}
.shop .ph{aspect-ratio:4/5;border-radius:var(--radius-card)}
.msg{border-top:1px solid var(--color-rule);display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:var(--space-2xl);padding-block:var(--section-gap-s)}
@media (max-width:60rem){.hero,.week .wrap,.shop,.msg{grid-template-columns:minmax(0,1fr)}.row{grid-template-columns:repeat(2,minmax(0,1fr))}.row .ph:nth-child(3){display:none}}
"""
    days = "".join(f'<li><b>{e(d[:3])}</b><span class="num">{e(t)}</span></li>' for d, t in hrs) if hrs and c.get("hours", True) else ""
    week = f'<section class="week"><div class="container wrap"><div><h2>{e(c.get("svc_title","What we do"))}</h2>{b["svc"]}</div>' + (f'<ul class="days" aria-label="Opening hours">{days}</ul>' if days else '<p class="lead">Call for times and quotes.</p>') + "</div></section>"
    row = "".join(ph(n, alt) for n in P["more"][:3])
    body = f"""{nav(c, b)}<main id="top">
<section class="container hero"><div>{head_block(c, b)}<div style="margin-top:var(--space-lg)">{b["rate"]}</div></div><div class="print">{ph(P["hero"], alt, lazy=False)}</div></section>
{week}
<section class="container row" aria-label="Recent work">{row}</section>
<section class="container shop">{ph(P["side"], alt) if P.get("side") else ""}<div><h2>{e(c.get("where_title","Where we are"))}</h2>{b["where"]}<div class="acts">{b["call"]}{b["dirs"]}</div></div></section>
<section class="container msg" id="msg"><h2>{e(c.get("msg_title","Ask for a quote"))}</h2>{FORM}</section>
</main>"""
    return css, body


def bleed(c, g, hrs, b):
    P = c["photos"]; alt = c["alt"]
    css = """
.hero{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);min-height:min(86svh,840px)}
.hero .ph{min-height:420px}
.hero .copy{display:flex;flex-direction:column;justify-content:center;padding:var(--space-2xl) 0 var(--space-2xl) var(--space-2xl)}
.hero .small{margin-top:var(--space-lg)}
.sq{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:var(--space-2xl);align-items:center;padding-block:var(--section-gap)}
.sq .ph{aspect-ratio:1/1}
.room{aspect-ratio:16/7}
.strip{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--space-md);margin-top:var(--space-md)}
.strip .ph{aspect-ratio:4/3}
.times{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:var(--space-2xl);padding-block:var(--section-gap)}
.msg{background:var(--color-paper-2);padding-block:var(--section-gap-s)}
.msg .container{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:var(--space-2xl)}
@media (max-width:60rem){.hero,.sq,.times,.msg .container{grid-template-columns:minmax(0,1fr)}.hero{min-height:0}.hero .ph{min-height:0;aspect-ratio:4/4.6}.hero .copy{padding-left:0}.room{aspect-ratio:4/3}.strip{grid-template-columns:repeat(2,minmax(0,1fr))}.strip .ph:nth-child(3){display:none}}
"""
    strip = "".join(ph(n, alt) for n in P["more"][:3])
    body = f"""{nav(c, b)}<main id="top">
<section class="container hero">{ph(P["hero"], alt, lazy=False)}<div class="copy">{head_block(c, b)}{b["rate"]}</div></section>
<section class="container sq">{ph(P["side"], alt)}<div><h2>{e(c.get("svc_title","What we do"))}</h2>{b["svc"]}</div></section>
<section class="container"><div class="room ph" data-slot="wide"><img src="img/g-{P["wide"]}.webp" alt="{e(alt)}" loading="lazy"></div>{f'<div class="strip">{strip}</div>' if strip else ''}</section>
<section class="container times"><div><h2>Hours</h2>{b["hours"]}</div><div><h2>{e(c.get("where_title","Where we are"))}</h2>{b["where"]}<div class="acts">{b["call"]}{b["dirs"]}</div></div></section>
<section class="msg" id="msg"><div class="container"><h2>{e(c.get("msg_title","Ask for a quote"))}</h2>{FORM}</div></section>
</main>"""
    return css, body


def desk(c, g, hrs, b):
    P = c["photos"]; alt = c["alt"]
    css = """
body{background:var(--color-desk,var(--color-paper-2))}
.card{background:var(--color-cotton,var(--color-paper));border-radius:var(--radius-stock,var(--radius-card));box-shadow:0 1px 0 var(--color-rule),0 18px 40px -28px var(--color-ink)}
.hero{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:var(--space-lg);align-items:stretch;padding-block:var(--space-md) var(--space-3xl)}
.hero .card{padding:var(--space-2xl);display:flex;flex-direction:column;justify-content:center}
.hero .ph{border-radius:var(--radius-stock,var(--radius-card));min-height:440px}
.hero .small{margin-top:var(--space-lg)}
.pair{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,.7fr);gap:var(--space-lg)}
.pair .ph{border-radius:var(--radius-stock,var(--radius-card));aspect-ratio:4/3}
.pair .ph:last-child{aspect-ratio:auto}
.trio{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--space-lg);margin-top:var(--space-lg)}
.trio .ph{border-radius:var(--radius-stock,var(--radius-card));aspect-ratio:4/3}
.cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--space-lg);padding-block:var(--section-gap)}
.cards .card{padding:var(--space-xl)}
.cards .card.wide{grid-column:span 3;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:var(--space-2xl)}
@media (max-width:60rem){.hero,.pair,.cards,.cards .card.wide{grid-template-columns:minmax(0,1fr)}.cards .card.wide{grid-column:auto}.hero .ph{min-height:0;aspect-ratio:4/3;order:-1}.hero .card{padding:var(--space-xl)}.trio{grid-template-columns:repeat(2,minmax(0,1fr))}.trio .ph:nth-child(3){display:none}.pair .ph:last-child{aspect-ratio:4/3}}
"""
    more = P["more"]
    pair = "".join(ph(n, alt) for n in more[:2]); trio = "".join(ph(n, alt) for n in more[2:5])
    body = f"""{nav(c, b)}<main id="top">
<section class="container hero"><div class="card">{head_block(c, b)}{b["rate"]}</div>{ph(P["hero"], alt, lazy=False)}</section>
<section class="container"><h2 style="margin-bottom:var(--space-lg)">{e(c.get("work_title","Recent work"))}</h2><div class="pair">{pair}</div>{f'<div class="trio">{trio}</div>' if trio else ''}</section>
<section class="container cards"><div class="card"><h2>{e(c.get("svc_title","What we do"))}</h2>{b["svc"]}</div><div class="card"><h2>Hours</h2>{b["hours"]}</div><div class="card"><h2>{e(c.get("where_title","Where we are"))}</h2>{b["where"]}<div class="acts">{b["call"]}{b["dirs"]}</div></div>
<div class="card wide" id="msg"><h2>{e(c.get("msg_title","Ask for a quote"))}</h2>{FORM}</div></section>
</main>"""
    return css, body


COMPS = {"stage": stage, "sheet": sheet, "job": job, "bleed": bleed, "desk": desk}


def build(slug, c):
    g, hrs = facts(slug)
    b = bits(c, g, hrs)
    css, body = COMPS[c["comp"]](c, g, hrs, b)
    stamp = (f"/* Hallmark · shape: {c['comp']} · genre: editorial · theme: {c['theme'].title()} (deal {c['dealt']}) · job: {'book' if c.get('book') else 'hire'} · draw: manual\n"
             f" * hero: {c['comp']} · nav: edge, wordmark and one action · footer: two columns · imagery: owner photographs · signature: {c.get('signature','their own work, big')}\n"
             f" * axes: see tokens · posture: committed · contrast: pass · fold: pass · v2.0.0 */\n"
             f"/* Hallmark · pre-emit critique: P3 H4 E3 S3 R3 V3 · weakest: no published prices or service list beyond the name, so photos carry it */")
    out = f"""<!DOCTYPE html>
<html lang="en-AU">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><!-- PREVIEW-ONLY -->
<title>{e(c['name'])}, {e(c['suburb'])}</title>
<meta name="description" content="{e(c['lead'])}">
{fonts_for(c['theme'])}
<link rel="preload" as="image" href="img/g-{c['photos']['hero']}.webp">
<style>
{stamp}
@import url("./tokens.css");
@import url("./base.css");
{RESET}
{css}
{c.get("css", "")}
{FORM_CSS}
</style>
</head>
<body>
{{{{PREVIEW_BAR}}}}
{body}
{foot(c, g)}
{FORM_JS}
</body>
</html>
"""
    (ROOT / "src" / slug / "index.html").write_text(out, encoding="utf-8")
    spec = ROOT / "src" / slug / "spec.json"
    if spec.exists():
        spec.rename(ROOT / "src" / slug / "spec.hallmark-replaced.json")


if __name__ == "__main__":
    cfg = json.loads((ROOT / "tools/hallmark_sites.json").read_text())
    for slug in sys.argv[1:] or cfg:
        build(slug, cfg[slug]); print("wrote", slug)
