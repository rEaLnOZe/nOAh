#!/usr/bin/env python3
"""Episode 02 (The overdraft trap) in the channel look "Kontoauszug" (statement / receipt).

Writes index.html and compositions/*.html from assets/timing.json (voice timings stay untouched).
Run:  python3 tools/build.py
Needs fontTools (caption / stamp widths are measured with assets/fonts/*.ttf).
Template: kanal/ep01-minimum-payment/tools/build.py (helpers copied 1:1, scenes are new).

Look (kanal/bible.md section 4): ground #ECE9E2 with grain, white torn receipts, ink #151515,
red #D7261E as the only accent, Anton headlines, Courier Prime 700 receipt text (>= 48 px),
captions Anton 64 px white on a red block, numbers / the system name on a black block.
Motion: rows print like a receipt printer (stepped clip reveal), stamps slam (1.4 -> 1, 0.18 s,
2-frame shake), red pen draws on (stroke-dashoffset), paper feeds (scene pushed up, next prints in),
tills tick, punch-ins 1.0 -> 1.06. Hero: a CHECKING receipt with a printed $ meter.
"""
import json, math, os

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(P + "/compositions", exist_ok=True)

INK = "#151515"; PAPER = "#ECE9E2"; WHITE = "#FFFFFF"; RED = "#D7261E"
GOLD = INK; GREEN = INK          # kept for kanal/tools/thumbnail.py compatibility: no other accent than red
TOTAL = 64.2
CX = 504                          # graphics axis (centre of the 120..888 safe column)
RF = 48                           # receipt text size (never below 48 px)
CW = 28.8                         # Courier Prime advance at 48 px (0.6 em)
GRAIN = ('<svg class="abs" width="1080" height="1920" style="left:0;top:0;opacity:.35" viewBox="0 0 1080 1920">'
         '<filter id="grainf"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="7"/>'
         '<feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .25 0"/></filter>'
         '<rect width="1080" height="1920" filter="url(#grainf)"/></svg>')

timing = json.load(open(P + "/assets/timing.json"))
S = {s["n"]: s for s in timing["sentences"]}

# ---------------------------------------------------------------- text metrics (Anton / Courier Prime)
def _load_metrics():
    from fontTools.ttLib import TTFont
    out = {}
    for key, f in (("anton", "Anton-Regular.ttf"), ("courier", "CourierPrime-Bold.ttf")):
        t = TTFont(P + "/assets/fonts/" + f)
        out[key] = (t.getBestCmap(), t["hmtx"], t["head"].unitsPerEm)
    return out
MET = _load_metrics()

def tw(text, font, size):
    cm, hm, upm = MET[font]
    return sum(hm[cm[ord(c)]][0] if ord(c) in cm else 0.6 * upm for c in text) * size / upm

# ---------------------------------------------------------------- drawing helpers (also used by the thumbnail)
def zig(w, h, T=22, tooth=46):
    """clip-path polygon: straight top, torn zig-zag bottom edge."""
    n = max(2, round(w / tooth)); step = w / n
    pts = ["0px 0px", f"{w}px 0px", f"{w}px {h - T}px"]
    for i in range(n):
        pts.append(f"{w - (i + 0.5) * step:.1f}px {h}px")
        pts.append(f"{w - (i + 1) * step:.1f}px {h - T}px")
    return "polygon(" + ", ".join(pts) + ")"

def paper(pid, x, y, w, h, inner="", extra_style="", torn=True):
    """White receipt / statement paper with torn bottom edge and a flat 0 6px 0 shadow."""
    clip = f"clip-path:{zig(w, h)};" if torn else ""
    return (f'<div id="{pid}" class="abs shadow" style="left:{x}px; top:{y}px; width:{w}px; height:{h}px; {extra_style}">'
            f'<div class="abs pbg" style="left:0; top:0; width:{w}px; height:{h}px; {clip}"></div>{inner}</div>')

def row(rid, y, left, right="", w=600, pad=30, style=""):
    return (f'<div id="{rid}" class="abs rc row" style="left:{pad}px; top:{y}px; width:{w - 2 * pad}px; {style}">'
            f'<span>{left}</span><span class="tab">{right}</span></div>')

def ctext(rid, y, text, w=600, style=""):
    return f'<div id="{rid}" class="abs rc" style="left:0; top:{y}px; width:{w}px; text-align:center; {style}">{text}</div>'

def dash(y, w=600, pad=30, did=""):
    i = f'id="{did}" ' if did else ""
    return f'<div {i}class="abs dash" style="left:{pad}px; top:{y}px; width:{w - 2 * pad}px;"></div>'

def fine(y, w=600, pad=30, widths=(1.0, 0.82, 0.58), gap=26, fid=""):
    i = f'id="{fid}" ' if fid else ""
    bars = "".join(f'<div class="abs fine" style="left:0; top:{k * gap}px; width:{round((w - 2 * pad) * f)}px;"></div>' for k, f in enumerate(widths))
    return f'<div {i}class="abs" style="left:{pad}px; top:{y}px; width:{w - 2 * pad}px; height:{len(widths) * gap}px;">{bars}</div>'

def face(pre, cx, ey, start="smile", r=11, dx=46, my=None, mw=84, sw=6, glasses=False, brows=True):
    """Dot eyes + line mouth. Mouth variants are stacked and switched by opacity (prefix-<mood>)."""
    my = my if my is not None else ey + 34
    h = mw / 2
    mouths = {
        "smile": f"M{cx-h} {my-4} Q{cx} {my+22} {cx+h} {my-4}",
        "neutral": f"M{cx-h} {my+4} L{cx+h} {my+4}",
        "frown": f"M{cx-h} {my+14} Q{cx} {my-10} {cx+h} {my+14}",
        "shock": f"M{cx-h*0.8} {my+6} q{h*0.4} -12 {h*0.8} 0 q{h*0.4} 12 {h*0.8} 0",
    }
    out = f'<circle cx="{cx-dx}" cy="{ey}" r="{r}" fill="{INK}"/><circle cx="{cx+dx}" cy="{ey}" r="{r}" fill="{INK}"/>'
    for k, d in mouths.items():
        if pre is None and k != start:
            continue
        ida = f'id="{pre}-{k}" ' if pre else ""
        out += f'<path {ida}d="{d}" fill="none" stroke="{INK}" stroke-width="{sw}" stroke-linecap="round" opacity="{1 if k == start else 0}"/>'
    if glasses:
        gid = f'id="{pre}-gl" ' if pre else ""
        gr = r * 2.6
        out += (f'<g {gid}>'
                f'<circle cx="{cx-dx}" cy="{ey}" r="{gr}" fill="none" stroke="{INK}" stroke-width="{sw}"/>'
                f'<circle cx="{cx+dx}" cy="{ey}" r="{gr}" fill="none" stroke="{INK}" stroke-width="{sw}"/>'
                f'<path d="M{cx-dx+gr} {ey} H{cx+dx-gr}" stroke="{INK}" stroke-width="{sw}"/>')
        out += (f'<path d="M{cx-dx-gr*0.9} {ey-gr-12} L{cx-dx+gr*0.7} {ey-gr-26} M{cx+dx+gr*0.9} {ey-gr-12} L{cx+dx-gr*0.7} {ey-gr-26}" stroke="{INK}" stroke-width="{sw+1}" stroke-linecap="round"/>' if brows else '')
        out += '</g>'
    return out

def face_svg(pre, w, ey, start="smile", glasses=False, **kw):
    return (f'<svg class="abs" style="left:0; top:0; overflow:visible" width="{w}" height="{ey + 80}" viewBox="0 0 {w} {ey + 80}">'
            f'{face(pre, w / 2, ey, start, glasses=glasses, **kw)}</svg>')

def pen_ellipse(cx, cy, rx, ry, rot=-3):
    """Hand-drawn red-pen loop: a bit more than one turn with a slight radius drift."""
    import math
    pts = []
    a0 = math.radians(200); sweep = math.radians(385); n = 64; ro = math.radians(rot)
    for k in range(n + 1):
        f = k / n; a = a0 + sweep * f; s = 0.97 + 0.06 * f
        x = rx * s * math.cos(a); y = ry * s * math.sin(a)
        pts.append((cx + x * math.cos(ro) - y * math.sin(ro), cy + x * math.sin(ro) + y * math.cos(ro)))
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)

def pen(pid, d, sw=8, color=RED):
    return (f'<path id="{pid}" d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" '
            f'pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"/>')

def pen_svg(inner, left=0, top=0, w=1080, h=1920, sid=""):
    i = f'id="{sid}" ' if sid else ""
    return f'<svg {i}class="abs" style="left:{left}px; top:{top}px; overflow:visible" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{inner}</svg>'

def stamp_w(text, fs, pad=20, border=8):
    return round(tw(text, "anton", fs) + 2 * pad + 2 * border)

