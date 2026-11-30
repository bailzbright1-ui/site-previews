#!/usr/bin/env python3
"""Hand-composed preview pages built on Hallmark themes (tokens.css + base.css from
`theme.mjs scaffold`, already in src/<slug>/). Shared plumbing lives here; each site has its own
composition and stylesheet. Facts come only from src/<slug>/google.json (see brief.md).

  python3 tools/hallmark_pages.py <slug> [<slug> ...]
"""
import json, sys, html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
e = html.escape


def facts(slug):
    g = json.loads((ROOT / "src" / slug / "google.json").read_text())
    hrs = [(d.split(":", 1)[0], d.split(":", 1)[1].strip().replace(" ", " ").replace(" ", " ").replace(" – ", " to "))
           for d in (g.get("regularOpeningHours") or {}).get("weekdayDescriptions", [])]
    return g, hrs


def hours_rows(hrs, cls="hrs"):
    return f'<table class="{cls}"><caption class="visually-hidden">Opening hours</caption><tbody>' + "".join(
        f'<tr><th scope="row">{e(d)}</th><td class="num">{e(t)}</td></tr>' for d, t in hrs) + "</tbody></table>"


FORM = """<form class="enq" data-lead novalidate aria-label="Enquiry">
  <input type="hidden" name="_subject" value="New enquiry from your website"><input type="text" name="_honey" style="display:none" tabindex="-1" autocomplete="off">
  <div class="f"><label for="n">Name</label><input id="n" name="name" required autocomplete="name">
  <label for="p">Phone</label><input id="p" name="phone" type="tel" required autocomplete="tel" inputmode="tel" pattern="[0-9 +\\(\\)]{8,}">
  <label for="m">How can we help?</label><textarea id="m" name="message" rows="4"></textarea>
  <button class="btn" type="submit">Send</button></div>
  <div class="done" role="status"><p class="lead">Thanks, we'll be in touch.</p><!--PREVIEW--><p class="small">This is a preview. Once your site is live, enquiries go straight to your inbox.</p><!--/PREVIEW--></div>
</form>"""

FORM_JS = """<script>
document.querySelectorAll('form[data-lead]').forEach(function(f){f.addEventListener('submit',function(e){e.preventDefault();if(!f.checkValidity()){f.reportValidity();return}var ep='{{FORM_ENDPOINT}}',b=f.querySelector('[type=submit]');if(!ep){f.classList.add('sent');return}b.disabled=true;b.textContent='Sending\\u2026';fetch(ep,{method:'POST',headers:{Accept:'application/json'},body:new FormData(f)}).then(function(r){if(!r.ok)throw 0;f.classList.add('sent')}).catch(function(){b.disabled=false;b.textContent='Try again';alert('Sorry, that did not send. Please call us instead.')})})});
</script>"""

FORM_CSS = """
.enq .f{display:grid;gap:var(--space-xs)}
.enq label{font-size:var(--text-sm);font-weight:600;margin-top:var(--space-xs)}
.enq input,.enq textarea{width:100%;padding:var(--space-sm) var(--space-md);border:1px solid var(--color-rule-2,var(--color-rule));background:var(--color-paper);color:var(--color-ink);border-radius:var(--radius-input,var(--radius-card))}
.enq input:focus-visible,.enq textarea:focus-visible{outline:2px solid var(--color-focus);outline-offset:1px}
.enq .btn{margin-top:var(--space-md);justify-self:start}
.enq .done{display:none}.enq.sent .f{display:none}.enq.sent .done{display:block}
.small{font-size:var(--text-sm);color:var(--color-muted);margin-top:var(--space-xs)}
.btn:active{transform:translateY(1px)}
.btn:disabled{opacity:.6;cursor:default;background:var(--color-paper-3,var(--color-paper-2));color:var(--color-muted)}
.btn{white-space:nowrap}
"""


def page(slug, title, desc, fonts, stamp, css, body, preload):
    g, _ = facts(slug)
    return f"""<!DOCTYPE html>
<html lang="en-AU">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><!-- PREVIEW-ONLY -->
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{fonts}
<link rel="preload" as="image" href="{preload}">
<style>
{stamp}
@import url("./tokens.css");
@import url("./base.css");
{css}
{FORM_CSS}
</style>
</head>
<body>
{{{{PREVIEW_BAR}}}}
{body}
{FORM_JS}
</body>
</html>
"""


def foot(g, name, extra=""):
    addr = g.get("formattedAddress", "").replace(", Australia", "")
    return f"""<footer class="foot"><div class="container fwrap">
  <div><p class="fname">{e(name)}</p><p>{e(addr)}</p><p><a href="{{{{PHONE_HREF}}}}">{{{{PHONE_DISPLAY}}}}</a></p>{extra}</div>
  <div><p><a href="{e(g.get('googleMapsUri',''))}" target="_blank" rel="noopener">Rated {g.get('rating')} on Google, from {g.get('userRatingCount')} reviews</a></p><div class="soc">{{{{SOCIAL}}}}</div><p class="small">&copy; {{{{YEAR}}}} {e(name)}</p></div>
</div></footer>"""


