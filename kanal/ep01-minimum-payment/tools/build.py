#!/usr/bin/env python3
"""Episode 01 (The minimum payment trap) in the channel look "Kontoauszug" (statement / receipt).

Writes index.html and compositions/*.html from assets/timing.json (voice timings stay untouched).
Run:  python3 tools/build.py
Needs fontTools (caption / stamp widths are measured with assets/fonts/*.ttf).
The previous paper-look generator is archived as tools/build_paper.py (render: out/ep01-paper.mp4).

Look (kanal/bible.md section 4): ground #ECE9E2 with grain, white torn receipts, ink #151515,
red #D7261E as the only accent, Anton headlines, Courier Prime 700 receipt text (>= 48 px),
captions Anton 64 px white on a red block, numbers / the system name on a black block.
Motion: rows print like a receipt printer (stepped clip reveal), stamps slam (1.4 -> 1, 0.18 s,
2-frame shake), red pen draws on (stroke-dashoffset), paper feeds (scene pushed up, next prints in),
tills tick, punch-ins 1.0 -> 1.06.
"""
import json, math, os

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(P + "/compositions", exist_ok=True)

INK = "#151515"; PAPER = "#ECE9E2"; WHITE = "#FFFFFF"; RED = "#D7261E"
GOLD = INK; GREEN = INK          # kept for kanal/tools/thumbnail.py compatibility: no other accent than red
TOTAL = 61.9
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

def receipt_char(pre, w=560, mood="frown", glasses=True, rows=(("BALANCE", "$5,000"), ("MINIMUM", "$143")), torn=True):
    """Standalone statement character as one SVG (used by the thumbnail). Height = w * 0.86."""
    h = round(w * 0.86); k = w / 560
    pts = [(0, 0), (w, 0), (w, h - 22 * k)]
    n = 12
    for i in range(n):
        pts.append((w - (i + 0.5) * w / n, h)); pts.append((w - (i + 1) * w / n, h - 22 * k))
    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    txt = "".join(
        f'<text x="{30*k:.0f}" y="{(250 + i * 66) * k:.0f}" font-family="Courier Prime" font-weight="700" font-size="{48*k:.0f}" fill="{INK}">{a}</text>'
        f'<text x="{w - 30*k:.0f}" y="{(250 + i * 66) * k:.0f}" text-anchor="end" font-family="Courier Prime" font-weight="700" font-size="{48*k:.0f}" fill="{INK}">{b}</text>'
        for i, (a, b) in enumerate(rows))
    return (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="overflow:visible; filter:drop-shadow(0 8px 0 rgba(0,0,0,.14))">'
            f'<polygon points="{poly}" fill="{WHITE}"/>'
            f'<text x="{w/2}" y="{66*k:.0f}" text-anchor="middle" font-family="Courier Prime" font-weight="700" font-size="{48*k:.0f}" letter-spacing="{4*k:.0f}" fill="{INK}">STATEMENT</text>'
            f'<g transform="scale({k})">{face(pre, 280, 128, mood, r=12, dx=52, my=172, mw=90, sw=7, glasses=glasses)}</g>'
            f'{txt}</svg>')

def thumb_hero(w=640):
    """Thumbnail hero: an aged statement (glasses, worried brows) showing $143/MO, circled in red pen."""
    h = 700; n = 13
    pts = [(0, 0), (w, 0), (w, h - 26)]
    for i in range(n):
        pts.append((w - (i + 0.5) * w / n, h)); pts.append((w - (i + 1) * w / n, h - 26))
    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    ell = pen_ellipse(w / 2, 540, w / 2 + 20, 108, -2)
    return (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="overflow:visible; filter:drop-shadow(0 10px 0 rgba(0,0,0,.14))">'
            f'<polygon points="{poly}" fill="{WHITE}"/>'
            f'<text x="{w/2}" y="78" text-anchor="middle" font-family="Courier Prime" font-weight="700" font-size="56" letter-spacing="5" fill="{INK}">STATEMENT</text>'
            f'<path d="M40 112 H{w-40}" stroke="{INK}" stroke-width="5" stroke-dasharray="12 10"/>'
            f'{face(None, w / 2, 214, "frown", r=13, dx=62, my=286, mw=110, sw=9, glasses=True)}'
            f'<text x="{w/2}" y="410" text-anchor="middle" font-family="Courier Prime" font-weight="700" font-size="54" fill="{INK}">MINIMUM DUE</text>'
            f'<text x="{w/2}" y="590" text-anchor="middle" font-family="Anton" font-size="150" fill="{INK}">$143/MO</text>'
            f'<path d="{ell}" fill="none" stroke="{RED}" stroke-width="12" stroke-linecap="round"/>'
            f'</svg>')

def card(prefix, width, mouth="frown"):
    """Compatibility hook for kanal/tools/thumbnail.py: the hero is now a statement receipt."""
    return receipt_char(prefix, width, mouth)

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
const print = (tl, sel, t, n, cps) => { tl.set(sel, {clipPath:'inset(0% 100% 0% 0%)'}, 0); tl.fromTo(sel, {clipPath:'inset(0% 100% 0% 0%)'}, {clipPath:'inset(0% 0% 0% 0%)', duration:Math.max(0.1, n * (cps||0.028)), ease:'steps(' + n + ')', immediateRender:false}, t); };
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

# scene table: (id, start, overlap into next scene)
scene_starts = [("hook", 0.0, 0.4), ("statement", S[4]["start"], 0.4), ("split", S[7]["start"], 0.4),
                ("road", S[13]["start"], 0.4), ("tower", S[14]["start"], 0.4), ("trillion", S[15]["start"], 0.4),
                ("wayout", S[16]["start"], 0.4), ("compare", S[18]["start"], 0.4), ("timelines", S[19]["start"], 0.4),
                ("close", S[20]["start"], 0.0)]
SC = {}
for i, (cid, st, ov) in enumerate(scene_starts):
    nxt = scene_starts[i + 1][1] if i + 1 < len(scene_starts) else TOTAL
    dur = (nxt - st + ov) if i + 1 < len(scene_starts) else (TOTAL - st)
    SC[cid] = dict(start=round(st, 3), dur=round(dur, 3), exit=round(nxt - st, 3))

def L(cid, t):
    return round(t - SC[cid]["start"], 3)

def W(n, i):
    return S[n]["words"][i]["start"]

def chars(s):
    return max(1, len(s.replace(" ", "")) + s.count(" "))

files = {}

# ================================================================ shared hero (frame 0 == last frame)
TITLE_FS = 116
TITLE_TOP = 292
TITLE_HTML = 'WHY DOES YOUR<br>CARD WANT YOU<br>TO PAY <span class="red">LESS?</span>'
assert tw("CARD WANT YOU", "anton", TITLE_FS) <= 768
HW = 560; HX = CX - HW // 2; HY = 668; HH = 362           # hero statement 224..784 x 668..1030
H_MIN_Y = 256
HERO_ELL = pen_ellipse(HW / 2, H_MIN_Y + 24, 292, 46, -2)
STAMP0 = dict(text="$8,000 LOST", cx=680, cy=1052, fs=64, rot=-8)

