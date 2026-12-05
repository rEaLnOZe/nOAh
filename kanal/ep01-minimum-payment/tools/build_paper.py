#!/usr/bin/env python3
"""ARCHIVE – Episode 01 in the old paper look (rendered as out/ep01-paper.mp4). Superseded by build.py (receipt look).
Running this overwrites index.html and compositions/*.html with the paper look.

Run:  python3 tools/build.py      (overwrites the generated HTML files)
Needs fontTools + brotli (caption / label widths are measured with the
bundled fonts in ~/.cache/hyperframes/fonts).
"""
import glob, json, math, os

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(P + "/compositions", exist_ok=True)

INK = "#1D2130"; PAPER = "#F3EDE2"; SURF = "#E6DCCB"; GREEN = "#1E9E6A"
GOLD = "#F2B33D"; RED = "#E5533C"; BLUE = "#5A9BD8"; WHITE = "#FBF8F1"; GREY = "#A39E95"
TOTAL = 61.9
CX = 504          # horizontal centre of the safe zone
FLOOR = 1090      # horizon / floor line

timing = json.load(open(P + "/assets/timing.json"))
S = {s["n"]: s for s in timing["sentences"]}

# ---------------------------------------------------------------- text metrics
def _load_metrics():
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    out = {}
    nun = sorted(glob.glob(os.path.expanduser("~/.cache/hyperframes/fonts/nunito/*.woff2")))
    arc = sorted(glob.glob(os.path.expanduser("~/.cache/hyperframes/fonts/archivo-black/*.woff2")))
    best = None
    for f in nun:
        t = TTFont(f)
        if best is None or len(t.getBestCmap()) > len(best.getBestCmap()):
            best = t
    best = instancer.instantiateVariableFont(best, {"wght": 900})
    for key, t in (("nunito", best), ("archivo", TTFont(arc[0]))):
        cm = t.getBestCmap(); hm = t["hmtx"]; upm = t["head"].unitsPerEm
        out[key] = (cm, hm, upm)
    return out
MET = _load_metrics()

def tw(text, font, size):
    cm, hm, upm = MET[font]
    return sum(hm[cm[ord(c)]][0] if ord(c) in cm else 0.6 * upm for c in text) * size / upm

# ---------------------------------------------------------------- figures
def face(ex1, ex2, ey, r, mx, my, mw, prefix, start="neutral", sw=6):
    h = mw / 2
    mouths = {
        "neutral": f"M{mx-h} {my} L{mx+h} {my}",
        "frown": f"M{mx-h} {my+8} Q{mx} {my-14} {mx+h} {my+8}",
        "smile": f"M{mx-h} {my-6} Q{mx} {my+22} {mx+h} {my-6}",
        "shock": f"M{mx-h} {my+4} q{h/2} -14 {h} 0 q{h/2} 14 {h} 0",
    }
    out = f'<circle cx="{ex1}" cy="{ey}" r="{r}" fill="{INK}"/><circle cx="{ex2}" cy="{ey}" r="{r}" fill="{INK}"/>'
    for k, d in mouths.items():
        if prefix is None and k != start:
            continue
        op = "1" if k == start else "0"
        ida = f'id="{prefix}-{k}" ' if prefix else ""
        out += f'<path {ida}d="{d}" fill="none" stroke="{INK}" stroke-width="{sw}" stroke-linecap="round" opacity="{op}"/>'
    return out

def card(prefix, width, mouth="neutral", fill=BLUE, shadow=True):
    """Credit-card character. viewBox 436x286; outline scaled to ~6 px."""
    sw = 6 * 420 / width
    fc = face(258, 336, 118, 13, 297, 176, 62, prefix, mouth, sw) if prefix is not False else ""
    cls = 'class="sh" ' if shadow else ""
    return f'''<svg {cls}viewBox="-8 -8 436 286" width="{width}" height="{width*286/436:.0f}" style="overflow:visible">
<rect x="0" y="0" width="420" height="270" rx="34" fill="{fill}" stroke="{INK}" stroke-width="{sw:.2f}"/>
<rect x="40" y="70" width="84" height="64" rx="12" fill="{GOLD}" stroke="{INK}" stroke-width="{sw:.2f}"/>
<path d="M40 102 H124 M82 70 V134" stroke="{INK}" stroke-width="{sw*0.7:.2f}"/>
<path d="M40 214 H170" stroke="{INK}" stroke-width="{max(8, sw):.1f}" stroke-linecap="round" opacity=".35"/>
{fc}
</svg>'''
CARD_H = 286 / 436

def bank(prefix, width, mouth="neutral"):
    """Generic bank building with columns and a face. viewBox 380x400."""
    sw = 6 * 380 / width
    cols = "".join(f'<rect x="{x}" y="178" width="38" height="150" rx="6" fill="{PAPER}" stroke="{INK}" stroke-width="{sw:.2f}"/>' for x in (48, 128, 214, 294))
    return f'''<svg class="sh" viewBox="-10 -10 380 400" width="{width}" height="{width*400/380:.0f}" style="overflow:visible">
<path d="M10 128 L180 18 L350 128 Z" fill="{BLUE}" stroke="{INK}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>
<rect x="18" y="128" width="324" height="44" rx="6" fill="{SURF}" stroke="{INK}" stroke-width="{sw:.2f}"/>
{cols}
<rect x="6" y="328" width="348" height="40" rx="8" fill="{SURF}" stroke="{INK}" stroke-width="{sw:.2f}"/>
{face(150, 210, 80, 10, 180, 106, 40, prefix, mouth, sw)}
</svg>'''
BANK_H = 400 / 380

def coin_svg(size, fill=GOLD):
    sw = max(6 * 100 / size, 4)
    return (f'<svg viewBox="-4 -4 108 108" width="{size}" height="{size}" style="overflow:visible">'
            f'<circle cx="50" cy="50" r="46" fill="{fill}" stroke="{INK}" stroke-width="{sw:.2f}"/>'
            f'<circle cx="50" cy="50" r="34" fill="none" stroke="{INK}" stroke-width="3" opacity=".4"/>'
            f'<text x="50" y="71" text-anchor="middle" font-family="Archivo Black" font-size="56" fill="{INK}">$</text></svg>')

def hand_svg():
    """Pointing hand cursor; finger tip at (41, 6) of a 120x160 box."""
    return f'''<svg viewBox="0 0 120 160" width="120" height="160" style="overflow:visible">
<rect x="26" y="4" width="32" height="92" rx="16" fill="{WHITE}" stroke="{INK}" stroke-width="6"/>
<rect x="16" y="66" width="96" height="88" rx="28" fill="{WHITE}" stroke="{INK}" stroke-width="6"/>
<path d="M58 70 V96 M80 72 V96" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>
<rect x="26" y="60" width="26" height="20" fill="{WHITE}"/>
</svg>'''

def arrow_svg(w=44, h=34):
    return (f'<svg viewBox="0 0 44 34" width="{w}" height="{h}" style="display:inline-block;vertical-align:middle;overflow:visible">'
            f'<path d="M3 17 H36 M24 5 L38 17 L24 29" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg>')

COMMON_CSS = f"""
#root {{ position:absolute; inset:0; overflow:hidden; }}
.abs {{ position:absolute; }}
.hl {{ font-family:'Archivo Black', sans-serif; color:{INK}; line-height:1.04; }}
.lbl {{ font-family:'Nunito', sans-serif; font-weight:900; color:{INK}; font-size:52px; line-height:1.15; }}
.ctr {{ left:120px; width:768px; text-align:center; }}
.sh {{ filter: drop-shadow(8px 8px 0 {INK}); }}
.pill {{ display:inline-block; padding:4px 28px 8px; border:6px solid {INK}; border-radius:999px; background:{GOLD}; box-shadow:8px 8px 0 {INK}; }}
.tab {{ font-variant-numeric: tabular-nums; }}
.full {{ left:0; top:0; width:1080px; height:1920px; }}
.disc {{ position:absolute; width:180px; height:44px; border:6px solid {INK}; border-radius:22px; background:{GOLD}; box-shadow:6px 6px 0 {INK}; overflow:hidden; }}
.disc i {{ position:absolute; inset:0; }}
"""