GOOGLE = lambda fam: f'<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?{fam}&display=swap" rel="stylesheet">'
FONTSHARE = lambda fam: f'<link rel="preconnect" href="https://api.fontshare.com" crossorigin><link href="https://api.fontshare.com/v2/css?{fam}&display=swap" rel="stylesheet">'


# ---------------------------------------------------------------- Pearl Nails Spa · Garden
def pearl():
    s = "pearl-nails-spa"; g, hrs = facts(s); name = "Pearl Nails Spa"
    css = """
.nav{display:flex;justify-content:space-between;align-items:center;padding-block:var(--space-lg);gap:var(--space-md)}
.word{font-family:var(--font-display);font-weight:600;font-size:var(--text-xl);text-decoration:none}
.btn{display:inline-flex;align-items:center;min-height:48px;padding:0 var(--space-lg);border-radius:var(--radius-pill);background:var(--color-accent);color:var(--color-accent-ink);font-weight:600;text-decoration:none;border:0;cursor:pointer;transition:background-color var(--dur-short) var(--ease-out)}
.btn:hover{background:var(--color-ink)}
.btn.ghost{background:transparent;color:var(--color-ink);box-shadow:inset 0 0 0 1px var(--color-rule-2)}
.btn.ghost:hover{background:var(--color-paper-2)}
.hero{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:var(--space-2xl);align-items:center;padding-block:var(--space-xl) var(--space-3xl)}
.hero .lead{margin-top:var(--space-lg);color:var(--color-ink-2)}
.acts{display:flex;flex-wrap:wrap;gap:var(--space-sm);margin-top:var(--space-xl)}
.rate{margin-top:var(--space-lg);font-size:var(--text-sm)}
.tall{aspect-ratio:3/4;border-radius:var(--radius-card)}
.salon{padding-block:var(--section-gap-s) 0}
.wide{aspect-ratio:16/8;border-radius:var(--radius-card)}
.cap{margin-top:var(--space-sm);color:var(--color-muted);font-family:var(--font-outlier);font-style:italic;font-size:var(--text-lg)}
.week{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.2fr);gap:var(--space-2xl);align-items:start;padding-block:var(--section-gap)}
.week h2{margin-bottom:var(--space-lg)}
.hrs{width:100%;border-collapse:collapse;font-size:var(--text-lg)}
.hrs th,.hrs td{padding:var(--space-sm) 0;border-bottom:1px solid var(--color-rule);text-align:left;font-weight:400}
.hrs td{text-align:right;font-family:var(--font-display);font-variant-numeric:oldstyle-nums tabular-nums}
.visit{border-top:1px solid var(--color-rule);display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:var(--space-2xl);padding-block:var(--section-gap)}
.visit address{font-style:normal;font-size:var(--text-lead);margin-top:var(--space-md)}
.foot{background:var(--color-paper-2);padding-block:var(--space-2xl)}
.fwrap{display:flex;justify-content:space-between;gap:var(--space-xl);flex-wrap:wrap}
.fname{font-family:var(--font-display);font-size:var(--text-xl);font-weight:600}
.foot a{text-decoration:none}.foot a:hover{text-decoration:underline}
.soc{margin-block:var(--space-sm)}
@media (max-width:60rem){.hero,.week,.visit{grid-template-columns:minmax(0,1fr)}.tall{aspect-ratio:4/4.4}.wide{aspect-ratio:4/3}}
"""
    stamp = ("/* Hallmark · shape: Field Guide · genre: editorial · theme: Garden (deal 3/3, seed nail-salon-mooloolaba-esplanade-ab02·1f35817b·2026-11-29·r0) · job: visit · draw: manual\n"
             " * hero: Stage, head left, the blue-tip set right · nav: edge, wordmark and phone · footer: two columns on oat · imagery: owner photographs · signature: the blue-tip set at full height\n"
             " * axes: light/roman-serif/chromatic-green · posture: committed · contrast: pass · fold: pass · v2.0.0 */\n"
             "/* Hallmark · pre-emit critique: P3 H4 E3 S3 R3 V4 · weakest: only three photos, so the salon photo runs wide once and the hours carry a section */")
    body = f"""<header class="container nav"><a class="word" href="#top">{name}</a><a class="btn ghost" href="{{{{PHONE_HREF}}}}">{{{{PHONE_DISPLAY}}}}</a></header>
<main id="top">
<section class="container hero">
  <div><h1>Nails on the Esplanade.</h1>
  <p class="lead">Pearl Nails Spa, 59-75 Mooloolaba Esplanade. Open seven days.</p>
  <div class="acts"><a class="btn" href="{{{{PHONE_HREF}}}}">Call {{{{PHONE_DISPLAY}}}}</a><a class="btn ghost" href="#visit">Find us</a></div>
  <p class="rate"><a href="{e(g['googleMapsUri'])}" target="_blank" rel="noopener">Rated {g['rating']} on Google, from {g['userRatingCount']} reviews</a></p></div>
  <div class="tall" data-slot="hero" data-alt="Blue French tip nails"><img src="img/g-3.webp" alt="Blue French tip nails by Pearl Nails Spa"></div>
</section>
<section class="container salon"><div class="wide" data-slot="salon"><img src="img/g-1.webp" alt="Pedicure chairs inside Pearl Nails Spa" loading="lazy"></div>
  <p class="cap">The salon, on the Esplanade at Mooloolaba.</p></section>
<section class="container week">
  <div class="tall" data-slot="set"><img src="img/g-2.webp" alt="A set of colourful nails" loading="lazy"></div>
  <div><h2>Open seven days</h2>{hours_rows(hrs)}</div>
</section>
<section class="container visit" id="visit">
  <div><h2>Come and see us</h2><address>59-75 Mooloolaba Esplanade<br>Mooloolaba QLD 4557</address>
  <div class="acts"><a class="btn" href="{{{{PHONE_HREF}}}}">Call {{{{PHONE_DISPLAY}}}}</a><a class="btn ghost" href="{e(g['googleMapsUri'])}" target="_blank" rel="noopener">Directions</a></div></div>
  <div><h2>Send a message</h2>{FORM}</div>
</section>
</main>
{foot(g, name)}"""
    return s, page(s, f"{name}, Mooloolaba Esplanade", "Pearl Nails Spa, 59-75 Mooloolaba Esplanade. Open seven days.",
                   GOOGLE("family=Vollkorn:wght@600&family=Hanken+Grotesk:wght@400;600&family=Newsreader:ital@1"), stamp, css, body, "img/g-3.webp")