def stamp(sid, text, cx, cy, fs=64, color=RED):
    w = stamp_w(text, fs); h = round(fs * 1.3) + 16
    return (f'<div id="{sid}" class="abs stamp" data-layout-allow-overlap data-layout-allow-occlusion style="left:{cx - w / 2:.0f}px; top:{cy - h / 2:.0f}px; width:{w}px; height:{h}px; '
            f'font-size:{fs}px; line-height:{h - 16}px; color:{color}; border-color:{color};">{text}</div>')

COMMON_CSS = f"""
@font-face {{ font-family:'Anton'; src:url('assets/fonts/Anton-Regular.ttf') format('truetype'); font-weight:400; }}
@font-face {{ font-family:'Courier Prime'; src:url('assets/fonts/CourierPrime-Bold.ttf') format('truetype'); font-weight:700; }}
#root {{ position:absolute; inset:0; overflow:hidden; }}
.abs {{ position:absolute; }}
.full {{ left:0; top:0; width:1080px; height:1920px; }}
.hl {{ font-family:'Anton', sans-serif; font-weight:400; color:{INK}; line-height:1; text-transform:uppercase; white-space:nowrap; }}
.rc {{ font-family:'Courier Prime', monospace; font-weight:700; font-size:{RF}px; line-height:1; color:{INK}; white-space:pre; }}
.row {{ display:flex; justify-content:space-between; }}
.ctr {{ left:120px; width:768px; text-align:center; }}
.red {{ color:{RED}; }}
.pbg {{ background:{WHITE}; }}
.shadow {{ filter:drop-shadow(0 6px 0 rgba(0,0,0,.12)); }}
.dash {{ border-top:4px dashed {INK}; height:0; }}
.fine {{ height:12px; background:{INK}; opacity:.16; }}
.stamp {{ font-family:'Anton', sans-serif; font-weight:400; text-align:center; white-space:nowrap; border:8px solid {RED}; background:transparent; opacity:.94; text-transform:uppercase; }}
.tab {{ font-variant-numeric:tabular-nums; }}
.slot {{ position:absolute; height:14px; background:{INK}; border-radius:7px; }}
"""

JS_HELPERS = """
const $ = s => document.querySelector(s);
const usd = v => '$' + Math.round(v).toString().replace(/\\B(?=(\\d{3})+(?!\\d))/g, ',');
const hide = (tl, sel) => tl.set(sel, {opacity:0}, 0);
const show = (tl, sel, t) => tl.set(sel, {opacity:1}, t);
const mouth = (tl, p, from, to, t) => { tl.set('#'+p+'-'+from, {opacity:0}, t); tl.set('#'+p+'-'+to, {opacity:1}, t); };
const count = (tl, sel, a, b, t, d, fmt, ease) => { const o = {v:a}; tl.fromTo(o, {v:a}, {v:b, duration:d, ease:ease||'power1.inOut', immediateRender:false, onUpdate:() => { $(sel).textContent = fmt(o.v); }}, t); };
const bump = (tl, sel, t, s) => { tl.fromTo(sel, {scale:1}, {scale:s||1.08, duration:0.1, ease:'power2.out', immediateRender:false}, t); tl.to(sel, {scale:1, duration:0.22, ease:'back.out(2.5)'}, t + 0.1); };
const hop = (tl, sel, t, h) => { tl.fromTo(sel, {y:0}, {y:-(h||30), duration:0.14, ease:'power2.out', immediateRender:false}, t); tl.to(sel, {y:0, duration:0.3, ease:'bounce.out'}, t + 0.14); };
const shake = (tl, sel, t, a) => { a = a||10; tl.fromTo(sel, {x:0}, {keyframes:[{x:-a,duration:1/30},{x:a*0.8,duration:1/30},{x:-a*0.4,duration:1/30},{x:0,duration:1/30}], immediateRender:false}, t); };
// receipt printer: a row types out left to right in character steps
const print = (tl, sel, t, n, cps) => { const d = Math.max(0.1, n * (cps||0.028)); tl.set(sel, {clipPath:'inset(0% 100% 0% 0%)'}, 0); tl.fromTo(sel, {clipPath:'inset(0% 100% 0% 0%)'}, {clipPath:'inset(0% 0% 0% 0%)', duration:d, ease:'steps(' + n + ')', immediateRender:false}, t); tl.set(sel, {clipPath:'none'}, t + d + 0.01); };
// rubber stamp: scale 1.4 -> 1 in 0.18 s, slight rotate, 2-frame shake of what it lands on
const slam = (tl, sel, t, rot, target) => { tl.set(sel, {opacity:0, rotation:rot}, 0); tl.fromTo(sel, {opacity:0, scale:1.4, rotation:rot - 5}, {opacity:0.94, scale:1, rotation:rot, duration:0.18, ease:'power4.in', immediateRender:false}, t); if (target) shake(tl, target, t + 0.18, 7); };
// red pen: draw a path on
const draw = (tl, sel, t, d) => tl.fromTo(sel, {attr:{'stroke-dashoffset':1.1}}, {attr:{'stroke-dashoffset':0}, duration:d||0.35, ease:'power1.inOut', immediateRender:false}, t);
// idle paper drift so no shot is ever frozen
const idle = (tl, sel, dur, amp, rot) => { const n = Math.max(1, Math.floor(dur / 0.9)); tl.fromTo(sel, {y:0, rotation:0}, {y:-(amp||9), rotation:(rot===undefined?0.6:rot), duration:0.9, ease:'sine.inOut', repeat:n - 1, yoyo:true, immediateRender:false}, 0); };
// paper feed transitions
const feedIn = (tl, sel) => tl.fromTo(sel, {y:1500}, {y:0, duration:0.42, ease:'power3.out'}, 0);
const feedOut = (tl, sel, t) => { tl.fromTo(sel, {y:0}, {y:-1500, duration:0.3, ease:'power3.in', immediateRender:false}, t); tl.set(sel, {autoAlpha:0}, t + 0.31); };
"""

def scene(cid, css, body, js):
    return f"""<template>
  <style>
{COMMON_CSS}
{css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920">
{body}
  </div>
  <script>
  (function() {{
{JS_HELPERS}
    const tl = gsap.timeline({{ paused: true }});
{js}
    window.__timelines["{cid}"] = tl;
  }})();
  </script>
</template>
"""

# ---------------------------------------------------------------- episode-2 helpers: $ meter, debit card, money format
def money(v):
    return ("-" if v < 0 else "") + f"${abs(v):,.2f}"

JS_HELPERS += """
const cash = v => (v < -0.004 ? '-' : '') + '$' + Math.abs(v).toFixed(2);
"""

def meter(pre, w, y, bal, pad=30, rng=10):
    """Printed $ meter: track with a hatched red zone below $0, zero tick, needle at `bal`. Height 140."""
    mw = w - 2 * pad; z = mw / 2; ppd = z / rng
    nx = z + max(-rng, min(rng, bal)) * ppd
    pat = f"{pre}-hatch"
    svg = (f'<svg class="abs" style="left:0; top:0; overflow:visible" width="{mw}" height="80" viewBox="0 0 {mw} 80">'
           f'<defs><pattern id="{pat}" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
           f'<rect width="7" height="16" fill="{RED}"/></pattern></defs>'
           f'<rect x="3" y="12" width="{z - 3:.1f}" height="52" fill="url(#{pat})" opacity=".55"/>'
           f'<rect x="3" y="12" width="{mw - 6}" height="52" fill="none" stroke="{INK}" stroke-width="6"/>'
           f'<path d="M{z:.1f} 0 V76" stroke="{INK}" stroke-width="8"/></svg>')
    labels = (f'<div class="abs rc red" style="left:0; top:88px;">-$10</div>'
              f'<div class="abs rc" style="left:{z - 43:.0f}px; top:88px;">$0</div>'
              f'<div class="abs rc" style="left:{mw - 144}px; top:88px;">+$10</div>')
    needle = (f'<div id="{pre}-nd" class="abs" style="left:{nx - 9:.1f}px; top:-14px; width:18px; height:104px;">'
              f'<div class="abs" style="left:3px; top:14px; width:12px; height:90px; background:{INK};"></div>'
              f'<div class="abs" style="left:-6px; top:0; width:30px; height:30px; border-radius:50%; background:{INK};"></div></div>')
    return (f'<div id="{pre}-mt" class="abs" style="left:{pad}px; top:{y}px; width:{mw}px; height:140px;">'
            f'{svg}{labels}{needle}</div>'), ppd

