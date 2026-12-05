#!/usr/bin/env python3
"""Folge 01 (Dispo-Spirale): erzeugt index.html und compositions/*.html.

Aufruf:  python3 tools/build.py      (überschreibt die generierten HTML-Dateien)
Braucht fontTools + brotli (Textbreiten der Untertitel/Pillen werden mit den
gebündelten Schriften aus ~/.cache/hyperframes/fonts gemessen).
"""
import glob, json, math, os

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(P + "/compositions", exist_ok=True)

INK = "#1D2130"; PAPER = "#F3EDE2"; SURF = "#E6DCCB"; GREEN = "#1E9E6A"
GOLD = "#F2B33D"; RED = "#E5533C"; BLUE = "#5A9BD8"
TOTAL = 64.9
CX = 504          # horizontale Mitte der Safe Zone
FLOOR = 1090      # Horizont / Boden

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
        op = "1" if k == start else "0"
        out += f'<path id="{prefix}-{k}" d="{d}" fill="none" stroke="{INK}" stroke-width="{sw}" stroke-linecap="round" opacity="{op}"/>'
    return out

def card(prefix, width, mouth="neutral"):
    """Konto-Figur (Bankkarte mit Gesicht). viewBox 436x286; Outline skaliert auf ~6 px."""
    k = 420 / width  # keep 6px outline at render size
    sw = 6 * k
    return f'''<svg class="sh" viewBox="-8 -8 436 286" width="{width}" height="{width*286/436:.0f}" style="overflow:visible">
<rect x="0" y="0" width="420" height="270" rx="34" fill="{BLUE}" stroke="{INK}" stroke-width="{sw:.2f}"/>
<rect x="40" y="70" width="84" height="64" rx="12" fill="{GOLD}" stroke="{INK}" stroke-width="{sw:.2f}"/>
<path d="M40 102 H124 M82 70 V134" stroke="{INK}" stroke-width="{sw*0.7:.2f}"/>
<path d="M40 214 H170" stroke="{INK}" stroke-width="8" stroke-linecap="round" opacity=".35"/>
{face(258, 336, 118, 13, 297, 176, 62, prefix, mouth, sw)}
</svg>'''
CARD_H = 286 / 436

def bank(prefix, width, mouth="neutral"):
    """Bankgebäude mit Säulen und Gesicht. viewBox 380x400."""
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

def coin_svg(size, fill=GOLD, mark="euro"):
    sw = 6 * 100 / size
    if mark == "euro":
        m = f'<path d="M62 34 A22 22 0 1 0 62 66" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/><path d="M28 45 H56 M28 56 H56" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>'
    else:
        m = f'<circle cx="36" cy="36" r="8" fill="none" stroke="{INK}" stroke-width="6"/><circle cx="64" cy="64" r="8" fill="none" stroke="{INK}" stroke-width="6"/><path d="M66 30 L34 70" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>'
    return f'<svg viewBox="-4 -4 108 108" width="{size}" height="{size}" style="overflow:visible"><circle cx="50" cy="50" r="46" fill="{fill}" stroke="{INK}" stroke-width="{max(sw,4):.2f}"/><circle cx="50" cy="50" r="34" fill="none" stroke="{INK}" stroke-width="3" opacity=".4"/>{m}</svg>'

def balloon_svg(idattr=""):
    return f'''<svg {idattr} class="abs sh" viewBox="0 0 200 230" width="180" height="207" style="overflow:visible">
      <path d="M100 166 C 92 190, 70 196, 64 230" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>
      <path d="M89 178 L111 178 L100 160 Z" fill="{RED}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>
      <circle cx="100" cy="88" r="78" fill="{RED}" stroke="{INK}" stroke-width="6.5"/>
      <rect x="54" y="77" width="92" height="22" rx="11" fill="{PAPER}" stroke="{INK}" stroke-width="5.5"/>
    </svg>'''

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
"""

JS_HELPERS = """
const pop = (tl, sel, t, extra) => tl.fromTo(sel, Object.assign({scale:0.4, opacity:0}, (extra||{}).from||{}), Object.assign({scale:1, opacity:1, duration:0.35, ease:'back.out(1.6)'}, (extra||{}).to||{}), t);
const mouth = (tl, p, from, to, t) => { tl.set('#'+p+'-'+from, {opacity:0}, t); tl.set('#'+p+'-'+to, {opacity:1}, t); };
const euro = v => { const r = Math.round(v); const a = Math.abs(r).toString().replace(/\\B(?=(\\d{3})+(?!\\d))/g, '.'); return (r < 0 ? '\\u2212' : '') + a + ' \\u20ac'; };
const $ = s => document.querySelector(s);
const bump = (tl, sel, t, s) => { tl.fromTo(sel, {scale:1}, {scale:s||1.08, duration:0.1, ease:'power2.out', immediateRender:false}, t); tl.to(sel, {scale:1, duration:0.2, ease:'back.out(2.5)'}, t + 0.1); };
const hop = (tl, sel, t, h) => { tl.fromTo(sel, {y:0}, {y:-(h||40), duration:0.15, ease:'power2.out', immediateRender:false}, t); tl.to(sel, {y:0, duration:0.3, ease:'bounce.out'}, t + 0.15); };
const shake = (tl, sel, t, a) => { a = a||14; tl.fromTo(sel, {x:0}, {keyframes:[{x:-a,duration:0.05},{x:a*0.8,duration:0.05},{x:-a*0.4,duration:0.05},{x:0,duration:0.06}], immediateRender:false}, t); };
const whipIn = (tl, sel, t) => tl.fromTo(sel, {x:1100, filter:'blur(10px)'}, {x:0, filter:'blur(0px)', duration:0.42, ease:'power3.out'}, t);
const whipOut = (tl, sel, t) => tl.fromTo(sel, {x:0, filter:'blur(0px)'}, {x:-1100, filter:'blur(10px)', duration:0.3, ease:'power3.in', immediateRender:false}, t);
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
scene_starts = [("hook", 0.0, 0.4), ("minus", S[3]["start"], 0.4), ("bank", S[5]["start"], 0.0),
                ("spirale", S[8]["start"], 0.45), ("vergleich", S[12]["start"], 0.4), ("rechnung", S[16]["start"], 0.4),
                ("paragraf", S[18]["start"], 0.4), ("ausweg", S[19]["start"], 0.4), ("schluss", S[20]["start"], 0.0)]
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

# shared layouts
HOOK_TITLE_CSS = "top:304px; font-size:104px;"
HOOK_CARD = dict(left=194, top=680, w=620)          # Frame-0 Karte (Boden bei 1087)
BAL = dict(left=680, top=520)                        # Ballon (Kreis-Mitte ~ 730/565)