# ---------------------------------------------------------------- Purely Precious · Brutal
def precious():
    s = "purely-precious-hair-beauty"; g, hrs = facts(s); name = "Purely Precious Hair & Beauty"
    book = g.get("websiteUri")
    css = """
.nav{display:flex;justify-content:space-between;align-items:stretch;border-bottom:3px solid var(--color-rule)}
.word{font-family:var(--font-display);font-weight:900;text-transform:uppercase;font-size:var(--text-lg);padding:var(--space-md) 0;text-decoration:none;letter-spacing:-0.01em}
.btn{display:inline-flex;align-items:center;min-height:52px;padding:0 var(--space-lg);background:var(--color-accent);color:var(--color-accent-ink);border:3px solid var(--color-rule);font-weight:900;text-transform:uppercase;text-decoration:none;cursor:pointer;transition:transform var(--dur-micro) var(--ease-out)}
.btn:hover{transform:translate(-3px,-3px);box-shadow:3px 3px 0 var(--color-rule)}
.btn.alt{background:var(--color-paper)}
.hero{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);border-bottom:3px solid var(--color-rule)}
.hero .copy{padding:var(--space-2xl) var(--space-xl) var(--space-2xl) 0;border-right:3px solid var(--color-rule);display:flex;flex-direction:column;justify-content:center}
.hero h1{text-transform:uppercase;font-size:clamp(2.6rem,4.6vw,4.9rem);line-height:1;max-width:12ch}
[data-slot] > img{filter:none}
.hero .lead{margin-top:var(--space-lg)}
.acts{display:flex;flex-wrap:wrap;gap:var(--space-sm);margin-top:var(--space-xl)}
.hero .pic{min-height:min(78svh,760px)}
.sheet{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));border-bottom:3px solid var(--color-rule)}
.sheet>div{aspect-ratio:3/4;border-right:3px solid var(--color-rule)}
.sheet>div:nth-child(3n){border-right:0}
.sheet>div:nth-child(n+4){border-top:3px solid var(--color-rule)}
.band{background:var(--color-accent);border-bottom:3px solid var(--color-rule);display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr)}
.band>div{padding:var(--space-2xl) var(--space-xl)}
.band>div+div{border-left:3px solid var(--color-rule)}
.band h2,.msg h2{text-transform:uppercase}
.hrs{width:100%;border-collapse:collapse;margin-top:var(--space-lg);font-size:var(--text-lg)}
.hrs th,.hrs td{padding:var(--space-xs) 0;border-bottom:2px solid var(--color-rule);text-align:left}
.hrs td{text-align:right;font-weight:900}
.band address{font-style:normal;font-size:var(--text-xl);font-weight:900;text-transform:uppercase;margin-top:var(--space-lg);line-height:1.15}
.msg{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:var(--space-2xl);padding-block:var(--space-3xl)}
.enq input,.enq textarea{border:3px solid var(--color-rule)}
.foot{border-top:3px solid var(--color-rule);padding-block:var(--space-xl)}
.fwrap{display:flex;justify-content:space-between;gap:var(--space-xl);flex-wrap:wrap}
.fname{font-weight:900;text-transform:uppercase}
.soc{margin-block:var(--space-sm)}
@media (max-width:60rem){.hero,.band,.msg{grid-template-columns:minmax(0,1fr)}.hero .copy{border-right:0;padding-right:0}.hero .pic{min-height:0;aspect-ratio:4/5;border-top:3px solid var(--color-rule)}
 .sheet{grid-template-columns:repeat(2,minmax(0,1fr))}.sheet>div:nth-child(3n){border-right:3px solid var(--color-rule)}.sheet>div:nth-child(2n){border-right:0}.sheet>div:nth-child(n+3){border-top:3px solid var(--color-rule)}
 .band>div+div{border-left:0;border-top:3px solid var(--color-rule)}.band>div{padding-inline:0}}
"""
    stamp = ("/* Hallmark · shape: Contact Sheet · genre: editorial · theme: Brutal (deal 1/3, seed hair-colour-salon-morayfield-060f·1f35817b·2026-11-29·r0) · job: book · draw: manual\n"
             " * hero: Split, head in a ruled cell, the red-violet colour full height · nav: ruled bar · footer: ruled row · imagery: owner photographs · signature: six colour jobs in a 3px contact sheet\n"
             " * axes: light/grotesk-heavy/chromatic-yellow · posture: committed · contrast: pass · fold: pass · v2.0.0 */\n"
             "/* Hallmark · pre-emit critique: P4 H4 E3 S4 R3 V4 · weakest: no services or prices published, so the photographs do the selling */")
    sheet = "".join(f'<div data-slot="w{i}"><img src="img/g-{i}.webp" alt="Hair by Purely Precious" loading="lazy"></div>' for i in (2, 7, 3, 5, 6, 1))
    body = f"""<header class="container nav"><a class="word" href="#top">Purely Precious</a><a class="btn" href="{e(book)}" target="_blank" rel="noopener">Book online</a></header>
<main id="top">
<section class="container hero">
  <div class="copy"><h1>Colour and cuts in Morayfield.</h1>
  <p class="lead">Rated {g['rating']} on Google from {g['userRatingCount']} reviews. Book online any time.</p>
  <div class="acts"><a class="btn" href="{e(book)}" target="_blank" rel="noopener">Book online</a><a class="btn alt" href="{{{{PHONE_HREF}}}}">Call {{{{PHONE_DISPLAY}}}}</a></div></div>
  <div class="pic" data-slot="hero"><img src="img/g-4.webp" alt="Red and violet colour by Purely Precious"></div>
</section>
<section class="container sheet" aria-label="Recent work">{sheet}</section>
<section class="container band">
  <div><h2>Hours</h2>{hours_rows(hrs)}</div>
  <div><h2>Find us</h2><address>16 Duro Avenue<br>Morayfield QLD 4506</address>
  <div class="acts"><a class="btn alt" href="{e(g['googleMapsUri'])}" target="_blank" rel="noopener">Directions</a><a class="btn alt" href="{{{{PHONE_HREF}}}}">Call</a></div></div>
</section>
<section class="container msg"><div><h2>Ask a question</h2><p class="lead" style="margin-top:var(--space-md)">Not sure what to book? Send a message and we'll get back to you.</p></div>{FORM}</section>
</main>
{foot(g, name)}"""
    return s, page(s, f"{name}, Morayfield", "Purely Precious Hair & Beauty, 16 Duro Avenue, Morayfield. Book online any time.",
                   GOOGLE("family=Libre+Franklin:wght@400;900"), stamp, css, body, "img/g-4.webp")


