#!/usr/bin/env python3
"""Make the picture that goes inside the outreach email: the business's preview on a laptop-sized screen with
the phone view overlaid, preview bar hidden. Writes studio/mail/<slug>.jpg (served at /mail/<slug>.jpg).

  python3 tools/email_shot.py <slug> [...]      (needs docs/<slug>/ built)
"""
import subprocess, sys, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "studio" / "mail"
JS = r"""
const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const [s,out]=process.argv.slice(2);
 const u='file://'+path.resolve('docs',s,'index.html');
 const hide='.osb,#osd{display:none!important} html{scroll-behavior:auto!important}';
 for (const [w,h,f,name] of [[1280,800,1,'d'],[390,844,2,'m']]){
  const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:f,reducedMotion:'reduce'});
  await p.goto(u);await p.addStyleTag({content:hide});await p.waitForTimeout(1400);
  await p.evaluate(()=>{document.querySelectorAll('[data-r]').forEach(e=>{e.classList.add('in','is-in','on');e.style.opacity='1';e.style.transform='none'})});
  await p.waitForTimeout(300);await p.screenshot({path:`${out}-${name}.png`});await p.close();}
 await b.close()})();
"""


def shot(slug):
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = Path("/tmp/claude-0/-home-user-site-previews/aa04f5df-8b66-534c-9236-75c77094f0be/scratchpad") / f"es-{slug}"
    js = tmp.with_suffix(".js"); js.write_text(JS)
    subprocess.run(["node", str(js), slug, str(tmp)], cwd=ROOT, check=True)
    d = Image.open(f"{tmp}-d.png").convert("RGB")                       # 1280x800
    m = Image.open(f"{tmp}-m.png").convert("RGB").resize((300, 650))    # phone
    W, H = 1200, 750
    canvas = Image.new("RGB", (W, H), (236, 238, 240))
    d = d.resize((1040, 650))
    # laptop screen with a thin frame
    frame = Image.new("RGB", (1040 + 16, 650 + 16), (30, 32, 35)); frame.paste(d, (8, 8))
    canvas.paste(frame, (24, 40))
    # phone with rounded corners, shadow and bezel
    r = 34
    mask = Image.new("L", (300, 650), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, 299, 649), r, fill=255)
    bez = Image.new("RGBA", (300 + 20, 650 + 20), (0, 0, 0, 0))
    ImageDraw.Draw(bez).rounded_rectangle((0, 0, 319, 669), r + 8, fill=(20, 21, 23, 255))
    bez.paste(m, (10, 10), mask)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((W - 340 + 10, 66 + 14, W - 20 + 10, 66 + 670 + 14), r + 8, fill=(0, 0, 0, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), sh)
    canvas.paste(bez, (W - 340, 66), bez)
    canvas.convert("RGB").save(OUT / f"{slug}.jpg", "JPEG", quality=82, optimize=True, progressive=True)
    return OUT / f"{slug}.jpg"


if __name__ == "__main__":
    for s in sys.argv[1:]:
        print(shot(s))