def card_svg(pre, w=460, mood="smile", sid=""):
    """Debit card character: black outline, chip, dot eyes + line mouth. Height = w * 0.63."""
    h = round(w * 0.63); k = w / 460
    i = f'id="{sid}" ' if sid else ""
    return (f'<svg {i}class="abs" style="left:0; top:0; overflow:visible" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<rect x="4" y="4" width="{w - 8}" height="{h - 8}" rx="{26 * k:.0f}" fill="{WHITE}" stroke="{INK}" stroke-width="{8 * k:.1f}"/>'
            f'<rect x="{40 * k:.0f}" y="{60 * k:.0f}" width="{78 * k:.0f}" height="{60 * k:.0f}" rx="{8 * k:.0f}" fill="none" stroke="{INK}" stroke-width="{6 * k:.1f}"/>'
            f'<path d="M{40 * k:.0f} {90 * k:.0f} H{118 * k:.0f} M{79 * k:.0f} {60 * k:.0f} V{120 * k:.0f}" stroke="{INK}" stroke-width="{4 * k:.1f}"/>'
            f'<rect x="{40 * k:.0f}" y="{220 * k:.0f}" width="{w - 80 * k:.0f}" height="{14 * k:.0f}" fill="{INK}" opacity=".2"/>'
            f'<text x="{w - 40 * k:.0f}" y="{90 * k:.0f}" text-anchor="end" font-family="Courier Prime" font-weight="700" font-size="{48 * k:.0f}" fill="{INK}">DEBIT</text>'
            f'<g transform="translate({30 * k:.1f} {0}) scale({k:.4f})">{face(pre, 230, 150, mood, r=12, dx=48, my=176, mw=84, sw=7)}</g>'
            f'</svg>'), h

def thumb_hero(w=660):
    """Thumbnail hero: shocked CHECKING receipt, balance -$4.00, a big red $35 FEE circled in red pen."""
    h = 760; n = 13
    pts = [(0, 0), (w, 0), (w, h - 26)]
    for i in range(n):
        pts.append((w - (i + 0.5) * w / n, h)); pts.append((w - (i + 1) * w / n, h - 26))
    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    ell = pen_ellipse(w / 2, 600, w / 2 + 16, 112, -2)
    return (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="overflow:visible; filter:drop-shadow(0 10px 0 rgba(0,0,0,.14))">'
            f'<polygon points="{poly}" fill="{WHITE}"/>'
            f'<text x="{w/2}" y="78" text-anchor="middle" font-family="Courier Prime" font-weight="700" font-size="56" letter-spacing="5" fill="{INK}">CHECKING</text>'
            f'<path d="M40 112 H{w-40}" stroke="{INK}" stroke-width="5" stroke-dasharray="12 10"/>'
            f'{face(None, w / 2, 210, "shock", r=13, dx=62, my=262, mw=110, sw=9)}'
            f'<text x="40" y="390" font-family="Courier Prime" font-weight="700" font-size="56" fill="{INK}">BALANCE</text>'
            f'<text x="{w-40}" y="390" text-anchor="end" font-family="Courier Prime" font-weight="700" font-size="56" fill="{RED}">-$4.00</text>'
            f'<text x="{w/2}" y="470" text-anchor="middle" font-family="Courier Prime" font-weight="700" font-size="54" fill="{INK}">OVERDRAFT FEE</text>'
            f'<text x="{w/2}" y="650" text-anchor="middle" font-family="Anton" font-size="160" fill="{RED}">$35.00</text>'
            f'<path d="{ell}" fill="none" stroke="{RED}" stroke-width="12" stroke-linecap="round"/>'
            f'</svg>')

def card(prefix, width, mouth="frown"):
    """Compatibility hook for kanal/tools/thumbnail.py."""
    return thumb_hero()

def ex_stamp(sid, cx, cy, rot=8):
    """Black "EXAMPLE" stamp, static (rotation in CSS), >= 48 px."""
    return (f'<div class="abs" data-layout-allow-overlap data-layout-allow-occlusion style="left:0; top:0; width:0; height:0;">'
            f'<div class="abs" style="left:{cx}px; top:{cy}px; transform:rotate({rot}deg);">'
            f'<div class="abs" style="left:0; top:0; transform:translate(-50%,-50%);">{stamp(sid, "EXAMPLE", 0, 0, 48, INK)}</div></div></div>')

# scene table: (id, start, overlap into next scene)
scene_starts = [("hook", 0.0, 0.4), ("account", S[4]["start"], 0.4), ("flat", S[8]["start"], 0.4),
                ("day", S[9]["start"], 0.4), ("order", S[13]["start"], 0.4), ("court", S[14]["start"], 0.4),
                ("apr", S[15]["start"], 0.4), ("cap", S[16]["start"], 0.4), ("wayout", S[17]["start"], 0.4),
                ("close", S[19]["start"], 0.0)]
SC = {}
for i, (cid, st, ov) in enumerate(scene_starts):
    nxt = scene_starts[i + 1][1] if i + 1 < len(scene_starts) else TOTAL
    dur = (nxt - st + ov) if i + 1 < len(scene_starts) else (TOTAL - st)
    SC[cid] = dict(start=round(st, 3), dur=round(dur, 3), exit=round(nxt - st, 3))

def L(cid, t):
    return round(t - SC[cid]["start"], 3)

def W(n, i):
    return S[n]["words"][i]["start"]

files = {}

# ================================================================ shared hero (frame 0 == last frame)
TITLE_FS = 132
TITLE_TOP = 292
TITLE_HTML = 'WHY WAS YOUR<br>COFFEE <span class="red">$41?</span>'
assert tw("WHY WAS YOUR", "anton", TITLE_FS) <= 768, tw("WHY WAS YOUR", "anton", TITLE_FS)
HW = 560; HX = CX - HW // 2; HY = 610; HH = 410
STAMP0 = dict(text="$35 FEE", cx=700, cy=1035, fs=68, rot=-8)
assert STAMP0["cx"] + stamp_w(STAMP0["text"], STAMP0["fs"]) / 2 < 888

def hero_inner(pre, ext=""):
    m, _ = meter(f"{pre}-m", HW, 240, -4)
    return (ctext(f"{pre}-hd", 18, "CHECKING", HW, "letter-spacing:4px;")
            + face_svg(f"{pre}-f", HW, 100, "shock", r=10, dx=44, my=124, mw=78)
            + row(f"{pre}-bal", 166, "BALANCE", '<span class="hv red">-$4.00</span>', HW)
            + m + ex_stamp(f"{pre}-ex", HW - 24, 24) + ext)

# ================================================================ 1 hook (S1-S3)
c = "hook"
EXT_H = 330
ext = (f'<div id="h-extc" class="abs" style="left:0; top:{HH - 22}px; width:{HW}px; height:{EXT_H + 4}px; overflow:hidden;">'
       f'<div id="h-exti" class="abs" style="left:0; top:0; width:{HW}px; height:{EXT_H}px;">'
       f'<div class="abs pbg" style="left:0; top:0; width:{HW}px; height:{EXT_H}px; clip-path:{zig(HW, EXT_H)};"></div>'
       f'{row("h-cof", 36, "COFFEE", "$6.00", HW)}'
       f'{row("h-fee", 102, "OVERDRAFT", "$35.00", HW, style=f"color:{RED};")}'
       f'{dash(172, HW)}'
       f'<div id="h-totl" class="abs rc" style="left:30px; top:226px;">TOTAL</div>'
       f'<div id="h-tot" class="abs hl tab" style="left:{HW - 330}px; top:192px; width:300px; text-align:right; font-size:100px;">$6.00</div>'
       f'{pen_svg(pen("h-ell", pen_ellipse(HW / 2, 126, 296, 46, -2), 7), 0, 0, HW, EXT_H)}'
       f'</div></div>')