# ---------------------------------------------------------------- Gentlemen's Cut · Riso
def gents():
    s = "gentlemens-cut-barbershop"; g, hrs = facts(s); name = "Gentlemen's Cut Barbershop"
    book = g.get("websiteUri")
    css = """
.nav{display:flex;justify-content:space-between;align-items:center;padding-block:var(--space-lg)}
.word{font-family:var(--font-display);font-weight:800;font-size:var(--text-xl);text-decoration:none;color:var(--color-ink)}
.btn{display:inline-flex;align-items:center;min-height:50px;padding:0 var(--space-lg);background:var(--color-accent);color:var(--color-accent-ink);font-family:var(--font-display);font-weight:800;font-size:var(--text-lg);text-decoration:none;border:0;border-radius:var(--radius-pill);cursor:pointer;transition:transform var(--dur-micro) var(--ease-out)}
.btn:hover{transform:translate(2px,2px)}
.btn.line{background:transparent;box-shadow:inset 0 0 0 2px var(--color-ink);color:var(--color-ink)}
[data-slot] > img{filter:none;mix-blend-mode:normal}
[data-slot]:has(> img)::before{content:none}
.hero{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:var(--space-2xl);align-items:center;padding-block:var(--space-lg) var(--space-3xl)}
.hero h1{font-size:clamp(3.2rem,7vw,7rem);line-height:.9;color:var(--color-ink)}
.hero h1 span{display:block;transform:translate(3px,-2px);color:var(--color-accent);mix-blend-mode:multiply}
.hero .lead{margin-top:var(--space-lg);color:var(--color-ink-2)}
.acts{display:flex;flex-wrap:wrap;gap:var(--space-sm);margin-top:var(--space-xl)}
.print{position:relative}
.print::before{content:"";position:absolute;inset:6% -4% -4% 8%;background:var(--color-accent);border-radius:var(--radius-card)}
.print>div{position:relative;aspect-ratio:4/5;border-radius:var(--radius-card)}
.week{background:var(--color-paper-2);padding-block:var(--section-gap-s)}
.week .wrap{display:grid;grid-template-columns:minmax(0,.7fr) minmax(0,1.3fr);gap:var(--space-2xl)}
.week h2{color:var(--color-ink)}
.days{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:var(--space-sm)}
.days li{background:var(--color-paper);padding:var(--space-md);border-radius:var(--radius-card)}
.days b{display:block;font-family:var(--font-display);font-weight:800;font-size:var(--text-xl);color:var(--color-ink)}
.days span{font-size:var(--text-sm);color:var(--color-muted)}
.row{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--space-md);padding-block:var(--section-gap-s)}
.row>div{aspect-ratio:3/4;border-radius:var(--radius-card)}
.shop{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:var(--space-2xl);align-items:center;padding-block:0 var(--section-gap)}
.shop .pic{aspect-ratio:4/5;border-radius:var(--radius-card)}
.shop address{font-style:normal;font-size:var(--text-lead);margin-top:var(--space-md)}
.msg{border-top:2px solid var(--color-rule);display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:var(--space-2xl);padding-block:var(--section-gap-s)}
.foot{background:var(--color-ink);color:var(--color-paper);padding-block:var(--space-2xl)}
.foot a{color:var(--color-paper)}
.foot .small{color:var(--color-paper-3)}
.fwrap{display:flex;justify-content:space-between;gap:var(--space-xl);flex-wrap:wrap}
.fname{font-family:var(--font-display);font-weight:800;font-size:var(--text-xl)}
.soc{margin-block:var(--space-sm)}
@media (max-width:60rem){.hero,.week .wrap,.shop,.msg{grid-template-columns:minmax(0,1fr)}.row{grid-template-columns:repeat(2,minmax(0,1fr))}.row>div:nth-child(3){display:none}}
"""
    stamp = ("/* Hallmark · shape: Job Sheet · genre: editorial · theme: Riso (deal 1/3, seed barbershop-mount-gravatt-east-df35·1f35817b·2026-11-29·r0) · job: book · draw: manual\n"
             " * hero: Stage, head left, the fade on a pink drum right · nav: edge, wordmark and booking · footer: blue drum · imagery: owner photographs · signature: the fade printed over a pink drum, the head a hair out of register\n"
             " * axes: light/grotesk-heavy/chromatic-pink · posture: committed · contrast: pass · fold: pass · v2.0.0 */\n"
             "/* Hallmark · pre-emit critique: P4 H4 E3 S4 R3 V3 · weakest: hours are the only list, so they get the job-sheet cells */\n/* waive 38iii: the second line is the riso misregistration the theme calls for, set as its own line, not an accented word */")
    days = "".join(f'<li><b>{e(d[:3])}</b><span class="num">{e(t)}</span></li>' for d, t in hrs)
    row = "".join(f'<div data-slot="c{i}"><img src="img/g-{i}.webp" alt="A cut at Gentlemen\'s Cut" loading="lazy"></div>' for i in (5, 4, 7))
    body = f"""<header class="container nav"><a class="word" href="#top">Gentlemen's Cut</a><a class="btn" href="{e(book)}" target="_blank" rel="noopener">Book</a></header>
<main id="top">
<section class="container hero">
  <div><h1>Fades on <span>Creek Road.</span></h1>
  <p class="lead">Gentlemen's Cut Barbershop, Mount Gravatt East. Book on Fresha in a minute.</p>
  <div class="acts"><a class="btn" href="{e(book)}" target="_blank" rel="noopener">Book on Fresha</a><a class="btn line" href="{{{{PHONE_HREF}}}}">Call {{{{PHONE_DISPLAY}}}}</a></div></div>
  <div class="print"><div data-slot="hero"><img src="img/g-2.webp" alt="A skin fade at Gentlemen's Cut"></div></div>
</section>
<section class="week"><div class="container wrap"><h2>Open seven days</h2><ul class="days">{days}</ul></div></section>
<section class="container row" aria-label="Recent cuts">{row}</section>
<section class="container shop">
  <div class="pic" data-slot="shop"><img src="img/g-1.webp" alt="Inside Gentlemen's Cut Barbershop" loading="lazy"></div>
  <div><h2>Shop 2, 742 Creek Road</h2><address>Mount Gravatt East QLD 4122</address>
  <div class="acts"><a class="btn" href="{e(book)}" target="_blank" rel="noopener">Book on Fresha</a><a class="btn line" href="{e(g['googleMapsUri'])}" target="_blank" rel="noopener">Directions</a></div>
  <p class="small" style="margin-top:var(--space-lg)"><a href="{e(g['googleMapsUri'])}" target="_blank" rel="noopener">Rated {g['rating']} on Google, from {g['userRatingCount']} reviews</a></p></div>
</section>
<section class="container msg"><h2>Got a question?</h2>{FORM}</section>
</main>
{foot(g, name)}"""
    return s, page(s, f"{name}, Mount Gravatt East", "Gentlemen's Cut Barbershop, Shop 2, 742 Creek Road, Mount Gravatt East. Book on Fresha.",
                   FONTSHARE("f[]=cabinet-grotesk@800") + GOOGLE("family=Literata:wght@400;600"), stamp, css, body, "img/g-2.webp")