JS_HELPERS = """
const pop = (tl, sel, t, extra) => tl.fromTo(sel, Object.assign({scale:0.4, opacity:0}, (extra||{}).from||{}), Object.assign({scale:1, opacity:1, duration:0.35, ease:'back.out(1.6)', immediateRender:false}, (extra||{}).to||{}), t);
const hide = (tl, sel) => tl.set(sel, {opacity:0}, 0);
const mouth = (tl, p, from, to, t) => { tl.set('#'+p+'-'+from, {opacity:0}, t); tl.set('#'+p+'-'+to, {opacity:1}, t); };
const usd = v => '$' + Math.round(v).toString().replace(/\\B(?=(\\d{3})+(?!\\d))/g, ',');
const $ = s => document.querySelector(s);
const count = (tl, sel, a, b, t, d, fmt, ease) => { const o = {v:a}; tl.fromTo(o, {v:a}, {v:b, duration:d, ease:ease||'power1.inOut', immediateRender:false, onUpdate:() => { $(sel).textContent = fmt(o.v); }}, t); };
const bump = (tl, sel, t, s) => { tl.fromTo(sel, {scale:1}, {scale:s||1.08, duration:0.1, ease:'power2.out', immediateRender:false}, t); tl.to(sel, {scale:1, duration:0.2, ease:'back.out(2.5)'}, t + 0.1); };
const hop = (tl, sel, t, h) => { tl.fromTo(sel, {y:0}, {y:-(h||40), duration:0.15, ease:'power2.out', immediateRender:false}, t); tl.to(sel, {y:0, duration:0.3, ease:'bounce.out'}, t + 0.15); };
const shake = (tl, sel, t, a) => { a = a||14; tl.fromTo(sel, {x:0}, {keyframes:[{x:-a,duration:0.05},{x:a*0.8,duration:0.05},{x:-a*0.4,duration:0.05},{x:0,duration:0.06}], immediateRender:false}, t); };
const float = (tl, sel, dur) => { const n = Math.max(1, Math.floor(dur / 0.8)); tl.fromTo(sel, {y:0}, {y:-10, duration:0.8, ease:'sine.inOut', repeat:n - 1, yoyo:true, immediateRender:false}, 0); };
const whipIn = (tl, sel, t) => tl.fromTo(sel, {x:1100}, {x:0, duration:0.42, ease:'power3.out'}, t);
const whipOut = (tl, sel, t) => { tl.fromTo(sel, {x:0}, {x:-1100, duration:0.3, ease:'power3.in', immediateRender:false}, t); tl.set(sel, {autoAlpha:0}, t + 0.31); };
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

files = {}

# ---------------------------------------------------------------- shared hook layout (frame 0 == last frame)
TITLE_FS = 84
HOOK_TITLE_CSS = f"top:304px; font-size:{TITLE_FS}px;"
HOOK_TITLE_HTML = 'Why does your<br>card want you<br>to pay <span class="r">less?</span>'
HOOK_CARD = dict(w=540); HOOK_CARD["left"] = CX - 270; HOOK_CARD["top"] = 1087 - round(540 * CARD_H)   # 234..774, 733..1087
SIGN = dict(w=440, h=116); SIGN["left"] = CX - 220; SIGN["top"] = 592                                      # 284..724, 592..708
ARMS = f'''<svg class="abs" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" overflow="visible">
<path d="M352 800 L338 704 M656 800 L670 704" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>
<circle cx="338" cy="702" r="15" fill="{WHITE}" stroke="{INK}" stroke-width="6"/><circle cx="670" cy="702" r="15" fill="{WHITE}" stroke="{INK}" stroke-width="6"/>
</svg>'''

def sign_html(pre, red_face=False):
    """Gold sign 'MINIMUM DUE' (+ optional red back side 'FOREVER')."""
    back = (f'<div id="{pre}-red" class="sgn" style="background:{RED}">FOREVER</div>' if red_face else "")
    return f'''<div id="{pre}" class="abs" style="left:{SIGN['left']}px; top:{SIGN['top']}px; width:{SIGN['w']}px; height:{SIGN['h']}px; transform-origin:50% 120%;">
  <div id="{pre}-flip" class="abs" style="inset:0">
    <div id="{pre}-gold" class="sgn">MINIMUM DUE</div>{back}
  </div>
</div>'''

SIGN_CSS = f""".sgn {{ position:absolute; inset:0; border:6px solid {INK}; border-radius:22px; background:{GOLD}; box-shadow:8px 8px 0 {INK};
  font-family:'Nunito', sans-serif; font-weight:900; font-size:52px; color:{INK}; display:flex; align-items:center; justify-content:center; letter-spacing:1px; }}"""

# ================================================================ 1 hook (S1-S3)
c = "hook"
CNT_TOP = 318
files[c] = scene(c, f"""
#h-title {{ {HOOK_TITLE_CSS} }}
#h-title .r {{ color:{RED}; }}
#h-cam {{ transform-origin:504px 700px; }}
#h-card {{ left:{HOOK_CARD['left']}px; top:{HOOK_CARD['top']}px; transform-origin:50% 100%; }}
#h-cnt {{ top:{CNT_TOP}px; font-size:150px; color:{RED}; -webkit-text-stroke:6px {INK}; paint-order:stroke fill; }}
#h-lab {{ top:{CNT_TOP + 172}px; }}
#h-lab .pill {{ background:{RED}; }}
#h-stamp {{ left:{390 - 175}px; top:{990 - 58}px; width:350px; height:116px; border:7px solid {RED}; border-radius:16px; background:{WHITE};
  font-size:84px; color:{RED}; display:flex; align-items:center; justify-content:center; transform:rotate(-6deg); box-shadow:6px 6px 0 {INK}; }}
{SIGN_CSS}
""", f"""
<div id="h-stage" class="abs full">
  <div id="h-cam" class="abs full">
    <div id="h-title" class="abs hl ctr">{HOOK_TITLE_HTML}</div>
    <div id="h-cntw" class="abs full"><div id="h-cnt" class="abs hl ctr tab">$0</div></div>
    <div id="h-lab" class="abs lbl ctr"><span class="pill">interest</span></div>
    {ARMS}
    <div id="h-card" class="abs">{card("h-c", HOOK_CARD['w'], "smile")}</div>
    <div id="h-stamp" class="abs hl tab">$5,000</div>
    {sign_html("h-sign")}
  </div>