# ================================================================ 1 hook
c = "hook"
files[c] = scene(c, f"""
#h-title {{ {HOOK_TITLE_CSS} }}
#h-arm {{ display:inline-block; color:{RED}; transform-origin:50% 60%; }}
#h-cam {{ transform-origin:504px 880px; }}
#h-balloon {{ left:{BAL['left']}px; top:{BAL['top']}px; transform-origin:50% 100%; }}
#h-card {{ left:{HOOK_CARD['left']}px; top:{HOOK_CARD['top']}px; transform-origin:50% 100%; }}
""", f"""
<div id="h-stage" class="abs full">
  <div id="h-cam" class="abs full">
    <div id="h-title" class="abs hl ctr">Dein Dispo<br>macht dich<br><span id="h-arm">arm.</span></div>
    {balloon_svg('id="h-balloon"')}
    <div id="h-card" class="abs">{card("h-c", HOOK_CARD['w'], "frown")}</div>
  </div>
</div>
""", f"""
    tl.fromTo('#h-cam', {{scale:1}}, {{scale:1.08, duration:1.4, ease:'power2.out'}}, 1/30);
    // Ballon schwingt ab t=0 (+-6 Grad, 0,8 s Zyklus)
    tl.fromTo('#h-balloon', {{rotation:0}}, {{rotation:6, duration:0.2, ease:'sine.out'}}, 0);
    for (let i=0;i<4;i++) {{
      tl.to('#h-balloon', {{rotation:-6, duration:0.4, ease:'sine.inOut'}}, 0.2 + i*0.8);
      tl.to('#h-balloon', {{rotation:6, duration:0.4, ease:'sine.inOut'}}, 0.6 + i*0.8);
    }}
    tl.to('#h-arm', {{scale:1.15, duration:0.1, ease:'power2.out'}}, {W(1,4):.3f});
    tl.to('#h-arm', {{scale:1, duration:0.3, ease:'back.out(2.2)'}}, {W(1,4)+0.1:.3f});
    mouth(tl, 'h-c', 'frown', 'shock', {W(2,0):.3f});
    hop(tl, '#h-card', {W(2,3):.3f}, 36);
    whipOut(tl, '#h-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 2 minus (3,4)
c = "minus"
STRIP = dict(left=124, w=760, h=120)
PILLW = tw("Tag 24", "nunito", 56) + 48 + 12
def strip_html(pre, top, d0, fill=GOLD):
    x0 = STRIP["left"] + 6 + (STRIP["w"] - 12) * (d0 - 0.5) / 30
    pl0 = min(max(x0 - PILLW / 2, 136), 776 - PILLW)
    pill_text = f"Tag {d0}"
    ticks = "".join(f'<div class="abs" style="left:{(STRIP["w"]-12)*i/30-1.5:.1f}px;top:0;width:4px;height:24px;background:{INK};opacity:.4"></div>' for i in range(1, 30))
    return f'''
  <div id="{pre}-strip" class="abs" style="left:{STRIP['left']}px;top:{top}px;width:{STRIP['w']}px;height:{STRIP['h']}px;border:6px solid {INK};border-radius:60px;background:{PAPER};overflow:hidden;box-shadow:8px 8px 0 {INK};transform-origin:50% 50%">
    <div id="{pre}-fill" class="abs" style="left:0;top:0;width:100%;height:100%;background:{fill};transform-origin:0 50%"></div>
    <div id="{pre}-red" class="abs" style="left:0;top:0;width:100%;height:100%;background:{RED};transform-origin:100% 50%"></div>
    <div class="abs" style="inset:0">{ticks}</div>
  </div>
  <svg id="{pre}-tri" class="abs" style="left:{x0-22:.1f}px;top:{top+STRIP['h']+4}px" width="44" height="34" viewBox="0 0 44 34"><path d="M3 31 L41 31 L22 3 Z" fill="{INK}"/></svg>
  <div id="{pre}-pill" class="abs" style="left:{pl0:.1f}px;top:{top+STRIP['h']+36}px"><span class="pill lbl" id="{pre}-day" style="font-size:56px;padding:0 24px 4px">{pill_text}</span></div>'''
STRIP_JS = f"""
    const dayX = d => {STRIP['left']} + 6 + ({STRIP['w']}-12)*(d-0.5)/30;
    const place = (pre, d) => {{
      $('#'+pre+'-day').textContent = 'Tag ' + Math.round(d);
      const x = dayX(d);
      $('#'+pre+'-tri').style.left = (x - 22) + 'px';
      $('#'+pre+'-pill').style.left = Math.min(Math.max(x - {PILLW/2:.1f}, 136), 776 - {PILLW:.1f}) + 'px';
    }};
"""
b4 = L(c, S[4]["start"])
sheetL, sheetT, sheetW, sheetH = 214, 290, 580, 800
r1w = tw("Antrag", "nunito", 76); r2w = tw("Unterschrift", "nunito", 76)
files[c] = scene(c, f"""
#m-klabel {{ top:312px; }}
#m-bal {{ top:368px; font-size:150px; transform-origin:50% 50%; }}
#m-cardw {{ left:274px; top:536px; transform-origin:50% 100%; }}
#m-drift, #m-bdrift {{ transform-origin:504px 760px; }}
#m-sheet {{ left:{sheetL}px; top:{sheetT}px; width:{sheetW}px; height:{sheetH}px; background:{SURF}; border:6px solid {INK}; border-radius:30px; box-shadow:8px 8px 0 {INK}; }}
.m-row {{ left:60px; font-size:76px; }}
.m-line {{ left:60px; width:448px; height:6px; background:{INK}; opacity:.35; border-radius:3px; }}
.m-strike {{ left:46px; height:16px; background:{RED}; border-radius:8px; transform-origin:0 50%; border:3px solid {INK}; }}
""", f"""
<div id="m-a" class="abs full"><div id="m-drift" class="abs full">
  <div id="m-klabel" class="abs lbl ctr">Kontostand</div>
  <div id="m-bal" class="abs hl ctr tab">230 €</div>
  <div id="m-cardw" class="abs">{card("m-c", 460, "neutral")}</div>
  {strip_html("m", 860, 5)}
</div></div>
<div id="m-b" class="abs full"><div id="m-bdrift" class="abs full">
  <div id="m-sheet" class="abs">
    <svg class="abs" style="left:170px;top:40px" width="240" height="170" viewBox="0 0 220 150">{face(70, 150, 60, 13, 110, 112, 60, "m-f", "neutral")}</svg>
    <div id="m-r1" class="abs lbl m-row" style="top:290px">Antrag</div>
    <div class="abs m-line" style="top:390px"></div>
    <div id="m-r2" class="abs lbl m-row" style="top:470px">Unterschrift</div>
    <div class="abs m-line" style="top:570px"></div>
    <div id="m-s1" class="abs m-strike" style="top:342px;width:{r1w+30:.0f}px"></div>
    <div id="m-s2" class="abs m-strike" style="top:522px;width:{r2w+30:.0f}px"></div>
    <div class="abs" style="left:60px;top:670px;width:448px;height:0;border-top:6px dashed {INK};opacity:.5"></div>
    <div id="m-penw" class="abs" style="left:50px;top:350px">
      <svg id="m-pen" class="abs sh" width="60" height="246" viewBox="0 0 60 250" style="left:-8px;top:-242px;transform-origin:8px 242px;overflow:visible">
        <path d="M8 246 L2 214 L22 214 Z" fill="{INK}"/>
        <rect x="2" y="40" width="40" height="176" rx="6" fill="{GOLD}" stroke="{INK}" stroke-width="5"/>
        <rect x="2" y="8" width="40" height="36" rx="10" fill="{RED}" stroke="{INK}" stroke-width="5"/>
      </svg>
    </div>
  </div>
</div></div>
""", f"""
{STRIP_JS}
    whipIn(tl, '#m-a', 0.06);
    tl.fromTo('#m-drift', {{scale:1}}, {{scale:1.03, duration:{b4:.3f}, ease:'none'}}, 0);
    tl.fromTo('#m-b', {{x:1100}}, {{x:1100, duration:0.01}}, 0);
    tl.fromTo('#m-red', {{scaleX:0}}, {{scaleX:0, duration:0.01}}, 0);
    const day = {{d:5}};
    tl.fromTo(day, {{d:5}}, {{d:24, duration:3.0, ease:'power1.inOut', onUpdate:()=>place('m', day.d)}}, 0.4);
    tl.fromTo('#m-fill', {{scaleX:4.5/30}}, {{scaleX:23.5/30, duration:3.0, ease:'power1.inOut'}}, 0.4);
    const bal = {{v:230}};
    const t0 = {L(c, W(3,7)) - 0.9:.3f}, t1 = {L(c, W(3,11)):.3f};
    tl.fromTo(bal, {{v:230}}, {{v:-180, duration:t1-t0, ease:'none', onUpdate:()=>{{ $('#m-bal').textContent = euro(bal.v); }}}}, t0);
    tl.set('#m-bal', {{color:'{RED}'}}, t0 + (t1-t0)*230/410);
    tl.to('#m-fill', {{backgroundColor:'{RED}', duration:0.3}}, t1 - 0.2);
    mouth(tl, 'm-c', 'neutral', 'frown', t0);
    mouth(tl, 'm-c', 'frown', 'shock', t1);
    tl.fromTo('#m-cardw', {{y:0, rotation:0}}, {{y:-50, rotation:-6, duration:0.16, ease:'power2.out'}}, t1);
    tl.to('#m-cardw', {{y:0, rotation:0, duration:0.35, ease:'back.out(2.5)'}}, t1 + 0.16);
    tl.fromTo('#m-bal', {{scale:1}}, {{scale:1.08, duration:0.4, ease:'power3.out'}}, t1);
    shake(tl, '#m-strip', t1 + 0.1, 10);
    // Wisch zum Formular
    whipOut(tl, '#m-a', {b4 - 0.24:.3f});
    tl.set('#m-a', {{autoAlpha:0}}, {b4 + 0.08:.3f});
    tl.set('#m-b', {{autoAlpha:0}}, 0);
    tl.set('#m-b', {{autoAlpha:1}}, {b4 - 0.1:.3f});
    whipIn(tl, '#m-b', {b4 - 0.1:.3f});
    tl.fromTo('#m-bdrift', {{scale:1}}, {{scale:1.03, duration:{SC[c]['dur'] - b4:.3f}, ease:'none'}}, {b4:.3f});
    tl.fromTo('#m-pen', {{rotation:34}}, {{rotation:34, duration:0.01}}, 0);
    const s1 = {L(c, W(4,1)) - 0.05:.3f}, s2 = {L(c, W(4,3)) - 0.05:.3f};
    tl.fromTo('#m-s1', {{scaleX:0}}, {{scaleX:1, duration:0.4, ease:'power2.inOut'}}, s1);
    tl.fromTo('#m-penw', {{x:0, y:0}}, {{x:{r1w+30:.0f}, y:0, duration:0.4, ease:'power2.inOut'}}, s1);
    tl.to('#m-penw', {{x:0, y:180, duration:0.3, ease:'power2.inOut'}}, s1 + 0.45);
    tl.fromTo('#m-s2', {{scaleX:0}}, {{scaleX:1, duration:0.5, ease:'power2.inOut'}}, s2);
    tl.to('#m-penw', {{x:{r2w+30:.0f}, duration:0.5, ease:'power2.inOut'}}, s2);
    mouth(tl, 'm-f', 'neutral', 'smile', s1);
    tl.to('#m-pen', {{rotation:120, y:200, opacity:0, duration:0.45, ease:'power3.in'}}, s2 + 0.6);
    hop(tl, '#m-sheet', s2 + 0.75, 24);
    whipOut(tl, '#m-b', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 3 bank (5,6,7)  + 4 spirale share positions
BANKP = dict(left=60, top=FLOOR - round(420 * BANK_H), w=420)     # 60..480
CARDP = dict(left=474, top=FLOOR - round(430 * CARD_H) - 2, w=430)  # 474..904
c = "bank"
s6 = L(c, S[6]["start"]); s7 = L(c, S[7]["start"])
coins3 = "".join(f'<div id="b-c{i}" class="abs" style="left:220px;top:722px">{coin_svg(100)}</div>' for i in range(3))
gold5 = "".join(f'<div id="b-g{i}" class="abs" style="left:{520 + i*64}px;top:{620 - (i%2)*40}px">{coin_svg(100)}</div>' for i in range(5))
pctW = tw("11 %", "archivo", 270)
labW = tw("Ø Dispozins 2026", "nunito", 60) + 56 + 12
files[c] = scene(c, f"""
#b-bankw {{ left:{BANKP['left']}px; top:{BANKP['top']}px; transform-origin:50% 100%; }}
#b-cardw {{ left:{CARDP['left']}px; top:{CARDP['top']}px; transform-origin:50% 100%; }}
#b-bal {{ top:320px; font-size:130px; color:{RED}; transform-origin:50% 50%; }}
#b-plus {{ top:316px; transform-origin:50% 50%; }}
#b-plus span {{ display:inline-block; font-size:110px; background:{GREEN}; border:6px solid {INK}; border-radius:30px; padding:0 34px 14px; box-shadow:8px 8px 0 {INK}; }}
#b-pct {{ top:430px; font-size:270px; color:{RED}; -webkit-text-stroke:8px {INK}; paint-order:stroke fill; transform-origin:50% 50%; }}
#b-lab {{ top:790px; }}
#b-lab .pill {{ font-size:60px; }}
#b-gl {{ left:540px; top:470px; width:300px; text-align:center; white-space:nowrap; }}
#b-gl .pill {{ font-size:52px; padding:0 22px 4px; }}
""", f"""
<div id="b-stage" class="abs full">
  <div id="b-fig" class="abs full">
    <div id="b-bal" class="abs hl ctr tab">−180 €</div>
    <div id="b-plus" class="abs hl ctr"><span>im Plus</span></div>
    {coins3}
    <div id="b-bankw" class="abs">{bank("b-k", BANKP['w'], "neutral")}</div>
    <div id="b-gl" class="abs"><span class="pill lbl">+ Gehalt</span></div>
    {gold5}
    <div id="b-cardw" class="abs">{card("b-c", CARDP['w'], "frown")}</div>
  </div>
  <div id="b-pct" class="abs hl ctr">11 %</div>
  <div id="b-lab" class="abs ctr"><span class="pill lbl">Ø Dispozins 2026</span></div>
</div>
""", f"""
    whipIn(tl, '#b-stage', 0.06);
    tl.fromTo('#b-plus', {{opacity:0}}, {{opacity:0, duration:0.01}}, 0);
    tl.fromTo('#b-gl', {{opacity:0}}, {{opacity:0, duration:0.01}}, 0);
    for (let i=0;i<5;i++) tl.fromTo('#b-g'+i, {{opacity:0}}, {{opacity:0, duration:0.01}}, 0);
    tl.fromTo('#b-pct', {{opacity:0}}, {{opacity:0, duration:0.01}}, 0);
    tl.fromTo('#b-lab', {{opacity:0}}, {{opacity:0, duration:0.01}}, 0);
    // Satz 5: Bank schiebt drei Münzen ins Konto (ab 9,7 s, je 0,6 s)
    const m0 = {L(c, 9.7):.3f};
    mouth(tl, 'b-k', 'neutral', 'smile', m0 - 0.1);
    tl.fromTo('#b-bankw', {{scaleX:1, scaleY:1}}, {{scaleX:1.06, scaleY:0.94, duration:0.15, ease:'power2.out'}}, m0 - 0.1);
    tl.to('#b-bankw', {{scaleX:1, scaleY:1, duration:0.3, ease:'back.out(3)'}}, m0 + 0.05);
    for (let i=0;i<3;i++) {{
      const t = m0 + i*0.14;
      tl.fromTo('#b-c'+i, {{x:0}}, {{x:440, duration:0.6, ease:'power2.inOut'}}, t);
      tl.fromTo('#b-c'+i, {{y:0}}, {{keyframes:[{{y:-190, duration:0.3, ease:'power2.out'}},{{y:140, duration:0.3, ease:'power2.in'}}]}}, t);
      tl.set('#b-c'+i, {{opacity:0}}, t + 0.6);
      if (i === 2) bump(tl, '#b-cardw', t + 0.58, 1.06);
    }}
    mouth(tl, 'b-c', 'frown', 'neutral', m0 + 0.9);
    // Satz 6: alles raus, 11 % auf freier Fläche
    const slam = {L(c, W(6,2)) - 0.18:.3f};
    tl.fromTo('#b-fig', {{y:0}}, {{y:1000, duration:0.3, ease:'power3.in'}}, slam - 0.22);
    tl.set('#b-fig', {{autoAlpha:0}}, slam + 0.1);
    tl.fromTo('#b-pct', {{scale:2.6, opacity:0}}, {{scale:1, opacity:1, duration:0.2, ease:'power4.in', immediateRender:false}}, slam);
    shake(tl, '#b-pct', slam + 0.2, 18);
    tl.fromTo('#b-lab', {{scale:0.4, opacity:0}}, {{scale:1, opacity:1, duration:0.35, ease:'back.out(1.6)', immediateRender:false}}, slam + 0.35);
    tl.fromTo('#b-pct', {{scale:1}}, {{scale:1.08, duration:0.7, ease:'power2.out', immediateRender:false}}, slam + 0.3);
    bump(tl, '#b-lab', {L(c, W(6,4)):.3f}, 1.08);
    const back = {s7 - 0.45:.3f};
    tl.to('#b-lab', {{opacity:0, y:60, duration:0.2, ease:'power2.in'}}, back);
    tl.to('#b-pct', {{opacity:0, scale:0.5, duration:0.25, ease:'power3.in'}}, back);
    tl.set('#b-fig', {{autoAlpha:1}}, back + 0.2);
    tl.to('#b-fig', {{y:0, duration:0.45, ease:'power3.out'}}, back + 0.2);
    // Satz 7: Gehalt-Münzen poppen aus der Karte und fallen hinein
    const g0 = {L(c, W(7,3)) - 0.35:.3f};
    tl.fromTo('#b-gl', {{scale:0.4, opacity:0}}, {{scale:1, opacity:1, duration:0.35, ease:'back.out(1.6)', immediateRender:false}}, g0);
    for (let i=0;i<5;i++) {{
      tl.fromTo('#b-g'+i, {{y:240, scale:0.3, opacity:0}}, {{y:0, scale:1, opacity:1, duration:0.35, ease:'back.out(1.6)', immediateRender:false}}, g0 + i*0.08);
      tl.to('#b-g'+i, {{y:250, scale:0.3, opacity:0, duration:0.3, ease:'power2.in'}}, g0 + 0.8 + i*0.16);
      if (i % 2 === 0) bump(tl, '#b-cardw', g0 + 1.08 + i*0.16, 1.05);
    }}
    tl.to('#b-gl', {{opacity:0, scale:0.6, duration:0.2}}, g0 + 1.7);
    const bal = {{v:-180}};
    const t1 = {L(c, W(7,7)):.3f};
    tl.fromTo(bal, {{v:-180}}, {{v:0, duration:t1-g0-0.85, ease:'power1.in', onUpdate:()=>{{ $('#b-bal').textContent = euro(bal.v); }}}}, g0 + 0.85);
    tl.set('#b-bal', {{opacity:0}}, t1 - 0.03);
    tl.fromTo('#b-plus', {{opacity:0, scale:0.5}}, {{opacity:1, scale:1, duration:0.35, ease:'back.out(2)', immediateRender:false}}, t1);
    mouth(tl, 'b-c', 'neutral', 'smile', t1);
    hop(tl, '#b-cardw', t1, 40);
    mouth(tl, 'b-k', 'smile', 'neutral', t1);
""")

# ================================================================ 4 spirale (8,9,10,11)
c = "spirale"
s9 = L(c, S[9]["start"]); s10 = L(c, S[10]["start"]); s11 = L(c, S[11]["start"])
pts = []
turns = 3.1; N = 260; R = 300
for i in range(N + 1):
    f = i / N
    th = math.pi + f * turns * 2 * math.pi
    r = R * (1 - f) + 16
    pts.append((330 + r * math.cos(th), 330 + r * math.sin(th)))
spiral_d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
# Karte zieht von CARDP auf Zentrum (Breite 540, Oberkante 360)
tgt_w, tgt_l, tgt_t = 540, 504 - 270, 400
csc = tgt_w / CARDP['w']
spW = tw("Dispo-Spirale", "archivo", 72) + 60 + 12
files[c] = scene(c, f"""
#s-bankw {{ left:{BANKP['left']}px; top:{BANKP['top']}px; transform-origin:50% 100%; }}
#s-cardw {{ left:{CARDP['left']}px; top:{CARDP['top']}px; transform-origin:0 0; }}
#s-coins {{ left:560px; top:640px; width:260px; text-align:center; }}
#s-coins .pill {{ background:{RED}; font-size:52px; padding:0 22px 4px; }}
#s-mon {{ top:312px; }}
#s-cam {{ transform-origin:504px 760px; }}
#s-spw {{ left:174px; top:390px; width:660px; height:660px; }}
#s-name {{ top:304px; }}
#s-name .pill {{ font-family:'Archivo Black'; font-weight:400; font-size:72px; padding:6px 30px 10px; }}
""", f"""
<div id="s-cam" class="abs full">
  <div id="s-bankw" class="abs">{bank("s-k", BANKP['w'], "neutral")}</div>
  <div id="s-mon" class="abs lbl ctr" style="font-size:60px">nächster Monat</div>
  {strip_html("s", 820, 24)}
  <svg id="s-spw" class="abs" viewBox="0 0 660 660" style="overflow:visible"><path id="s-sp" d="{spiral_d}" pathLength="1" fill="none" stroke="{RED}" stroke-width="20" stroke-linecap="round" stroke-linejoin="round" style="stroke-dasharray:1 1"/></svg>
  <div id="s-cardw" class="abs"><div id="s-cardi" style="transform-origin:50% 100%">{card("s-c", CARDP['w'], "smile")}</div></div>
  <div id="s-coins" class="abs">
    <div style="height:96px;position:relative">
      <div class="abs" style="left:36px;top:0">{coin_svg(86)}</div><div class="abs" style="left:88px;top:-16px">{coin_svg(86)}</div><div class="abs" style="left:140px;top:0">{coin_svg(86)}</div>
    </div>
    <span class="pill lbl">Zinsen</span>
  </div>
  <div id="s-name" class="abs ctr"><span class="pill">Dispo-Spirale</span></div>
</div>
""", f"""
{STRIP_JS}
    ['#s-mon','#s-strip','#s-tri','#s-pill','#s-spw','#s-name'].forEach(s => tl.fromTo(s, {{opacity:0}}, {{opacity:0, duration:0.01}}, 0));
    tl.fromTo('#s-red', {{scaleX:6.5/30}}, {{scaleX:6.5/30, duration:0.01}}, 0);
    tl.fromTo('#s-fill', {{scaleX:1}}, {{scaleX:1, duration:0.01}}, 0);
    tl.fromTo('#s-sp', {{strokeDashoffset:1}}, {{strokeDashoffset:1, duration:0.01}}, 0);
    // Satz 8: Zinsen-Münzen poppen aus der Karte und fliegen zur Bank
    tl.fromTo('#s-coins', {{y:160, scale:0.3, opacity:0}}, {{y:0, scale:1, opacity:1, duration:0.35, ease:'back.out(1.6)'}}, 0.15);
    mouth(tl, 's-c', 'smile', 'frown', {L(c, W(8,1)):.3f});
    const fly = {L(c, W(8,4)) - 0.25:.3f};
    tl.to('#s-coins', {{x:-400, duration:0.6, ease:'power2.inOut'}}, fly);
    tl.to('#s-coins', {{keyframes:[{{y:-150, duration:0.3, ease:'power2.out'}},{{y:80, duration:0.3, ease:'power2.in'}}]}}, fly);
    tl.to('#s-coins', {{scale:0.3, opacity:0, duration:0.15, ease:'power2.in'}}, fly + 0.5);
    mouth(tl, 's-k', 'neutral', 'smile', fly + 0.55);
    bump(tl, '#s-bankw', fly + 0.58, 1.08);
    // Satz 9: Bank geht, Karte kommt in die Mitte, Kalender-Leiste
    tl.fromTo('#s-bankw', {{x:0}}, {{x:-700, duration:0.35, ease:'power3.in'}}, {s9 - 0.4:.3f});
    tl.fromTo('#s-cardw', {{x:0, y:0, scale:1}}, {{x:{tgt_l - CARDP['left']}, y:{tgt_t - CARDP['top']}, scale:{csc:.4f}, duration:0.5, ease:'power3.inOut'}}, {s9 - 0.3:.3f});
    tl.fromTo('#s-mon', {{opacity:0, scale:0.5}}, {{opacity:1, scale:1, duration:0.35, ease:'back.out(1.6)', immediateRender:false}}, {s9:.3f});
    tl.fromTo('#s-strip', {{opacity:0, scaleX:0}}, {{opacity:1, scaleX:1, duration:0.4, ease:'back.out(1.4)', immediateRender:false}}, {s9 + 0.1:.3f});
    const day = {{d:24}};
    tl.fromTo(['#s-tri','#s-pill'], {{opacity:0}}, {{opacity:1, duration:0.2, immediateRender:false}}, {s9 + 0.4:.3f});
    hop(tl, '#s-cardi', {L(c, W(9,4)):.3f}, 30);
    hop(tl, '#s-cardi', {L(c, W(9,10)):.3f}, 30);
    shake(tl, '#s-strip', {L(c, W(9,10)) + 0.1:.3f}, 8);
    const m1 = {L(c, W(9,8)) - 0.3:.3f}, m2 = {L(c, W(10,1)) - 0.15:.3f};
    tl.fromTo(day, {{d:24}}, {{d:21, duration:0.5, ease:'power3.inOut', onUpdate:()=>place('s', day.d)}}, m1);
    tl.to('#s-red', {{scaleX:9.5/30, duration:0.5, ease:'power3.inOut'}}, m1);
    mouth(tl, 's-c', 'frown', 'shock', m1 + 0.4);
    tl.to(day, {{d:17, duration:0.45, ease:'power3.inOut', onUpdate:()=>place('s', day.d)}}, m2);
    tl.to('#s-red', {{scaleX:13.5/30, duration:0.45, ease:'power3.inOut'}}, m2);
    const fr = {L(c, W(10,3)):.3f};
    tl.to('#s-red', {{scaleX:1, duration:0.3, ease:'power2.inOut'}}, Math.max(fr, m2 + 0.47));
    tl.fromTo('#s-cam', {{scale:1}}, {{scale:1.08, duration:0.35, ease:'power3.out'}}, fr);
    shake(tl, '#s-strip', fr + 0.2, 12);
    // Satz 11: Spirale aus der Leiste, Konto wird hineingezogen
    const sp = {s11:.3f};
    tl.to('#s-cam', {{scale:1, duration:0.4, ease:'power2.inOut'}}, Math.max(sp - 0.15, fr + 0.36));
    tl.to('#s-strip', {{scaleX:0.1, opacity:0, duration:0.35, ease:'power3.in'}}, sp - 0.1);
    tl.to(['#s-tri','#s-pill','#s-mon'], {{opacity:0, duration:0.2, ease:'power2.in'}}, sp - 0.1);
    tl.fromTo('#s-spw', {{opacity:0, rotation:-140, transformOrigin:'50% 50%'}}, {{opacity:1, rotation:0, duration:1.1, ease:'power2.out', immediateRender:false}}, sp + 0.05);
    tl.to('#s-sp', {{strokeDashoffset:0, duration:0.95, ease:'power2.inOut'}}, sp + 0.05);
    tl.to('#s-cardw', {{x:{504 - CARDP['left'] - 30}, y:{720 - CARDP['top'] - 20}, scale:0.14, rotation:300, duration:1.0, ease:'power2.in'}}, sp + 0.2);
    tl.to('#s-cardw', {{opacity:0, duration:0.15}}, sp + 1.1);
    const nm = {L(c, W(11,3)) - 0.05:.3f};
    tl.fromTo('#s-name', {{scale:0.4, opacity:0}}, {{scale:1, opacity:1, duration:0.35, ease:'back.out(1.6)', immediateRender:false}}, nm);
    tl.fromTo('#s-spw', {{scale:1}}, {{scale:1.08, duration:0.6, ease:'power3.out', immediateRender:false}}, nm + 0.2);
    tl.to('#s-spw', {{rotation:30, duration:1.2, ease:'none'}}, sp + 1.15);
""")

# ================================================================ 5 vergleich (12-15)
c = "vergleich"
rows = [("EZB-Leitzins", 2.65, GREEN), ("Ø Ratenkredit", 8.9, BLUE), ("Ø Dispo", 11.3, RED)]
rows_html = ""
for i, (name, v, col) in enumerate(rows):
    top = 386 + i * 168
    rows_html += f'''
  <div id="v-r{i}" class="abs" style="left:140px;top:{top}px;width:728px;height:150px">
    <div id="v-n{i}" class="abs lbl" style="left:0;top:0;font-size:58px;transform-origin:0 50%">{name}</div>
    <div id="v-v{i}" class="abs hl tab" style="right:0;top:2px;font-size:64px;text-align:right;transform-origin:100% 50%">0 %</div>
    <div id="v-q{i}" class="abs hl" style="right:0;top:2px;font-size:64px;text-align:right;color:#5F5A52;transform-origin:100% 50%">?</div>
    <div id="v-t{i}" class="abs" style="left:0;top:80px;width:720px;height:72px;border:6px solid {INK};border-radius:36px;background:{PAPER};overflow:hidden;box-shadow:8px 8px 0 {INK};transform-origin:0 50%">
      <div id="v-f{i}" class="abs" style="left:0;top:0;width:100%;height:100%;background:{col};transform-origin:0 50%;border-right:6px solid {INK}"></div>
    </div>
  </div>'''
VCARD = dict(w=326); VCARD["left"] = CX - VCARD["w"] // 2; VCARD["top"] = 1098 - round(VCARD["w"] * CARD_H)
files[c] = scene(c, f"""
#v-panel {{ background:{SURF}; }}
#v-title {{ top:300px; font-size:62px; }}
#v-block {{ transform-origin:504px 600px; }}
#v-drift {{ transform-origin:504px 760px; }}
#v-cardw {{ left:{VCARD['left']}px; top:{VCARD['top']}px; transform-origin:50% 100%; }}
""", f"""
<div id="v-stage" class="abs full">
  <div id="v-panel" class="abs full"></div>
  <div id="v-drift" class="abs full">
  <div id="v-title" class="abs lbl ctr">Zinsen pro Jahr</div>
  <div id="v-block" class="abs full">{rows_html}</div>
  <div id="v-cardw" class="abs">{card("v-c", VCARD['w'], "neutral")}</div>
  </div>
</div>
""", f"""
    tl.fromTo('#v-panel', {{clipPath:'inset(0% 100% 0% 0%)'}}, {{clipPath:'inset(0% 0% 0% 0%)', duration:0.42, ease:'power2.inOut'}}, 0);
    pop(tl, '#v-title', 0.25);
    for (let i=0;i<3;i++) {{
      const ti = {L(c, 25.8):.3f} + i*0.3;
      tl.fromTo('#v-n'+i, {{opacity:0, x:-60}}, {{opacity:1, x:0, duration:0.35, ease:'back.out(1.6)'}}, ti - 0.1);
      tl.fromTo('#v-t'+i, {{scaleX:0}}, {{scaleX:1, duration:0.4, ease:'back.out(1.4)'}}, ti);
      tl.fromTo('#v-q'+i, {{opacity:0, scale:0.4}}, {{opacity:1, scale:1, duration:0.35, ease:'back.out(1.8)'}}, ti + 0.15);
      tl.fromTo('#v-v'+i, {{opacity:0}}, {{opacity:0, duration:0.01}}, 0);
      tl.fromTo('#v-f'+i, {{scaleX:0}}, {{scaleX:0, duration:0.01}}, 0);
    }}
    tl.fromTo('#v-cardw', {{scale:0, opacity:0}}, {{scale:1, opacity:1, duration:0.4, ease:'back.out(1.6)'}}, 0.4);
    hop(tl, '#v-cardw', {L(c, W(12,3)):.3f}, 30);
    mouth(tl, 'v-c', 'neutral', 'frown', {L(c, W(12,2)):.3f});
    const vg = {L(c, W(12,7)):.3f};
    tl.fromTo('#v-block', {{scale:1}}, {{scale:1.08, duration:0.4, ease:'power3.out'}}, vg);
    tl.to('#v-block', {{scale:1, duration:0.4, ease:'power2.inOut'}}, vg + 0.5);
    const vals = [2.65, 8.9, 11.3], dec = [2,1,1];
    const fmt = (v,d) => v.toFixed(d).replace('.', ',') + ' %';
    const grow = (i, t0, t1, ease) => {{
      tl.fromTo('#v-f'+i, {{scaleX:0}}, {{scaleX:vals[i]/11.8, duration:t1-t0, ease:ease, immediateRender:false}}, t0);
      tl.fromTo('#v-v'+i, {{opacity:0}}, {{opacity:1, duration:0.12, immediateRender:false}}, t0);
      tl.to('#v-q'+i, {{opacity:0, duration:0.1}}, t0);
      const o = {{v:0}};
      tl.fromTo(o, {{v:0}}, {{v:vals[i], duration:t1-t0, ease:ease, onUpdate:()=>{{ $('#v-v'+i).textContent = fmt(o.v, dec[i]); }}}}, t0);
      bump(tl, '#v-v'+i, t1, 1.15);
    }};
    // Satz 13: Zentralbank 2,65 % (wächst über den ganzen Satz)
    grow(0, {L(c, 27.9):.3f}, {L(c, 30.0):.3f}, 'power1.inOut');
    bump(tl, '#v-n0', {L(c, W(13,8)) + 0.1:.3f}, 1.06);
    bump(tl, '#v-v0', {L(c, W(13,11)):.3f}, 1.15);
    // Satz 14: Ratenkredit 8,9 %
    grow(1, {L(c, 32.5):.3f}, {L(c, 33.3):.3f}, 'power2.out');
    mouth(tl, 'v-c', 'frown', 'shock', {L(c, W(14,3)):.3f});
    hop(tl, '#v-cardw', {L(c, W(14,3)):.3f}, 26);
    bump(tl, '#v-n1', {L(c, W(14,5)):.3f}, 1.06);
    bump(tl, '#v-v1', {L(c, W(14,7)):.3f}, 1.15);
    tl.fromTo('#v-t1', {{scaleY:1}}, {{scaleY:1.2, duration:0.12, ease:'power2.out', immediateRender:false}}, {L(c, W(14,7)):.3f});
    tl.to('#v-t1', {{scaleY:1, duration:0.3, ease:'back.out(3)'}}, {L(c, W(14,7)) + 0.12:.3f});
    // Satz 15: Dispo 11,3 %
    grow(2, {L(c, 36.75):.3f}, {L(c, W(15,3)) + 0.05:.3f}, 'power4.out');
    bump(tl, '#v-n2', {L(c, W(15,2)):.3f}, 1.08);
    tl.fromTo('#v-cardw', {{scale:1}}, {{scale:0.7, duration:0.45, ease:'back.in(1.6)', immediateRender:false}}, {L(c, 37.2):.3f});
    shake(tl, '#v-t2', {L(c, W(15,3)) + 0.1:.3f}, 12);
    whipOut(tl, '#v-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 6 rechnung (16,17)
c = "rechnung"
s17 = L(c, S[17]["start"])
segs = "".join(f'<div id="r-sg{i}" class="abs" style="left:{i*64}px;top:0;width:56px;height:100px;border:5px solid {INK};border-radius:14px;background:{PAPER};overflow:hidden"><div id="r-sf{i}" class="abs" style="inset:0;background:{GOLD}"></div></div>' for i in range(12))
boxW = tw("170 €", "archivo", 150) + 60 + 12
files[c] = scene(c, f"""
#r-ex {{ top:308px; }}
#r-ex .pill {{ background:{SURF}; font-size:52px; padding:0 24px 4px; }}
#r-from {{ top:384px; font-size:124px; color:{RED}; -webkit-text-stroke:6px {INK}; paint-order:stroke fill; transform-origin:50% 50%; }}
#r-arrow {{ left:124px; top:556px; width:760px; height:100px; }}
#r-mon {{ left:140px; top:668px; }}
#r-zl {{ left:500px; width:368px; text-align:right; top:668px; }}
#r-to {{ top:764px; transform-origin:50% 50%; }}
#r-to .box {{ display:inline-block; font-size:150px; background:{GOLD}; border:6px solid {INK}; border-radius:30px; padding:4px 30px 16px; box-shadow:8px 8px 0 {INK}; }}
#r-adrift, #r-bdrift {{ transform-origin:504px 760px; }}
#r-tt {{ top:308px; font-size:88px; transform-origin:50% 50%; }}
#r-cnt {{ top:416px; transform-origin:50% 50%; }}
#r-lab {{ top:548px; z-index:3; }}
#r-lab .pill {{ font-family:'Archivo Black'; font-weight:400; font-size:64px; padding:2px 30px 10px; }}
#r-drop {{ left:224px; top:580px; width:560px; height:500px; overflow:hidden; z-index:2; }}
#r-stack {{ left:150px; top:40px; width:260px; }}
#r-hole {{ left:184px; top:972px; z-index:1; transform-origin:50% 50%; }}
#r-minus {{ left:184px; top:1050px; width:640px; text-align:center; color:{PAPER}; z-index:4; }}
#r-cam {{ transform-origin:504px 800px; }}
""", f"""
<div id="r-a" class="abs full"><div id="r-adrift" class="abs full">
  <div id="r-ex" class="abs ctr"><span class="pill lbl">Beispielrechnung</span></div>
  <div id="r-from" class="abs hl ctr tab">−1.500 €</div>
  <div id="r-arrow" class="abs">{segs}</div>
  <div id="r-mon" class="abs lbl">12 Monate</div>
  <div id="r-zl" class="abs lbl">Zinsen</div>
  <div id="r-to" class="abs ctr"><span class="box hl tab" id="r-num">0 €</span></div>
</div></div>
<div id="r-b" class="abs full"><div id="r-bdrift" class="abs full"><div id="r-cam" class="abs full">
  <div id="r-tt" class="abs hl ctr">14 € pro Monat</div>
  <div id="r-cnt" class="abs ctr"><span class="pill lbl tab" id="r-cntt" style="font-size:64px;padding:0 30px 6px">1 von 12</span></div>
  <svg id="r-hole" class="abs" width="640" height="160" viewBox="0 0 640 160"><ellipse cx="320" cy="80" rx="312" ry="72" fill="{INK}"/><ellipse cx="320" cy="80" rx="312" ry="72" fill="none" stroke="{RED}" stroke-width="10"/></svg>
  <div id="r-minus" class="abs lbl" style="font-size:52px">Minus</div>
  <div id="r-lab" class="abs ctr"><span class="pill">14 €</span></div>
  <div id="r-drop" class="abs" data-layout-allow-overflow>
    <div id="r-stack" class="abs">
      <svg class="sh" width="260" height="230" viewBox="-6 -6 260 230" style="overflow:visible">
        <g stroke="{INK}" stroke-width="6"><rect x="10" y="150" width="228" height="62" rx="12" fill="{GOLD}"/><rect x="18" y="86" width="228" height="62" rx="12" fill="{GOLD}"/><rect x="4" y="22" width="228" height="62" rx="12" fill="{GOLD}"/></g>
      </svg>
    </div>
  </div>
</div></div></div>
""", f"""
    whipIn(tl, '#r-a', 0.06);
    tl.fromTo('#r-adrift', {{scale:1}}, {{scale:1.03, duration:{s17:.3f}, ease:'none'}}, 0);
    tl.fromTo('#r-b', {{x:1100}}, {{x:1100, duration:0.01}}, 0);
    for (let i=0;i<12;i++) tl.fromTo('#r-sf'+i, {{opacity:0}}, {{opacity:0, duration:0.01}}, 0);
    tl.fromTo('#r-from', {{opacity:0}}, {{opacity:0, duration:0.01}}, 0);
    pop(tl, '#r-mon', {L(c, W(16,3)) - 0.05:.3f}, {{from:{{transformOrigin:'0% 50%'}}}});
    for (let i=0;i<12;i++) tl.fromTo('#r-sg'+i, {{y:40, opacity:0}}, {{y:0, opacity:1, duration:0.25, ease:'back.out(2)'}}, {L(c, W(16,3)) - 0.1:.3f} + i*0.03);
    pop(tl, '#r-from', {L(c, W(16,6)) - 0.05:.3f});
    const a0 = {L(c, W(16,6)) + 0.5:.3f}, a1 = {L(c, W(16,13)) + 0.05:.3f};
    for (let i=0;i<12;i++) tl.to('#r-sf'+i, {{opacity:1, duration:0.12, ease:'power2.out'}}, a0 + i*(a1-a0-0.15)/11);
    const n = {{v:0}};
    tl.fromTo(n, {{v:0}}, {{v:170, duration:a1-a0, ease:'power1.inOut', onUpdate:()=>{{ $('#r-num').textContent = euro(n.v); }}}}, a0);
    tl.fromTo('#r-to', {{scale:1}}, {{scale:1.05, duration:0.45, ease:'power3.out'}}, a1);
    shake(tl, '#r-from', {L(c, W(16,9)):.3f}, 10);
    bump(tl, '#r-zl', {L(c, W(16,15)):.3f}, 1.1);
    // Teil B: 14 € pro Monat fallen 12-mal ins Minus-Loch
    whipOut(tl, '#r-a', {s17 - 0.24:.3f});
    tl.set('#r-a', {{autoAlpha:0}}, {s17 + 0.08:.3f});
    tl.set('#r-b', {{autoAlpha:0}}, 0);
    tl.set('#r-b', {{autoAlpha:1}}, {s17 - 0.1:.3f});
    whipIn(tl, '#r-b', {s17 - 0.1:.3f});
    tl.fromTo('#r-bdrift', {{scale:1}}, {{scale:1.02, duration:{SC[c]['exit'] - s17:.3f}, ease:'none'}}, {s17:.3f});
    tl.fromTo('#r-stack', {{y:-260}}, {{y:-260, duration:0.01}}, 0);
    const tt = {L(c, W(17,2)) - 0.05:.3f}, step = 0.33;
    const cnt = {{v:0}};
    tl.fromTo('#r-cnt', {{opacity:0, scale:0.4}}, {{opacity:1, scale:1, duration:0.3, ease:'back.out(1.8)', immediateRender:false}}, tt + 0.25);
    tl.set('#r-cnt', {{opacity:0}}, 0);
    tl.fromTo(cnt, {{v:1}}, {{v:12, duration:11*step, ease:'steps(11)', onUpdate:()=>{{ $('#r-cntt').textContent = Math.min(12, Math.max(1, Math.floor(cnt.v + 1e-6))) + ' von 12'; }}}}, tt + 0.3);
    for (let i=0;i<12;i++) {{
      const t = tt + i*step;
      tl.fromTo('#r-stack', {{y:-260}}, {{y:0, duration:0.1, ease:'power2.out', immediateRender:false}}, t);
      tl.fromTo('#r-stack', {{y:0}}, {{y:520, duration:0.18, ease:'power2.in', immediateRender:false}}, t + 0.13);
      tl.fromTo('#r-hole', {{scaleX:1.07}}, {{scaleX:1, duration:0.2, ease:'power2.out', immediateRender:false}}, t + 0.3);
    }}
    const last = tt + 11*step + 0.3;
    tl.fromTo('#r-cam', {{scale:1}}, {{scale:1.08, duration:0.45, ease:'power3.out'}}, last);
    tl.fromTo('#r-b', {{scale:1, opacity:1}}, {{scale:2.6, opacity:0, duration:0.38, ease:'power3.in', transformOrigin:'50% 50%', immediateRender:false}}, {SC[c]['exit']});
""")

# ================================================================ 7 paragraf (18)
c = "paragraf"
checks = ""
for i in range(6):
    cx = 30 + (i % 3) * 112; cy = 124 + (i // 3) * 132
    checks += f'<rect x="{cx}" y="{cy}" width="96" height="112" rx="14" fill="{PAPER}" stroke="{INK}" stroke-width="5"/><path id="p-ck{i}" d="M{cx+20} {cy+58} L{cx+42} {cy+82} L{cx+78} {cy+30}" pathLength="1" fill="none" stroke="{GREEN}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round" style="stroke-dasharray:1 1"/>'
bubW = tw("Beratung!", "nunito", 64) + 80 + 12
files[c] = scene(c, f"""
#p-law {{ top:306px; }}
#p-law .pill {{ font-family:'Archivo Black'; font-weight:400; font-size:66px; padding:4px 30px 10px; }}
#p-drift {{ transform-origin:504px 760px; }}
#p-figw {{ left:110px; top:470px; transform-origin:50% 100%; }}
#p-arm {{ left:444px; top:640px; transform-origin:12px 12px; }}
#p-calw {{ left:500px; top:490px; transform-origin:50% 50%; }}
#p-cal-h {{ left:6px; top:6px; width:380px; height:92px; text-align:center; font-size:56px; line-height:92px; }}
#p-bub {{ left:{CX - bubW/2:.0f}px; top:968px; transform-origin:20% 0%; }}
#p-bub .b {{ display:inline-block; font-size:64px; background:{PAPER}; border:6px solid {INK}; border-radius:36px; padding:6px 40px 12px; box-shadow:8px 8px 0 {INK}; }}
""", f"""
<div id="p-stage" class="abs full"><div id="p-drift" class="abs full">
  <div id="p-law" class="abs ctr"><span class="pill">§ 504a BGB</span></div>
  <div id="p-figw" class="abs">
    <svg class="sh" width="360" height="480" viewBox="-6 -6 312 412" style="overflow:visible">
      <rect x="0" y="0" width="300" height="400" rx="46" fill="{GOLD}" stroke="{INK}" stroke-width="5.2"/>
      {face(110, 190, 96, 13, 150, 146, 64, "p-f", "neutral", 5.2)}
      <text x="150" y="352" text-anchor="middle" font-family="Archivo Black" font-size="200" fill="{INK}">§</text>
    </svg>
  </div>
  <svg id="p-arm" class="abs" width="220" height="60" viewBox="0 0 220 60" style="overflow:visible"><path d="M12 12 L160 12" stroke="{INK}" stroke-width="18" stroke-linecap="round"/><circle cx="172" cy="12" r="28" fill="{GOLD}" stroke="{INK}" stroke-width="6"/></svg>
  <div id="p-calw" class="abs">
    <svg class="sh" width="392" height="420" viewBox="-6 -6 404 432" style="overflow:visible">
      <rect x="0" y="0" width="392" height="420" rx="26" fill="{SURF}" stroke="{INK}" stroke-width="6"/>
      <path d="M0 26 Q0 0 26 0 H366 Q392 0 392 26 V98 H0 Z" fill="{RED}" stroke="{INK}" stroke-width="6"/>
      <rect x="18" y="-24" width="20" height="48" rx="10" fill="{PAPER}" stroke="{INK}" stroke-width="5"/><rect x="354" y="-24" width="20" height="48" rx="10" fill="{PAPER}" stroke="{INK}" stroke-width="5"/>
      {checks}
    </svg>
    <div id="p-cal-h" class="abs lbl">6 Monate</div>
  </div>
  <div id="p-bub" class="abs"><span class="b lbl">Beratung!</span></div>
</div></div>
""", f"""
    tl.fromTo('#p-drift', {{scale:1}}, {{scale:1.03, duration:{SC[c]['exit']:.3f}, ease:'none'}}, 0);
    tl.fromTo('#p-figw', {{y:600}}, {{y:0, duration:0.42, ease:'back.out(1.4)'}}, 0);
    tl.fromTo('#p-arm', {{rotation:70, opacity:0}}, {{rotation:70, opacity:1, duration:0.2}}, 0.3);
    pop(tl, '#p-law', 0.25);
    tl.fromTo('#p-calw', {{x:600}}, {{x:0, duration:0.42, ease:'back.out(1.4)'}}, 0.45);
    tl.fromTo('#p-bub', {{opacity:0}}, {{opacity:0, duration:0.01}}, 0);
    const c0 = {L(c, W(18,3)):.3f};
    for (let i=0;i<6;i++) tl.fromTo('#p-ck'+i, {{strokeDashoffset:1}}, {{strokeDashoffset:0, duration:0.18, ease:'power2.out'}}, c0 + i*0.19);
    bump(tl, '#p-calw', c0 + 1.2, 1.06);
    mouth(tl, 'p-f', 'neutral', 'frown', {L(c, W(18,5)):.3f});
    hop(tl, '#p-figw', {L(c, W(18,7)):.3f}, 26);
    bump(tl, '#p-law', {L(c, W(18,10)):.3f}, 1.1);
    const hb = {L(c, W(18,13)) - 0.2:.3f};
    tl.to('#p-arm', {{rotation:-55, duration:0.35, ease:'back.out(2)'}}, hb);
    mouth(tl, 'p-f', 'frown', 'smile', hb);
    tl.fromTo('#p-bub', {{scale:0.3, opacity:0}}, {{scale:1, opacity:1, duration:0.35, ease:'back.out(1.8)', immediateRender:false}}, hb + 0.1);
    tl.fromTo('#p-figw', {{scaleY:1}}, {{scaleY:1.05, duration:0.15, ease:'power2.out'}}, hb);
    tl.to('#p-figw', {{scaleY:1, duration:0.3, ease:'back.out(3)'}}, hb + 0.15);
    bump(tl, '#p-bub', {L(c, W(18,14)) + 0.1:.3f}, 1.08);
    whipOut(tl, '#p-stage', {SC[c]['exit'] - 0.22:.3f});
""")

# ================================================================ 8 ausweg (19)
c = "ausweg"
CH_H = 270
zero = 128
stair = f"M24 {CH_H-30} " + " ".join("h116 v-36" for _ in range(6))
zig = f"M24 {CH_H-30} " + " ".join("L{} 56 L{} {}".format(24 + 144 * k + 92, 24 + 144 * k + 132, CH_H - 44) for k in range(5))
def chart(cid, path, col):
    return f'''<svg id="{cid}" class="abs sh" width="768" height="{CH_H}" viewBox="0 0 768 {CH_H}" style="overflow:visible">
  <rect x="3" y="3" width="756" height="{CH_H-6}" rx="24" fill="{PAPER}" stroke="{INK}" stroke-width="6"/>
  <path d="M6 {zero} H756 V{CH_H-30} Q756 {CH_H-6} 732 {CH_H-6} H30 Q6 {CH_H-6} 6 {CH_H-30} Z" fill="{RED}" opacity=".18"/>
  <path d="M6 {zero} H756" stroke="{INK}" stroke-width="5" stroke-dasharray="18 12"/>
  <path id="{cid}-p" d="{path}" pathLength="1" fill="none" stroke="{col}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round" style="stroke-dasharray:1 1"/>
</svg>'''
icon_ok = f'<svg width="70" height="70" viewBox="0 0 64 64"><circle cx="32" cy="32" r="28" fill="{GREEN}" stroke="{INK}" stroke-width="5"/><path d="M18 33 L28 43 L46 22" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg>'
icon_x = f'<svg width="70" height="70" viewBox="0 0 64 64"><circle cx="32" cy="32" r="28" fill="{RED}" stroke="{INK}" stroke-width="5"/><path d="M21 21 L43 43 M43 21 L21 43" stroke="{INK}" stroke-width="7" stroke-linecap="round"/></svg>'
files[c] = scene(c, f"""
.a-lab {{ left:120px; width:768px; height:64px; display:flex; align-items:center; justify-content:center; gap:18px; transform-origin:50% 50%; }}
.a-lab .lbl {{ font-size:58px; }}
#a-lb {{ top:292px; }}
#a-la {{ top:654px; }}
#a-cb {{ left:120px; top:362px; transform-origin:50% 50%; }}
#a-ca {{ left:120px; top:730px; transform-origin:50% 50%; }}
#a-drift {{ transform-origin:504px 300px; }}
""", f"""
<div id="a-stage" class="abs full"><div id="a-drift" class="abs full">
  <div id="a-lb" class="abs a-lab"><span id="a-ib">{icon_ok}</span><span class="lbl">jeden Monat kleiner</span></div>
  {chart("a-cb", stair, GREEN)}
  <div id="a-la" class="abs a-lab"><span id="a-ia">{icon_x}</span><span class="lbl">nur kurz weg</span></div>
  {chart("a-ca", zig, RED)}
</div></div>
""", f"""
    tl.fromTo('#a-drift', {{scale:1}}, {{scale:1.03, duration:{SC[c]['exit']:.3f}, ease:'none'}}, 0);
    pop(tl, '#a-lb', 0.05);
    tl.fromTo('#a-cb', {{y:400, opacity:0}}, {{y:0, opacity:1, duration:0.4, ease:'back.out(1.4)'}}, 0.05);
    tl.fromTo(['#a-la','#a-ca'], {{opacity:0}}, {{opacity:0, duration:0.01}}, 0);
    const b0 = {L(c, 55.5):.3f};
    tl.fromTo('#a-cb-p', {{strokeDashoffset:1}}, {{strokeDashoffset:0, duration:0.8, ease:'power1.inOut'}}, b0);
    bump(tl, '#a-ib', b0 + 0.8, 1.35);
    bump(tl, '#a-cb', {L(c, W(19,6)):.3f}, 1.04);
    bump(tl, '#a-lb', {L(c, W(19,9)):.3f}, 1.08);
    const a0 = {L(c, 57.8):.3f};
    tl.fromTo('#a-la', {{scale:0.4, opacity:0}}, {{scale:1, opacity:1, duration:0.35, ease:'back.out(1.6)', immediateRender:false}}, a0 - 0.3);
    tl.fromTo('#a-ca', {{y:400, opacity:0}}, {{y:0, opacity:1, duration:0.35, ease:'back.out(1.4)', immediateRender:false}}, a0 - 0.3);
    tl.fromTo('#a-ca-p', {{strokeDashoffset:1}}, {{strokeDashoffset:0, duration:0.8, ease:'none'}}, a0);
    bump(tl, '#a-ia', {L(c, W(19,11)):.3f}, 1.35);
    shake(tl, '#a-ca', {L(c, W(19,13)):.3f}, 14);
    shake(tl, '#a-ca', {L(c, W(19,14)) + 0.25:.3f}, 10);
    tl.fromTo('#a-stage', {{scale:1, opacity:1, filter:'blur(0px)'}}, {{scale:0.7, opacity:0, filter:'blur(10px)', duration:0.32, ease:'power3.in', transformOrigin:'50% 45%', immediateRender:false}}, {SC[c]['exit'] - 0.05:.3f});
""")

# ================================================================ 9 schluss (20,21) + Loop zurück auf Frame 0
c = "schluss"
coins_e = ""
for i, x in enumerate((CX - 75 - 150, CX - 75, CX + 75)):
    coins_e += f'<div id="e-k{i}" class="abs" style="left:{x}px;top:530px;width:150px;height:150px"><div id="e-f{i}" class="abs" style="inset:0">{coin_svg(150)}</div><div id="e-b{i}" class="abs" style="inset:0">{coin_svg(150, RED, "pct")}</div></div>'
k_ = L(c, W(21, 3)) - 0.15
m0 = L(c, 64.35)
files[c] = scene(c, f"""
#e-t1 {{ top:310px; font-size:110px; }}
#e-t1 .u {{ display:inline-block; background:{GREEN}; border:6px solid {INK}; border-radius:24px; padding:0 26px 10px; box-shadow:8px 8px 0 {INK}; }}
#e-t2 {{ top:300px; font-size:96px; transform-origin:50% 50%; }}
#e-t2 .r {{ color:{RED}; font-size:130px; -webkit-text-stroke:6px {INK}; paint-order:stroke fill; }}
#e-t0 {{ {HOOK_TITLE_CSS} }}
#e-t0 .r {{ color:{RED}; }}
#e-cam {{ transform-origin:504px 880px; }}
#e-cardw {{ left:{HOOK_CARD['left']}px; top:{HOOK_CARD['top']}px; transform-origin:50% 100%; }}
#e-bal {{ left:{BAL['left']}px; top:{BAL['top']}px; transform-origin:50% 100%; }}
""", f"""
<div id="e-cam" class="abs full">
  <div id="e-t1" class="abs hl ctr"><span class="u">Dein Geld?</span></div>
  <div id="e-t2" class="abs hl ctr"><span id="e-t2a" style="display:inline-block">Ist aber ein</span><br><span class="r" id="e-t2b" style="display:inline-block">Kredit.</span></div>
  <div id="e-t0" class="abs hl ctr">Dein Dispo<br>macht dich<br><span class="r">arm.</span></div>
  {balloon_svg('id="e-bal"')}
  <div id="e-cardw" class="abs">{card("e-c", HOOK_CARD['w'], "smile")}</div>
  {coins_e}
</div>
""", f"""
    tl.fromTo('#e-cardw', {{y:600}}, {{y:0, duration:0.42, ease:'back.out(1.3)'}}, 0.02);
    ['#e-t1','#e-t2','#e-t0','#e-bal'].forEach(s => tl.fromTo(s, {{opacity:0}}, {{opacity:0, duration:0.01}}, 0));
    for (let i=0;i<3;i++) {{
      tl.fromTo('#e-b'+i, {{opacity:0}}, {{opacity:0, duration:0.01}}, 0);
      // Münzen poppen aus der Karte nach oben
      tl.fromTo('#e-k'+i, {{y:260, scale:0.2, opacity:0}}, {{y:0, scale:1, opacity:1, duration:0.4, ease:'back.out(1.8)'}}, 0.45 + i*0.12);
    }}
    hop(tl, '#e-k1', {L(c, W(20,4)):.3f}, 30);
    hop(tl, '#e-cardw', {L(c, W(20,5)):.3f}, 24);
    tl.fromTo('#e-t1', {{scale:0.4, opacity:0}}, {{scale:1, opacity:1, duration:0.35, ease:'back.out(1.6)', immediateRender:false}}, {L(c, W(20,7)) - 0.1:.3f});
    hop(tl, '#e-k0', {L(c, W(20,8)):.3f}, 26); hop(tl, '#e-k2', {L(c, W(20,8)) + 0.08:.3f}, 26);
    const ia = {L(c, W(21,0)) - 0.12:.3f}, k = {k_:.3f};
    tl.to('#e-t1', {{opacity:0, scale:0.8, duration:0.15, ease:'power2.in'}}, ia - 0.1);
    tl.fromTo('#e-t2', {{opacity:0}}, {{opacity:1, duration:0.01, immediateRender:false}}, ia);
    tl.fromTo('#e-t2a', {{opacity:0, y:40}}, {{opacity:1, y:0, duration:0.3, ease:'back.out(1.6)'}}, ia);
    tl.fromTo('#e-t2b', {{scale:2.2, opacity:0}}, {{scale:1, opacity:1, duration:0.22, ease:'power4.in'}}, k);
    for (let i=0;i<3;i++) {{
      const t = k + i*0.07;
      tl.to('#e-k'+i, {{scaleX:0, duration:0.12, ease:'power2.in'}}, t);
      tl.set('#e-f'+i, {{opacity:0}}, t + 0.12);
      tl.set('#e-b'+i, {{opacity:1}}, t + 0.12);
      tl.to('#e-k'+i, {{scaleX:1, duration:0.14, ease:'power2.out'}}, t + 0.12);
    }}
    mouth(tl, 'e-c', 'smile', 'shock', k + 0.15);
    tl.fromTo('#e-cam', {{scale:1}}, {{scale:1.08, duration:0.4, ease:'power3.out'}}, k + 0.2);
    // Loop: Morph zurück ins Frame-0-Layout
    const m0 = {m0:.3f};
    tl.to('#e-cam', {{scale:1, duration:0.4, ease:'power2.inOut'}}, m0);
    tl.to('#e-t2', {{opacity:0, filter:'blur(8px)', duration:0.15, ease:'power2.in'}}, m0);
    tl.fromTo('#e-t0', {{opacity:0, filter:'blur(8px)'}}, {{opacity:1, filter:'blur(0px)', duration:0.18, ease:'power2.out', immediateRender:false}}, m0 + 0.14);
    mouth(tl, 'e-c', 'shock', 'frown', m0 + 0.1);
    tl.to(['#e-k0','#e-k2'], {{x:(i)=> i===0 ? 150 : -150, scale:0.4, opacity:0, duration:0.25, ease:'power2.in'}}, m0);
    tl.to('#e-k1', {{x:{BAL['left'] + 90 - (CX)}, y:{BAL['top'] + 79 - 605}, scale:1.1, duration:0.3, ease:'power2.inOut'}}, m0);
    tl.to('#e-k1', {{opacity:0, duration:0.1}}, m0 + 0.28);
    tl.fromTo('#e-bal', {{opacity:0}}, {{opacity:1, duration:0.1, immediateRender:false}}, m0 + 0.26);
""")

# ================================================================ captions
NUM = {"elf": "11", "elf.": "11.", "drei": "3", "neun": "9", "fünfzehnhundert": "1.500", "hundertsiebzig": "170", "vierzehn": "14", "sechs": "6"}
def wt(w): return NUM.get(w["w"], w["w"])
def is_gold(t): return t.rstrip(".,:") in {"11", "3", "9", "1.500", "170", "14", "6", "Dispo-Spirale"}
CAP_FS = 64; CAP_MAXW = 540; PILL_EXTRA = 2 * 20 + 2 * 5
def gwidth(seg):
    ws = [wt(w) for w in seg]
    return sum(tw(t, "nunito", CAP_FS) + (PILL_EXTRA if is_gold(t) else 0) for t in ws) + tw(" ", "nunito", CAP_FS) * (len(ws) - 1)
groups = []
for n in range(1, 22):
    words = S[n]["words"]; K = len(words)
    best = [0] + [1e9] * K; back = [0] * (K + 1)
    for j in range(1, K + 1):
        for k in range(1, 4):
            i = j - k
            if i < 0: break
            seg = words[i:j]
            if gwidth(seg) > CAP_MAXW and k > 1: continue
            cost = {1: 6, 2: 0, 3: 0.5}[k]
            if j < K and seg[-1]["w"][-1] not in ",:": cost += 2.5
            for w in seg[:-1]:
                if w["w"][-1] in ",:": cost += 3
            if best[i] + cost < best[j]:
                best[j] = best[i] + cost; back[j] = i
    cuts = []; j = K
    while j > 0: cuts.append((back[j], j)); j = back[j]
    for a, b in reversed(cuts):
        groups.append(dict(n=n, words=words[a:b], last=(b == K)))
for g in groups:
    g["start"] = max(0.1, g["words"][0]["start"] - 0.06)
for i, g in enumerate(groups):
    nxt = groups[i + 1]["start"] if i + 1 < len(groups) else TOTAL
    g["end"] = min(S[g["n"]]["end"] + 0.3, nxt) if g["last"] else nxt
cap_html = ""; cap_js = ""
for i, g in enumerate(groups):
    spans = []
    for w in g["words"]:
        t = wt(w)
        spans.append(f'<span class="gp">{t}</span>' if is_gold(t) else f'<span class="w">{t}</span>')
    dur = round(g["end"] - g["start"], 3)
    cap_html += f'    <div id="cap{i}" class="clip cap" data-start="{g["start"]:.3f}" data-duration="{dur}" data-track-index="0"><div class="cin" id="cin{i}">{" ".join(spans)}</div></div>\n'
    cap_js += f"    tl.fromTo('#cin{i}', {{scale:0.86, y:14}}, {{scale:1, y:0, duration:0.16, ease:'back.out(2)'}}, {g['start']:.3f});\n"
CAPL = CX - 276
files["captions"] = f"""<template>
  <style>
    #root {{ position:absolute; inset:0; pointer-events:none; }}
    .cap {{ position:absolute; left:{CAPL}px; width:552px; top:1144px; height:96px; display:flex; align-items:center; justify-content:center; text-align:center; }}
    .cin {{ font-family:'Nunito', sans-serif; font-weight:900; font-size:{CAP_FS}px; line-height:1; color:{INK}; white-space:nowrap; transform-origin:50% 60%; }}
    .cin .w {{ -webkit-text-stroke:12px {PAPER}; paint-order:stroke fill; }}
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
<html lang="de" data-resolution="portrait">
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
    print(f'{g["start"]:6.2f}-{g["end"]:6.2f} {gwidth(g["words"]):5.0f}', " ".join(wt(w) for w in g["words"]))
print("pct", round(pctW), "lab", round(labW), "box170", round(boxW), "spill", round(spW), "pillw", round(PILLW))