# ---------------------------------------------------------------- Milestone Cafe · Hedgerow
def milestone():
    s = "milestone-cafe-kitchen"; g, hrs = facts(s); name = "Milestone Cafe & Kitchen"
    css = """
.nav{display:flex;justify-content:space-between;align-items:center;padding-block:var(--space-lg)}
.word{font-family:var(--font-display);font-size:var(--text-xl);text-decoration:none}
.btn{display:inline-flex;align-items:center;min-height:48px;padding:0 var(--space-lg);border-radius:var(--radius-pill);background:var(--color-accent);color:var(--color-accent-ink);font-weight:600;text-decoration:none;border:0;cursor:pointer;transition:background-color var(--dur-short) var(--ease-out)}
.btn:hover{background:var(--color-accent-2)}
.btn.line{background:transparent;color:var(--color-ink);box-shadow:inset 0 0 0 1px var(--color-muted)}
.btn.line:hover{background:var(--color-paper-3)}
.hero{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);min-height:min(88svh,860px)}
.hero .pic{min-height:420px}
.hero .copy{display:flex;flex-direction:column;justify-content:center;padding:var(--space-2xl) 0 var(--space-2xl) var(--space-2xl)}
.hero h1{font-size:clamp(2.8rem,5.4vw,5.6rem)}
.hero .lead{margin-top:var(--space-lg);color:var(--color-ink-2)}
.acts{display:flex;flex-wrap:wrap;gap:var(--space-sm);margin-top:var(--space-xl)}
.glass{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:var(--space-2xl);align-items:center;padding-block:var(--section-gap)}
.glass .pic{aspect-ratio:1/1}
.glass p{margin-top:var(--space-md);color:var(--color-ink-2);font-size:var(--text-lead)}
.room{aspect-ratio:16/7}
.times{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:var(--space-2xl);padding-block:var(--section-gap)}
.hrs{width:100%;border-collapse:collapse;margin-top:var(--space-lg)}
.hrs th,.hrs td{padding:var(--space-sm) 0;border-bottom:1px solid var(--color-rule);text-align:left;font-weight:400}
.hrs td{text-align:right;font-family:var(--font-outlier);font-size:var(--text-sm)}
.times address{font-style:normal;font-size:var(--text-lead);margin-top:var(--space-lg)}
.msg{background:var(--color-paper-2);padding-block:var(--section-gap-s)}
.msg .container{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:var(--space-2xl)}
.enq input,.enq textarea{background:var(--color-paper-3);border-color:var(--color-rule)}
.foot{padding-block:var(--space-2xl);border-top:1px solid var(--color-rule)}
.fwrap{display:flex;justify-content:space-between;gap:var(--space-xl);flex-wrap:wrap}
.fname{font-family:var(--font-display);font-size:var(--text-xl)}
.soc{margin-block:var(--space-sm)}
@media (max-width:60rem){.hero,.glass,.times,.msg .container{grid-template-columns:minmax(0,1fr)}.hero{min-height:0}.hero .pic{min-height:0;aspect-ratio:4/4.6}.hero .copy{padding-left:0}.room{aspect-ratio:4/3}}
"""
    stamp = ("/* Hallmark · shape: Menu Board · genre: editorial · theme: Hedgerow (deal 2/3, seed brunch-cafe-southport-gold-25d3·1f35817b·2026-11-29·r0) · job: visit · draw: manual\n"
             " * hero: Split bleed, the brunch table left full height, head right · nav: edge, wordmark and call · footer: two columns · imagery: owner photographs in true colour · signature: the brunch table at full height on leaf green · hedgerow: drenched, pills\n"
             " * axes: dark/high-contrast-serif/chromatic-green · posture: drenched · contrast: pass · fold: pass · v2.0.0 */\n"
             "/* Hallmark · pre-emit critique: P3 H4 E3 S3 R3 V4 · weakest: no menu or prices published, so the plates and the hours carry it */")
    body = f"""<header class="container nav"><a class="word" href="#top">Milestone</a><a class="btn line" href="{{{{PHONE_HREF}}}}">{{{{PHONE_DISPLAY}}}}</a></header>
<main id="top">
<section class="container hero">
  <div class="pic" data-slot="hero"><img src="img/g-1.webp" alt="Brunch plates at Milestone Cafe and Kitchen"></div>
  <div class="copy"><h1>Brunch on Scarborough Street.</h1>
  <p class="lead">Milestone Cafe and Kitchen, Southport. Open every day from 7am.</p>
  <div class="acts"><a class="btn" href="{e(g['googleMapsUri'])}" target="_blank" rel="noopener">Get directions</a><a class="btn line" href="{{{{PHONE_HREF}}}}">Call</a></div></div>
</section>
<section class="container glass">
  <div class="pic" data-slot="coffee"><img src="img/g-3.webp" alt="Iced coffee in a Milestone glass" loading="lazy"></div>
  <div><h2>Coffee, iced or hot.</h2><p><a href="{e(g['googleMapsUri'])}" target="_blank" rel="noopener">Rated {g['rating']} on Google, from {g['userRatingCount']} reviews.</a></p></div>
</section>
<section class="container"><div class="room" data-slot="room"><img src="img/g-2.webp" alt="Inside Milestone Cafe and Kitchen" loading="lazy"></div></section>
<section class="container times">
  <div><h2>Hours</h2>{hours_rows(hrs)}</div>
  <div><h2>Find us</h2><address>56 Scarborough Street<br>Southport QLD 4215</address>
  <div class="acts"><a class="btn" href="{e(g['googleMapsUri'])}" target="_blank" rel="noopener">Directions</a></div></div>
</section>
<section class="msg"><div class="container"><h2>Bookings and questions</h2>{FORM}</div></section>
</main>
{foot(g, name)}"""
    return s, page(s, f"{name}, Southport", "Milestone Cafe and Kitchen, 56 Scarborough Street, Southport. Open every day from 7am.",
                   GOOGLE("family=Prata&family=Manrope:wght@400;600&family=IBM+Plex+Mono:wght@400"), stamp, css, body, "img/g-1.webp")