</div>
""", f"""
    hide(tl, ['#h-cntw', '#h-lab', '#h-stamp']);
    // frame-0 motion: slow push + sign swing from t=0
    tl.fromTo('#h-cam', {{scale:1}}, {{scale:1.03, duration:2.2, ease:'sine.out'}}, 1/30);
    tl.fromTo('#h-sign', {{rotation:0}}, {{rotation:4, duration:0.25, ease:'sine.out'}}, 0);
    for (let i = 0; i < 2; i++) {{
      tl.to('#h-sign', {{rotation:-4, duration:0.5, ease:'sine.inOut'}}, 0.25 + i);
      tl.to('#h-sign', {{rotation:4, duration:0.5, ease:'sine.inOut'}}, 0.75 + i);
    }}
    tl.to('#h-sign', {{rotation:0, duration:0.3, ease:'sine.out'}}, 2.25);
    hop(tl, '#h-card', {W(1,3):.3f}, 26);
    bump(tl, '#h-title .r', {W(1,8):.3f}, 1.15);
    // S2: title clears, $5,000 stamps, red counter rises
    tl.to('#h-title', {{opacity:0, y:-30, scale:0.9, duration:0.22, ease:'power2.in'}}, {W(2,0) - 0.1:.3f});
    tl.to('#h-cam', {{scale:1, duration:0.4, ease:'power2.inOut'}}, {W(2,0):.3f});
    hop(tl, '#h-sign', {W(2,2):.3f}, 24);
    tl.set('#h-stamp', {{opacity:1}}, {W(2,4) - 0.1:.3f});
    tl.fromTo('#h-stamp', {{scale:1.15, rotation:-12, x:-50, y:50}}, {{scale:1, rotation:-6, x:0, y:0, duration:0.12, ease:'power4.in', immediateRender:false}}, {W(2,4) - 0.1:.3f});
    shake(tl, '#h-card', {W(2,4) + 0.08:.3f}, 10);
    tl.fromTo('#h-cntw', {{opacity:0, y:520, scale:0.3}}, {{opacity:1, y:0, scale:1, duration:0.7, ease:'power3.out', immediateRender:false}}, {W(2,9):.3f});
    count(tl, '#h-cnt', 0, 8000, {W(2,9):.3f}, {W(2,12) - W(2,9) + 0.1:.3f}, v => usd(Math.round(v/100)*100), 'power2.out');
    tl.set('#h-cnt', {{textContent:'$8,000+'}}, {W(2,12) + 0.25:.3f});
    bump(tl, '#h-cnt', {W(2,12) + 0.25:.3f}, 1.1);
    mouth(tl, 'h-c', 'smile', 'neutral', {W(2,11):.3f});
    shake(tl, '#h-cam', {W(2,11) + 0.05:.3f}, 8);
    pop(tl, '#h-lab', {W(2,14) - 0.05:.3f});
    mouth(tl, 'h-c', 'neutral', 'frown', {W(2,14) + 0.3:.3f});
    // S3: punch-in, sign swings
    tl.fromTo('#h-cam', {{scale:1}}, {{scale:1.08, duration:0.6, ease:'power3.out', immediateRender:false}}, {W(3,0):.3f});
    tl.fromTo('#h-sign', {{rotation:0}}, {{keyframes:[{{rotation:-10, duration:0.12}}, {{rotation:8, duration:0.16}}, {{rotation:-5, duration:0.14}}, {{rotation:2, duration:0.12}}, {{rotation:0, duration:0.1}}], immediateRender:false}}, {W(3,3) - 0.05:.3f});
    float(tl, '#h-stage', {SC[c]['exit'] - 0.25:.3f});
    whipOut(tl, '#h-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ statement sheet (shared by S4-6 and S16-17)
SHEET = dict(left=CX - 280, top=330, w=560, h=757)     # 224..784? -> keep text inside 760

def sheet_html(pre, variant):
    if variant == "lines":
        fine = f'''<div id="{pre}-fine" class="abs" style="left:44px; top:600px; width:472px; height:120px;">
      <div class="fl" style="top:10px; width:100%"></div><div class="fl" style="top:50px; width:86%"></div><div class="fl" style="top:90px; width:62%"></div></div>'''
    else:
        fine = f'''<div id="{pre}-fine" class="abs" style="left:44px; top:600px; width:472px; height:120px;">
      <div class="fl" style="top:10px; width:100%"></div><div class="fl" style="top:50px; width:86%"></div><div class="fl" style="top:90px; width:62%"></div></div>
    <div id="{pre}-box" class="abs lbl box"><div class="ln">Pay $192/mo {arrow_svg()}</div><div class="ln">paid off in <span id="{pre}-3y" style="display:inline-block">3 years</span></div></div>'''
    return f'''<div id="{pre}" class="abs sheet" style="left:{SHEET['left']}px; top:{SHEET['top']}px; width:{SHEET['w']}px; height:{SHEET['h']}px;">
  <div class="hdr lbl">STATEMENT</div>
  <svg class="abs" style="left:0; top:0" width="560" height="200" viewBox="0 0 560 200" overflow="visible">{face(236, 324, 124, 12, 280, 160, 56, pre + "-f", "neutral", 6)}</svg>
  <div class="abs lbl" style="left:44px; top:190px; font-size:44px;" id="{pre}-bl">Balance</div>
  <div class="abs hl tab" style="left:40px; top:240px; font-size:100px;" id="{pre}-bv">$5,000</div>
  <div class="abs" style="left:40px; top:370px; width:480px; border-top:5px dashed {INK}; opacity:.35"></div>
  <div id="{pre}-min" class="abs lbl" style="left:44px; top:388px; width:472px; font-size:44px;">Minimum due<span id="{pre}-mv" class="abs tab" style="right:0; top:0">$143</span></div>
  <div id="{pre}-btn" class="abs lbl btn">Pay minimum</div>
  {fine}
</div>'''

SHEET_CSS = f"""
.sheet {{ background:{WHITE}; border:6px solid {INK}; border-radius:26px; box-shadow:8px 8px 0 {INK}; overflow:visible; }}
.hdr {{ position:absolute; left:0; top:0; width:100%; height:84px; background:{BLUE}; border-bottom:6px solid {INK}; border-radius:20px 20px 0 0;
  font-size:40px; letter-spacing:4px; display:flex; align-items:center; justify-content:center; }}
.btn {{ left:110px; top:476px; width:340px; height:88px; border:6px solid {INK}; border-radius:999px; background:{GREEN}; box-shadow:6px 6px 0 {INK};
  font-size:44px; display:flex; align-items:center; justify-content:center; }}
.fl {{ position:absolute; left:0; height:16px; border-radius:8px; background:{SURF}; border:3px solid #CFC3AE; }}
.box {{ left:35px; top:588px; width:478px; height:150px; border:6px solid {INK}; border-radius:20px; background:{GOLD}; box-shadow:8px 8px 0 {INK};
  font-size:48px; line-height:1.12; text-align:center; padding-top:14px; }}
.ln {{ white-space:nowrap; }}
"""
SX = SHEET["left"]; SY = SHEET["top"]

# ================================================================ 2 statement (S4-S6)
c = "statement"
CHECK = dict(left=SX + 430, top=SY + 210, s=150)
coins_html = "".join(f'<div id="st-k{i}" class="abs" style="left:{SX + 70 + i*90}px; top:{SY + 606}px;">{coin_svg(96)}</div>' for i in range(5))
files[c] = scene(c, SHEET_CSS + f"""
#st-check {{ left:{CHECK['left']}px; top:{CHECK['top']}px; }}
#st-hand {{ left:{CX - 6}px; top:{SY + 520}px; }}
""", f"""
<div id="st-stage" class="abs full">
  {sheet_html("st-s", "lines")}
  {coins_html}
  <svg id="st-check" class="abs sh" width="150" height="150" viewBox="0 0 150 150" overflow="visible">
    <circle id="st-checkc" cx="75" cy="75" r="68" fill="{GREEN}" stroke="{INK}" stroke-width="6"/>
    <path d="M42 78 L66 102 L110 52" fill="none" stroke="{INK}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>
  </svg>
  <div id="st-hand" class="abs">{hand_svg()}</div>
</div>
""", f"""
    hide(tl, ['#st-s-bl', '#st-s-bv', '#st-s-min', '#st-s-btn', '#st-check', '#st-hand', {", ".join(f"'#st-k{i}'" for i in range(5))}]);
    whipIn(tl, '#st-stage', 0);
    mouth(tl, 'st-s-f', 'neutral', 'smile', 0.35);
    hop(tl, '#st-s', {L(c, W(4,1)):.3f}, 30);
    pop(tl, ['#st-s-bl', '#st-s-bv'], {L(c, W(4,2)):.3f}, {{from:{{x:-40}}, to:{{x:0}}}});
    pop(tl, '#st-s-min', {L(c, W(4,4)):.3f}, {{from:{{x:-40}}, to:{{x:0}}}});
    bump(tl, '#st-s-bv', {L(c, W(4,7)):.3f}, 1.12);
    tl.fromTo('#st-s-mv', {{scale:1}}, {{scale:0.7, duration:0.2, ease:'power2.out', immediateRender:false}}, {L(c, W(4,10)):.3f});
    tl.to('#st-s-mv', {{scale:1, duration:0.3, ease:'back.out(2)'}}, {L(c, W(4,11)):.3f});
    // S5: button, hand taps, check
    pop(tl, '#st-s-btn', {L(c, W(5,0)) - 0.1:.3f});
    tl.fromTo('#st-hand', {{opacity:0, x:330, y:300}}, {{opacity:1, x:0, y:0, duration:0.5, ease:'power3.out', immediateRender:false}}, {L(c, W(5,1)):.3f});
    tl.to('#st-hand', {{scale:0.86, duration:0.08, ease:'power2.in'}}, {L(c, W(5,3)):.3f});
    tl.to('#st-hand', {{scale:1, duration:0.18, ease:'back.out(2)'}}, {L(c, W(5,3)) + 0.08:.3f});
    tl.to('#st-s-btn', {{scale:0.92, duration:0.08}}, {L(c, W(5,3)):.3f});
    tl.to('#st-s-btn', {{scale:1, duration:0.2, ease:'back.out(2)'}}, {L(c, W(5,3)) + 0.08:.3f});
    pop(tl, '#st-check', {L(c, W(5,5)) - 0.1:.3f}, {{to:{{ease:'back.out(2.4)'}}}});
    tl.to('#st-hand', {{x:260, y:320, opacity:0, duration:0.35, ease:'power2.in'}}, {L(c, W(5,6)):.3f});
    // S6: check greys out, $143 splits into coins
    tl.to('#st-checkc', {{attr:{{fill:'{GREY}'}}, duration:0.2}}, {L(c, W(6,0)):.3f});
    tl.to('#st-s-btn', {{backgroundColor:'{SURF}', duration:0.2}}, {L(c, W(6,0)):.3f});
    mouth(tl, 'st-s-f', 'smile', 'neutral', {L(c, W(6,0)):.3f});
    shake(tl, '#st-check', {L(c, W(6,0)) + 0.05:.3f}, 10);
    bump(tl, '#st-s-mv', {L(c, W(6,4)) - 0.1:.3f}, 1.25);
    for (let i = 0; i < 5; i++) {{
      tl.fromTo('#st-k' + i, {{opacity:0, scale:0.2, x:{SX + 470} - ({SX + 70} + i*90 + 48), y:-210}},
        {{opacity:1, scale:1, x:0, y:0, duration:0.4, ease:'back.out(1.5)', immediateRender:false}}, {L(c, W(6,4)) + 0.05 + i*0.07:.3f});
    }}
    tl.to('#st-s-mv', {{opacity:0, duration:0.15}}, {L(c, W(6,4)) + 0.1:.3f});
    for (let i = 0; i < 5; i++) hop(tl, '#st-k' + i, {L(c, W(6,6)) + 0.16:.3f} + i*0.05, 26);
    mouth(tl, 'st-s-f', 'neutral', 'shock', {L(c, W(6,6)):.3f});
    float(tl, '#st-stage', {SC[c]['exit'] - 0.25:.3f});
    whipOut(tl, '#st-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 3 split (S7-S12)
c = "split"
BAR = dict(left=120, top=392, w=768, h=72)
def stack(pre, n, left, col):
    out = f'<div id="{pre}" class="abs" style="left:{left}px; top:{1087 - (36*(n-1)+44) - 6}px; width:212px; height:{36*(n-1)+56}px;">'
    for i in range(n):
        out += f'<div class="disc" style="left:0; top:{36*(n-1-i)}px; z-index:{i}"><i class="{pre}-c" style="background:{col}; opacity:0"></i></div>'
    return out + "</div>"
BANKP = dict(w=260); BANKP["left"] = 520; BANKP["top"] = 1087 - round(220 * BANK_H)
CAL = dict(left=140, top=1087 - 300, w=260, h=300)
months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL"]
cal_months = "".join(f'<div id="cm{i}" class="abs hl mon">{m}</div>' for i, m in enumerate(months))
SPC = (CX, 700)
pts = []
th_end = math.radians(-50) + 6 * math.pi
for k in range(0, 241):  # 3 turns, outer radius 210
    th = th_end * k / 240
    r = 12 + 198 * k / 240
    pts.append((SPC[0] + r * math.cos(th), SPC[1] + r * math.sin(th)))
pts.reverse()
spiral_d = f"M{BAR['left'] + BAR['w'] - 36} {BAR['top'] + BAR['h']} L{pts[0][0]:.1f} {pts[0][1]:.1f} " + " ".join(f"L{x:.1f} {y:.1f}" for x, y in pts[1:])
files[c] = scene(c, f"""
#sp-bl {{ left:{BAR['left']}px; top:{BAR['top'] - 72}px; font-size:48px; }}
#sp-bar {{ left:{BAR['left']}px; top:{BAR['top']}px; width:{BAR['w']}px; height:{BAR['h']}px; background:{RED}; border:6px solid {INK}; border-radius:18px; box-shadow:8px 8px 0 {INK}; }}
#sp-sliver {{ left:{BAR['left'] + BAR['w'] - 60}px; top:{BAR['top'] - 40}px; width:150px; height:150px; border-radius:75px; background:{GREEN}; border:6px solid {INK}; }}
#sp-debt {{ right:{1080 - 888}px; top:{BAR['top'] + BAR['h'] + 26}px; }}
#sp-debt .pill {{ background:{GREEN}; }}
#sp-sum {{ left:{120 + 190 - 130}px; top:{1087 - 340 - 120}px; width:260px; text-align:center; }}
#sp-int {{ left:{BANKP['left'] + 130 - 200}px; top:{BANKP['top'] - 96}px; width:400px; text-align:center; font-size:48px; }}
#sp-int .pill {{ background:{RED}; }}
#sp-bank {{ left:{BANKP['left']}px; top:{BANKP['top']}px; transform-origin:50% 100%; }}
#sp-cal {{ left:{CAL['left']}px; top:{CAL['top']}px; width:{CAL['w']}px; height:{CAL['h']}px; transform-origin:50% 100%; }}
#sp-calbox {{ position:absolute; inset:0; background:{WHITE}; border:6px solid {INK}; border-radius:22px; box-shadow:8px 8px 0 {INK}; overflow:hidden; }}
#sp-calhd {{ position:absolute; left:0; top:0; width:100%; height:78px; background:{RED}; border-bottom:6px solid {INK}; }}
#sp-page {{ position:absolute; left:0; top:78px; width:100%; height:210px; transform-origin:50% 0%; }}
.mon {{ left:0; top:0; width:100%; height:100%; display:flex; align-items:center; justify-content:center; font-size:96px; }}
.ring {{ position:absolute; top:-22px; width:22px; height:52px; border-radius:11px; background:{INK}; }}
#sp-tag {{ top:{620}px; }}
#sp-tagi {{ display:inline-block; transform-origin:50% 50%; }}
#sp-name {{ left:{CX - 250}px; top:{960 - 92}px; width:500px; height:184px; border:6px solid {INK}; border-radius:40px; background:{GOLD}; box-shadow:8px 8px 0 {INK};
  font-size:60px; line-height:1.1; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; }}