def hero_inner(pre, ext=""):
    return (ctext(f"{pre}-hd", 18, "STATEMENT", HW, "letter-spacing:4px;")
            + face_svg(f"{pre}-f", HW, 100, "smile", r=10, dx=44, my=124, mw=78)
            + row(f"{pre}-bal", 160, "BALANCE", '<span class="hv">$5,000</span>', HW)
            + dash(236, HW)
            + row(f"{pre}-min", H_MIN_Y, "MINIMUM DUE", "$143", HW)
            + ext
            + pen_svg(pen(f"{pre}-ell", HERO_ELL, 7), 0, 0, HW, HH, sid=f"{pre}-pen"))

# ================================================================ 1 hook (S1-S3)
c = "hook"
EXT_H = 300; CNT_FS = 110
LOST_W = stamp_w("LOST", 72); LOST_CX = HW - 10          # hangs a little over the right paper edge
assert 28 + tw("$8,000+", "anton", CNT_FS) < LOST_CX - LOST_W / 2 - 10, "LOST stamp would cover the number"
assert HX + LOST_CX + LOST_W / 2 + 12 < 888
ext = (f'<div id="h-extc" class="abs" style="left:0; top:{HH - 22}px; width:{HW}px; height:{EXT_H + 4}px; overflow:hidden;">'
       f'<div id="h-exti" class="abs" style="left:0; top:0; width:{HW}px; height:{EXT_H}px;">'
       f'<div class="abs pbg" style="left:0; top:0; width:{HW}px; height:{EXT_H}px; clip-path:{zig(HW, EXT_H)};"></div>'
       f'{row("h-intl", 34, "INTEREST PAID", "", HW)}'
       f'<div id="h-cnt" class="abs hl red tab" style="left:28px; top:108px; font-size:{CNT_FS}px;">$0</div>'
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
      {stamp("h-lost", "LOST", HX + LOST_CX, HY + HH + 166, 72)}
    </div>
    {stamp("h-st0", STAMP0["text"], STAMP0["cx"], STAMP0["cy"], STAMP0["fs"])}
  </div>
</div>
""", f"""
    // frame 0: title + hero statement + "$8,000 LOST" stamp all visible; everything already moving
    tl.set('#h-st0', {{rotation:{STAMP0['rot']}}}, 0);
    tl.set('#h-ell', {{attr:{{'stroke-dashoffset':0}}}}, 0);
    tl.set('#h-exti', {{y:-{EXT_H + 4}}}, 0);
    hide(tl, ['#h-lost']);
    tl.fromTo('#h-cam', {{scale:1}}, {{scale:1.035, duration:2.2, ease:'sine.out'}}, 1/30);
    tl.fromTo('#h-float', {{rotation:0, y:0}}, {{rotation:-1.2, y:-6, duration:0.55, ease:'sine.inOut', repeat:3, yoyo:true, immediateRender:false}}, 0);
    tl.fromTo('#h-st0', {{scale:1}}, {{scale:1.06, duration:0.5, ease:'sine.inOut', repeat:3, yoyo:true, immediateRender:false}}, 0);
    hop(tl, '#h-rc', {W(1,3):.3f}, 22);
    bump(tl, '#h-title .red', {W(1,8):.3f}, 1.14);
    // S2: title feeds up, stamp lifts, statement rises, the paper keeps printing: interest paid
    tl.to('#h-title', {{y:-420, opacity:0, duration:0.3, ease:'power2.in'}}, {W(2,0) - 0.12:.3f});
    tl.to('#h-st0', {{scale:1.3, opacity:0, duration:0.22, ease:'power2.in'}}, {W(2,0) - 0.12:.3f});
    tl.to('#h-cam', {{scale:1, duration:0.4, ease:'power2.inOut'}}, {W(2,0):.3f});
    tl.fromTo('#h-move', {{y:0}}, {{y:-{HY - 330}, duration:0.5, ease:'power3.inOut', immediateRender:false}}, {W(2,0) + 0.05:.3f});
    tl.fromTo('#h-ell', {{attr:{{'stroke-dashoffset':0}}}}, {{attr:{{'stroke-dashoffset':1.1}}, duration:0.2, immediateRender:false}}, {W(2,0) + 0.05:.3f});
    tl.fromTo('#h-float', {{rotation:0, y:0}}, {{rotation:0.8, y:-8, duration:0.7, ease:'sine.inOut', repeat:5, yoyo:true, immediateRender:false}}, {W(2,0) + 0.6:.3f});
    bump(tl, '#h-bal .hv', {W(2,4):.3f}, 1.25);
    shake(tl, '#h-rc', {W(2,4) + 0.1:.3f}, 8);
    mouth(tl, 'h-f', 'smile', 'neutral', {W(2,8):.3f});
    tl.fromTo('#h-exti', {{y:-{EXT_H + 4}}}, {{y:0, duration:0.55, ease:'steps(9)', immediateRender:false}}, {W(2,9) - 0.05:.3f});
    print(tl, '#h-intl', {W(2,9) + 0.1:.3f}, 13);
    count(tl, '#h-cnt', 0, 8000, {W(2,10):.3f}, {W(2,12) - W(2,10) + 0.1:.3f}, v => usd(Math.round(v/100)*100), 'power2.out');
    tl.set('#h-cnt', {{textContent:'$8,000+'}}, {W(2,12) + 0.22:.3f});
    bump(tl, '#h-cnt', {W(2,12) + 0.22:.3f}, 1.12);
    slam(tl, '#h-lost', {W(2,14) - 0.05:.3f}, -10, '#h-rc');
    mouth(tl, 'h-f', 'neutral', 'frown', {W(2,14) + 0.2:.3f});
    // S3: punch-in, red pen circles the minimum
    tl.fromTo('#h-cam', {{scale:1}}, {{scale:1.06, duration:0.6, ease:'power3.out', immediateRender:false}}, {W(3,0):.3f});
    tl.set('#h-cam', {{transformOrigin:'504px 640px'}}, {W(3,0):.3f});
    draw(tl, '#h-ell', {W(3,3) - 0.12:.3f}, 0.35);
    shake(tl, '#h-rc', {W(3,3) + 0.25:.3f}, 6);
    feedOut(tl, '#h-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ statement sheet (S4-S6 and S16-S17)
SW_ = 660; SXL = CX - SW_ // 2; SY = 310; SH = 720
def sheet_inner(pre, variant):
    common = (ctext(f"{pre}-hd", 22, "STATEMENT", SW_, "letter-spacing:6px;")
              + dash(88, SW_, 40)
              + face_svg(f"{pre}-f", SW_, 128, "neutral", r=11, dx=46, my=150, mw=80)
              + f'<div id="{pre}-bl" class="abs rc" style="left:40px; top:206px;">BALANCE</div>'
              + f'<div id="{pre}-bv" class="abs hl tab" style="left:36px; top:262px; font-size:140px; transform-origin:0 50%;">$5,000</div>'
              + dash(432, SW_, 40)
              + row(f"{pre}-min", 456, "MINIMUM DUE", f'<span id="{pre}-mv" style="display:inline-block">$143</span>', SW_, 40))
    if variant == "check":
        extra = (f'<div id="{pre}-cb" class="abs" style="left:40px; top:538px; width:420px; height:60px;">'
                 f'<div class="abs" style="left:0; top:0; width:56px; height:56px; border:6px solid {INK};"></div>'
                 f'<div class="abs rc" style="left:84px; top:6px;">PAY MINIMUM</div></div>'
                 + pen_svg(pen(f"{pre}-tick", "M52 562 L72 588 L112 524", 10, INK), 0, 0, SW_, SH, sid=f"{pre}-tks")
                 + pen_svg(pen(f"{pre}-strike", "M30 570 L470 566", 8), 0, 0, SW_, SH)
                 + fine(626, SW_, 40, gap=24, fid=f"{pre}-fine"))
    else:
        extra = (fine(546, SW_, 40, widths=(1.0, 0.9, 0.74, 0.5), gap=26, fid=f"{pre}-fine")
                 + f'<div id="{pre}-box" class="abs" style="left:40px; top:530px; width:{SW_ - 80}px; height:150px; border:5px solid {INK};">'
                 + ctext(f"{pre}-b1", 18, "PAY $192/MO", SW_ - 90)
                 + ctext(f"{pre}-b2", 80, f'PAID IN <span id="{pre}-3y" style="display:inline-block">3 YEARS</span>', SW_ - 90)
                 + '</div>'
                 + pen_svg(pen(f"{pre}-ell", pen_ellipse(SW_ / 2, 605, 330, 104, -2), 8), 0, 0, SW_, SH))
    return common + extra

# ================================================================ 2 statement (S4-S6)
c = "statement"
files[c] = scene(c, "", f"""
<div id="st-stage" class="abs full">
  <div id="st-float" class="abs full">
    {paper("st-s", SXL, SY, SW_, SH, sheet_inner("st", "check"))}
  </div>
</div>
""", f"""
    feedIn(tl, '#st-stage');
    idle(tl, '#st-float', {SC[c]['dur']:.3f}, 8, 0.5);
    hide(tl, ['#st-f-neutral']); show(tl, '#st-f-smile', 0);
    hop(tl, '#st-s', {L(c, W(4,1)):.3f}, 26);
    print(tl, '#st-bl', {L(c, W(4,2)):.3f}, 7);
    print(tl, '#st-bv', {L(c, W(4,5)) - 0.1:.3f}, 6, 0.05);
    bump(tl, '#st-bv', {L(c, W(4,7)):.3f}, 1.08);
    print(tl, '#st-min', {L(c, W(4,10)) - 0.15:.3f}, 16, 0.022);
    tl.fromTo('#st-mv', {{scale:1}}, {{scale:0.7, duration:0.2, ease:'power2.out', immediateRender:false}}, {L(c, W(4,11)):.3f});
    tl.to('#st-mv', {{scale:1, duration:0.3, ease:'back.out(2)'}}, {L(c, W(4,12)) + 0.1:.3f});
    // S5: the box is printed, a black pen ticks it: "responsible"
    print(tl, '#st-cb', {L(c, W(5,0)) - 0.1:.3f}, 13);
    print(tl, '#st-fine', {L(c, W(5,2)):.3f}, 10, 0.03);
    draw(tl, '#st-tick', {L(c, W(5,5)):.3f}, 0.25);
    mouth(tl, 'st-f', 'smile', 'smile', {L(c, W(5,5)):.3f});
    hop(tl, '#st-s', {L(c, W(5,6)):.3f}, 18);
    // S6: red pen strikes the choice, circles the $143
    draw(tl, '#st-strike', {L(c, W(6,0)):.3f}, 0.22);
    mouth(tl, 'st-f', 'smile', 'neutral', {L(c, W(6,0)):.3f});
    shake(tl, '#st-s', {L(c, W(6,0)) + 0.2:.3f}, 8);
    bump(tl, '#st-mv', {L(c, W(6,4)) - 0.05:.3f}, 1.35);
    tl.to('#st-mv', {{color:'{RED}', duration:0.1}}, {L(c, W(6,4)) - 0.05:.3f});
    tl.fromTo('#st-s', {{scale:1}}, {{scale:1.06, duration:0.5, ease:'power3.out', immediateRender:false, transformOrigin:'50% 70%'}}, {L(c, W(6,4)):.3f});
    mouth(tl, 'st-f', 'neutral', 'shock', {L(c, W(6,6)):.3f});
    shake(tl, '#st-min', {L(c, W(6,6)):.3f}, 10);
    feedOut(tl, '#st-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 3 split (S7-S12)
c = "split"
PW = 600; PX = CX - PW // 2; PY = 300; PH = 290
months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL"]
mins = ["$143", "$142", "$140", "$139", "$138", "$136", "$135"]
bals = [5000, 4950, 4901, 4851, 4803, 4755, 4707]
DEBT_Y = 640           # debt block (part A); moves up to 300 in part B
CAL = dict(x=140, y=660, w=300, h=330)
MT = dict(x=500, y=690, w=368, h=250)
cal_pages = "".join(
    f'<div id="cp{i}" class="abs" style="left:0; top:0; width:{CAL["w"]}px; height:{CAL["h"]}px; z-index:{20 - i}; transform-origin:12% 0%;">'
    f'<div class="abs pbg" style="left:0; top:0; width:{CAL["w"]}px; height:{CAL["h"]}px; clip-path:{zig(CAL["w"], CAL["h"], 18, 40)};"></div>'
    f'<div class="abs hl" style="left:0; top:96px; width:{CAL["w"]}px; text-align:center; font-size:150px;">{m}</div></div>'
    for i, m in enumerate(months))
files[c] = scene(c, f"""
#sp-cal {{ left:{CAL['x']}px; top:{CAL['y']}px; width:{CAL['w']}px; height:{CAL['h']}px; }}
#sp-calhd {{ left:0; top:0; width:{CAL['w']}px; height:70px; background:{INK}; z-index:30; }}
.ring {{ position:absolute; top:-20px; width:22px; height:52px; border-radius:11px; background:{INK}; border:5px solid {PAPER}; z-index:31; }}
#sp-bar {{ left:{PX}px; top:{DEBT_Y + 200}px; width:{PW}px; height:56px; border:6px solid {INK}; background:{WHITE}; }}
#sp-barf {{ left:0; top:0; width:100%; height:100%; background:{INK}; transform-origin:0 50%; }}
#sp-sliver {{ left:{PX + PW - 14}px; top:{DEBT_Y + 200}px; width:14px; height:56px; background:{INK}; }}
""", f"""
<div id="sp-stage" class="abs full">
  <div id="sp-pay" class="abs full">
    {paper("sp-r", PX, PY, PW, PH,
           ctext("sp-hd", 22, "PAYMENT  $143.17", PW)
           + dash(92, PW)
           + row("sp-int", 116, "INTEREST", '<span id="sp-iv">$93.17</span>', PW, style=f"color:{RED};")
           + row("sp-pri", 190, "PRINCIPAL", "$50.00", PW)
           + pen_svg(pen("sp-ell", pen_ellipse(PW / 2, 140, 318, 50, -2), 8), 0, 0, PW, PH))}
  </div>
  <div id="sp-debt" class="abs full">
    <div id="sp-dl" class="abs rc" style="left:{PX}px; top:{DEBT_Y}px;">YOUR DEBT</div>
    <div id="sp-dv" class="abs hl tab" style="left:{PX - 4}px; top:{DEBT_Y + 56}px; font-size:120px; transform-origin:0 50%;">$5,000</div>
    <div id="sp-bar" class="abs"><div id="sp-barf" class="abs"></div></div>
    <div id="sp-sliver" class="abs"></div>
  </div>
  <div id="sp-cal" class="abs" data-layout-allow-overlap data-layout-allow-occlusion>
    {cal_pages}
    <div id="sp-calhd" class="abs"></div>
    <div class="ring" style="left:64px"></div><div class="ring" style="left:{CAL['w'] - 86}px"></div>
  </div>
  {paper("sp-mt", MT['x'], MT['y'], MT['w'], MT['h'],
         ctext("sp-mtl", 28, "MINIMUM", MT['w'])
         + f'<div id="sp-mtv" class="abs hl tab" style="left:0; top:96px; width:{MT["w"]}px; text-align:center; font-size:120px;">$143</div>')}
  {stamp("sp-trap1", "THE MINIMUM", CX, 760, 96)}
  {stamp("sp-trap2", "PAYMENT TRAP", CX, 900, 96)}
</div>
""", f"""
    feedIn(tl, '#sp-stage');
    hide(tl, ['#sp-cal', '#sp-mt', '#sp-sliver']);
    // S7: the $143 payment prints its split: $93.17 interest (red)
    print(tl, '#sp-hd', 0.12, 16, 0.02);
    print(tl, '#sp-dl', 0.3, 9);
    print(tl, '#sp-dv', 0.45, 6, 0.04);
    print(tl, '#sp-int', {L(c, W(7,0)) - 0.05:.3f}, 14, 0.03);
    count(tl, '#sp-iv', 0, 93.17, {L(c, W(7,0)) + 0.1:.3f}, 0.6, v => '$' + v.toFixed(2), 'power1.out');
    draw(tl, '#sp-ell', {L(c, W(7,3)) - 0.1:.3f}, 0.35);
    shake(tl, '#sp-r', {L(c, W(7,3)) + 0.25:.3f}, 8);
    // S8: only $50.00 reaches the debt: a sliver comes off the bar
    print(tl, '#sp-pri', {L(c, W(8,1)) - 0.1:.3f}, 15, 0.03);
    const hit = {L(c, W(8,4)):.3f};
    show(tl, '#sp-sliver', hit);
    tl.to('#sp-barf', {{scaleX:{(PW - 12 - 14) / (PW - 12):.4f}, duration:0.01}}, hit);
    tl.fromTo('#sp-sliver', {{x:0, y:0, rotation:0}}, {{x:60, y:420, rotation:70, opacity:0, duration:0.7, ease:'power2.in', immediateRender:false}}, hit);
    count(tl, '#sp-dv', 5000, 4950, hit, 0.35, usd, 'power1.out');
    bump(tl, '#sp-dv', hit + 0.35, 1.06);
    shake(tl, '#sp-bar', hit, 6);
    // S9-S11: tear-off calendar, minimum shrinks, debt barely moves
    const b0 = {L(c, W(9,0)) - 0.15:.3f};
    tl.to('#sp-pay', {{y:-900, duration:0.4, ease:'power3.in'}}, b0);
    tl.set('#sp-pay', {{autoAlpha:0}}, b0 + 0.41);
    tl.to('#sp-debt', {{y:{300 - DEBT_Y}, duration:0.45, ease:'power3.inOut'}}, b0 + 0.1);
    tl.fromTo('#sp-cal', {{opacity:1, y:900}}, {{y:0, duration:0.42, ease:'power3.out', immediateRender:false}}, b0 + 0.2);
    tl.fromTo('#sp-mt', {{opacity:1, y:900}}, {{y:0, duration:0.42, ease:'power3.out', immediateRender:false}}, b0 + 0.3);
    const bals = {bals}, mins = {json.dumps(mins)};
    const tear = (i, t, d) => {{
      tl.to('#cp' + i, {{rotation:-28, y:360, x:-60, opacity:0, duration:d, ease:'power2.in'}}, t);
      tl.set('#sp-mtv', {{textContent:mins[i + 1]}}, t + d * 0.5);
      if (d >= 0.3) bump(tl, '#sp-mt', t + d * 0.5, 1.06);
    }};
    tear(0, {L(c, W(9,1)) - 0.1:.3f}, 0.35);
    tl.fromTo('#sp-mtv', {{scale:1}}, {{scale:0.85, duration:0.3, ease:'power2.out', immediateRender:false}}, {L(c, W(9,4)):.3f});
    tl.to('#sp-mtv', {{scale:1, duration:0.2}}, {L(c, W(9,7)):.3f});
    tear(1, {L(c, W(10,0)) - 0.05:.3f}, 0.3);
    count(tl, '#sp-dv', 4950, 4901, {L(c, W(10,2)):.3f}, 0.8, usd, 'power1.inOut');
    tl.to('#sp-barf', {{scaleX:{(4901 / 5000):.4f}, duration:0.8, ease:'power1.inOut'}}, {L(c, W(10,2)):.3f});
    shake(tl, '#sp-dv', {L(c, W(10,4)):.3f}, 5);
    [2, 3, 4, 5].forEach((i, k) => tear(i, {L(c, W(11,0)) - 0.05:.3f} + k * 0.2, 0.18));
    count(tl, '#sp-dv', 4901, 4707, {L(c, W(11,0)):.3f}, 0.85, usd, 'none');
    tl.to('#sp-barf', {{scaleX:{(4707 / 5000):.4f}, duration:0.85, ease:'none'}}, {L(c, W(11,0)):.3f});
    // S12: the system gets its name: two red stamps
    const s0 = {L(c, W(12,0)) - 0.1:.3f};
    tl.to(['#sp-cal', '#sp-mt'], {{y:1000, duration:0.3, ease:'power3.in'}}, s0 - 0.12);
    tl.set(['#sp-cal', '#sp-mt'], {{autoAlpha:0}}, s0 + 0.19);
    slam(tl, '#sp-trap1', s0 + 0.08, -4, '#sp-stage');
    slam(tl, '#sp-trap2', {L(c, W(12,3)) - 0.12:.3f}, -4, '#sp-stage');
    tl.fromTo('#sp-stage', {{scale:1}}, {{scale:1.06, duration:0.6, ease:'power3.out', immediateRender:false, transformOrigin:'504px 830px'}}, s0 + 0.08);
    feedOut(tl, '#sp-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 4 road (S13): a long receipt prints 2026 -> 2045
c = "road"
yrs = {2026: 5000, 2027: 4432, 2028: 3928, 2029: 3482, 2030: 3086, 2031: 2736, 2032: 2425, 2033: 2149, 2034: 1905,
       2035: 1689, 2036: 1497, 2037: 1327, 2038: 1176, 2039: 1042, 2040: 924, 2041: 815, 2042: 684, 2043: 521, 2044: 317}
RW = 600; RX = CX - RW // 2; RY = 300; RH = 800
WIN_Y = 250; WIN_H = 500; ROWH = 64; VIS = WIN_H // ROWH        # 7 rows visible
year_rows = "".join(row(f"yr{k}", k * ROWH + 8, str(y), f"${v:,}", RW) for k, (y, v) in enumerate(yrs.items()))
year_rows += row(f"yr{len(yrs)}", len(yrs) * ROWH + 8, "2045", "PAID", RW)
NROW = len(yrs) + 1
ta = 0.35; tb = L(c, W(13, 9))
row_t = [round(ta + (tb - ta) * math.sqrt(k / (NROW - 1)), 3) for k in range(NROW)]
files[c] = scene(c, "", f"""
<div id="rd-stage" class="abs full">
  <div id="rd-float" class="abs full">
  {paper("rd-r", RX, RY, RW, RH,
         ctext("rd-hd", 20, "MINIMUM ONLY", RW, "letter-spacing:3px;")
         + face_svg("rd-f", RW, 110, "smile", glasses=True, brows=False, r=10, dx=44, my=132, mw=78)
         + ctext("rd-ex", 166, "EXAMPLE 22.36% APR", RW)
         + dash(232, RW)
         + f'<div class="abs" style="left:0; top:{WIN_Y}px; width:{RW}px; height:{WIN_H}px; overflow:hidden;"><div id="rd-rows" class="abs" style="left:0; top:0; width:{RW}px;">{year_rows}</div></div>')}
  </div>
  {stamp("rd-19", "19 YEARS", CX, 790, 120)}
</div>
""", f"""
    feedIn(tl, '#rd-stage');
    idle(tl, '#rd-float', {SC[c]['dur']:.3f}, 6, 0.4);
    hide(tl, ['#rd-f-gl']);
    const rt = {row_t};
    rt.forEach((t, k) => {{
      tl.set('#yr' + k, {{opacity:0}}, 0);
      print(tl, '#yr' + k, t, 11, Math.min(0.02, k === 0 ? 0.02 : (t - rt[k-1]) / 14));
      tl.set('#yr' + k, {{opacity:1}}, t);
      if (k >= {VIS}) tl.to('#rd-rows', {{y:-(k - {VIS - 1}) * {ROWH}, duration:Math.min(0.12, k > 0 ? (t - rt[k-1]) * 0.8 : 0.12), ease:'power1.out'}}, t);
    }});
    mouth(tl, 'rd-f', 'smile', 'neutral', {L(c, W(13,5)):.3f});
    show(tl, '#rd-f-gl', {L(c, W(13,7)):.3f});
    bump(tl, '#rd-r', {L(c, W(13,7)):.3f}, 1.04);
    slam(tl, '#rd-19', {L(c, W(13,8)) - 0.06:.3f}, -8, '#rd-r');
    mouth(tl, 'rd-f', 'neutral', 'frown', {L(c, W(13,10)):.3f});
    tl.fromTo('#rd-stage', {{scale:1}}, {{scale:1.06, duration:0.6, ease:'power3.out', immediateRender:false, transformOrigin:'504px 760px'}}, {L(c, W(13,8)):.3f});
    feedOut(tl, '#rd-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 5 tower (S14): borrowed vs paid back
c = "tower"
TW_ = 330; T1X = 140; T2X = 538; SLOT_Y = 392; TOPY = SLOT_Y + 7
H5 = 250; H13 = round(H5 * 13200 / 5000)          # 660
def tower_paper(pid, x, h, label, vid, val, red=False):
    nb = max(0, (h - 130) // 44)
    bars = "".join(f'<div class="abs fine" style="left:28px; top:{24 + k * 44}px; width:{TW_ - 56 - (k * 37) % 90}px;"></div>' for k in range(nb))
    col = f"color:{RED};" if red else ""
    return (f'<div class="abs" style="left:{x}px; top:{TOPY}px; width:{TW_}px; height:{1100 - TOPY}px; overflow:hidden;">'
            f'<div id="{pid}" class="abs shadow" style="left:0; top:0; width:{TW_}px; height:{h}px;">'
            f'<div class="abs pbg" style="left:0; top:0; width:{TW_}px; height:{h}px; clip-path:{zig(TW_, h, 18, 40)};"></div>{bars}'
            f'<div id="{vid}" class="abs hl tab" style="left:0; top:{h - 126}px; width:{TW_}px; text-align:center; font-size:96px; {col}">{val}</div>'
            f'</div></div>'
            f'<div class="slot" style="left:{x - 16}px; top:{SLOT_Y}px; width:{TW_ + 32}px;"></div>'
            f'<div class="abs rc" style="left:{x}px; top:{SLOT_Y - 84}px; width:{TW_}px; text-align:center;">{label}</div>')
assert tw("$13,200", "anton", 96) < TW_ - 20
files[c] = scene(c, "", f"""
<div id="tw-stage" class="abs full">
  {tower_paper("tw-a", T1X, H5, "BORROWED", "tw-av", "$5,000")}
  {tower_paper("tw-b", T2X, H13, "PAID BACK", "tw-bv", "$5,000", red=True)}
</div>
""", f"""
    feedIn(tl, '#tw-stage');
    tl.set('#tw-b', {{y:-{H13 - H5}}}, 0);
    tl.fromTo('#tw-a', {{y:-{H5}}}, {{y:0, duration:0.35, ease:'steps(7)', immediateRender:false}}, 0.1);
    tl.fromTo('#tw-b', {{y:-{H13}}}, {{y:-{H13 - H5}, duration:0.35, ease:'steps(7)', immediateRender:false}}, 0.2);
    const g0 = 0.6, g1 = {L(c, W(14,7)) + 0.1:.3f};
    tl.to('#tw-b', {{y:0, duration:g1 - g0, ease:'steps(24)'}}, g0);
    count(tl, '#tw-bv', 5000, 13200, g0, g1 - g0, v => usd(Math.round(v/100)*100), 'none');
    bump(tl, '#tw-bv', g1 + 0.02, 1.12);
    shake(tl, '#tw-b', g1 + 0.02, 6);
    bump(tl, '#tw-av', {L(c, W(14,9)):.3f}, 1.14);
    tl.fromTo('#tw-stage', {{scale:1}}, {{scale:1.05, duration:{SC[c]['exit'] - 0.3:.3f}, ease:'sine.inOut', immediateRender:false, transformOrigin:'504px 700px'}}, 0.4);
    feedOut(tl, '#tw-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 6 trillion (S15): stacks of statements
c = "trillion"
SHW, SHH = 176, 226
stacks_x = [124, 312, 500, 688]
NPER = 6
sheets = ""; order = []
for s_ in range(4):
    for k in range(NPER):
        i = s_ * NPER + k
        rot = ((i * 37) % 9) - 4
        y = 1080 - SHH - k * 30
        bars = "".join(f'<div class="abs fine" style="left:18px; top:{70 + b * 30}px; width:{SHW - 36 - (b * 29 + i * 13) % 60}px; height:10px;"></div>' for b in range(4))
        sheets += (f'<div id="ts{i}" class="abs shadow" style="left:{stacks_x[s_]}px; top:{y}px; width:{SHW}px; height:{SHH}px; z-index:{k};">'
                   f'<div class="abs pbg" style="left:0; top:0; width:{SHW}px; height:{SHH}px; clip-path:{zig(SHW, SHH, 14, 30)};"></div>'
                   f'<div class="abs" style="left:18px; top:22px; width:{SHW - 36}px; height:14px; background:{INK};"></div>{bars}</div>')
        order.append((k, s_, i, rot))
order.sort()
files[c] = scene(c, "", f"""
<div id="tr-stage" class="abs full">
  <div id="tr-num" class="abs hl ctr tab" style="top:296px; font-size:180px;">$0.00</div>
  <div id="tr-tri" class="abs hl ctr" style="top:486px; font-size:100px;">TRILLION</div>
  <div id="tr-lab" class="abs rc ctr" style="top:606px;">ON U.S. CREDIT CARDS</div>
  {sheets}
</div>
""", f"""
    feedIn(tl, '#tr-stage');
    const fmt = v => '$' + v.toFixed(2);
    count(tl, '#tr-num', 0, 1.29, 0.1, {L(c, W(15,8)) - 0.1:.3f}, fmt, 'power1.inOut');
    bump(tl, '#tr-num', {L(c, W(15,8)):.3f}, 1.1);
    tl.to('#tr-num', {{color:'{RED}', duration:0.1}}, {L(c, W(15,8)):.3f});
    bump(tl, '#tr-tri', {L(c, W(15,9)):.3f}, 1.1);
    print(tl, '#tr-lab', {L(c, W(15,10)) - 0.2:.3f}, 20, 0.02);
    const order = {json.dumps([[i, rot] for (_, _, i, rot) in order])};
    const a = 0.2, b = {L(c, W(15,12)) - 0.3:.3f};
    order.forEach(([i, rot], k) => {{
      const t = a + k * (b - a) / (order.length - 1);
      tl.set('#ts' + i, {{opacity:0}}, 0);
      tl.fromTo('#ts' + i, {{opacity:0, y:-90, rotation:rot * 3}}, {{opacity:1, y:0, rotation:rot, duration:0.24, ease:'power2.in', immediateRender:false}}, t);
    }});
    tl.fromTo('#tr-stage', {{scale:1}}, {{scale:1.05, duration:{SC[c]['exit'] - 0.3:.3f}, ease:'sine.inOut', immediateRender:false, transformOrigin:'504px 400px'}}, 0.4);
    feedOut(tl, '#tr-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 7 wayout (S16-S17): the 3-year box, circled in red
c = "wayout"
MAG = dict(left=CX - 140, top=SY + 470)
files[c] = scene(c, "", f"""
<div id="wo-stage" class="abs full">
  <div id="wo-float" class="abs full">
    {paper("wo-s", SXL, SY, SW_, SH, sheet_inner("wo", "box"))}
  </div>
  <svg id="wo-mag" class="abs" style="left:{MAG['left']}px; top:{MAG['top']}px; overflow:visible" width="300" height="320" viewBox="0 0 300 320">
    <path d="M176 176 L262 290" stroke="{INK}" stroke-width="30" stroke-linecap="round"/>
    <circle cx="110" cy="110" r="96" fill="rgba(255,255,255,.35)" stroke="{INK}" stroke-width="14"/>
    <path d="M52 92 A62 62 0 0 1 98 50" fill="none" stroke="{INK}" stroke-width="8" stroke-linecap="round" opacity=".35"/>
  </svg>
  {stamp("wo-law", "BY LAW", SXL + SW_ - 110, SY + 210, 72, INK)}
</div>
""", f"""
    feedIn(tl, '#wo-stage');
    idle(tl, '#wo-float', {SC[c]['dur']:.3f}, 7, 0.4);
    hide(tl, ['#wo-box', '#wo-f-neutral', '#wo-law']); show(tl, '#wo-f-frown', 0);
    tl.fromTo('#wo-mag', {{x:260, y:-640, rotation:-12}}, {{x:0, y:0, rotation:0, duration:{L(c, W(16,4)) - 0.1:.3f}, ease:'power2.inOut'}}, 0.1);
    mouth(tl, 'wo-f', 'frown', 'shock', {L(c, W(16,4)):.3f});
    tl.fromTo('#wo-mag', {{scale:1}}, {{scale:1.18, duration:0.2, ease:'power2.out', immediateRender:false}}, {L(c, W(16,4)):.3f});
    // fine print turns into the 3-year box
    tl.to('#wo-fine', {{opacity:0, duration:0.12}}, {L(c, W(16,6)) - 0.05:.3f});
    show(tl, '#wo-box', {L(c, W(16,6)):.3f});
    print(tl, '#wo-box', {L(c, W(16,6)):.3f}, 15, 0.025);
    tl.to('#wo-mag', {{x:360, y:520, opacity:0, duration:0.35, ease:'power2.in'}}, {L(c, W(16,7)):.3f});
    slam(tl, '#wo-law', {L(c, W(17,0)) - 0.05:.3f}, 8, '#wo-s');
    mouth(tl, 'wo-f', 'shock', 'smile', {L(c, W(17,2)):.3f});
    draw(tl, '#wo-ell', {L(c, W(17,5)) - 0.1:.3f}, 0.45);
    tl.fromTo('#wo-s', {{scale:1}}, {{scale:1.06, duration:0.5, ease:'power3.out', immediateRender:false, transformOrigin:'50% 80%'}}, {L(c, W(17,5)):.3f});
    bump(tl, '#wo-3y', {L(c, W(17,11)):.3f}, 1.25);
    hop(tl, '#wo-s', {L(c, W(17,12)) + 0.1:.3f}, 16);
    feedOut(tl, '#wo-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 8 compare (S18): $143 vs $192, +$49
c = "compare"
CPW = 600; CPX = CX - CPW // 2; CPY = 306; CPH = 400
KB = 2.6; B1 = round(143 * KB); B2 = round(192 * KB)
files[c] = scene(c, f"""
.cbar {{ left:30px; height:44px; background:{INK}; transform-origin:0 50%; }}
#cp-ext {{ left:{30 + B1}px; top:282px; width:{B2 - B1}px; height:44px; border:5px solid {INK}; background:{WHITE}; transform-origin:0 50%; }}
""", f"""
<div id="cp-stage" class="abs full">
  {paper("cp-r", CPX, CPY, CPW, CPH,
         ctext("cp-hd", 22, "PER MONTH", CPW, "letter-spacing:4px;")
         + dash(88, CPW)
         + row("cp-r1", 110, "MINIMUM", "$143", CPW)
         + f'<div id="cp-b1" class="abs cbar" style="top:170px; width:{B1}px;"></div>'
         + row("cp-r2", 222, "3-YEAR PLAN", "$192", CPW)
         + f'<div id="cp-b2" class="abs cbar" style="top:282px; width:{B1}px;"></div><div id="cp-ext" class="abs"></div>')}
  <div id="cp-plus" class="abs hl ctr tab" style="top:760px; font-size:180px;">+$49</div>
  <div id="cp-mo" class="abs rc ctr" style="top:960px;">MORE A MONTH</div>
  {pen_svg(pen("cp-ell", pen_ellipse(CX, 850, 190, 112, -4), 9))}
  {pen_svg(pen("cp-arr", f"M{CPX + 30 + (B1 + B2) / 2:.0f} {CPY + 340} Q{CPX + 470} {CPY + 400} {CX + 120} {752}", 7))}
</div>
""", f"""
    feedIn(tl, '#cp-stage');
    hide(tl, ['#cp-plus', '#cp-mo']);
    print(tl, '#cp-r1', 0.15, 12, 0.02);
    tl.fromTo('#cp-b1', {{scaleX:0}}, {{scaleX:1, duration:0.4, ease:'steps(10)', immediateRender:false}}, 0.3);
    print(tl, '#cp-r2', 0.45, 15, 0.02);
    tl.fromTo('#cp-b2', {{scaleX:0}}, {{scaleX:1, duration:0.4, ease:'steps(10)', immediateRender:false}}, 0.6);
    tl.set('#cp-ext', {{scaleX:0}}, 0);
    bump(tl, '#cp-r1', {L(c, W(18,2)):.3f}, 1.06);
    tl.to('#cp-ext', {{scaleX:1, duration:0.35, ease:'steps(5)'}}, {L(c, W(18,4)):.3f});
    show(tl, '#cp-plus', {L(c, W(18,5)) - 0.05:.3f});
    count(tl, '#cp-plus', 0, 49, {L(c, W(18,5)) - 0.05:.3f}, 0.4, v => '+$' + Math.round(v), 'power1.out');
    draw(tl, '#cp-arr', {L(c, W(18,5)) - 0.1:.3f}, 0.3);
    draw(tl, '#cp-ell', {L(c, W(18,6)):.3f}, 0.35);
    print(tl, '#cp-mo', {L(c, W(18,7)):.3f}, 12, 0.025);
    show(tl, '#cp-mo', {L(c, W(18,7)):.3f});
    bump(tl, '#cp-plus', {L(c, W(18,9)) - 0.1:.3f}, 1.1);
    tl.fromTo('#cp-stage', {{scale:1}}, {{scale:1.05, duration:{SC[c]['exit'] - 0.3:.3f}, ease:'sine.inOut', immediateRender:false, transformOrigin:'504px 700px'}}, 0.3);
    feedOut(tl, '#cp-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 9 timelines (S19): 3-year receipt vs 19-year receipt
c = "timelines"
TL_SLOT = 400; TLW = 300; L3X = 150; L19X = 560
H3 = 150; H19 = 700
def tl_paper(pid, x, h, n_bars):
    bars = "".join(f'<div class="abs fine" style="left:26px; top:{26 + k * 40}px; width:{TLW - 52 - (k * 41) % 80}px;"></div>' for k in range(n_bars))
    return (f'<div class="abs" style="left:{x}px; top:{TL_SLOT + 7}px; width:{TLW}px; height:{1100 - TL_SLOT}px; overflow:hidden;">'
            f'<div id="{pid}" class="abs shadow" style="left:0; top:0; width:{TLW}px; height:{h}px;">'
            f'<div class="abs pbg" style="left:0; top:0; width:{TLW}px; height:{h}px; clip-path:{zig(TLW, h, 18, 40)};"></div>{bars}</div></div>'
            f'<div class="slot" style="left:{x - 16}px; top:{TL_SLOT}px; width:{TLW + 32}px;"></div>')
files[c] = scene(c, "", f"""
<div id="tl-stage" class="abs full">
  <div id="tl-l3" class="abs hl" style="left:{L3X}px; top:296px; width:{TLW}px; text-align:center; font-size:84px;">3 YEARS</div>
  <div id="tl-l19" class="abs hl red" style="left:{L19X}px; top:296px; width:{TLW}px; text-align:center; font-size:84px;">19 YEARS</div>
  {tl_paper("tl-p3", L3X, H3, 3)}
  {tl_paper("tl-p19", L19X, H19, 16)}
  {pen_svg(pen("tl-x1", f"M{L19X + 10} {TL_SLOT + 60} L{L19X + TLW - 10} {TL_SLOT + H19 - 60}", 12) + pen("tl-x2", f"M{L19X + TLW - 10} {TL_SLOT + 60} L{L19X + 10} {TL_SLOT + H19 - 60}", 12))}
  {stamp("tl-paid", "PAID", L3X + TLW // 2, TL_SLOT + 92, 80, INK)}
  <div id="tl-save" class="abs hl tab" style="left:{L3X - 30}px; top:700px; width:{TLW + 60}px; text-align:center; font-size:110px;">≈$0</div>
  <div id="tl-less" class="abs rc" style="left:{L3X - 30}px; top:840px; width:{TLW + 60}px; text-align:center; line-height:1.15;">LESS<br>INTEREST</div>
</div>
""", f"""
    feedIn(tl, '#tl-stage');
    hide(tl, ['#tl-save', '#tl-less']);
    tl.set('#tl-p19', {{y:-{H19}}}, 0); tl.set('#tl-p3', {{y:-{H3}}}, 0);
    tl.to('#tl-p3', {{y:0, duration:0.3, ease:'steps(4)'}}, {L(c, W(19,0)) + 0.1:.3f});
    slam(tl, '#tl-paid', {L(c, W(19,1)) + 0.05:.3f}, -8, '#tl-p3');
    tl.to('#tl-p19', {{y:0, duration:{L(c, W(19,4)) - 0.5:.3f}, ease:'steps(30)'}}, 0.3);
    draw(tl, '#tl-x1', {L(c, W(19,4)):.3f}, 0.18);
    draw(tl, '#tl-x2', {L(c, W(19,4)) + 0.16:.3f}, 0.18);
    shake(tl, '#tl-p19', {L(c, W(19,4)) + 0.3:.3f}, 8);
    show(tl, '#tl-save', {L(c, W(19,6)):.3f});
    count(tl, '#tl-save', 0, 6300, {L(c, W(19,6)):.3f}, {L(c, W(19,9)) - L(c, W(19,6)) + 0.1:.3f}, v => '\\u2248' + usd(Math.round(v/100)*100), 'power2.out');
    show(tl, '#tl-less', {L(c, W(19,10)) - 0.1:.3f});
    print(tl, '#tl-less', {L(c, W(19,10)) - 0.1:.3f}, 8, 0.03);
    bump(tl, '#tl-save', {L(c, W(19,11)):.3f}, 1.1);
    tl.fromTo('#tl-stage', {{scale:1}}, {{scale:1.05, duration:{SC[c]['exit'] - 0.3:.3f}, ease:'sine.inOut', immediateRender:false, transformOrigin:'504px 700px'}}, 0.3);
    feedOut(tl, '#tl-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 10 close (S20-S21) + loop morph to frame 0
c = "close"
m0 = round(L(c, W(21, 5)) + 0.28, 3)
files[c] = scene(c, f"""
#e-t0 {{ top:{TITLE_TOP}px; font-size:{TITLE_FS}px; }}
#e-t1 {{ top:330px; font-size:130px; }}
#e-t2 {{ top:380px; font-size:150px; }}
#e-cam {{ transform-origin:504px 760px; }}
""", f"""
<div id="e-cam" class="abs full">
  <div id="e-t1" class="abs hl ctr">FINISH YOUR<br>DEBT?</div>
  {pen_svg(pen("e-strike", f"M{CX - 300} 430 Q{CX} 470 {CX + 300} 410", 12))}
  <div id="e-t2" class="abs hl ctr">MAKE IT <span class="red">LAST.</span></div>
  <div id="e-t0" class="abs hl ctr">{TITLE_HTML}</div>
  <div id="e-float" class="abs full">
    {paper("e-rc", HX, HY, HW, HH, hero_inner("e"))}
  </div>
  {stamp("e-fe", "FOREVER", STAMP0['cx'], STAMP0['cy'], 84)}
  {stamp("e-st0", STAMP0["text"], STAMP0["cx"], STAMP0["cy"], STAMP0["fs"])}
</div>
""", f"""
    hide(tl, ['#e-t0', '#e-t2', '#e-fe', '#e-st0']);
    tl.set('#e-st0', {{rotation:{STAMP0['rot']}}}, 0);
    tl.set('#e-ell', {{attr:{{'stroke-dashoffset':0}}}}, 0);
    feedIn(tl, '#e-float');
    tl.fromTo('#e-t1', {{opacity:0, y:-40}}, {{opacity:1, y:0, duration:0.3, ease:'power3.out', immediateRender:false}}, {L(c, W(20,0)) + 0.1:.3f});
    hop(tl, '#e-rc', {L(c, W(20,1)):.3f}, 20);
    mouth(tl, 'e-f', 'smile', 'neutral', {L(c, W(20,5)):.3f});
    draw(tl, '#e-strike', {L(c, W(20,5)) - 0.05:.3f}, 0.3);
    tl.fromTo('#e-float', {{rotation:0}}, {{rotation:1, duration:0.6, ease:'sine.inOut', repeat:3, yoyo:true, immediateRender:false}}, 0.45);
    // S21: "make it last" + FOREVER stamp
    const ia = {L(c, W(21,0)) - 0.1:.3f};
    tl.to(['#e-t1', '#e-strike'], {{opacity:0, y:-30, duration:0.15, ease:'power2.in'}}, ia - 0.08);
    tl.fromTo('#e-t2', {{opacity:0, scale:1.3}}, {{opacity:1, scale:1, duration:0.18, ease:'power4.in', immediateRender:false}}, ia + 0.05);
    slam(tl, '#e-fe', {L(c, W(21,3)) - 0.1:.3f}, {STAMP0['rot']}, '#e-rc');
    mouth(tl, 'e-f', 'neutral', 'smile', {L(c, W(21,3)) + 0.05:.3f});
    tl.fromTo('#e-cam', {{scale:1}}, {{scale:1.06, duration:0.45, ease:'power3.out', immediateRender:false}}, {L(c, W(21,3)) - 0.1:.3f});
    bump(tl, '#e-t2 .red', {L(c, W(21,5)):.3f}, 1.15);
    // loop morph: back into frame 0 (title, hero, "$8,000 LOST" stamp)
    const m0 = {m0:.3f};
    tl.to('#e-cam', {{scale:1, duration:0.3, ease:'power2.inOut'}}, m0);
    tl.to('#e-t2', {{opacity:0, y:-40, duration:0.14, ease:'power2.in'}}, m0);
    tl.fromTo('#e-t0', {{opacity:0, y:30}}, {{opacity:1, y:0, duration:0.18, ease:'power2.out', immediateRender:false}}, m0 + 0.12);
    tl.to('#e-fe', {{scaleX:0, duration:0.08, ease:'power2.in'}}, m0 + 0.04);
    tl.set('#e-fe', {{opacity:0}}, m0 + 0.12);
    tl.fromTo('#e-st0', {{opacity:0.94, scaleX:0}}, {{scaleX:1, duration:0.1, ease:'power2.out', immediateRender:false}}, m0 + 0.12);
""")

# ================================================================ captions (Anton 64, white on red; numbers + name on black)
MERGE = {(2, 4, 7): "$5,000,", (2, 11, 13): "$8,000", (7, 0, 2): "$93", (8, 1, 3): "$50", (13, 8, 10): "19 years",
         (14, 5, 8): "$13,000", (15, 4, 10): "$1.29 trillion", (17, 11, 13): "3 years.", (18, 5, 7): "$49",
         (19, 0, 2): "3 years", (19, 4, 5): "19,", (19, 7, 10): "$6,000", (12, 2, 5): "minimum payment trap."}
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
CAP_FS = 64; CAP_MAXW = 600; TPAD = 13
def gwidth(seg):
    return sum(tw(w["w"], "anton", CAP_FS) + 2 * TPAD for w in seg) + 2 * 10
groups = []
for n in range(1, 22):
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
{hosts}      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:100"></div>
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