# ---------------------------------------------------------------- River City Thai · Coral
def rivercity():
    s = "river-city-thai-massage"; g, hrs = facts(s); name = "River City Thai Massage"
    css = """
body{background:var(--color-desk)}
.nav{display:flex;justify-content:space-between;align-items:center;padding-block:var(--space-lg)}
.word{font-family:var(--font-display);font-weight:600;font-size:var(--text-lg);text-decoration:none}
.btn{display:inline-flex;align-items:center;min-height:48px;padding:0 var(--space-lg);border-radius:var(--radius-pill);background:var(--color-print);color:var(--color-cotton);font-weight:600;text-decoration:none;border:0;cursor:pointer;transition:background-color var(--dur-short) var(--ease-out)}
.btn:hover{background:var(--color-accent-2)}
.btn.soft{background:var(--color-cotton);color:var(--color-ink);box-shadow:inset 0 0 0 1px var(--color-rule-2)}
.btn.soft:hover{background:var(--color-paper-2)}
.card{background:var(--color-cotton);border-radius:var(--radius-stock);box-shadow:0 1px 0 var(--color-rule-2),0 18px 40px -28px var(--color-print)}
.hero{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:var(--space-lg);align-items:stretch;padding-block:var(--space-md) var(--space-3xl)}
.hero .card{padding:var(--space-2xl);display:flex;flex-direction:column;justify-content:center}
.hero .lead{margin-top:var(--space-lg);color:var(--color-ink-2)}
.acts{display:flex;flex-wrap:wrap;gap:var(--space-sm);margin-top:var(--space-xl)}
.hero .pic{border-radius:var(--radius-stock);min-height:440px}
.mon{margin-top:var(--space-lg);font-size:var(--text-sm);color:var(--color-muted)}
.inside h2{margin-bottom:var(--space-lg)}
.pair{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,.7fr);gap:var(--space-lg)}
.pair>div{border-radius:var(--radius-stock);aspect-ratio:4/3}
.pair>div:last-child{aspect-ratio:auto}
.trio{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--space-lg);margin-top:var(--space-lg)}
.trio>div{border-radius:var(--radius-stock);aspect-ratio:4/3}
.times{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:var(--space-lg);padding-block:var(--section-gap)}
.times .card{padding:var(--space-xl)}
.hrs{width:100%;border-collapse:collapse;margin-top:var(--space-md)}
.hrs th,.hrs td{padding:var(--space-xs) 0;border-bottom:1px solid var(--color-rule);text-align:left;font-weight:400}
.hrs td{text-align:right;font-family:var(--font-outlier);font-size:var(--text-sm)}
.times address{font-style:normal;font-size:var(--text-lead);margin-top:var(--space-md)}
.foot{padding-block:var(--space-2xl);border-top:1px solid var(--color-rule-2)}
.fwrap{display:flex;justify-content:space-between;gap:var(--space-xl);flex-wrap:wrap}
.fname{font-family:var(--font-display);font-weight:600;font-size:var(--text-lg)}
.soc{margin-block:var(--space-sm)}
@media (max-width:60rem){.hero,.times,.pair{grid-template-columns:minmax(0,1fr)}.hero .pic{min-height:0;aspect-ratio:4/3;order:-1}.hero .card{padding:var(--space-xl)}.trio{grid-template-columns:repeat(2,minmax(0,1fr))}.trio>div:nth-child(3){display:none}.pair>div:last-child{aspect-ratio:4/3}}
"""
    stamp = ("/* Hallmark · shape: Desk · genre: modern-minimal · theme: Coral (deal 3/3, seed thai-massage-maryborough-heritage-4de9·1f35817b·2026-11-29·r0) · job: visit · draw: manual\n"
             " * hero: Desk, a cotton card beside the treatment room · nav: edge, wordmark and call · footer: two columns · imagery: owner photographs · signature: the details set on a cotton card, lit from the left\n"
             " * axes: light/grotesk-sans/warm · posture: restrained · contrast: pass · fold: pass · v2.0.0 */\n"
             "/* Hallmark · pre-emit critique: P3 H3 E3 S3 R4 V3 · weakest: no treatments or prices published, so the rooms and the hours carry it */")
    body = f"""<header class="container nav"><a class="word" href="#top">River City Thai Massage</a><a class="btn soft" href="{{{{PHONE_HREF}}}}">{{{{PHONE_DISPLAY}}}}</a></header>
<main id="top">
<section class="container hero">
  <div class="card"><h1>Thai massage on Lennox Street.</h1>
  <p class="lead">River City Thai Massage, Maryborough. Open seven days.</p>
  <div class="acts"><a class="btn" href="{{{{PHONE_HREF}}}}">Call to book</a><a class="btn soft" href="#visit">Hours and address</a></div>
  <p class="mon">Open until 8pm on Mondays.</p></div>
  <div class="pic" data-slot="hero"><img src="img/g-7.webp" alt="A treatment room at River City Thai Massage"></div>
</section>
<section class="container inside"><h2>Inside</h2>
  <div class="pair"><div data-slot="r1"><img src="img/g-2.webp" alt="Reception at River City Thai Massage" loading="lazy"></div><div data-slot="r2"><img src="img/g-8.webp" alt="The counter at River City Thai Massage" loading="lazy"></div></div>
  <div class="trio"><div data-slot="r3"><img src="img/g-1.webp" alt="A treatment room" loading="lazy"></div><div data-slot="r4"><img src="img/g-3.webp" alt="The front desk" loading="lazy"></div><div data-slot="r5"><img src="img/g-4.webp" alt="River City Thai Massage cards" loading="lazy"></div></div>
</section>
<section class="container times" id="visit">
  <div class="card"><h2>Hours</h2>{hours_rows(hrs)}</div>
  <div class="card"><h2>Find us</h2><address>161 Lennox Street<br>Maryborough QLD 4650</address>
  <div class="acts"><a class="btn" href="{{{{PHONE_HREF}}}}">Call {{{{PHONE_DISPLAY}}}}</a><a class="btn soft" href="{e(g['googleMapsUri'])}" target="_blank" rel="noopener">Directions</a></div>
  <p class="mon"><a href="{e(g['googleMapsUri'])}" target="_blank" rel="noopener">Rated {g['rating']} on Google, from {g['userRatingCount']} reviews</a></p>
  <h2 style="margin-top:var(--space-2xl);font-size:var(--text-title)">Send a message</h2>{FORM}</div>
</section>
</main>
{foot(g, name)}"""
    return s, page(s, f"{name}, Maryborough", "River City Thai Massage, 161 Lennox Street, Maryborough. Open seven days.",
                   FONTSHARE("f[]=general-sans@400,600") + GOOGLE("family=Geist+Mono:wght@400"), stamp, css, body, "img/g-7.webp")


SITES = {"pearl-nails-spa": pearl, "purely-precious-hair-beauty": precious, "gentlemens-cut-barbershop": gents,
         "milestone-cafe-kitchen": milestone, "river-city-thai-massage": rivercity}

if __name__ == "__main__":
    for slug in sys.argv[1:] or SITES:
        s, out = SITES[slug]()
        (ROOT / "src" / s / "index.html").write_text(out, encoding="utf-8")
        spec = ROOT / "src" / s / "spec.json"
        if spec.exists():
            spec.rename(ROOT / "src" / s / "spec.hallmark-replaced.json")   # hand-built now: gen_site must not overwrite it
        print("wrote", s)