""", f"""
<div id="sp-stage" class="abs full">
  <div id="sp-bl" class="abs lbl">Balance</div>
  <div id="sp-sliver" class="abs"></div>
  <div id="sp-bar" class="abs"></div>
  <div id="sp-debt" class="abs lbl"><span class="pill">$50 to debt</span></div>
  <svg id="sp-spiral" class="abs" style="left:0; top:0" width="1080" height="1920" viewBox="0 0 1080 1920" overflow="visible">
    <path id="sp-sp0" d="{spiral_d}" fill="none" stroke="{INK}" stroke-width="26" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"/>
    <path id="sp-sp1" d="{spiral_d}" fill="none" stroke="{RED}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"/>
  </svg>
  <div id="sp-sum" class="abs lbl tab"><span class="pill">$143</span></div>
  {stack("sp-r", 8, 120, RED)}
  {stack("sp-g", 4, 318, GREEN)}
  <div id="sp-cal" class="abs"><div id="sp-calbox"><div id="sp-calhd"></div><div id="sp-page">{cal_months}</div></div>
    <div class="ring" style="left:60px"></div><div class="ring" style="left:178px"></div></div>
  <div id="sp-tag" class="abs lbl ctr"><span id="sp-tagi" class="pill tab">Minimum <span id="sp-t143">$143</span><span id="sp-t142" style="display:none">$142</span><span id="sp-t140" style="display:none">$140</span><span id="sp-t135" style="display:none">$135</span></span></div>
  <div id="sp-bank" class="abs">{bank("sp-b", BANKP['w'], "neutral")}</div>
  <div id="sp-int" class="abs lbl"><span class="pill">Interest $93</span></div>
  <div id="sp-name" class="abs lbl">The minimum<br>payment trap</div>