files[c] = scene(c, f"""
#h-title {{ top:{TITLE_TOP}px; font-size:{TITLE_FS}px; }}
#h-cam {{ transform-origin:504px 760px; }}
""", f"""
<div id="h-stage" class="abs full">
  <div id="h-cam" class="abs full">
    <div id="h-title" class="abs hl ctr">{TITLE_HTML}</div>
    <div id="h-move" class="abs full">
      <div id="h-float" class="abs full">
        {paper("h-rc", HX, HY, HW, HH, hero_inner("h", ext))}
      </div>
    </div>
    {stamp("h-st0", STAMP0["text"], STAMP0["cx"], STAMP0["cy"], STAMP0["fs"])}
  </div>
  {stamp("h-name", "THE OVERDRAFT TRAP", CX, 1086, 64)}
</div>
""", f"""
    // frame 0: title + hero account (-$4.00, needle in the red) + "$35 FEE" stamp, everything already moving
    tl.set('#h-st0', {{rotation:{STAMP0['rot']}}}, 0);
    tl.set('#h-exti', {{y:-{EXT_H + 4}}}, 0);
    tl.fromTo('#h-cam', {{scale:1}}, {{scale:1.02, duration:1.9, ease:'sine.out'}}, 1/30);
    tl.fromTo('#h-float', {{rotation:0, y:0}}, {{rotation:-1.2, y:-6, duration:0.5, ease:'sine.inOut', repeat:3, yoyo:true, immediateRender:false}}, 0);
    tl.fromTo('#h-st0', {{scale:1}}, {{scale:1.06, duration:0.45, ease:'sine.inOut', repeat:3, yoyo:true, immediateRender:false}}, 0);
    tl.fromTo('#h-m-nd', {{rotation:0}}, {{rotation:-8, duration:0.12, ease:'sine.inOut', repeat:9, yoyo:true, immediateRender:false, transformOrigin:'50% 100%'}}, 0.2);
    hop(tl, '#h-rc', {W(1,3):.3f}, 22);
    bump(tl, '#h-title .red', {W(1,4):.3f}, 1.14);
    // S2: title feeds up, stamp lifts, the account rises and prints the coffee, the fee and the total
    tl.to('#h-title', {{y:-420, opacity:0, duration:0.3, ease:'power2.in'}}, {W(2,0) - 0.12:.3f});
    tl.to('#h-st0', {{scale:1.3, opacity:0, duration:0.22, ease:'power2.in'}}, {W(2,0) - 0.12:.3f});
    tl.to('#h-cam', {{scale:1, duration:0.4, ease:'power2.inOut'}}, {W(2,0):.3f});
    tl.fromTo('#h-move', {{y:0}}, {{y:-{HY - 320}, duration:0.5, ease:'power3.inOut', immediateRender:false}}, {W(2,0) + 0.05:.3f});
    tl.fromTo('#h-float', {{rotation:0, y:0}}, {{rotation:0.8, y:-8, duration:0.7, ease:'sine.inOut', repeat:5, yoyo:true, immediateRender:false}}, {W(2,0) + 0.6:.3f});
    tl.fromTo('#h-exti', {{y:-{EXT_H + 4}}}, {{y:0, duration:0.5, ease:'steps(9)', immediateRender:false}}, {W(2,2) - 0.2:.3f});
    print(tl, '#h-cof', {W(2,2) - 0.2:.3f}, 12, 0.02);
    print(tl, '#h-totl', {W(2,2):.3f}, 5, 0.03);
    print(tl, '#h-tot', {W(2,2):.3f}, 5, 0.03);
    bump(tl, '#h-cof', {W(2,3):.3f}, 1.06);
    print(tl, '#h-fee', {W(2,8) - 0.05:.3f}, 15, 0.02);
    count(tl, '#h-tot', 6, 41, {W(2,11):.3f}, {W(2,13) - W(2,11) + 0.05:.3f}, v => '$' + v.toFixed(2), 'power2.out');
    bump(tl, '#h-tot', {W(2,13) + 0.1:.3f}, 1.14);
    tl.to('#h-tot', {{color:'{RED}', duration:0.1}}, {W(2,13) + 0.1:.3f});
    mouth(tl, 'h-f', 'shock', 'frown', {W(2,13) + 0.1:.3f});
    shake(tl, '#h-rc', {W(2,13) + 0.15:.3f}, 8);
    // S3: punch-in, red pen circles the fee, the system gets its name
    tl.fromTo('#h-cam', {{scale:1}}, {{scale:1.06, duration:0.6, ease:'power3.out', immediateRender:false}}, {W(3,0):.3f});
    tl.set('#h-cam', {{transformOrigin:'504px 700px'}}, {W(3,0):.3f});
    draw(tl, '#h-ell', {W(3,2):.3f}, 0.35);
    slam(tl, '#h-name', {W(3,3) - 0.1:.3f}, -3, '#h-rc');
    feedOut(tl, '#h-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 2 account (S4-S7): $2 -> coffee -> -$4 -> $35 fee
c = "account"
AW = 660; AX = CX - AW // 2; AY = 296; AH = 600
am, appd = meter("ac-m", AW, 438, 2, pad=40)
CRX, CRY, CRW, CRH = 130, 928, 340, 200
CDW = 360; cdsvg, CDH = card_svg("ac-cd", CDW, "smile")
CDX, CDY = 888 - CDW, 930
FRW, FRH = 600, 210; FRX = CX - FRW // 2; FRY = 922
files[c] = scene(c, "", f"""
<div id="ac-stage" class="abs full">
  <div id="ac-float" class="abs full">
    {paper("ac-s", AX, AY, AW, AH,
           ctext("ac-hd", 22, "CHECKING", AW, "letter-spacing:6px;")
           + dash(88, AW, 40)
           + face_svg("ac-f", AW, 132, "smile", r=11, dx=46, my=156, mw=80)
           + f'<div id="ac-bl" class="abs rc" style="left:40px; top:214px;">BALANCE</div>'
           + f'<div id="ac-bv" class="abs hl tab" style="left:36px; top:270px; font-size:140px; transform-origin:0 50%;">$2.00</div>'
           + am + ex_stamp("ac-ex", AW - 70, 44))}
  </div>
  <div id="ac-cof" class="abs full">
    {paper("ac-cr", CRX, CRY, CRW, CRH,
           ctext("ac-crl", 22, "COFFEE", CRW)
           + f'<div id="ac-crv" class="abs hl" style="left:0; top:78px; width:{CRW}px; text-align:center; font-size:96px;">$6.00</div>')}
  </div>
  <div id="ac-card" class="abs" style="left:{CDX}px; top:{CDY}px; width:{CDW}px; height:{CDH}px;">{cdsvg}</div>
  <div id="ac-pw" class="abs full">{stamp("ac-paid", "PAID", (CRX + CRW + CDX) // 2, CRY + 118, 64, INK)}</div>
  <div id="ac-fee" class="abs full">
    {paper("ac-fr", FRX, FRY, FRW, FRH,
           ctext("ac-frl", 22, "OVERDRAFT FEE", FRW)
           + f'<div id="ac-frv" class="abs hl red tab" style="left:0; top:76px; width:{FRW}px; text-align:center; font-size:110px;">$0.00</div>'
           + pen_svg(pen("ac-ell", pen_ellipse(FRW / 2, 132, 230, 70, -3), 8), 0, 0, FRW, FRH))}
  </div>
</div>
""", f"""
    feedIn(tl, '#ac-stage');
    idle(tl, '#ac-float', {SC[c]['dur']:.3f}, 7, 0.4);
    hide(tl, ['#ac-cof', '#ac-card', '#ac-fee', '#ac-paid']);
    print(tl, '#ac-bl', 0.12, 7, 0.02);
    print(tl, '#ac-bv', 0.3, 5, 0.04);
    hop(tl, '#ac-s', {L(c, W(4,3)):.3f}, 22);
    bump(tl, '#ac-bv', {L(c, W(4,3)):.3f}, 1.1);
    tl.fromTo('#ac-m-nd', {{rotation:0}}, {{rotation:6, duration:0.2, ease:'sine.inOut', repeat:5, yoyo:true, immediateRender:false, transformOrigin:'50% 100%'}}, {L(c, W(4,4)):.3f});
    // S5: the card slides in and taps, the coffee receipt prints
    show(tl, '#ac-card', {L(c, W(5,0)) - 0.15:.3f});
    tl.fromTo('#ac-card', {{x:520, rotation:12}}, {{x:0, rotation:-4, duration:0.4, ease:'power3.out', immediateRender:false}}, {L(c, W(5,0)) - 0.15:.3f});
    tl.to('#ac-card', {{scale:0.92, rotation:0, duration:0.08, ease:'power2.in'}}, {L(c, W(5,1)) + 0.06:.3f});
    tl.to('#ac-card', {{scale:1, duration:0.25, ease:'back.out(3)'}}, {L(c, W(5,1)) + 0.14:.3f});
    show(tl, '#ac-cof', {L(c, W(5,5)):.3f});
    tl.fromTo('#ac-cr', {{y:260}}, {{y:0, duration:0.4, ease:'steps(8)', immediateRender:false}}, {L(c, W(5,5)):.3f});
    print(tl, '#ac-crl', {L(c, W(5,5)) + 0.1:.3f}, 6, 0.03);
    bump(tl, '#ac-crv', {L(c, W(5,7)):.3f}, 1.12);
    // S6: the bank pays anyway; the balance falls through zero, the needle drops into the red
    slam(tl, '#ac-paid', {L(c, W(6,2)) - 0.05:.3f}, -10, '#ac-cr');
    mouth(tl, 'ac-f', 'smile', 'neutral', {L(c, W(6,2)):.3f});
    const d0 = {L(c, W(6,5)):.3f}, d1 = {L(c, W(6,10)) + 0.1:.3f};
    count(tl, '#ac-bv', 2, -4, d0, d1 - d0, cash, 'power1.inOut');
    tl.to('#ac-m-nd', {{x:{-6 * appd:.1f}, duration:d1 - d0, ease:'power1.inOut'}}, d0);
    tl.to('#ac-bv', {{color:'{RED}', duration:0.05}}, {L(c, W(6,7)):.3f});
    mouth(tl, 'ac-f', 'neutral', 'shock', {L(c, W(6,9)):.3f});
    bump(tl, '#ac-bv', d1, 1.1);
    shake(tl, '#ac-s', d1, 9);
    // S7: coffee and card drop away, the fee receipt prints: about $35 at big banks
    // coffee + card fade out in place (cleared before 17.3 s), fee receipt fades in in place: nothing crosses the caption band
    const f0 = {L(c, W(7,0)) - 0.42:.3f};
    tl.to(['#ac-cof', '#ac-card', '#ac-pw'], {{opacity:0, scale:0.94, duration:0.2, ease:'power2.in'}}, f0);
    tl.set(['#ac-cof', '#ac-card', '#ac-pw'], {{autoAlpha:0}}, f0 + 0.21);
    show(tl, '#ac-fee', f0 + 0.22);
    tl.fromTo('#ac-fr', {{opacity:0, y:-30}}, {{opacity:1, y:0, duration:0.25, ease:'power3.out', immediateRender:false}}, f0 + 0.22);
    print(tl, '#ac-frl', f0 + 0.3, 13, 0.02);
    count(tl, '#ac-frv', 0, 35, {L(c, W(7,6)) - 0.8:.3f}, 0.9, v => '$' + v.toFixed(2), 'power2.out');
    draw(tl, '#ac-ell', {L(c, W(7,6)) + 0.15:.3f}, 0.35);
    bump(tl, '#ac-frv', {L(c, W(7,6)) + 0.12:.3f}, 1.1);
    mouth(tl, 'ac-f', 'shock', 'frown', {L(c, W(7,6)):.3f});
    feedOut(tl, '#ac-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 3 flat (S8): $4 short and $400 short pay the same fee
c = "flat"
PCT_FS = 104
assert tw("AT THOSE BANKS", "anton", PCT_FS) <= 760
FW_ = 330; F1X = 140; F2X = 888 - FW_; FY = 470; FH = 430
def flat_paper(pid, x, val):
    return paper(pid, x, FY, FW_, FH,
                 ctext(f"{pid}-sl", 24, "SHORT", FW_)
                 + f'<div id="{pid}-sv" class="abs hl tab" style="left:0; top:80px; width:{FW_}px; text-align:center; font-size:120px;">{val}</div>'
                 + dash(230, FW_)
                 + ctext(f"{pid}-fl", 250, "FEE", FW_)
                 + f'<div id="{pid}-fv" class="abs hl red tab" style="left:0; top:304px; width:{FW_}px; text-align:center; font-size:100px;">$35</div>')
files[c] = scene(c, "", f"""
<div id="fl-stage" class="abs full">
  <div id="fl-pct" class="abs hl ctr" style="top:318px; font-size:{PCT_FS}px;">AT THOSE BANKS</div>
  <div id="fl-zero" class="abs rc ctr" style="top:1068px;">SOME BANKS CHARGE $0</div>
  {flat_paper("fl-a", F1X, "$4")}
  {flat_paper("fl-b", F2X, "$400")}
  <div id="fl-eq" class="abs hl red" style="left:{CX - 40}px; top:{FY + 290}px; width:80px; text-align:center; font-size:120px;">=</div>
  {stamp("fl-st", "FLAT FEE PER ITEM", CX, 958, 72)}
</div>
""", f"""
    feedIn(tl, '#fl-stage');
    hide(tl, ['#fl-zero', '#fl-a', '#fl-b', '#fl-eq', '#fl-a-fv', '#fl-b-fv', '#fl-a-fl', '#fl-b-fl']);
    print(tl, '#fl-pct', 0.1, 14, 0.02);
    show(tl, '#fl-zero', {L(c, W(8,2)):.3f}); print(tl, '#fl-zero', {L(c, W(8,2)):.3f}, 20, 0.02);
    show(tl, '#fl-a', {L(c, W(8,3)) - 0.1:.3f});
    tl.fromTo('#fl-a', {{y:500}}, {{y:0, duration:0.3, ease:'power3.out', immediateRender:false}}, {L(c, W(8,3)) - 0.1:.3f});
    show(tl, '#fl-b', {L(c, W(8,6)) - 0.1:.3f});
    tl.fromTo('#fl-b', {{y:500}}, {{y:0, duration:0.3, ease:'power3.out', immediateRender:false}}, {L(c, W(8,6)) - 0.1:.3f});
    bump(tl, '#fl-b-sv', {L(c, W(8,7)):.3f}, 1.12);
    const s0 = {L(c, W(8,8)) - 0.1:.3f};
    show(tl, ['#fl-a-fl', '#fl-b-fl', '#fl-a-fv', '#fl-b-fv'], s0);
    print(tl, '#fl-a-fl', s0, 3, 0.03); print(tl, '#fl-b-fl', s0, 3, 0.03);
    bump(tl, '#fl-a-fv', s0 + 0.05, 1.15); bump(tl, '#fl-b-fv', s0 + 0.05, 1.15);
    show(tl, '#fl-eq', s0 + 0.1);
    bump(tl, '#fl-eq', s0 + 0.1, 1.3);
    slam(tl, '#fl-st', s0 + 0.2, -4, '#fl-stage');
    feedOut(tl, '#fl-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 4 day (S9-S12): three swipes, three fees, $105
c = "day"
DW = 600; DX = CX - DW // 2; DY = 300; DH = 510
items = [("COFFEE", "$6.00"), ("LUNCH", "$12.00"), ("BUS", "$3.00")]
day_rows = ""
for k, (a, b) in enumerate(items):
    day_rows += row(f"dy-i{k}", 108 + k * 124, a, b, DW)
    day_rows += row(f"dy-f{k}", 108 + k * 124 + 60, "  OVERDRAFT", "$35.00", DW, style=f"color:{RED};")
assert tw("EXAMPLE · MAX 3 A DAY", "courier", RF) <= 768
files[c] = scene(c, "", f"""
<div id="dy-stage" class="abs full">
  <div id="dy-cam" class="abs full">
    {paper("dy-r", DX, DY, DW, DH, ctext("dy-hd", 22, "TODAY", DW, "letter-spacing:6px;") + dash(88, DW) + day_rows)}
    <div id="dy-lab" class="abs rc ctr" style="top:840px;">FEES TODAY</div>
    <div id="dy-cnt" class="abs hl red ctr tab" style="top:888px; font-size:150px;">$35</div>
    <div id="dy-ex" class="abs rc ctr" style="top:1062px;">EXAMPLE · MAX 3 A DAY</div>
  </div>
  {stamp("dy-st", "3 SWIPES", 770, 990, 50)}
</div>
""", f"""
    feedIn(tl, '#dy-stage');
    hide(tl, ['#dy-cnt', '#dy-lab', '#dy-ex', '#dy-i1', '#dy-f1', '#dy-i2', '#dy-f2', '#dy-f0']);
    print(tl, '#dy-i0', 0.15, 14, 0.02);
    show(tl, '#dy-f0', {L(c, W(9,3)):.3f});
    print(tl, '#dy-f0', {L(c, W(9,3)):.3f}, 20, 0.018);
    show(tl, ['#dy-lab', '#dy-cnt'], {L(c, W(9,5)):.3f});
    print(tl, '#dy-lab', {L(c, W(9,5)):.3f}, 10, 0.02);
    bump(tl, '#dy-cnt', {L(c, W(9,5)):.3f}, 1.15);
    // S10 lunch, S11 bus: each swipe is its own item, each item its own fee
    show(tl, '#dy-i1', {L(c, W(10,0)) - 0.1:.3f}); print(tl, '#dy-i1', {L(c, W(10,0)) - 0.1:.3f}, 13, 0.02);
    show(tl, '#dy-f1', {L(c, W(10,2)) - 0.1:.3f}); print(tl, '#dy-f1', {L(c, W(10,2)) - 0.1:.3f}, 20, 0.015);
    count(tl, '#dy-cnt', 35, 70, {L(c, W(10,2)):.3f}, 0.35, v => '$' + Math.round(v), 'power1.out');
    bump(tl, '#dy-cnt', {L(c, W(10,2)) + 0.35:.3f}, 1.1);
    show(tl, '#dy-i2', {L(c, W(11,1)) - 0.1:.3f}); print(tl, '#dy-i2', {L(c, W(11,1)) - 0.1:.3f}, 11, 0.015);
    show(tl, '#dy-f2', {L(c, W(11,2)) - 0.05:.3f}); print(tl, '#dy-f2', {L(c, W(11,2)) - 0.05:.3f}, 20, 0.012);
    count(tl, '#dy-cnt', 70, 105, {L(c, W(11,2)):.3f}, 0.3, v => '$' + Math.round(v), 'power1.out');
    shake(tl, '#dy-r', {L(c, W(11,2)) + 0.3:.3f}, 7);
    // S12: three swipes, one day: $105
    slam(tl, '#dy-st', {L(c, W(12,0)) - 0.05:.3f}, 8, '#dy-r');
    show(tl, '#dy-ex', {L(c, W(12,2)):.3f}); print(tl, '#dy-ex', {L(c, W(12,2)):.3f}, 21, 0.02);
    tl.fromTo('#dy-cam', {{scale:1}}, {{scale:1.05, duration:0.6, ease:'power3.out', immediateRender:false, transformOrigin:'504px 900px'}}, {L(c, W(12,4)):.3f});
    bump(tl, '#dy-cnt', {L(c, W(12,5)):.3f}, 1.18);
    bump(tl, '#dy-cnt', {L(c, W(12,7)):.3f}, 1.12);
    feedOut(tl, '#dy-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 5 order (S13): biggest first, so more items bounce
c = "order"
OW = 500; OX = 140; OY = 492; ROW0 = 112; RH_ = 66
o_items = [("COFFEE", "$6"), ("LUNCH", "$12"), ("BUS", "$3"), ("BILL", "$80")]
OH = ROW0 + 4 * RH_ + 30
assert tw("BIGGEST FIRST", "anton", 112) <= 768
o_rows = "".join(row(f"or-i{k}", ROW0 + k * RH_, a, b, OW) for k, (a, b) in enumerate(o_items))
stick = "".join(f'<div id="or-s{k}" class="abs hl red" style="left:{OX + OW + 22}px; top:{OY + ROW0 + k * RH_ - 10}px; font-size:64px;">+$35</div>' for k in range(4))
files[c] = scene(c, "", f"""
<div id="or-stage" class="abs full">
  <div id="or-pl" class="abs rc ctr" style="top:300px;">POSTED</div>
  <div id="or-m1" class="abs hl ctr" style="top:352px; font-size:112px;">BY TIME</div>
  <div id="or-m2" class="abs hl red ctr" style="top:352px; font-size:112px;">BIGGEST FIRST</div>
  {paper("or-r", OX, OY, OW, OH, ctext("or-hd", 22, "START $83", OW) + dash(88, OW) + o_rows + ex_stamp("or-ex", OW - 70, OH + 12))}
  {stick}
</div>
""", f"""
    feedIn(tl, '#or-stage');
    hide(tl, ['#or-m2', '#or-s0', '#or-s1', '#or-s2']);
    [0, 1, 2, 3].forEach(k => print(tl, '#or-i' + k, 0.15 + k * 0.12, 10, 0.012));
    tl.fromTo('#or-s3', {{opacity:0, scale:1.4}}, {{opacity:1, scale:1, duration:0.18, ease:'power4.in', immediateRender:false}}, 0.75);
    // "posted your biggest purchase first": the $80 bill jumps to the top
    const r0 = {L(c, W(13,4)):.3f};
    tl.to('#or-m1', {{y:-60, opacity:0, duration:0.15, ease:'power2.in'}}, r0);
    tl.fromTo('#or-m2', {{opacity:0, y:60}}, {{opacity:1, y:0, duration:0.2, ease:'power3.out', immediateRender:false}}, r0 + 0.1);
    tl.to('#or-s3', {{opacity:0, duration:0.15}}, r0);
    tl.to('#or-i3', {{y:{-3 * RH_}, x:40, duration:0.4, ease:'power3.inOut'}}, r0);
    tl.to('#or-i3', {{x:0, duration:0.15}}, r0 + 0.4);
    tl.to(['#or-i0', '#or-i1', '#or-i2'], {{y:{RH_}, duration:0.4, ease:'power3.inOut'}}, r0 + 0.05);
    tl.to(['#or-s0', '#or-s1', '#or-s2'], {{y:{RH_}, duration:0.01}}, r0);
    shake(tl, '#or-r', r0 + 0.45, 7);
    // "so more would bounce": every small item after the bill gets its own fee
    [{L(c, W(13,8)):.3f}, {L(c, W(13,9)):.3f}, {L(c, W(13,10)):.3f}].forEach((t, k) => {{
      tl.fromTo('#or-s' + k, {{opacity:0, scale:1.4}}, {{opacity:1, scale:1, duration:0.16, ease:'power4.in', immediateRender:false}}, t);
      tl.to('#or-i' + k, {{color:'{RED}', duration:0.05}}, t);
    }});
    feedOut(tl, '#or-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 6 court (S14): Bank of America, $410 million, 2011
c = "court"
CW_ = 620; CX_ = CX - CW_ // 2; CY_ = 300; CH_ = 690
assert tw("HIGH-TO-LOW POSTING", "courier", RF) <= CW_ - 40
files[c] = scene(c, "", f"""
<div id="ct-stage" class="abs full">
  {paper("ct-r", CX_, CY_, CW_, CH_,
         ctext("ct-hd", 22, "SETTLEMENT", CW_, "letter-spacing:6px;")
         + dash(88, CW_)
         + ctext("ct-b", 112, "BANK OF AMERICA", CW_)
         + ctext("ct-w", 176, "HIGH-TO-LOW POSTING", CW_)
         + dash(250, CW_)
         + f'<div id="ct-v" class="abs hl tab" style="left:0; top:272px; width:{CW_}px; text-align:center; font-size:210px;">$0</div>'
         + f'<div id="ct-mil" class="abs hl" style="left:0; top:490px; width:{CW_}px; text-align:center; font-size:96px;">MILLION</div>'
         + ctext("ct-y", 606, "NOV 2011", CW_))}
  {stamp("ct-st", "SETTLED", 700, 1040, 84, INK)}
</div>
""", f"""
    feedIn(tl, '#ct-stage');
    hide(tl, ['#ct-mil', '#ct-st']);
    print(tl, '#ct-b', 0.12, 15, 0.025);
    print(tl, '#ct-w', 0.5, 19, 0.02);
    count(tl, '#ct-v', 0, 410, {L(c, W(14,3)):.3f}, {L(c, W(14,8)) - L(c, W(14,3)):.3f}, v => '$' + Math.round(v), 'power1.inOut');
    show(tl, '#ct-mil', {L(c, W(14,8)):.3f}); print(tl, '#ct-mil', {L(c, W(14,8)):.3f}, 7, 0.03);
    bump(tl, '#ct-v', {L(c, W(14,8)):.3f}, 1.1);
    print(tl, '#ct-y', {L(c, W(14,9)):.3f}, 8, 0.03);
    slam(tl, '#ct-st', {L(c, W(14,10)):.3f}, -8, '#ct-r');
    tl.fromTo('#ct-stage', {{scale:1}}, {{scale:1.04, duration:{SC[c]['exit'] - 0.3:.3f}, ease:'sine.inOut', immediateRender:false, transformOrigin:'504px 600px'}}, 0.3);
    feedOut(tl, '#ct-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 7 apr (S15): as a loan, ~17,000 % APR (CFPB)
c = "apr"
PW_ = 600; PX_ = CX - PW_ // 2; PY_ = 300; PH_ = 330
APR_FS = 200
assert tw("17,000%", "anton", APR_FS) <= 768, tw("17,000%", "anton", APR_FS)
files[c] = scene(c, "", f"""
<div id="ap-stage" class="abs full">
  {paper("ap-r", PX_, PY_, PW_, PH_,
         ctext("ap-hd", 22, "AS A LOAN", PW_, "letter-spacing:6px;")
         + dash(88, PW_)
         + row("ap-1", 110, "BORROWED", "$24", PW_)
         + row("ap-2", 172, "FOR", "3 DAYS", PW_)
         + row("ap-3", 234, "MEDIAN FEE", "$34", PW_, style=f"color:{RED};"))}
  <div id="ap-v" class="abs hl red ctr tab" style="top:680px; font-size:{APR_FS}px;">0%</div>
  <div id="ap-l" class="abs rc ctr" style="top:910px;">A YEAR (CFPB, 2014)</div>
  {pen_svg(pen("ap-ul", f"M{CX - 330} 900 Q{CX} 918 {CX + 330} 894", 10))}
</div>
""", f"""
    feedIn(tl, '#ap-stage');
    hide(tl, ['#ap-v', '#ap-l']);
    print(tl, '#ap-1', 0.15, 15, 0.015);
    print(tl, '#ap-2', 0.45, 10, 0.015);
    print(tl, '#ap-3', {L(c, W(15,2)):.3f}, 14, 0.02);
    const a0 = {max(0.3, L(c, W(15,6)) - 0.8):.3f}, a1 = {L(c, W(15,9)):.3f};
    show(tl, '#ap-v', a0);
    count(tl, '#ap-v', 0, 17000, a0, a1 - a0, v => (Math.round(v / 100) * 100).toLocaleString('en-US') + '%', 'power2.in');
    bump(tl, '#ap-v', a1, 1.12);
    shake(tl, '#ap-v', a1 + 0.1, 8);
    show(tl, '#ap-l', {L(c, W(15,4)):.3f}); print(tl, '#ap-l', {L(c, W(15,4)):.3f}, 19, 0.02);
    draw(tl, '#ap-ul', {L(c, W(15,11)):.3f}, 0.3);
    tl.fromTo('#ap-stage', {{scale:1}}, {{scale:1.04, duration:{SC[c]['exit'] - 0.3:.3f}, ease:'sine.inOut', immediateRender:false, transformOrigin:'504px 760px'}}, 0.3);
    feedOut(tl, '#ap-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 8 cap (S16): the $5 cap, cancelled by Congress in 2025
c = "cap"
KW = 620; KX = CX - KW // 2; KY = 300; KH = 500
assert stamp_w("CANCELLED 2025", 84) <= 768
files[c] = scene(c, "", f"""
<div id="cp-stage" class="abs full">
  {paper("cp-r", KX, KY, KW, KH,
         ctext("cp-hd", 22, "CFPB RULE · DEC 2024", KW)
         + dash(88, KW)
         + f'<div id="cp-t" class="abs hl" style="left:0; top:120px; width:{KW}px; text-align:center; font-size:130px;">FEE CAP</div>'
         + f'<div id="cp-v" class="abs hl tab" style="left:0; top:270px; width:{KW}px; text-align:center; font-size:180px;">$5</div>'
         + pen_svg(pen("cp-x1", f"M40 120 L{KW - 40} {KH - 50}", 14) + pen("cp-x2", f"M{KW - 40} 120 L40 {KH - 50}", 14), 0, 0, KW, KH))}
  {stamp("cp-st", "CANCELLED 2025", CX, 890, 84)}
  <div id="cp-by" class="abs rc ctr" style="top:1026px;">BY CONGRESS</div>
</div>
""", f"""
    feedIn(tl, '#cp-stage');
    hide(tl, ['#cp-by']);
    print(tl, '#cp-hd', 0.12, 20, 0.015);
    print(tl, '#cp-t', 0.3, 7, 0.03);
    bump(tl, '#cp-v', {L(c, W(16,1)):.3f}, 1.18);
    hop(tl, '#cp-r', {L(c, W(16,2)):.3f}, 18);
    show(tl, '#cp-by', {L(c, W(16,3)):.3f}); print(tl, '#cp-by', {L(c, W(16,3)):.3f}, 11, 0.025);
    draw(tl, '#cp-x1', {L(c, W(16,4)) - 0.05:.3f}, 0.18);
    draw(tl, '#cp-x2', {L(c, W(16,4)) + 0.12:.3f}, 0.18);
    slam(tl, '#cp-st', {L(c, W(16,7)) - 0.05:.3f}, -6, '#cp-r');
    tl.fromTo('#cp-stage', {{scale:1}}, {{scale:1.05, duration:0.5, ease:'power3.out', immediateRender:false, transformOrigin:'504px 700px'}}, {L(c, W(16,7)):.3f});
    feedOut(tl, '#cp-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 9 wayout (S17-S18): opt-in rule; opted out = declined, no fee
c = "wayout"
WCW = 460; wcsvg, WCH = card_svg("wo-cd", WCW, "neutral")
WCX = CX - WCW // 2; WCY = 310
GW = 600; GX = CX - GW // 2; GY = 660; GH = 300
def cbox(rid, y, label):
    return (f'<div id="{rid}" class="abs" style="left:40px; top:{y}px; width:{GW - 80}px; height:60px;">'
            f'<div class="abs" style="left:0; top:0; width:56px; height:56px; border:6px solid {INK};"></div>'
            f'<div class="abs rc" style="left:84px; top:6px;">{label}</div></div>')
QW = 640; QX = CX - QW // 2; QY = 300; QH = 340
files[c] = scene(c, "", f"""
<div id="wo-stage" class="abs full">
  <div id="wo-card" class="abs" style="left:{WCX}px; top:{WCY}px; width:{WCW}px; height:{WCH}px;">{wcsvg}</div>
  <div id="wo-dec" class="abs full">
    {paper("wo-q", QX, QY, QW, QH,
           row("wo-q1", 40, "COFFEE", "$6.00", QW)
           + dash(240, QW)
           + row("wo-q2", 270, "OVERDRAFT FEE", '<span id="wo-q2v">$0.00</span>', QW))}
    {stamp("wo-dst", "DECLINED", CX, QY + 160, 80, INK)}
  </div>
  {paper("wo-g", GX, GY, GW, GH,
         ctext("wo-gh", 22, "OVERDRAFT COVERAGE", GW)
         + dash(88, GW)
         + cbox("wo-in", 116, "OPTED IN") + cbox("wo-out", 200, "OPTED OUT")
         + pen_svg(pen("wo-tin", "M52 140 L72 166 L112 102", 10, INK)
                   + pen("wo-strk", "M30 146 L330 142", 8)
                   + pen("wo-ell", pen_ellipse(200, 146, 190, 50, -2), 7)
                   + pen("wo-tout", "M52 224 L72 250 L112 186", 10, INK), 0, 0, GW, GH))}
  {stamp("wo-law", "BY LAW", 640, 1040, 72, INK)}
</div>
""", f"""
    feedIn(tl, '#wo-stage');
    hide(tl, ['#wo-dec', '#wo-dst', '#wo-law']);
    tl.set('#wo-tin', {{attr:{{'stroke-dashoffset':0}}}}, 0);
    idle(tl, '#wo-card', {L(c, W(18,2)):.3f}, 8, 1.2);
    print(tl, '#wo-gh', 0.2, 18, 0.015);
    slam(tl, '#wo-law', {L(c, W(17,1)) - 0.05:.3f}, -6, '#wo-g');
    mouth(tl, 'wo-cd', 'neutral', 'smile', {L(c, W(17,2)):.3f});
    hop(tl, '#wo-card', {L(c, W(17,5)):.3f}, 20);
    bump(tl, '#wo-in', {L(c, W(17,14)):.3f}, 1.06);
    draw(tl, '#wo-ell', {L(c, W(17,13)):.3f}, 0.4);
    // S18: opt out -> the tick moves; the coffee is declined, no fee
    const o0 = {L(c, W(18,0)):.3f};
    tl.to('#wo-ell', {{opacity:0, duration:0.15}}, o0);
    draw(tl, '#wo-strk', o0, 0.2);
    draw(tl, '#wo-tout', o0 + 0.2, 0.25);
    hop(tl, '#wo-g', o0 + 0.45, 14);
    tl.to('#wo-card', {{y:-700, duration:0.3, ease:'power3.in'}}, {L(c, W(18,2)):.3f});
    tl.set('#wo-card', {{autoAlpha:0}}, {L(c, W(18,2)) + 0.31:.3f});
    show(tl, '#wo-dec', {L(c, W(18,3)):.3f});
    tl.fromTo('#wo-q', {{y:-400}}, {{y:0, duration:0.35, ease:'power3.out', immediateRender:false}}, {L(c, W(18,3)):.3f});
    print(tl, '#wo-q1', {L(c, W(18,3)) + 0.1:.3f}, 15, 0.015);
    print(tl, '#wo-q2', {L(c, W(18,4)) + 0.1:.3f}, 18, 0.015);
    slam(tl, '#wo-dst', {L(c, W(18,8)):.3f}, -7, '#wo-q');
    bump(tl, '#wo-q2', {L(c, W(18,9)):.3f}, 1.1);
    tl.fromTo('#wo-stage', {{scale:1}}, {{scale:1.04, duration:0.5, ease:'power3.out', immediateRender:false, transformOrigin:'504px 500px'}}, {L(c, W(18,9)):.3f});
    feedOut(tl, '#wo-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 10 close (S19-S20) + loop morph to frame 0
c = "close"
T1_FS = 132; T2_FS = 114
assert tw("HOW MANY TIMES", "anton", T2_FS) <= 768, tw("HOW MANY TIMES", "anton", T2_FS)
assert tw("HOW SHORT", "anton", T1_FS) <= 768
m0 = round(L(c, W(20, 7)) + 0.36, 3)
assert SC[c]["start"] + m0 < TOTAL - 0.1
files[c] = scene(c, f"""
#e-t0 {{ top:{TITLE_TOP}px; font-size:{TITLE_FS}px; }}
#e-t1 {{ top:320px; font-size:{T1_FS}px; }}
#e-t2 {{ top:300px; font-size:{T2_FS}px; }}
#e-cam {{ transform-origin:504px 760px; }}
""", f"""
<div id="e-cam" class="abs full">
  <div id="e-t1" class="abs hl ctr">HOW SHORT<br>YOU ARE?</div>
  {pen_svg(pen("e-strike", f"M{CX - 330} 460 Q{CX} 490 {CX + 330} 430", 12))}
  <div id="e-t2" class="abs hl ctr">HOW MANY TIMES<br>YOU <span class="red">SWIPE.</span></div>
  <div id="e-t0" class="abs hl ctr">{TITLE_HTML}</div>
  <div id="e-float" class="abs full">
    {paper("e-rc", HX, HY, HW, HH, hero_inner("e"))}
  </div>
  {stamp("e-fe", "PER SWIPE", STAMP0['cx'] - 40, STAMP0['cy'], 68)}
  {stamp("e-st0", STAMP0["text"], STAMP0["cx"], STAMP0["cy"], STAMP0["fs"])}
</div>
""", f"""
    hide(tl, ['#e-t0', '#e-t2', '#e-fe', '#e-st0']);
    tl.set('#e-st0', {{rotation:{STAMP0['rot']}}}, 0);
    feedIn(tl, '#e-float');
    tl.fromTo('#e-t1', {{opacity:0, y:-40}}, {{opacity:1, y:0, duration:0.3, ease:'power3.out', immediateRender:false}}, {L(c, W(19,0)) + 0.1:.3f});
    hop(tl, '#e-rc', {L(c, W(19,4)):.3f}, 20);
    draw(tl, '#e-strike', {L(c, W(19,8)) - 0.05:.3f}, 0.3);
    tl.fromTo('#e-float', {{rotation:0}}, {{rotation:1, duration:0.6, ease:'sine.inOut', repeat:3, yoyo:true, immediateRender:false}}, 0.45);
    // S20: "how many times you swipe" + PER SWIPE stamp
    const ia = {L(c, W(20,0)) - 0.1:.3f};
    tl.to(['#e-t1', '#e-strike'], {{opacity:0, y:-30, duration:0.15, ease:'power2.in'}}, ia - 0.08);
    tl.fromTo('#e-t2', {{opacity:0, scale:1.3}}, {{opacity:1, scale:1, duration:0.18, ease:'power4.in', immediateRender:false}}, ia + 0.05);
    slam(tl, '#e-fe', {L(c, W(20,5)) - 0.1:.3f}, {STAMP0['rot']}, '#e-rc');
    tl.fromTo('#e-cam', {{scale:1}}, {{scale:1.06, duration:0.45, ease:'power3.out', immediateRender:false}}, {L(c, W(20,5)) - 0.1:.3f});
    bump(tl, '#e-t2 .red', {L(c, W(20,7)):.3f}, 1.15);
    // loop morph: back into frame 0 (title, hero, "$35 FEE" stamp)
    const m0 = {m0:.3f};
    tl.set('#e-cam', {{scale:1}}, m0);
    tl.set(['#e-t2', '#e-fe'], {{opacity:0}}, m0);
    tl.set('#e-t0', {{opacity:1}}, m0);
    tl.set('#e-st0', {{opacity:0.94}}, m0);
""")

# ================================================================ captions (Anton 64, white on red; numbers + name on black)
MERGE = {(2, 2, 4): "$6,", (2, 11, 13): "$35", (3, 3, 5): "overdraft trap", (4, 3, 5): "$2", (5, 6, 7): "$6",
         (6, 7, 9): "$4", (7, 6, 8): "$35.", (8, 3, 4): "$4", (8, 6, 8): "$400,", (10, 2, 3): "$35.",
         (12, 0, 1): "3", (12, 4, 9): "$105.", (14, 4, 9): "$410 million", (15, 9, 12): "17,000%.",
         (16, 1, 2): "$5", (16, 7, 9): "2025.", (1, 4, 5): "$41?"}
KEY_T = set(MERGE.values())
def tokens(n):
    ws = S[n]["words"]; out = []; i = 0
    while i < len(ws):
        m = [(a, b, t) for (nn, a, b), t in MERGE.items() if nn == n and a == i]
        if m:
            a, b, t = m[0]
            out.append(dict(w=t, start=ws[a]["start"], key=t in KEY_T)); i = b
        else:
            out.append(dict(w=ws[i]["w"], start=ws[i]["start"], key=False)); i += 1
    return out
for (nn, a, b), t in MERGE.items():
    got = " ".join(w["w"] for w in S[nn]["words"][a:b])
    assert got, (nn, a, b)
    print("merge", nn, repr(got), "->", t)
CAP_FS = 64; CAP_MAXW = 600; TPAD = 13
def gwidth(seg):
    return sum(tw(w["w"], "anton", CAP_FS) + 2 * TPAD for w in seg) + 2 * 10
groups = []
for n in range(1, len(S) + 1):
    words = tokens(n); K_ = len(words)
    best = [0] + [1e9] * K_; back = [0] * (K_ + 1)
    for j in range(1, K_ + 1):
        for k in range(1, 4):
            i = j - k
            if i < 0: break
            seg = words[i:j]
            if gwidth(seg) > CAP_MAXW and k > 1: continue
            cost = {1: 6, 2: 0, 3: 0.5}[k]
            if j < K_ and seg[-1]["w"][-1] not in ",:": cost += 2.5
            for w in seg[:-1]:
                if w["w"][-1] in ",:": cost += 3
            if best[i] + cost < best[j]:
                best[j] = best[i] + cost; back[j] = i
    cuts = []; j = K_
    while j > 0: cuts.append((back[j], j)); j = back[j]
    for a, b in reversed(cuts):
        groups.append(dict(n=n, words=words[a:b], last=(b == K_)))
for g in groups:
    g["start"] = max(0.1, g["words"][0]["start"] - 0.06)
for i, g in enumerate(groups):
    nxt = groups[i + 1]["start"] if i + 1 < len(groups) else TOTAL
    g["end"] = min(S[g["n"]]["end"] + 0.3, nxt) if g["last"] else nxt
assert max(gwidth(g["words"]) for g in groups) <= 700, "caption group too wide"
cap_html = ""; cap_js = ""
for i, g in enumerate(groups):
    toks = g["words"]
    spans = []
    for k, w in enumerate(toks):
        cls = "k" if w["key"] else "w"
        if k == 0: cls += " f"
        if k == len(toks) - 1: cls += " l"
        spans.append(f'<span class="{cls}">{w["w"]}</span>')
    dur = round(g["end"] - g["start"], 3)
    cap_html += f'    <div id="cap{i}" class="clip cap" data-start="{g["start"]:.3f}" data-duration="{dur}" data-track-index="0"><div class="cin" id="cin{i}">{"".join(spans)}</div></div>\n'
    cap_js += f"    tl.fromTo('#cin{i}', {{scale:0.86, y:10}}, {{scale:1, y:0, duration:0.14, ease:'back.out(2)'}}, {g['start']:.3f});\n"
CAP_W = 720; CAPL = CX - CAP_W // 2
files["captions"] = f"""<template>
  <style>
    @font-face {{ font-family:'Anton'; src:url('assets/fonts/Anton-Regular.ttf') format('truetype'); font-weight:400; }}
    #root {{ position:absolute; inset:0; pointer-events:none; }}
    .cap {{ position:absolute; left:{CAPL}px; width:{CAP_W}px; top:1144px; height:96px; display:flex; align-items:center; justify-content:center; text-align:center; }}
    .cin {{ display:flex; font-family:'Anton', sans-serif; font-weight:400; font-size:{CAP_FS}px; line-height:1; color:{WHITE}; white-space:nowrap; transform-origin:50% 60%; }}
    .cin span {{ display:block; padding:8px {TPAD}px 10px; background:{RED}; }}
    .cin span.k {{ background:{INK}; }}
    .cin span.f {{ padding-left:{TPAD + 10}px; }}
    .cin span.l {{ padding-right:{TPAD + 10}px; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
{cap_html}  </div>
  <script>
  (function() {{
    const tl = gsap.timeline({{ paused: true }});
{cap_js}    window.__timelines["captions"] = tl;
  }})();
  </script>
</template>
"""
# ================================================================ index
TAG_TEXT = "EXAMPLE · NO-CUSHION BANK"
TAG_W = round(tw(TAG_TEXT, "courier", 48)) + 40
assert TAG_W <= 780, TAG_W
hosts = ""
for i, (cid, st, ov) in enumerate(scene_starts):
    sc = SC[cid]
    hosts += f'''      <div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{sc['start']}" data-duration="{sc['dur']}" data-track-index="{1 + i % 2}" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:{10 + i}"></div>\n'''
index = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family:'Courier Prime'; src:url('assets/fonts/CourierPrime-Bold.ttf') format('truetype'); font-weight:700; }}
      :root {{ --ground: {PAPER}; --ink: {INK}; --red: {RED}; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: var(--ground); }}
      #root {{ width: 100%; height: 100%; position: relative; }}
      #ground {{ position: absolute; inset: 0; background: var(--ground); z-index: 0; }}
      .abs {{ position: absolute; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-fps="30" data-width="1080" data-height="1920">
      <div id="ground">{GRAIN}</div>
{hosts}      <div id="extag" class="clip" data-start="0" data-duration="{S[13]['start']:.3f}" data-track-index="6" data-layout-allow-safe-zone style="position:absolute; left:{CX - TAG_W // 2}px; top:214px; width:{TAG_W}px; height:68px; z-index:90; background:{WHITE}; filter:drop-shadow(0 6px 0 rgba(0,0,0,.12)); clip-path:{zig(TAG_W, 68, 10, 24)}; font-family:'Courier Prime', monospace; font-weight:700; font-size:48px; line-height:56px; text-align:center; color:{INK}; white-space:nowrap;">{TAG_TEXT}</div>
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:100"></div>
      <audio id="voice" class="clip" src="assets/voice.wav" data-start="0" data-track-index="4" data-volume="1"></audio>
      <audio id="music" class="clip" src="assets/music.wav" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="0.12" data-fade-in="0.3" data-fade-out="2.5"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
if __name__ == "__main__":
    open(P + "/index.html", "w").write(index)
    for k, v in files.items():
        open(f"{P}/compositions/{k}.html", "w").write(v)
    print(json.dumps({k: (v["start"], v["dur"]) for k, v in SC.items()}))
    print(len(groups), "caption groups; max width", round(max(gwidth(g["words"]) for g in groups)))