</div>
""", f"""
    hide(tl, ['#sp-sliver', '#sp-debt', '#sp-int', '#sp-cal', '#sp-tag', '#sp-name', {", ".join(f"'#cm{i}'" for i in range(1, len(months)))}]);
    whipIn(tl, '#sp-stage', 0);
    const W0 = {BAR['w']};
    // S7: red part of the stack -> bank
    tl.to('.sp-r-c', {{opacity:1, duration:0.15, stagger:0.03}}, 0.05);
    hop(tl, '#sp-r', {L(c, W(7,0)) + 0.35:.3f}, 30);
    tl.to('#sp-sum', {{opacity:0, scale:0.6, duration:0.2, ease:'power2.in'}}, {L(c, W(7,1)):.3f});
    tl.fromTo('#sp-r', {{x:0, y:0, scale:1}}, {{keyframes:[{{x:220, y:-170, scale:0.8, duration:0.24, ease:'power2.out'}}, {{x:430, y:20, scale:0.35, duration:0.24, ease:'power2.in'}}], immediateRender:false}}, {L(c, W(7,1)) + 0.05:.3f});
    tl.set('#sp-r', {{opacity:0}}, {L(c, W(7,1)) + 0.53:.3f});
    mouth(tl, 'sp-b', 'neutral', 'smile', {L(c, W(7,1)) + 0.5:.3f});
    hop(tl, '#sp-bank', {L(c, W(7,1)) + 0.5:.3f}, 34);
    pop(tl, '#sp-int', {L(c, W(7,3)) - 0.05:.3f});
    // S8: green part -> balance bar, bar shrinks a sliver
    tl.to('.sp-g-c', {{opacity:1, duration:0.15, stagger:0.03}}, {L(c, W(8,1)) - 0.05:.3f});
    const hit = {21.45 - SC[c]['start']:.3f};
    tl.fromTo('#sp-g', {{x:0, y:0, scale:1}}, {{x:{888 - 30 - 408}, y:{BAR['top'] + 36 - 1011}, scale:0.45, duration:0.38, ease:'power2.in', immediateRender:false}}, hit - 0.38);
    tl.set('#sp-g', {{opacity:0}}, hit);
    tl.to('#sp-bar', {{width:W0 - 8, duration:0.15, ease:'power2.out'}}, hit);
    shake(tl, '#sp-bar', hit, 6);
    tl.fromTo('#sp-sliver', {{opacity:1, scale:0.2}}, {{opacity:0, scale:1.3, duration:0.3, ease:'power2.out', immediateRender:false}}, hit);
    pop(tl, '#sp-debt', {21.0 - SC[c]['start']:.3f});
    mouth(tl, 'sp-b', 'smile', 'neutral', {L(c, W(8,5)):.3f});
    // S9: calendar + shrinking minimum tag
    tl.to(['#sp-debt', '#sp-int'], {{opacity:0, scale:0.7, duration:0.2, ease:'power2.in'}}, {L(c, W(9,1)) + 0.3:.3f});
    pop(tl, '#sp-cal', {L(c, W(8,5)) + 0.25:.3f}, {{from:{{y:60}}, to:{{y:0}}}});
    pop(tl, '#sp-tag', {L(c, W(8,5)) + 0.4:.3f});
    const flip = (i, t, d) => {{
      tl.to('#sp-page', {{scaleY:0.05, duration:d, ease:'power2.in'}}, t);
      tl.set('#cm' + (i-1), {{opacity:0}}, t + d);
      tl.set('#cm' + i, {{opacity:1}}, t + d);
      tl.to('#sp-page', {{scaleY:1, duration:d * 1.4, ease:'back.out(2)'}}, t + d);
      if (d >= 0.1) hop(tl, '#sp-bank', t + d, 16);
    }};
    const tagv = (a, b, t) => {{ tl.set('#sp-t' + a, {{display:'none'}}, t); tl.set('#sp-t' + b, {{display:'inline'}}, t); bump(tl, '#sp-tag', t, 1.1); }};
    flip(1, {L(c, W(9,1)) - 0.1:.3f}, 0.1);
    tagv(143, 142, {L(c, W(9,1)):.3f});
    tl.to('#sp-tagi', {{scale:0.88, duration:0.25, ease:'power2.out'}}, {L(c, W(9,4)):.3f});

    tl.to('#sp-bar', {{width:W0 - 12, duration:0.5, ease:'power1.inOut'}}, {L(c, W(9,7)):.3f});
    // S10: barely moves
    flip(2, {L(c, W(10,0)):.3f}, 0.1);
    tagv(142, 140, {L(c, W(10,0)) + 0.1:.3f});
    tl.to('#sp-bar', {{width:W0 - 15, duration:0.6, ease:'power1.inOut'}}, {L(c, W(10,3)):.3f});
    shake(tl, '#sp-bar', {L(c, W(10,4)):.3f}, 4);
    // S11: faster flips, bar almost frozen
    flip(3, {L(c, W(11,0)) - 0.05:.3f}, 0.06);
    flip(4, {L(c, W(11,0)) + 0.17:.3f}, 0.06);
    flip(5, {L(c, W(11,0)) + 0.39:.3f}, 0.06);
    flip(6, {L(c, W(11,0)) + 0.61:.3f}, 0.06);
    tagv(140, 135, {L(c, W(11,0)) + 0.67:.3f});
    tl.to('#sp-bar', {{width:W0 - 16, duration:0.6, ease:'none'}}, {L(c, W(11,0)):.3f});
    // S12: spiral from the bar, name on gold pill
    tl.to(['#sp-cal', '#sp-tag', '#sp-bank'], {{scale:0.3, opacity:0, duration:0.22, ease:'power2.in'}}, {L(c, W(12,0)) - 0.2:.3f});
    tl.to(['#sp-sp0', '#sp-sp1'], {{attr:{{'stroke-dashoffset':0}}, duration:0.9, ease:'power2.inOut'}}, {L(c, W(12,0)) - 0.05:.3f});
    pop(tl, '#sp-name', {L(c, W(12,0)) + 0.1:.3f}, {{to:{{ease:'back.out(2)'}}}});
    bump(tl, '#sp-name', {L(c, W(12,4)):.3f}, 1.08);
    tl.fromTo('#sp-spiral', {{rotation:0}}, {{rotation:0, duration:0.01}}, 0);
    float(tl, '#sp-stage', {SC[c]['exit'] - 0.25:.3f});
    whipOut(tl, '#sp-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 4 road (S13)
c = "road"
TLN = dict(left=150, top=640, w=708, h=30)
RC = dict(w=360); RC["h"] = round(360 * CARD_H); RC["top"] = 1087 - RC["h"]; RC["x0"] = 130; RC["x1"] = 340
k_ = 360 / 436
gl = (f'<svg id="rd-gl" class="abs" style="left:0; top:0" width="360" height="240" viewBox="0 0 360 240" overflow="visible">'
      f'<circle cx="{(258+8)*k_:.0f}" cy="{(118+8)*k_:.0f}" r="25" fill="none" stroke="{INK}" stroke-width="6"/>'
      f'<circle cx="{(336+8)*k_:.0f}" cy="{(118+8)*k_:.0f}" r="25" fill="none" stroke="{INK}" stroke-width="6"/>'
      f'<path d="M{(258+8)*k_+25:.0f} {(118+8)*k_:.0f} H{(336+8)*k_-25:.0f}" stroke="{INK}" stroke-width="6"/></svg>')
cane = (f'<svg id="rd-cane" class="abs" style="left:{RC['w'] - 6}px; top:{-10}px" width="80" height="220" viewBox="0 0 80 220" overflow="visible">'
        f'<path d="M14 60 Q14 20 40 20 Q64 20 64 50 V{RC["h"] + 10}" fill="none" stroke="{INK}" stroke-width="18" stroke-linecap="round"/>'
        f'<path d="M14 60 Q14 20 40 20 Q64 20 64 50 V{RC["h"] + 10}" fill="none" stroke="#9B6A3C" stroke-width="8" stroke-linecap="round"/></svg>')
files[c] = scene(c, f"""
#rd-ex {{ top:306px; font-size:44px; }}
#rd-ex .pill {{ background:{WHITE}; padding:2px 26px 6px; }}
#rd-year {{ top:392px; font-size:150px; }}
#rd-track {{ left:{TLN['left']}px; top:{TLN['top']}px; width:{TLN['w']}px; height:{TLN['h']}px; background:{SURF}; border:6px solid {INK}; border-radius:15px; overflow:hidden; }}
#rd-fill {{ position:absolute; left:0; top:0; height:100%; width:100%; background:{RED}; transform-origin:0 50%; }}
#rd-dot {{ left:{TLN['left'] - 24}px; top:{TLN['top'] - 9}px; width:48px; height:48px; border-radius:24px; background:{GOLD}; border:6px solid {INK}; box-shadow:4px 4px 0 {INK}; }}
.yl {{ top:{TLN['top'] + 46}px; font-size:52px; }}
#rd-19 {{ top:{TLN['top'] + 128}px; }}
#rd-card {{ left:{RC['x0']}px; top:{RC['top']}px; width:{RC['w']}px; height:{RC['h']}px; }}
#rd-bob {{ position:absolute; inset:0; }}
""", f"""
<div id="rd-stage" class="abs full">
  <div id="rd-ex" class="abs lbl ctr"><span class="pill">Example</span></div>
  <div id="rd-year" class="abs hl ctr tab">2026</div>
  <div id="rd-track" class="abs"><div id="rd-fill"></div></div>
  <div id="rd-dot" class="abs"></div>
  <div class="abs lbl yl" style="left:{TLN['left']}px">2026</div>
  <div class="abs lbl yl" style="right:{1080 - TLN['left'] - TLN['w']}px">2045</div>
  <div id="rd-19" class="abs lbl ctr"><span class="pill tab">19 years</span></div>
  <div id="rd-card" class="abs"><div id="rd-bob">{card("rd-c", RC["w"], "smile")}{gl}{cane}</div></div>
</div>
""", f"""
    hide(tl, ['#rd-19', '#rd-gl', '#rd-cane']);
    whipIn(tl, '#rd-stage', 0);
    const TW = {TLN['w']};
    const t0 = {L(c, W(13,6)):.3f}, t1 = {L(c, W(13,9)):.3f};
    tl.fromTo('#rd-fill', {{scaleX:0}}, {{scaleX:0.06, duration:t0, ease:'none'}}, 0);
    tl.fromTo('#rd-dot', {{x:0}}, {{x:TW*0.06, duration:t0, ease:'none'}}, 0);
    tl.to('#rd-fill', {{scaleX:1, duration:t1 - t0, ease:'power2.in'}}, t0);
    tl.to('#rd-dot', {{x:TW, duration:t1 - t0, ease:'power2.in'}}, t0);
    count(tl, '#rd-year', 2026, 2045, t0, t1 - t0, v => String(Math.round(v)), 'power2.in');
    bump(tl, '#rd-year', t1, 1.1);
    // card walks along the floor, ages
    tl.fromTo('#rd-card', {{x:0}}, {{x:{RC['x1'] - RC['x0']}, duration:{L(c, W(13,11)) + 0.3:.3f}, ease:'none'}}, 0);
    const steps = {int((L(c, W(13,11)) + 0.3) / 0.36)};
    for (let i = 0; i < steps; i++) {{
      tl.to('#rd-bob', {{y:-14, rotation:-2, duration:0.18, ease:'sine.out'}}, i*0.36);
      tl.to('#rd-bob', {{y:0, rotation:0, duration:0.18, ease:'sine.in'}}, i*0.36 + 0.18);
    }}
    mouth(tl, 'rd-c', 'smile', 'neutral', {L(c, W(13,5)):.3f});
    pop(tl, '#rd-gl', {L(c, W(13,7)):.3f});
    pop(tl, '#rd-19', {L(c, W(13,8)) - 0.05:.3f});
    pop(tl, '#rd-cane', {L(c, W(13,9)):.3f}, {{from:{{y:-40}}, to:{{y:0}}}});
    mouth(tl, 'rd-c', 'neutral', 'frown', {L(c, W(13,10)):.3f});
    whipOut(tl, '#rd-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 5 tower (S14)
c = "tower"
K = 500 / 13200
STK = dict(left=150, w=240); TWR = dict(left=520, w=240)
h5 = round(5000 * K); h13 = 500
files[c] = scene(c, f"""
#tw-ex {{ top:306px; font-size:44px; }}
#tw-ex .pill {{ background:{WHITE}; padding:2px 26px 6px; }}
#tw-stack {{ left:{STK['left']}px; top:{1087 - h5}px; width:{STK['w']}px; height:{h5}px; }}
#tw-tower {{ left:{TWR['left']}px; top:{1087 - h13}px; width:{TWR['w']}px; height:{h13}px; }}
.bills {{ position:absolute; left:0; bottom:0; width:100%; border:6px solid {INK}; border-radius:14px; box-shadow:8px 8px 0 {INK};
  background:repeating-linear-gradient(180deg, {GREEN} 0 34px, {INK} 34px 39px); }}
#tw-tf {{ height:{h5}px; background:repeating-linear-gradient(180deg, {RED} 0 34px, {INK} 34px 39px); }}
#tw-sl {{ left:{STK['left'] + STK['w']//2 - 200}px; top:{1087 - h5 - 168}px; width:400px; text-align:center; }}
#tw-tl {{ left:{TWR['left'] + TWR['w']//2 - 200}px; top:{1087 - h5 - 168}px; width:400px; text-align:center; }}
.lab1 {{ font-size:44px; }}
.val {{ font-size:64px; margin-top:6px; }}
""", f"""
<div id="tw-stage" class="abs full">
  <div id="tw-ex" class="abs lbl ctr"><span class="pill">Example</span></div>
  <div id="tw-stack" class="abs"><div class="bills" style="height:100%"></div></div>
  <div id="tw-tower" class="abs"><div id="tw-tf" class="bills"></div></div>
  <div id="tw-sl" class="abs"><div class="lbl lab1">borrowed</div><div class="hl val tab">$5,000</div></div>
  <div id="tw-tl" class="abs"><div class="lbl lab1">paid back</div><div id="tw-tv" class="hl val tab">$5,000</div></div>
</div>
""", f"""
    whipIn(tl, '#tw-stage', 0);
    const g0 = {L(c, W(14,5)) - 0.1:.3f}, g1 = {L(c, W(14,7)) + 0.1:.3f};
    hop(tl, '#tw-tower', 0.5, 20);
    tl.to('#tw-tf', {{height:{h5 + 40}, duration:g0 - 0.6, ease:'sine.inOut'}}, 0.6);
    tl.to('#tw-tl', {{y:-40, duration:g0 - 0.6, ease:'sine.inOut'}}, 0.6);
    count(tl, '#tw-tv', 5000, 5000 + 40 / {K:.6f}, 0.6, g0 - 0.6, v => usd(Math.round(v/100)*100), 'sine.inOut');
    tl.to('#tw-tf', {{height:{h13}, duration:g1 - g0, ease:'power2.out'}}, g0);
    tl.to('#tw-tl', {{y:{-(h13 - h5)}, duration:g1 - g0, ease:'power2.out'}}, g0);
    count(tl, '#tw-tv', 5000 + 40 / {K:.6f}, 13200, g0, g1 - g0, v => usd(Math.round(v/100)*100), 'power2.out');
    bump(tl, '#tw-tl', g1 + 0.05, 1.12);
    bump(tl, ['#tw-stack', '#tw-sl'], {L(c, W(14,9)):.3f}, 1.1);
    whipOut(tl, '#tw-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 6 trillion (S15)
c = "trillion"
ICW, ICH, GAP = 120, round(120 * CARD_H), 18
cols, rows = 4, 4
gw = cols * ICW + (cols - 1) * GAP; gx = CX - gw // 2; gy = 690
icon_cols = [BLUE, GOLD, GREEN, RED]
icons = ""
for r in range(rows):
    for col in range(cols):
        i = r * cols + col
        rot = ((i * 37) % 11) - 5
        icons += (f'<div id="tr-i{i}" class="abs" style="left:{gx + col*(ICW+GAP)}px; top:{gy + r*(ICH+GAP+14)}px; transform:rotate({rot}deg)">'
                  f'{card(False, ICW, fill=icon_cols[(i*3) % 4], shadow=False)}</div>')
files[c] = scene(c, f"""
#tr-num {{ top:330px; font-size:170px; }}
#tr-tri {{ top:516px; font-size:92px; }}
""", f"""
<div id="tr-stage" class="abs full">
  <div id="tr-num" class="abs hl ctr tab">$0.00</div>
  <div id="tr-tri" class="abs hl ctr">trillion</div>
  {icons}
</div>
""", f"""
    hide(tl, [{", ".join(f"'#tr-i{i}'" for i in range(cols*rows))}]);
    whipIn(tl, '#tr-stage', 0);
    const fmt = v => '$' + v.toFixed(2);
    count(tl, '#tr-num', 0, 1.29, 0.05, {39.9 - SC[c]['start'] - 0.05:.3f}, fmt, 'power1.inOut');
    bump(tl, '#tr-num', {39.9 - SC[c]['start'] + 0.02:.3f}, 1.1);
    bump(tl, '#tr-tri', {L(c, W(15,8)):.3f}, 1.12);
    const order = [0, 1, 2, 3, 5, 10, 15, 6, 12, 9, 14, 7, 4, 11, 13, 8];
    for (let k = 0; k < 4; k++) tl.fromTo('#tr-i' + k, {{opacity:0, scale:0.2, y:-60}}, {{opacity:1, scale:1, y:0, duration:0.3, ease:'back.out(2)', immediateRender:false}}, 0.1 + k * 0.06);
    const a = {L(c, W(15,3)):.3f}, b = {L(c, W(15,12)) - 0.35:.3f};
    order.slice(4).forEach((n, k) => tl.fromTo('#tr-i' + n, {{opacity:0, scale:0.2, y:-60}}, {{opacity:1, scale:1, y:0, duration:0.3, ease:'back.out(2)', immediateRender:false}}, a + k * (b - a) / 11));
    tl.fromTo('#tr-stage', {{y:0}}, {{y:0, duration:0.01}}, 0);
    for (let i = 0; i < 16; i++) hop(tl, '#tr-i' + i, {L(c, W(15,12)):.3f} + (i % 4) * 0.04 + Math.floor(i / 4) * 0.03, 18);
    whipOut(tl, '#tr-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 7 wayout (S16-S17)
c = "wayout"
MAG = dict(left=CX - 110, top=SY + 600 + 60 - 110)     # lens centre over the fine print
files[c] = scene(c, SHEET_CSS + f"""
#wo-mag {{ left:{MAG['left']}px; top:{MAG['top']}px; }}
""", f"""
<div id="wo-stage" class="abs full">
  {sheet_html("wo-s", "box")}
  <svg id="wo-mag" class="abs sh" width="300" height="320" viewBox="0 0 300 320" overflow="visible">
    <path d="M176 176 L262 290" stroke="{INK}" stroke-width="34" stroke-linecap="round"/>
    <path d="M176 176 L262 290" stroke="{GOLD}" stroke-width="16" stroke-linecap="round"/>
    <circle cx="110" cy="110" r="96" fill="none" stroke="{INK}" stroke-width="14"/>
    <path d="M52 92 A62 62 0 0 1 98 50" fill="none" stroke="{INK}" stroke-width="8" stroke-linecap="round" opacity=".35"/>
  </svg>
</div>
""", f"""
    hide(tl, ['#wo-s-box']);
    whipIn(tl, '#wo-stage', 0);
    // magnifier glides down to the fine print
    tl.fromTo('#wo-mag', {{x:180, y:-560}}, {{x:0, y:0, duration:{L(c, W(16,4)) - 0.2:.3f}, ease:'power2.inOut'}}, 0.1);
    mouth(tl, 'wo-s-f', 'neutral', 'shock', {L(c, W(16,4)):.3f});
    tl.fromTo('#wo-mag', {{scale:1}}, {{scale:1.15, duration:0.2, ease:'power2.out', immediateRender:false}}, {L(c, W(16,4)):.3f});
    // fine print becomes the way-out box
    tl.set('#wo-s-fine', {{opacity:0}}, {L(c, W(16,6)):.3f});
    pop(tl, '#wo-s-box', {L(c, W(16,6)):.3f}, {{from:{{scale:0.5}}, to:{{ease:'back.out(2)'}}}});
    tl.to('#wo-mag', {{x:330, y:420, opacity:0, duration:0.35, ease:'power2.in'}}, {L(c, W(16,6)) + 0.1:.3f});
    mouth(tl, 'wo-s-f', 'shock', 'smile', {L(c, W(17,1)):.3f});
    tl.to('#wo-s-box', {{scale:1.12, duration:0.35, ease:'back.out(2)'}}, {L(c, W(17,1)):.3f});
    tl.to(['#wo-s-btn', '#wo-s-min', '#wo-s-bv', '#wo-s-bl'], {{opacity:0.0, duration:0.01}}, 0);
    tl.set(['#wo-s-btn', '#wo-s-min', '#wo-s-bv', '#wo-s-bl'], {{opacity:1}}, 0.02);
    tl.to('#wo-s-btn', {{backgroundColor:'{SURF}', duration:0.25}}, {L(c, W(17,5)):.3f});
    bump(tl, '#wo-s-box', {L(c, W(17,5)):.3f}, 1.2);
    tl.set('#wo-s-box', {{scale:1.12}}, {L(c, W(17,5)) + 0.31:.3f});
    bump(tl, '#wo-s-3y', {L(c, W(17,11)):.3f}, 1.25);
    hop(tl, '#wo-s', {L(c, W(17,12)) + 0.1:.3f}, 20);
    float(tl, '#wo-stage', {SC[c]['exit'] - 0.25:.3f});
    whipOut(tl, '#wo-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 8 compare (S18)
c = "compare"
KB = 2.6
B1 = round(143 * KB); B2 = round(192 * KB)
R1 = 390; R2 = 672; BH = 136
files[c] = scene(c, f"""
.cl {{ left:120px; font-size:52px; }}
.bar {{ left:120px; height:{BH}px; border:6px solid {INK}; border-radius:20px; box-shadow:8px 8px 0 {INK}; overflow:hidden; }}
#cp-b1 {{ top:{R1}px; width:{B1}px; background:{RED}; }}
#cp-b2 {{ top:{R2}px; width:{B2}px; background:{GREEN}; }}
#cp-gap {{ position:absolute; left:{B1 - 6}px; top:0; width:{B2 - B1}px; height:100%; background:{GOLD}; border-left:6px dashed {INK}; }}
.cv {{ font-size:80px; }}
#cp-v1 {{ left:{120 + B1 + 26}px; top:{R1 + 18}px; }}
#cp-v2 {{ left:{120 + B2 + 26}px; top:{R2 + 18}px; }}
#cp-guide {{ left:{120 + B1 - 3}px; top:{R1 + BH}px; height:{R2 - R1 - BH}px; border-left:6px dashed {INK}; opacity:.5; }}
#cp-plus {{ left:{120 + (B1 + B2)//2 - 150}px; top:{R2 + BH + 34}px; width:300px; text-align:center; font-size:64px; }}
#cp-plus .pill {{ font-family:'Archivo Black', sans-serif; }}
""", f"""
<div id="cp-stage" class="abs full">
  <div class="abs lbl cl" style="top:{R1 - 76}px">minimum</div>
  <div id="cp-b1" class="abs bar"></div>
  <div id="cp-v1" class="abs hl cv tab">$143</div>
  <div class="abs lbl cl" style="top:{R2 - 76}px">3 years</div>
  <div id="cp-b2" class="abs bar"><div id="cp-gap"></div></div>
  <div id="cp-v2" class="abs hl cv tab">$192</div>
  <div id="cp-guide" class="abs"></div>
  <div id="cp-plus" class="abs lbl tab"><span class="pill">+$49</span></div>
</div>
""", f"""
    hide(tl, ['#cp-plus', '#cp-gap', '#cp-guide']);
    whipIn(tl, '#cp-stage', 0);
    tl.fromTo('#cp-b1', {{width:0}}, {{width:{B1}, duration:0.5, ease:'power3.out', immediateRender:false}}, 0.15);
    tl.fromTo('#cp-v1', {{x:{-B1}}}, {{x:0, duration:0.5, ease:'power3.out', immediateRender:false}}, 0.15);
    tl.fromTo('#cp-b2', {{width:0}}, {{width:{B2}, duration:0.6, ease:'power3.out', immediateRender:false}}, 0.3);
    tl.fromTo('#cp-v2', {{x:{-B2}}}, {{x:0, duration:0.6, ease:'power3.out', immediateRender:false}}, 0.3);
    bump(tl, '#cp-v1', {L(c, W(18,2)):.3f}, 1.12);
    pop(tl, '#cp-guide', {L(c, W(18,5)) - 0.3:.3f}, {{from:{{scaleY:0, scale:1}}, to:{{scaleY:1}}}});
    pop(tl, '#cp-gap', {L(c, W(18,5)) - 0.15:.3f}, {{from:{{scale:1, scaleX:0}}, to:{{scaleX:1}}}});
    pop(tl, '#cp-plus', {L(c, W(18,5)) - 0.05:.3f}, {{to:{{ease:'back.out(2.2)'}}}});
    bump(tl, '#cp-v2', {L(c, W(18,7)):.3f}, 1.12);
    bump(tl, '#cp-plus', {L(c, W(18,9)):.3f}, 1.15);
    float(tl, '#cp-stage', {SC[c]['exit'] - 0.25:.3f});
    whipOut(tl, '#cp-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 9 timelines (S19)
c = "timelines"
GL = 120; RL = 760
APPROX = (f'<svg viewBox="0 0 56 50" width="56" height="50" style="display:inline-block; vertical-align:middle; margin-right:14px; overflow:visible">'
          f'<path d="M4 18 Q16 6 28 18 T52 18 M4 38 Q16 26 28 38 T52 38" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/></svg>')
files[c] = scene(c, f"""
.tll {{ left:120px; width:760px; font-size:52px; }}
.tbar {{ left:120px; height:70px; border:6px solid {INK}; border-radius:18px; box-shadow:8px 8px 0 {INK}; transform-origin:0 50%; }}
#tl-red {{ top:480px; width:{RL}px; background:{RED}; }}
#tl-grn {{ top:640px; width:{GL}px; background:{GREEN}; }}
#tl-3y {{ left:{120 + GL + 26}px; top:640px; font-size:52px; white-space:nowrap; }}
#tl-strike {{ left:104px; top:{480 + 29}px; width:{RL + 32}px; height:12px; background:{INK}; border-radius:6px; transform-origin:0 50%; }}
#tl-save {{ top:{900 - 60}px; font-size:110px; white-space:nowrap; }}
#tl-int {{ top:{900 + 64}px; font-size:56px; }}
""", f"""
<div id="tl-stage" class="abs full">
  <div class="abs lbl tll" style="top:404px">Minimum only<span class="abs" style="right:0; top:0">19 years</span></div>
  <div id="tl-red" class="abs tbar"></div>
  <div id="tl-strike" class="abs"></div>
  <div id="tl-grn" class="abs tbar"></div>
  <div id="tl-3y" class="abs lbl">3 years <span style="font-size:44px">(pay $192/mo)</span></div>
  <div id="tl-save" class="abs hl ctr tab">{APPROX}<span id="tl-num">\u2212$6,300</span></div>
  <div id="tl-int" class="abs lbl ctr">interest</div>
</div>
""", f"""
    hide(tl, ['#tl-save', '#tl-int', '#tl-strike', '#tl-3y']);
    whipIn(tl, '#tl-stage', 0);
    tl.fromTo('#tl-red', {{scaleX:0}}, {{scaleX:1, duration:0.55, ease:'power2.out', immediateRender:false}}, 0.12);
    tl.fromTo('#tl-grn', {{scaleX:0}}, {{scaleX:1, duration:0.3, ease:'power2.out', immediateRender:false}}, {L(c, W(19,1)) - 0.2:.3f});
    pop(tl, '#tl-3y', {L(c, W(19,1)) - 0.1:.3f}, {{from:{{x:-30}}, to:{{x:0}}}});
    bump(tl, '#tl-grn', {L(c, W(19,2)):.3f}, 1.08);
    // the long red one gets crossed out ("instead of nineteen")
    shake(tl, '#tl-red', {L(c, W(19,4)) - 0.1:.3f}, 12);
    tl.fromTo('#tl-strike', {{opacity:1, scaleX:0}}, {{scaleX:1, duration:0.3, ease:'power2.out', immediateRender:false}}, {L(c, W(19,4)) + 0.1:.3f});
    pop(tl, '#tl-save', {L(c, W(19,6)):.3f}, {{to:{{ease:'back.out(2)'}}}});
    count(tl, '#tl-num', 0, 6300, {L(c, W(19,6)):.3f}, {L(c, W(19,9)) - L(c, W(19,6)) + 0.1:.3f}, v => '\\u2212' + usd(Math.round(v/100)*100), 'power2.out');
    pop(tl, '#tl-int', {L(c, W(19,10)) - 0.05:.3f});
    bump(tl, '#tl-save', {L(c, W(19,11)):.3f}, 1.08);
    float(tl, '#tl-stage', {SC[c]['exit'] - 0.25:.3f});
    whipOut(tl, '#tl-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 10 close (S20-S21) + loop morph to frame 0
c = "close"
m0 = round(L(c, W(21, 5)) + 0.3, 3)
files[c] = scene(c, f"""
#e-t0 {{ {HOOK_TITLE_CSS} }}
#e-t0 .r {{ color:{RED}; }}
#e-t1 {{ top:320px; font-size:100px; }}
#e-t2 {{ top:330px; font-size:104px; }}
#e-t2 .r {{ color:{RED}; }}
#e-strike {{ left:{CX - 170}px; top:{320 + 104 + 52}px; width:340px; height:14px; background:{RED}; border:4px solid {INK}; border-radius:7px; transform-origin:0 50%; }}
#e-cam {{ transform-origin:504px 700px; }}
#e-card {{ left:{HOOK_CARD['left']}px; top:{HOOK_CARD['top']}px; transform-origin:50% 100%; }}
#e-sign-red {{ opacity:0; color:{INK}; }}
{SIGN_CSS}
""", f"""
<div id="e-cam" class="abs full">
  <div id="e-t1" class="abs hl ctr">Finish your<br>debt?</div>
  <div id="e-strike" class="abs"></div>
  <div id="e-t2" class="abs hl ctr">Make it <span class="r">last.</span></div>
  <div id="e-t0" class="abs hl ctr">{HOOK_TITLE_HTML}</div>
  <div id="e-arms" class="abs full">{ARMS}</div>
  <div id="e-card" class="abs">{card("e-c", HOOK_CARD['w'], "smile")}</div>
  {sign_html("e-sign", red_face=True)}
</div>
""", f"""
    hide(tl, ['#e-t0', '#e-t2', '#e-strike', '#e-t1']);
    // card + sign return (scale-in at the frame-0 position)
    tl.fromTo(['#e-card', '#e-arms'], {{scale:0.2, opacity:0, transformOrigin:'504px 1087px'}}, {{scale:1, opacity:1, duration:0.4, ease:'back.out(1.6)', immediateRender:false}}, 0.02);
    tl.fromTo('#e-sign', {{opacity:0, y:-120}}, {{opacity:1, y:0, duration:0.35, ease:'back.out(1.8)', immediateRender:false}}, 0.22);
    tl.fromTo('#e-sign', {{rotation:0}}, {{keyframes:[{{rotation:-6, duration:0.2}}, {{rotation:4, duration:0.25}}, {{rotation:0, duration:0.2}}], immediateRender:false}}, 0.57);
    pop(tl, '#e-t1', {L(c, W(20,0)) + 0.15:.3f});
    bump(tl, '#e-sign', {L(c, W(20,1)):.3f}, 1.08);
    hop(tl, '#e-card', {L(c, W(20,5)):.3f}, 24);
    tl.fromTo('#e-strike', {{opacity:1, scaleX:0}}, {{scaleX:1, duration:0.25, ease:'power2.out', immediateRender:false}}, {L(c, W(20,7)) - 0.05:.3f});
    mouth(tl, 'e-c', 'smile', 'neutral', {L(c, W(20,7)):.3f});
    // S21: title swap, sign flips to red FOREVER
    const ia = {L(c, W(21,0)) - 0.08:.3f};
    tl.to(['#e-t1', '#e-strike'], {{opacity:0, scale:0.85, duration:0.15, ease:'power2.in'}}, ia - 0.1);
    pop(tl, '#e-t2', ia + 0.05);
    const f = {L(c, W(21,3)) - 0.05:.3f};
    tl.to('#e-sign-flip', {{scaleX:0, duration:0.12, ease:'power2.in'}}, f);
    tl.set('#e-sign-gold', {{opacity:0}}, f + 0.12);
    tl.set('#e-sign-red', {{opacity:1}}, f + 0.12);
    tl.to('#e-sign-flip', {{scaleX:1, duration:0.16, ease:'back.out(2)'}}, f + 0.12);
    mouth(tl, 'e-c', 'neutral', 'smile', f + 0.12);
    tl.fromTo('#e-cam', {{scale:1}}, {{scale:1.06, duration:0.4, ease:'power3.out', immediateRender:false}}, f + 0.1);
    bump(tl, '#e-t2 .r', {L(c, W(21,5)):.3f}, 1.15);
    // loop morph back into frame 0
    const m0 = {m0:.3f};
    tl.to('#e-cam', {{scale:1, duration:0.35, ease:'power2.inOut'}}, m0);
    tl.to('#e-t2', {{opacity:0, filter:'blur(8px)', duration:0.15, ease:'power2.in'}}, m0);
    tl.fromTo('#e-t0', {{opacity:0, filter:'blur(8px)'}}, {{opacity:1, filter:'blur(0px)', duration:0.18, ease:'power2.out', immediateRender:false}}, m0 + 0.14);
    tl.to('#e-sign-flip', {{scaleX:0, duration:0.1, ease:'power2.in'}}, m0 + 0.05);
    tl.set('#e-sign-red', {{opacity:0}}, m0 + 0.15);
    tl.set('#e-sign-gold', {{opacity:1}}, m0 + 0.15);
    tl.to('#e-sign-flip', {{scaleX:1, duration:0.14, ease:'power2.out'}}, m0 + 0.15);
""")

# ================================================================ captions
# spoken words -> caption tokens (merges keep the first word's start time)
MERGE = {(2, 4, 7): "$5,000,", (2, 11, 13): "$8,000", (7, 0, 2): "$93", (8, 1, 3): "$50", (13, 8, 10): "19 years",
         (14, 5, 8): "$13,000", (15, 4, 10): "$1.29 trillion", (17, 11, 13): "3 years.", (18, 5, 7): "$49",
         (19, 0, 2): "3 years", (19, 4, 5): "19,", (19, 7, 10): "$6,000", (12, 2, 5): "minimum payment trap."}
GOLD_T = {"$5,000,", "$8,000", "$93", "$50", "19 years", "$13,000", "$1.29 trillion", "3 years.", "$49", "3 years", "19,", "minimum payment trap."}
def tokens(n):
    ws = S[n]["words"]; out = []; i = 0
    while i < len(ws):
        m = [(a, b, t) for (nn, a, b), t in MERGE.items() if nn == n and a == i]
        if m:
            a, b, t = m[0]
            out.append(dict(w=t, start=ws[a]["start"], gold=t in GOLD_T)); i = b
        else:
            gold = False
            out.append(dict(w=ws[i]["w"], start=ws[i]["start"], gold=gold)); i += 1
    return out
CAP_FS = 64; CAP_MAXW = 540; PILL_EXTRA = 2 * 20 + 2 * 5
def gwidth(seg):
    return sum(tw(w["w"], "nunito", CAP_FS) + (PILL_EXTRA if w["gold"] else 0) for w in seg) + tw(" ", "nunito", CAP_FS) * (len(seg) - 1)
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
cap_html = ""; cap_js = ""
for i, g in enumerate(groups):
    spans = [(f'<span class="gp gp2">{w["w"].replace("minimum ", "minimum<br>")}</span>' if w["w"] == "minimum payment trap." else f'<span class="gp">{w["w"]}</span>') if w["gold"] else f'<span class="w">{w["w"]}</span>' for w in g["words"]]
    dur = round(g["end"] - g["start"], 3)
    st_ = ' style="top:1130px"' if any(w["w"] == "minimum payment trap." for w in g["words"]) else ""
    cap_html += f'    <div id="cap{i}"{st_} class="clip cap" data-start="{g["start"]:.3f}" data-duration="{dur}" data-track-index="0"><div class="cin" id="cin{i}">{" ".join(spans)}</div></div>\n'
    cap_js += f"    tl.fromTo('#cin{i}', {{scale:0.86, y:14}}, {{scale:1, y:0, duration:0.16, ease:'back.out(2)'}}, {g['start']:.3f});\n"
CAPL = CX - 276
files["captions"] = f"""<template>
  <style>
    #root {{ position:absolute; inset:0; pointer-events:none; }}
    .cap {{ position:absolute; left:{CAPL}px; width:552px; top:1144px; height:96px; display:flex; align-items:center; justify-content:center; text-align:center; }}
    .cin {{ font-family:'Nunito', sans-serif; font-weight:900; font-size:{CAP_FS}px; line-height:1; color:{INK}; white-space:nowrap; transform-origin:50% 60%; }}
    .cin .w {{ -webkit-text-stroke:12px {PAPER}; paint-order:stroke fill; }}
    .cin .gp.gp2 {{ line-height:0.92; padding:4px 22px 10px; }}
    .cin .gp {{ display:inline-block; background:{GOLD}; border:5px solid {INK}; border-radius:999px; padding:2px 20px 8px; box-shadow:5px 5px 0 {INK}; }}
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
      :root {{ --ground: {PAPER}; --ink: {INK}; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: var(--ground); }}
      #root {{ width: 100%; height: 100%; position: relative; }}
      #ground {{ position: absolute; inset: 0; background: var(--ground); z-index: 0; }}
      #floor {{ position: absolute; left: 0; top: {FLOOR}px; width: 1080px; height: {1920 - FLOOR}px; background: {SURF}; border-top: 6px solid {INK}; z-index: 1; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-fps="30" data-width="1080" data-height="1920">
      <div id="ground"></div>
      <div id="floor" data-layout-ignore></div>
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
open(P + "/index.html", "w").write(index)
for k, v in files.items():
    open(f"{P}/compositions/{k}.html", "w").write(v)
print(json.dumps({k: (v["start"], v["dur"]) for k, v in SC.items()}))
print(len(groups), "caption groups; max width", round(max(gwidth(g["words"]) for g in groups)))
for g in groups:
    print(f'{g["start"]:6.2f}-{g["end"]:6.2f} {gwidth(g["words"]):5.0f}', " ".join(w["w"] for w in g["words"]))
