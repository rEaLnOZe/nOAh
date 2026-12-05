#!/usr/bin/env python3
"""Generates index.html, compositions/*.html for Folge 01 (Dispo-Spirale)."""
import json, math, os, re

P = "/home/user/nOAh/kanal/folge01"
os.makedirs(P + "/compositions", exist_ok=True)

INK = "#1D2130"; PAPER = "#F3EDE2"; SURF = "#E6DCCB"; GREEN = "#1E9E6A"
GOLD = "#F2B33D"; RED = "#E5533C"; BLUE = "#5A9BD8"
TOTAL = 65.5

timing = json.load(open(P + "/assets/timing.json"))
S = {s["n"]: s for s in timing["sentences"]}

# ---------------------------------------------------------------- figures
def face(ex1, ex2, ey, r, mx, my, mw, prefix, start="neutral", sw=6):
    """two dot eyes + 4 mouth variants (only `start` visible)."""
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

def card(prefix, width, mouth="neutral", extra_cls=""):
    """Konto-Figur: Bankkarte mit Gesicht. viewBox 436x286."""
    return f'''<svg class="sh {extra_cls}" viewBox="-8 -8 436 286" width="{width}" height="{width*286/436:.0f}">
<rect x="0" y="0" width="420" height="270" rx="34" fill="{BLUE}" stroke="{INK}" stroke-width="6"/>
<rect x="40" y="70" width="84" height="64" rx="12" fill="{GOLD}" stroke="{INK}" stroke-width="6"/>
<path d="M40 102 H124 M82 70 V134" stroke="{INK}" stroke-width="4"/>
<path d="M40 214 H170" stroke="{INK}" stroke-width="8" stroke-linecap="round" opacity=".35"/>
{face(258, 336, 118, 13, 297, 176, 62, prefix, mouth)}
</svg>'''

def bank(prefix, width, mouth="neutral"):
    """Bankgebaeude mit Saeulen und Gesicht. viewBox 380x400."""
    cols = "".join(f'<rect x="{x}" y="178" width="38" height="150" rx="6" fill="{PAPER}" stroke="{INK}" stroke-width="6"/>' for x in (48, 128, 214, 294))
    return f'''<svg class="sh" viewBox="-10 -10 380 400" width="{width}" height="{width*400/380:.0f}">
<path d="M10 128 L180 18 L350 128 Z" fill="{BLUE}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>
<rect x="18" y="128" width="324" height="44" rx="6" fill="{SURF}" stroke="{INK}" stroke-width="6"/>
{cols}
<rect x="6" y="328" width="348" height="40" rx="8" fill="{SURF}" stroke="{INK}" stroke-width="6"/>
{face(150, 210, 80, 10, 180, 106, 40, prefix, mouth)}
</svg>'''

def coin_svg(size, fill=GOLD, mark="euro"):
    if mark == "euro":
        m = f'<path d="M62 34 A22 22 0 1 0 62 66" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/><path d="M28 45 H56 M28 56 H56" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>'
    elif mark == "pct":
        m = f'<circle cx="36" cy="36" r="8" fill="none" stroke="{INK}" stroke-width="6"/><circle cx="64" cy="64" r="8" fill="none" stroke="{INK}" stroke-width="6"/><path d="M66 30 L34 70" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>'
    return f'<svg viewBox="-4 -4 108 108" width="{size}" height="{size}"><circle cx="50" cy="50" r="46" fill="{fill}" stroke="{INK}" stroke-width="6"/><circle cx="50" cy="50" r="34" fill="none" stroke="{INK}" stroke-width="3" opacity=".4"/>{m}</svg>'

COMMON_CSS = f"""
#root {{ position:absolute; inset:0; overflow:hidden; }}
.abs {{ position:absolute; }}
.hl {{ font-family:'Archivo Black', sans-serif; color:{INK}; line-height:1.04; }}
.lbl {{ font-family:'Nunito', sans-serif; font-weight:900; color:{INK}; font-size:52px; line-height:1.15; }}
.ctr {{ left:120px; width:768px; text-align:center; }}
.sh {{ filter: drop-shadow(8px 8px 0 {INK}); overflow:visible; }}
.pill {{ display:inline-block; padding:4px 28px 8px; border:6px solid {INK}; border-radius:999px; background:{GOLD}; box-shadow:8px 8px 0 {INK}; }}
.tab {{ font-variant-numeric: tabular-nums; }}
"""

JS_HELPERS = """
const pop = (tl, sel, t, extra) => tl.fromTo(sel, Object.assign({scale:0.4, opacity:0}, (extra||{}).from||{}), Object.assign({scale:1, opacity:1, duration:0.35, ease:'back.out(1.6)'}, (extra||{}).to||{}), t);
const mouth = (tl, p, from, to, t) => { tl.set('#'+p+'-'+from, {opacity:0}, t); tl.set('#'+p+'-'+to, {opacity:1}, t); };
const euro = v => { const r = Math.round(v); const a = Math.abs(r).toString().replace(/\\B(?=(\\d{3})+(?!\\d))/g, '.'); return (r < 0 ? '\\u2212' : '') + a + ' \\u20ac'; };
const $ = s => document.querySelector(s);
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

# scene table: (id, start, next_start)
scene_starts = [("hook", 0.0), ("minus", S[3]["start"]), ("bank", S[5]["start"]), ("spirale", S[8]["start"]),
                 ("vergleich", S[12]["start"]), ("rechnung", S[16]["start"]), ("paragraf", S[18]["start"]),
                 ("ausweg", S[19]["start"]), ("schluss", S[20]["start"])]
OVER = 0.4
SC = {}
for i, (cid, st) in enumerate(scene_starts):
    nxt = scene_starts[i + 1][1] if i + 1 < len(scene_starts) else TOTAL
    dur = (nxt - st + OVER) if i + 1 < len(scene_starts) else (TOTAL - st)
    SC[cid] = dict(start=round(st, 3), dur=round(dur, 3), exit=round(nxt - st, 3))

def L(cid, t):
    """root time -> local scene time"""
    return round(t - SC[cid]["start"], 3)

def W(n, i):
    return S[n]["words"][i]["start"]

files = {}

# ---------------------------------------------------------------- 1 hook
c = "hook"
files[c] = scene(c, f"""
#h-title {{ top:300px; font-size:104px; }}
#h-arm {{ display:inline-block; color:{RED}; transform-origin:50% 60%; }}
#h-cam {{ left:0; top:640px; width:1080px; height:470px; transform-origin:504px 300px; }}
#h-balloon {{ left:560px; top:0px; transform-origin:50% 100%; }}
#h-card {{ left:304px; top:185px; }}
""", f"""
<div id="h-stage" class="abs" style="inset:0">
  <div id="h-title" class="abs hl ctr">Dein Dispo<br>macht dich<br><span id="h-arm">arm.</span></div>
  <div id="h-cam" class="abs">
    <svg id="h-balloon" class="abs sh" viewBox="0 0 200 210" width="200" height="210">
      <path d="M100 156 C 90 180, 60 172, 44 208" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>
      <path d="M90 166 L110 166 L100 150 Z" fill="{RED}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>
      <circle cx="100" cy="80" r="74" fill="{RED}" stroke="{INK}" stroke-width="6"/>
      <rect x="58" y="70" width="84" height="20" rx="10" fill="{PAPER}" stroke="{INK}" stroke-width="5"/>
    </svg>
    <div id="h-card" class="abs">{card("h-c", 400, "frown")}</div>
  </div>
</div>
""", f"""
    tl.to('#h-arm', {{scale:1.2, duration:0.12, ease:'power2.out'}}, {W(1,4):.3f});
    tl.to('#h-arm', {{scale:1, duration:0.3, ease:'back.out(2)'}}, {W(1,4)+0.12:.3f});
    mouth(tl, 'h-c', 'frown', 'shock', {W(2,0):.3f});
    tl.fromTo('#h-cam', {{scale:1}}, {{scale:1.08, duration:0.5, ease:'power3.out'}}, {W(2,0):.3f});
    const wob = [9,-8,6,-4,0];
    wob.forEach((r,i) => tl.to('#h-balloon', {{rotation:r, duration:0.18, ease:'sine.inOut'}}, {W(2,0)+0.05:.3f} + i*0.18));
    tl.fromTo('#h-stage', {{x:0, filter:'blur(0px)'}}, {{x:-1100, filter:'blur(10px)', duration:0.3, ease:'power3.in', immediateRender:false}}, {SC[c]['exit'] - 0.22:.3f});
""")

# ---------------------------------------------------------------- 2 minus (sentences 3,4)
c = "minus"
def day_x(d):  # strip left 140 width 728
    return 140 + 728 * (d - 0.5) / 30
ticks = "".join(f'<div class="abs" style="left:{648*i/30-1.5:.1f}px;top:0;width:3px;height:16px;background:{INK};opacity:.45"></div>' for i in range(1, 30))
b4 = L(c, S[4]["start"])
files[c] = scene(c, f"""
#m-klabel {{ top:300px; }}
#m-bal {{ top:368px; font-size:150px; transform-origin:50% 50%; }}
#m-cardw {{ left:354px; top:560px; transform-origin:50% 100%; }}
#m-strip {{ left:120px; top:880px; width:660px; height:64px; border:6px solid {INK}; border-radius:32px; background:{PAPER}; overflow:hidden; box-shadow:8px 8px 0 {INK}; }}
#m-fill {{ left:0; top:0; width:100%; height:100%; background:{GOLD}; transform-origin:0 50%; }}
#m-d1 {{ left:128px; top:772px; }}
#m-d30 {{ left:722px; top:772px; }}
#m-mk {{ left:0; top:944px; width:240px; text-align:center; }}
#m-mk .pill {{ font-size:52px; padding:0 24px 4px; }}
#m-sheet {{ left:262px; top:330px; width:484px; height:720px; background:{SURF}; border:6px solid {INK}; border-radius:28px; box-shadow:8px 8px 0 {INK}; }}
#m-r1 {{ left:48px; top:262px; font-size:60px; }}
#m-r2 {{ left:48px; top:440px; font-size:60px; }}
.m-line {{ left:48px; width:376px; height:6px; background:{INK}; opacity:.35; border-radius:3px; }}
.m-strike {{ left:36px; height:12px; background:{RED}; border-radius:6px; transform-origin:0 50%; border:3px solid {INK}; }}
#m-pen {{ left:0; top:0; }}
""", f"""
<div id="m-a" class="abs" style="inset:0">
  <div id="m-klabel" class="abs lbl ctr">Kontostand</div>
  <div id="m-bal" class="abs hl ctr tab">230 €</div>
  <div id="m-cardw" class="abs">{card("m-c", 300, "neutral")}</div>
  <div id="m-d1" class="abs lbl">1</div>
  <div id="m-d30" class="abs lbl">30</div>
  <div id="m-strip" class="abs"><div id="m-fill" class="abs"></div><div class="abs" style="inset:0">{ticks}</div></div>
  <div id="m-mk" class="abs">
    <svg width="44" height="30" viewBox="0 0 44 30" style="display:block;margin:0 auto"><path d="M22 3 L41 27 L3 27 Z" fill="{INK}"/></svg>
    <span class="pill lbl" id="m-day">Tag 5</span>
  </div>
</div>
<div id="m-b" class="abs" style="inset:0">
  <div id="m-sheet" class="abs">
    <svg class="abs" style="left:132px;top:44px" width="220" height="150" viewBox="0 0 220 150">{face(70, 150, 60, 13, 110, 112, 60, "m-f", "neutral")}</svg>
    <div id="m-r1" class="abs lbl">Antrag</div>
    <div class="abs m-line" style="top:352px"></div>
    <div id="m-r2" class="abs lbl">Unterschrift</div>
    <div class="abs m-line" style="top:530px"></div>
    <div id="m-s1" class="abs m-strike" style="top:300px;width:236px"></div>
    <div id="m-s2" class="abs m-strike" style="top:478px;width:386px"></div>
    <div class="abs" style="left:48px;top:600px;width:376px;height:6px;border-top:6px dashed {INK};opacity:.5"></div>
    <div id="m-penw" class="abs" style="left:40px;top:306px">
      <svg id="m-pen" class="abs sh" width="60" height="250" viewBox="0 0 60 250" style="left:-6px;top:-246px;transform-origin:6px 246px">
        <path d="M8 246 L2 214 L22 214 Z" fill="{INK}"/>
        <rect x="2" y="40" width="40" height="176" rx="6" fill="{GOLD}" stroke="{INK}" stroke-width="6" transform="rotate(0)"/>
        <rect x="2" y="8" width="40" height="36" rx="10" fill="{RED}" stroke="{INK}" stroke-width="6"/>
      </svg>
    </div>
  </div>
</div>
""", f"""
    // part A: entrance (whip from right)
    tl.fromTo('#m-a', {{x:1100, filter:'blur(10px)'}}, {{x:0, filter:'blur(0px)', duration:0.42, ease:'power3.out'}}, 0.06);
    tl.fromTo('#m-b', {{opacity:0}}, {{opacity:0, duration:0.01}}, 0);
    const dx = d => 120 + 660*(d-0.5)/30 - 120;
    const day = {{d:5}};
    tl.fromTo('#m-mk', {{x:dx(5)}}, {{x:dx(24), duration:3.0, ease:'power1.inOut'}}, 0.4);
    tl.fromTo('#m-fill', {{scaleX:4.5/30}}, {{scaleX:23.5/30, duration:3.0, ease:'power1.inOut'}}, 0.4);
    tl.fromTo(day, {{d:5}}, {{d:24, duration:3.0, ease:'power1.inOut', onUpdate:()=>{{ $('#m-day').textContent = 'Tag ' + Math.round(day.d); }}}}, 0.4);
    const bal = {{v:230}};
    const t0 = {L(c, W(3,7)) - 0.9:.3f}, t1 = {L(c, W(3,11)):.3f};
    tl.fromTo(bal, {{v:230}}, {{v:-180, duration:t1-t0, ease:'none', onUpdate:()=>{{ $('#m-bal').textContent = euro(bal.v); }}}}, t0);
    tl.set('#m-bal', {{color:'{RED}'}}, t0 + (t1-t0)*230/410);
    tl.to('#m-fill', {{backgroundColor:'{RED}', duration:0.3}}, t1 - 0.2);
    mouth(tl, 'm-c', 'neutral', 'frown', t0);
    mouth(tl, 'm-c', 'frown', 'shock', t1);
    tl.fromTo('#m-cardw', {{y:0, rotation:0}}, {{y:-46, rotation:-6, duration:0.16, ease:'power2.out'}}, t1);
    tl.to('#m-cardw', {{y:0, rotation:0, duration:0.35, ease:'back.out(2.5)'}}, t1 + 0.16);
    tl.fromTo('#m-bal', {{scale:1}}, {{scale:1.08, duration:0.4, ease:'power3.out'}}, t1);
    // part A out, part B (form) in
    tl.fromTo('#m-a', {{scale:1, opacity:1, filter:'blur(0px)'}}, {{opacity:0, scale:0.9, filter:'blur(8px)', duration:0.25, ease:'power3.in', immediateRender:false}}, {b4 - 0.22:.3f});
    tl.fromTo('#m-b', {{opacity:0, y:320}}, {{opacity:1, y:0, duration:0.38, ease:'back.out(1.6)', immediateRender:false}}, {b4:.3f});
    tl.fromTo('#m-pen', {{rotation:28}}, {{rotation:28, duration:0.01}}, 0);
    const s1 = {L(c, W(4,1)) - 0.05:.3f}, s2 = {L(c, W(4,3)) - 0.05:.3f};
    tl.fromTo('#m-s1', {{scaleX:0}}, {{scaleX:1, duration:0.4, ease:'power2.inOut'}}, s1);
    tl.fromTo('#m-penw', {{x:0, y:0}}, {{x:236, y:0, duration:0.4, ease:'power2.inOut'}}, s1);
    tl.to('#m-penw', {{x:0, y:178, duration:0.3, ease:'power2.inOut'}}, s1 + 0.45);
    tl.fromTo('#m-s2', {{scaleX:0}}, {{scaleX:1, duration:0.5, ease:'power2.inOut'}}, s2);
    tl.to('#m-penw', {{x:386, duration:0.5, ease:'power2.inOut'}}, s2);
    mouth(tl, 'm-f', 'neutral', 'smile', s1);
    // pen strikes itself out and drops
    tl.to('#m-pen', {{rotation:120, y:160, opacity:0, duration:0.45, ease:'power3.in'}}, s2 + 0.6);
    tl.fromTo('#m-b', {{x:0, filter:'blur(0px)'}}, {{x:-1100, filter:'blur(10px)', duration:0.3, ease:'power3.in', immediateRender:false}}, {SC[c]['exit'] - 0.22:.3f});
""")

# ---------------------------------------------------------------- 3 bank (5,6,7)
c = "bank"
s6 = L(c, S[6]["start"]); s7 = L(c, S[7]["start"])
coins3 = "".join(f'<div id="b-c{i}" class="abs b-coin" style="left:250px;top:560px">{coin_svg(90)}</div>' for i in range(3))
gold5 = "".join(f'<div id="b-g{i}" class="abs" style="left:{300+i*70 - (35 if i%2 else 0)}px;top:{930 - (i%2)*24}px">{coin_svg(96)}</div>' for i in range(5))
files[c] = scene(c, f"""
#b-bankw {{ left:110px; top:330px; transform-origin:50% 100%; }}
#b-cardw {{ left:574px; top:510px; transform-origin:50% 50%; }}
#b-bal {{ top:770px; font-size:120px; color:{RED}; transform-origin:50% 50%; }}
#b-hole {{ left:284px; top:950px; width:440px; height:110px; transform-origin:50% 50%; }}
#b-pct {{ top:360px; font-size:290px; color:{RED}; -webkit-text-stroke:8px {INK}; paint-order:stroke fill; transform-origin:50% 50%; letter-spacing:-6px; }}
#b-lab {{ top:720px; }}
#b-lab .pill {{ font-size:56px; }}
""", f"""
<div id="b-stage" class="abs" style="inset:0">
  <div id="b-dim" class="abs" style="inset:0">
    <svg id="b-hole" class="abs" viewBox="0 0 440 110"><ellipse cx="220" cy="55" rx="214" ry="49" fill="{INK}" stroke="{INK}" stroke-width="6"/><ellipse id="b-holefill" cx="220" cy="60" rx="200" ry="40" fill="{GOLD}" stroke="{INK}" stroke-width="5"/></svg>
    {gold5}
    <div id="b-bankw" class="abs">{bank("b-k", 330, "neutral")}</div>
    {coins3}
    <div id="b-cardw" class="abs">{card("b-c", 300, "frown")}</div>
    <div id="b-bal" class="abs hl ctr tab">−180 €</div>
  </div>
  <div id="b-pct" class="abs hl ctr">11 %</div>
  <div id="b-lab" class="abs ctr"><span class="pill lbl">Ø Dispozins 2026</span></div>
</div>
""", f"""
    tl.fromTo('#b-bankw', {{x:-520, opacity:1}}, {{x:0, duration:0.4, ease:'back.out(1.4)'}}, 0);
    tl.fromTo('#b-cardw', {{x:520}}, {{x:0, duration:0.4, ease:'back.out(1.4)'}}, 0.08);
    pop(tl, '#b-bal', 0.2);
    tl.fromTo('#b-hole', {{scaleX:0}}, {{scaleX:1, duration:0.35, ease:'back.out(1.6)'}}, 0.25);
    tl.fromTo('#b-holefill', {{scale:0, transformOrigin:'50% 50%'}}, {{scale:0, duration:0.01}}, 0);
    for (let i=0;i<5;i++) tl.fromTo('#b-g'+i, {{y:-760, opacity:0}}, {{y:-760, opacity:0, duration:0.01}}, 0);
    // bank pushes coins into the account
    mouth(tl, 'b-k', 'neutral', 'smile', 0.5);
    tl.fromTo('#b-bankw', {{scaleX:1, scaleY:1}}, {{scaleX:1.06, scaleY:0.94, duration:0.15, ease:'power2.out'}}, 0.55);
    tl.to('#b-bankw', {{scaleX:1, scaleY:1, duration:0.3, ease:'back.out(3)'}}, 0.7);
    for (let i=0;i<3;i++) {{
      const t = 0.62 + i*0.16;
      tl.fromTo('#b-c'+i, {{x:0, y:0, scale:0.4, opacity:0}}, {{opacity:1, scale:1, duration:0.12}}, t);
      tl.to('#b-c'+i, {{x:430, duration:0.55, ease:'power2.inOut'}}, t);
      tl.to('#b-c'+i, {{keyframes:[{{y:-170, duration:0.27, ease:'power2.out'}},{{y:0, duration:0.28, ease:'power2.in'}}]}}, t);
      tl.to('#b-c'+i, {{scale:0.2, opacity:0, duration:0.12, ease:'power2.in'}}, t + 0.55);
    }}
    tl.fromTo('#b-cardw', {{scale:1}}, {{scale:1.1, duration:0.12, ease:'power2.out'}}, 1.2);
    tl.to('#b-cardw', {{scale:1, duration:0.3, ease:'back.out(3)'}}, 1.32);
    // 11 % slams in
    tl.to('#b-dim', {{opacity:0.08, duration:0.25, ease:'power2.out'}}, {s6:.3f});
    const slam = {L(c, W(6,2)) - 0.18:.3f};
    tl.fromTo('#b-pct', {{scale:2.6, opacity:0}}, {{scale:1, opacity:1, duration:0.2, ease:'power4.in'}}, slam);
    tl.fromTo('#b-stage', {{x:0}}, {{keyframes:[{{x:-18,duration:0.05}},{{x:14,duration:0.05}},{{x:-8,duration:0.05}},{{x:0,duration:0.06}}]}}, slam + 0.2);
    tl.fromTo('#b-pct', {{rotation:0}}, {{rotation:0, duration:0.01}}, 0);
    pop(tl, '#b-lab', slam + 0.35);
    tl.fromTo('#b-pct', {{color:'{RED}'}}, {{scale:1.08, duration:0.6, ease:'power2.out'}}, slam + 0.25);
    // 11 % retreats into a corner badge
    const back = {s7 - 0.35:.3f};
    tl.to('#b-lab', {{opacity:0, scale:0.8, duration:0.18, ease:'power2.in'}}, back);
    tl.to('#b-pct', {{scale:0.32, x:270, y:-200, duration:0.45, ease:'power3.inOut'}}, back);
    tl.to('#b-dim', {{opacity:1, duration:0.3, ease:'power2.out'}}, back + 0.15);
    // salary coins fill the hole
    const g0 = {L(c, W(7,3)) - 0.25:.3f};
    for (let i=0;i<5;i++) {{
      tl.fromTo('#b-g'+i, {{y:-760, opacity:1}}, {{y:0, opacity:1, duration:0.42, ease:'power2.in', immediateRender:false}}, g0 + i*0.2);
    }}
    tl.to('#b-holefill', {{scale:1, duration:0.9, ease:'power2.out'}}, g0 + 0.3);
    const bal = {{v:-180}};
    const t1 = {L(c, W(7,7)):.3f};
    tl.fromTo(bal, {{v:-180}}, {{v:0, duration:t1-g0-0.1, ease:'power1.in', onUpdate:()=>{{ $('#b-bal').textContent = euro(bal.v); }}}}, g0 + 0.1);
    const plus = {{p:0}};
    tl.fromTo(plus, {{p:0}}, {{p:1, duration:0.05, onUpdate:()=>{{ if (plus.p > 0.5) $('#b-bal').textContent = 'im Plus'; else $('#b-bal').textContent = euro(bal.v); }}}}, t1);
    tl.to('#b-bal', {{color:'{INK}', duration:0.01}}, t1);
    tl.fromTo('#b-bal', {{backgroundColor:'rgba(30,158,106,0)'}}, {{backgroundColor:'rgba(30,158,106,0)', duration:0.01}}, 0);
    tl.fromTo('#b-bal', {{scale:1}}, {{scale:1.08, duration:0.4, ease:'power3.out'}}, t1);
    mouth(tl, 'b-c', 'frown', 'smile', t1);
    tl.fromTo('#b-stage', {{scale:1, opacity:1, filter:'blur(0px)'}}, {{scale:0.6, opacity:0, filter:'blur(12px)', duration:0.35, ease:'power3.in', immediateRender:false}}, {SC[c]['exit']});
""")

# ---------------------------------------------------------------- 4 spirale (8,9,10,11)
c = "spirale"
s9 = L(c, S[9]["start"]); s10 = L(c, S[10]["start"]); s11 = L(c, S[11]["start"])
pts = []
turns = 3.1; N = 220; R = 236
for i in range(N + 1):
    f = i / N
    th = math.pi + f * turns * 2 * math.pi
    r = R * (1 - f) + 14
    pts.append((260 + r * math.cos(th), 260 + r * math.sin(th)))
spiral_d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
ticks2 = "".join(f'<div class="abs" style="left:{648*i/30-1.5:.1f}px;top:0;width:3px;height:20px;background:{INK};opacity:.45"></div>' for i in range(1, 30))
files[c] = scene(c, f"""
#s-bankw {{ left:120px; top:380px; }}
#s-cardw {{ left:574px; top:500px; }}
#s-coins {{ left:600px; top:340px; width:260px; text-align:center; }}
#s-coins .pill {{ background:{RED}; font-size:52px; padding:0 22px 4px; }}
#s-mon {{ top:560px; }}
#s-strip {{ left:120px; top:680px; width:660px; height:90px; border:6px solid {INK}; border-radius:45px; background:{GOLD}; overflow:hidden; box-shadow:8px 8px 0 {INK}; transform-origin:0 50%; }}
#s-red {{ left:0; top:0; width:100%; height:100%; background:{RED}; transform-origin:100% 50%; }}
#s-mk {{ left:0; top:790px; width:260px; text-align:center; }}
#s-mk .pill {{ font-size:56px; padding:0 24px 4px; }}
#s-spw {{ left:244px; top:360px; width:520px; height:520px; }}
#s-pill {{ top:930px; }}
#s-pill .pill {{ font-family:'Archivo Black'; font-weight:400; font-size:66px; padding:6px 30px 10px; }}
#s-c {{ left:0; top:0; width:1080px; height:1100px; transform-origin:504px 700px; }}
""", f"""
<div id="s-a" class="abs" style="inset:0">
  <div id="s-bankw" class="abs">{bank("s-k", 300, "neutral")}</div>
  <div id="s-cardw" class="abs">{card("s-c", 300, "neutral")}</div>
  <div id="s-coins" class="abs">
    <div style="height:90px;position:relative">
      <div class="abs" style="left:40px;top:0">{coin_svg(80)}</div><div class="abs" style="left:96px;top:-14px">{coin_svg(80)}</div><div class="abs" style="left:152px;top:0">{coin_svg(80)}</div>
    </div>
    <span class="pill lbl">Zinsen</span>
  </div>
</div>
<div id="s-b" class="abs" style="inset:0">
  <div id="s-mon" class="abs lbl ctr">nächster Monat</div>
  <div id="s-strip" class="abs"><div id="s-red" class="abs"></div><div class="abs" style="inset:0">{ticks2}</div></div>
  <div id="s-mk" class="abs">
    <svg width="44" height="30" viewBox="0 0 44 30" style="display:block;margin:0 auto"><path d="M22 3 L41 27 L3 27 Z" fill="{INK}"/></svg>
    <span class="pill lbl" id="s-day">Tag 24</span>
  </div>
</div>
<div id="s-c" class="abs">
  <svg id="s-spw" class="abs" viewBox="0 0 520 520"><path id="s-sp" d="{spiral_d}" pathLength="1" fill="none" stroke="{RED}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round" style="stroke-dasharray:1 1"/><circle id="s-dot" cx="260" cy="260" r="20" fill="{INK}"/></svg>
  <div id="s-pill" class="abs ctr"><span class="pill">Dispo-Spirale</span></div>
</div>
""", f"""
    pop(tl, '#s-bankw', 0, {{from:{{y:60}}, to:{{y:0}}}});
    pop(tl, '#s-cardw', 0.1, {{from:{{y:60}}, to:{{y:0}}}});
    pop(tl, '#s-coins', 0.35);
    const fly = {L(c, W(8,4)) - 0.25:.3f};
    tl.to('#s-coins', {{x:-470, duration:0.6, ease:'power2.inOut'}}, fly);
    tl.to('#s-coins', {{keyframes:[{{y:-90, duration:0.3, ease:'power2.out'}},{{y:60, duration:0.3, ease:'power2.in'}}]}}, fly);
    tl.to('#s-coins', {{scale:0.3, opacity:0, duration:0.15, ease:'power2.in'}}, fly + 0.55);
    mouth(tl, 's-c', 'neutral', 'frown', fly + 0.1);
    mouth(tl, 's-k', 'neutral', 'smile', fly + 0.6);
    tl.fromTo('#s-bankw', {{scale:1}}, {{scale:1.08, duration:0.12, ease:'power2.out'}}, fly + 0.62);
    tl.to('#s-bankw', {{scale:1, duration:0.3, ease:'back.out(3)'}}, fly + 0.74);
    tl.fromTo('#s-a', {{scale:1, opacity:1, filter:'blur(0px)'}}, {{opacity:0, scale:0.8, filter:'blur(8px)', duration:0.25, ease:'power3.in', immediateRender:false}}, {s9 - 0.25:.3f});
    // calendar strip
    tl.fromTo('#s-b', {{opacity:0, scale:0.7}}, {{opacity:1, scale:1, duration:0.38, ease:'back.out(1.6)'}}, {s9:.3f});
    const dx = d => 120 + 660*(d-0.5)/30 - 130;
    const day = {{d:24}};
    const upd = () => {{ $('#s-day').textContent = 'Tag ' + Math.round(day.d); }};
    tl.fromTo('#s-mk', {{x:dx(24)}}, {{x:dx(24), duration:0.01}}, 0);
    tl.fromTo('#s-red', {{scaleX:6.5/30}}, {{scaleX:6.5/30, duration:0.01}}, 0);
    const m1 = {L(c, W(9,8)) - 0.3:.3f}, m2 = {L(c, W(10,3)) - 0.3:.3f};
    tl.to('#s-mk', {{x:dx(21), duration:0.5, ease:'power3.inOut'}}, m1);
    tl.to('#s-red', {{scaleX:9.5/30, duration:0.5, ease:'power3.inOut'}}, m1);
    tl.fromTo(day, {{d:24}}, {{d:21, duration:0.5, ease:'power3.inOut', onUpdate:upd}}, m1);
    tl.to('#s-mk', {{x:dx(17), duration:0.5, ease:'power3.inOut'}}, m2);
    tl.to('#s-red', {{scaleX:13.5/30, duration:0.5, ease:'power3.inOut'}}, m2);
    tl.to(day, {{d:17, duration:0.5, ease:'power3.inOut', onUpdate:upd}}, m2);
    tl.to('#s-red', {{scaleX:1, duration:0.4, ease:'power2.inOut'}}, m2 + 0.55);
    // spiral grows out of the strip
    const sp = {s11:.3f};
    tl.to('#s-strip', {{scaleX:0.15, opacity:0, duration:0.35, ease:'power3.in'}}, sp - 0.1);
    tl.to(['#s-mk','#s-mon'], {{opacity:0, y:30, duration:0.2, ease:'power2.in'}}, sp - 0.1);
    tl.fromTo('#s-sp', {{strokeDashoffset:1}}, {{strokeDashoffset:0, duration:0.95, ease:'power2.inOut'}}, sp + 0.1);
    tl.fromTo('#s-spw', {{rotation:-120, transformOrigin:'50% 50%'}}, {{rotation:0, duration:1.1, ease:'power2.out'}}, sp + 0.1);
    pop(tl, '#s-dot', sp + 0.95, {{from:{{transformOrigin:'50% 50%'}}}});
    const nm = {L(c, W(11,3)) - 0.05:.3f};
    pop(tl, '#s-pill', nm);
    tl.fromTo('#s-c', {{scale:1}}, {{scale:1.08, duration:0.5, ease:'power3.out'}}, nm + 0.2);
""")

# ---------------------------------------------------------------- 5 vergleich (12-15)
c = "vergleich"
rows = [("EZB-Leitzins", 2.65, GREEN, 13, 8, "2,65"), ("Ø Ratenkredit", 8.9, BLUE, 14, 2, "8,9"), ("Ø Dispo", 11.3, RED, 15, 2, "11,3")]
rows_html = ""
for i, (name, v, col, n, wi, txt) in enumerate(rows):
    top = 420 + i * 196
    rows_html += f'''
  <div id="v-r{i}" class="abs" style="left:120px;top:{top}px;width:660px;height:180px;transform-origin:0 70%">
    <div id="v-n{i}" class="abs lbl" style="left:0;top:0;font-size:56px;transform-origin:0 50%">{name}</div>
    <div id="v-v{i}" class="abs hl tab" style="right:0;top:2px;font-size:64px;text-align:right;transform-origin:100% 50%">{txt} %</div>
    <div class="abs" style="left:0;top:84px;width:652px;height:76px;border:6px solid {INK};border-radius:38px;background:{PAPER};overflow:hidden;box-shadow:8px 8px 0 {INK}" id="v-t{i}">
      <div id="v-f{i}" class="abs" style="left:0;top:0;width:100%;height:100%;background:{col};transform-origin:0 50%;border-right:6px solid {INK}"></div>
    </div>
  </div>'''
files[c] = scene(c, f"""
#v-panel {{ inset:0; background:{SURF}; }}
#v-title {{ top:300px; }}
#v-cardw {{ left:170px; top:990px; transform-origin:50% 50%; }}
#v-bankw {{ left:700px; top:968px; }}
""", f"""
<div id="v-stage" class="abs" style="inset:0">
  <div id="v-panel" class="abs"></div>
  <div id="v-title" class="abs lbl ctr" style="font-size:60px">Zinsen pro Jahr</div>
  {rows_html}
  <div id="v-cardw" class="abs">{card("v-c", 190, "neutral")}</div>
  <div id="v-bankw" class="abs">{bank("v-k", 130, "smile")}</div>
</div>
""", f"""
    tl.fromTo('#v-panel', {{clipPath:'inset(0% 100% 0% 0%)'}}, {{clipPath:'inset(0% 0% 0% 0%)', duration:0.42, ease:'power2.inOut'}}, 0);
    pop(tl, '#v-title', 0.35);
    for (let i=0;i<3;i++) {{
      tl.fromTo('#v-t'+i, {{scaleX:0, transformOrigin:'0% 50%'}}, {{scaleX:1, duration:0.4, ease:'back.out(1.4)'}}, 0.55 + i*0.12);
      tl.fromTo('#v-f'+i, {{scaleX:0}}, {{scaleX:0, duration:0.01}}, 0);
      tl.fromTo('#v-n'+i, {{opacity:0}}, {{opacity:0, duration:0.01}}, 0);
      tl.fromTo('#v-v'+i, {{opacity:0}}, {{opacity:0, duration:0.01}}, 0);
    }}
    pop(tl, '#v-cardw', 0.9);
    pop(tl, '#v-bankw', {L(c, W(13,1)) - 0.1:.3f});
    const vals = [2.65, 8.9, 11.3], dec = [2,1,1];
    const fmt = (v,d) => v.toFixed(d).replace('.', ',') + ' %';
    const grow = (i, tn, t0, t1, ease) => {{
      tl.fromTo('#v-n'+i, {{opacity:0, x:-40}}, {{opacity:1, x:0, duration:0.35, ease:'back.out(1.6)', immediateRender:false}}, tn);
      tl.fromTo('#v-f'+i, {{scaleX:0}}, {{scaleX:vals[i]/12, duration:t1-t0, ease:ease, immediateRender:false}}, t0);
      tl.fromTo('#v-v'+i, {{opacity:0}}, {{opacity:1, duration:0.15, immediateRender:false}}, t0);
      const o = {{v:0}};
      tl.fromTo(o, {{v:0}}, {{v:vals[i], duration:t1-t0, ease:ease, onUpdate:()=>{{ $('#v-v'+i).textContent = fmt(o.v, dec[i]); }}}}, t0);
      tl.fromTo('#v-v'+i, {{scale:1}}, {{scale:1.12, duration:0.12, ease:'power2.out', immediateRender:false}}, t1);
      tl.to('#v-v'+i, {{scale:1, duration:0.3, ease:'back.out(2)'}}, t1 + 0.12);
    }};
    grow(0, {L(c, W(13,8)) - 0.1:.3f}, {L(c, W(13,8)) + 0.1:.3f}, {L(c, W(13,11)) + 0.1:.3f}, 'power2.out');
    grow(1, {L(c, W(14,2)) - 0.1:.3f}, {L(c, W(14,6)):.3f}, {L(c, W(14,7)) + 0.1:.3f}, 'power2.out');
    const d3 = {L(c, W(15,2)) - 0.05:.3f}, e3 = {L(c, W(15,3)) + 0.05:.3f};
    grow(2, d3, d3 + 0.1, e3, 'power4.out');
    tl.fromTo('#v-v2', {{scale:1}}, {{scale:1.3, duration:0.45, ease:'power3.out', immediateRender:false}}, e3 + 0.45);
    tl.fromTo('#v-t2', {{x:0}}, {{keyframes:[{{x:-12,duration:0.05}},{{x:10,duration:0.05}},{{x:-5,duration:0.05}},{{x:0,duration:0.05}}]}}, e3);
    mouth(tl, 'v-c', 'neutral', 'shock', e3);
    tl.fromTo('#v-cardw', {{scale:1}}, {{scale:0.55, duration:0.45, ease:'back.in(1.4)'}}, e3);
    tl.fromTo('#v-stage', {{x:0, filter:'blur(0px)'}}, {{x:-1100, filter:'blur(10px)', duration:0.3, ease:'power3.in', immediateRender:false}}, {SC[c]['exit'] - 0.22:.3f});
""")

# ---------------------------------------------------------------- 6 rechnung (16,17)
c = "rechnung"
s17 = L(c, S[17]["start"])
segs = "".join(f'<div id="r-sg{i}" class="abs" style="left:{i*58}px;top:0;width:50px;height:70px;border:5px solid {INK};border-radius:12px;background:{PAPER};overflow:hidden"><div id="r-sf{i}" class="abs" style="inset:0;background:{GOLD}"></div></div>' for i in range(12))
pips = "".join(f'<div id="r-p{i}" class="abs" style="left:{i*46}px;top:0;width:34px;height:34px;border:5px solid {INK};border-radius:50%;background:{PAPER}"></div>' for i in range(12))
files[c] = scene(c, f"""
#r-ex {{ top:300px; }}
#r-ex .pill {{ background:{SURF}; font-size:48px; padding:0 24px 4px; }}
#r-from {{ left:120px; top:410px; font-size:104px; color:{RED}; -webkit-text-stroke:5px {INK}; paint-order:stroke fill; }}
#r-arrow {{ left:126px; top:572px; width:760px; height:80px; }}
#r-mon {{ left:120px; top:664px; }}
#r-zl {{ left:120px; top:736px; font-size:56px; }}
#r-to {{ left:120px; top:812px; width:660px; text-align:right; transform-origin:100% 50%; }}
#r-to .box {{ display:inline-block; font-size:140px; background:{GOLD}; border:6px solid {INK}; border-radius:28px; padding:4px 30px 14px; box-shadow:8px 8px 0 {INK}; }}
#r-tt {{ top:310px; font-size:96px; transform-origin:50% 50%; }}
#r-drop {{ left:284px; top:430px; width:440px; height:556px; overflow:hidden; }}
#r-stack {{ left:96px; top:0; width:248px; }}
#r-hole {{ left:264px; top:930px; }}
#r-pips {{ left:232px; top:1066px; width:548px; height:40px; }}
""", f"""
<div id="r-a" class="abs" style="inset:0">
  <div id="r-ex" class="abs ctr"><span class="pill lbl">Beispielrechnung</span></div>
  <div id="r-from" class="abs hl tab">−1.500 €</div>
  <div id="r-arrow" class="abs">{segs}<svg class="abs" style="left:700px;top:-6px" width="60" height="82" viewBox="0 0 60 82"><path d="M6 6 L54 41 L6 76 Z" fill="{INK}"/></svg></div>
  <div id="r-mon" class="abs lbl">12 Monate</div>
  <div id="r-zl" class="abs lbl">Zinsen</div>
  <div id="r-to" class="abs"><span class="box hl tab" id="r-num">0 €</span></div>
</div>
<div id="r-b" class="abs" style="inset:0">
  <div id="r-tt" class="abs hl ctr">14 € / Monat</div>
  <svg id="r-hole" class="abs" width="480" height="120" viewBox="0 0 480 120"><ellipse cx="240" cy="60" rx="232" ry="52" fill="{INK}"/><ellipse cx="240" cy="60" rx="232" ry="52" fill="none" stroke="{RED}" stroke-width="8"/></svg>
  <div id="r-drop" class="abs" data-layout-allow-overflow>
    <div id="r-stack" class="abs">
      <svg class="sh" width="248" height="200" viewBox="-6 -6 260 210">
        <g stroke="{INK}" stroke-width="6"><rect x="10" y="120" width="228" height="56" rx="10" fill="{GOLD}"/><rect x="18" y="66" width="228" height="56" rx="10" fill="{GOLD}"/><rect x="6" y="12" width="228" height="56" rx="10" fill="{GOLD}"/></g>
      </svg>
    </div>
  </div>
  <div id="r-pips" class="abs">{pips}</div>
</div>
""", f"""
    tl.fromTo('#r-a', {{x:1100, filter:'blur(10px)'}}, {{x:0, filter:'blur(0px)', duration:0.42, ease:'power3.out'}}, 0.06);
    tl.fromTo('#r-b', {{opacity:0}}, {{opacity:0, duration:0.01}}, 0);
    for (let i=0;i<12;i++) tl.fromTo('#r-sf'+i, {{opacity:0}}, {{opacity:0, duration:0.01}}, 0);
    tl.fromTo('#r-from', {{opacity:0}}, {{opacity:0, duration:0.01}}, 0);
    tl.fromTo('#r-mon', {{opacity:0}}, {{opacity:0, duration:0.01}}, 0);
    pop(tl, '#r-mon', {L(c, W(16,3)) - 0.05:.3f}, {{from:{{transformOrigin:'0% 50%'}}}});
    pop(tl, '#r-from', {L(c, W(16,6)) - 0.05:.3f}, {{from:{{transformOrigin:'0% 50%'}}}});
    const a0 = {L(c, W(16,6)) + 0.5:.3f}, a1 = {L(c, W(16,13)) + 0.05:.3f};
    for (let i=0;i<12;i++) tl.to('#r-sf'+i, {{opacity:1, duration:0.12, ease:'power2.out'}}, a0 + i*(a1-a0-0.15)/11);
    const n = {{v:0}};
    tl.fromTo(n, {{v:0}}, {{v:170, duration:a1-a0, ease:'power1.inOut', onUpdate:()=>{{ $('#r-num').textContent = euro(n.v); }}}}, a0);
    tl.fromTo('#r-to', {{scale:1}}, {{scale:1.08, duration:0.45, ease:'power3.out'}}, a1);
    tl.fromTo('#r-a', {{scale:1, opacity:1, filter:'blur(0px)'}}, {{opacity:0, scale:0.85, filter:'blur(8px)', duration:0.25, ease:'power3.in', immediateRender:false}}, {s17 - 0.2:.3f});
    // 14 euro a month, 12 drops into the hole
    tl.fromTo('#r-b', {{opacity:0, y:200}}, {{opacity:1, y:0, duration:0.38, ease:'back.out(1.6)', immediateRender:false}}, {s17:.3f});
    const tt = {L(c, W(17,2)) - 0.1:.3f};
    tl.fromTo('#r-tt', {{scale:1}}, {{scale:1.08, duration:0.4, ease:'power3.out'}}, {L(c, W(17,5)):.3f});
    tl.fromTo('#r-stack', {{y:-240}}, {{y:-240, duration:0.01}}, 0);
    const step = 0.31;
    for (let i=0;i<12;i++) {{
      const t = tt + i*step;
      tl.fromTo('#r-stack', {{y:-240}}, {{y:560, duration:0.3, ease:'power2.in', immediateRender:false}}, t);
      tl.fromTo('#r-p'+i, {{backgroundColor:'{PAPER}'}}, {{backgroundColor:'{GOLD}', duration:0.08, immediateRender:false}}, t + 0.26);
      tl.fromTo('#r-hole', {{scaleX:1.07, transformOrigin:'50% 50%'}}, {{scaleX:1, duration:0.2, ease:'power2.out', immediateRender:false}}, t + 0.26);
    }}
    tl.to('#r-b', {{scale:2.6, opacity:0, duration:0.38, ease:'power3.in', transformOrigin:'50% 50%'}}, {SC[c]['exit']});
""")

# ---------------------------------------------------------------- 7 paragraf (18)
c = "paragraf"
checks = ""
for i in range(6):
    cx = 30 + (i % 3) * 104; cy = 120 + (i // 3) * 118
    checks += f'<rect x="{cx}" y="{cy}" width="88" height="100" rx="12" fill="{PAPER}" stroke="{INK}" stroke-width="5"/><path id="p-ck{i}" d="M{cx+18} {cy+52} L{cx+38} {cy+74} L{cx+72} {cy+28}" pathLength="1" fill="none" stroke="{GREEN}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" style="stroke-dasharray:1 1"/>'
files[c] = scene(c, f"""
#p-law {{ top:300px; }}
#p-law .pill {{ font-family:'Archivo Black'; font-weight:400; font-size:64px; padding:4px 30px 10px; }}
#p-figw {{ left:120px; top:440px; transform-origin:50% 100%; }}
#p-arm {{ left:410px; top:600px; transform-origin:12px 12px; }}
#p-calw {{ left:530px; top:450px; }}
#p-cal-h {{ left:6px; top:6px; width:340px; height:86px; text-align:center; font-size:52px; line-height:86px; }}
#p-bub {{ left:150px; top:910px; transform-origin:20% 0%; }}
#p-bub .b {{ display:inline-block; position:relative; font-size:64px; background:{PAPER}; border:6px solid {INK}; border-radius:36px; padding:6px 40px 12px; box-shadow:8px 8px 0 {INK}; }}
""", f"""
<div id="p-stage" class="abs" style="inset:0">
  <div id="p-law" class="abs ctr"><span class="pill">§ 504a BGB</span></div>
  <div id="p-figw" class="abs">
    <svg class="sh" width="300" height="400" viewBox="-6 -6 312 412">
      <rect x="0" y="0" width="300" height="400" rx="46" fill="{GOLD}" stroke="{INK}" stroke-width="6"/>
      {face(110, 190, 96, 13, 150, 146, 64, "p-f", "neutral")}
      <text x="150" y="352" text-anchor="middle" font-family="Archivo Black" font-size="200" fill="{INK}">§</text>
    </svg>
  </div>
  <svg id="p-arm" class="abs" width="200" height="60" viewBox="0 0 200 60" style="overflow:visible"><path d="M12 12 L150 12" stroke="{INK}" stroke-width="16" stroke-linecap="round"/><circle cx="160" cy="12" r="24" fill="{GOLD}" stroke="{INK}" stroke-width="6"/></svg>
  <div id="p-calw" class="abs">
    <svg class="sh" width="352" height="372" viewBox="-6 -6 364 384">
      <rect x="0" y="0" width="352" height="372" rx="24" fill="{SURF}" stroke="{INK}" stroke-width="6"/>
      <path d="M0 24 Q0 0 24 0 H328 Q352 0 352 24 V92 H0 Z" fill="{RED}" stroke="{INK}" stroke-width="6"/>
      <rect x="18" y="-22" width="18" height="44" rx="9" fill="{PAPER}" stroke="{INK}" stroke-width="5"/><rect x="316" y="-22" width="18" height="44" rx="9" fill="{PAPER}" stroke="{INK}" stroke-width="5"/>
      {checks}
    </svg>
    <div id="p-cal-h" class="abs lbl">6 Monate</div>
  </div>
  <div id="p-bub" class="abs"><span class="b lbl">Beratung!</span></div>
</div>
""", f"""
    tl.fromTo('#p-figw', {{y:500}}, {{y:0, duration:0.4, ease:'back.out(1.4)'}}, 0);
    tl.fromTo('#p-arm', {{rotation:70, opacity:0}}, {{rotation:70, opacity:1, duration:0.2}}, 0.25);
    pop(tl, '#p-law', 0.3);
    tl.fromTo('#p-calw', {{x:500}}, {{x:0, duration:0.4, ease:'back.out(1.4)'}}, 0.5);
    tl.fromTo('#p-bub', {{opacity:0}}, {{opacity:0, duration:0.01}}, 0);
    const c0 = {L(c, W(18,3)):.3f};
    for (let i=0;i<6;i++) tl.fromTo('#p-ck'+i, {{strokeDashoffset:1}}, {{strokeDashoffset:0, duration:0.18, ease:'power2.out'}}, c0 + i*0.19);
    tl.fromTo('#p-calw', {{scale:1}}, {{scale:1.06, duration:0.12, ease:'power2.out', transformOrigin:'50% 50%'}}, c0 + 1.2);
    tl.to('#p-calw', {{scale:1, duration:0.3, ease:'back.out(3)'}}, c0 + 1.32);
    mouth(tl, 'p-f', 'neutral', 'frown', {L(c, W(18,5)):.3f});
    const hb = {L(c, W(18,13)) - 0.15:.3f};
    tl.to('#p-arm', {{rotation:-55, duration:0.35, ease:'back.out(2)'}}, hb);
    mouth(tl, 'p-f', 'frown', 'smile', hb);
    tl.fromTo('#p-bub', {{scale:0.3, opacity:0}}, {{scale:1, opacity:1, duration:0.35, ease:'back.out(1.8)', immediateRender:false}}, hb + 0.1);
    tl.fromTo('#p-figw', {{scaleY:1}}, {{scaleY:1.05, duration:0.15, ease:'power2.out'}}, hb);
    tl.to('#p-figw', {{scaleY:1, duration:0.3, ease:'back.out(3)'}}, hb + 0.15);
    tl.fromTo('#p-stage', {{x:0, filter:'blur(0px)'}}, {{x:-1100, filter:'blur(10px)', duration:0.3, ease:'power3.in', immediateRender:false}}, {SC[c]['exit'] - 0.22:.3f});
""")

# ---------------------------------------------------------------- 8 ausweg (19)
c = "ausweg"
stair = "M20 250 " + " ".join(f"h{116} v-38" for _ in range(6))
zig = "M20 250 " + " ".join("L{} 70 L{} 236".format(20 + 140 * k + 90, 20 + 140 * k + 130) for k in range(5))
def chart(cid, path, col):
    return f'''<svg id="{cid}" class="abs sh" width="768" height="290" viewBox="0 0 768 290">
  <rect x="3" y="3" width="752" height="276" rx="22" fill="{PAPER}" stroke="{INK}" stroke-width="6"/>
  <path d="M6 140 H752 V256 Q752 276 732 276 H26 Q6 276 6 256 Z" fill="{RED}" opacity=".18"/>
  <path d="M6 140 H752" stroke="{INK}" stroke-width="5" stroke-dasharray="18 12"/>
  <path id="{cid}-p" d="{path}" pathLength="1" fill="none" stroke="{col}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round" style="stroke-dasharray:1 1"/>
</svg>'''
icon_ok = f'<svg width="64" height="64" viewBox="0 0 64 64"><circle cx="32" cy="32" r="28" fill="{GREEN}" stroke="{INK}" stroke-width="5"/><path d="M18 33 L28 43 L46 22" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg>'
icon_x = f'<svg width="64" height="64" viewBox="0 0 64 64"><circle cx="32" cy="32" r="28" fill="{RED}" stroke="{INK}" stroke-width="5"/><path d="M21 21 L43 43 M43 21 L21 43" stroke="{INK}" stroke-width="7" stroke-linecap="round"/></svg>'
files[c] = scene(c, f"""
.a-lab {{ left:120px; width:768px; height:70px; display:flex; align-items:center; gap:18px; }}
#a-lb {{ top:300px; }}
#a-la {{ top:700px; }}
#a-cb {{ left:120px; top:384px; }}
#a-ca {{ left:120px; top:784px; }}
.a-zero {{ left:136px; font-size:48px; }}
""", f"""
<div id="a-stage" class="abs" style="inset:0">
  <div id="a-lb" class="abs a-lab"><span id="a-ib">{icon_ok}</span><span class="lbl">jeden Monat kleiner</span></div>
  {chart("a-cb", stair, GREEN)}
  <div id="a-la" class="abs a-lab"><span id="a-ia">{icon_x}</span><span class="lbl">nur kurz weg</span></div>
  {chart("a-ca", zig, RED)}
</div>
""", f"""
    pop(tl, '#a-lb', 0.05, {{from:{{transformOrigin:'0% 50%'}}}});
    tl.fromTo('#a-cb', {{y:300, opacity:0}}, {{y:0, opacity:1, duration:0.4, ease:'back.out(1.4)'}}, 0.1);
    tl.fromTo('#a-ca', {{y:300, opacity:0}}, {{y:0, opacity:1, duration:0.4, ease:'back.out(1.4)'}}, 0.25);
    tl.fromTo('#a-la', {{opacity:0}}, {{opacity:0, duration:0.01}}, 0);
    tl.fromTo('#a-ib', {{scale:1}}, {{scale:1, duration:0.01}}, 0);
    const b0 = {L(c, W(19,6)) - 0.1:.3f}, b1 = {L(c, W(19,10)):.3f};
    tl.fromTo('#a-cb-p', {{strokeDashoffset:1}}, {{strokeDashoffset:0, duration:b1-b0, ease:'power1.inOut'}}, b0);
    tl.fromTo('#a-ib', {{scale:1, rotation:0}}, {{scale:1.3, rotation:-10, duration:0.15, ease:'power2.out', immediateRender:false}}, b1);
    tl.to('#a-ib', {{scale:1, rotation:0, duration:0.3, ease:'back.out(3)'}}, b1 + 0.15);
    const a0 = {L(c, W(19,11)) - 0.1:.3f}, a1 = {L(c, W(19,14)) + 0.4:.3f};
    pop(tl, '#a-la', a0, {{from:{{transformOrigin:'0% 50%'}}}});
    tl.fromTo('#a-ca-p', {{strokeDashoffset:1}}, {{strokeDashoffset:0, duration:a1-a0, ease:'none'}}, a0);
    tl.fromTo('#a-ca', {{x:0}}, {{keyframes:[{{x:-14,duration:0.05}},{{x:12,duration:0.05}},{{x:-6,duration:0.05}},{{x:0,duration:0.05}}]}}, a1);
    tl.fromTo('#a-stage', {{scale:1, opacity:1, filter:'blur(0px)'}}, {{scale:0.7, opacity:0, filter:'blur(10px)', duration:0.32, ease:'power3.in', transformOrigin:'50% 40%', immediateRender:false}}, {SC[c]['exit']});
""")

# ---------------------------------------------------------------- 9 schluss (20,21)
c = "schluss"
s21 = L(c, S[21]["start"])
coins_e = ""
for i, x in enumerate((360, 476, 592)):
    coins_e += f'<div id="e-k{i}" class="abs" style="left:{x}px;top:610px;width:140px;height:140px"><div id="e-f{i}" class="abs" style="inset:0">{coin_svg(140)}</div><div id="e-b{i}" class="abs" style="inset:0">{coin_svg(140, RED, "pct")}</div></div>'
files[c] = scene(c, f"""
#e-t1 {{ top:320px; font-size:110px; }}
#e-t1 .u {{ display:inline-block; background:{GREEN}; border:6px solid {INK}; border-radius:24px; padding:0 26px 10px; box-shadow:8px 8px 0 {INK}; }}
#e-t2 {{ top:300px; font-size:96px; transform-origin:50% 50%; }}
#e-t2 .r {{ color:{RED}; font-size:130px; -webkit-text-stroke:6px {INK}; paint-order:stroke fill; }}
#e-cam {{ left:0; top:0; width:1080px; height:1110px; transform-origin:504px 760px; }}
#e-cardw {{ left:280px; top:730px; }}
""", f"""
<div id="e-cam" class="abs">
  <div id="e-t1" class="abs hl ctr"><span class="u">Dein Geld?</span></div>
  <div id="e-t2" class="abs hl ctr"><span id="e-t2a" style="display:inline-block">Ist aber ein</span><br><span class="r" id="e-t2b" style="display:inline-block">Kredit.</span></div>
  <div id="e-cardw" class="abs">{card("e-c", 460, "smile")}</div>
  {coins_e}
</div>
""", f"""
    tl.fromTo('#e-cardw', {{y:500, opacity:0}}, {{y:0, opacity:1, duration:0.42, ease:'back.out(1.4)'}}, 0);
    for (let i=0;i<3;i++) {{
      tl.fromTo('#e-k'+i, {{y:-700}}, {{y:0, duration:0.4, ease:'bounce.out'}}, 0.35 + i*0.14);
      tl.fromTo('#e-b'+i, {{opacity:0}}, {{opacity:0, duration:0.01}}, 0);
    }}
    tl.fromTo('#e-t2', {{opacity:0}}, {{opacity:0, duration:0.01}}, 0);
    pop(tl, '#e-t1', {L(c, W(20,8)) - 0.15:.3f});
    const k = {L(c, W(21,3)) - 0.15:.3f};
    for (let i=0;i<3;i++) {{
      const t = k + i*0.07;
      tl.to('#e-k'+i, {{scaleX:0, duration:0.12, ease:'power2.in'}}, t);
      tl.set('#e-f'+i, {{opacity:0}}, t + 0.12);
      tl.set('#e-b'+i, {{opacity:1}}, t + 0.12);
      tl.to('#e-k'+i, {{scaleX:1, duration:0.14, ease:'power2.out'}}, t + 0.12);
    }}
    const ia = {L(c, W(21,0)) - 0.12:.3f};
    tl.to('#e-t1', {{opacity:0, scale:0.8, duration:0.15, ease:'power2.in'}}, ia - 0.1);
    tl.fromTo('#e-t2', {{opacity:0}}, {{opacity:1, duration:0.01, immediateRender:false}}, ia);
    tl.fromTo('#e-t2a', {{opacity:0, y:40}}, {{opacity:1, y:0, duration:0.3, ease:'back.out(1.6)'}}, ia);
    tl.fromTo('#e-t2b', {{scale:2.2, opacity:0}}, {{scale:1, opacity:1, duration:0.22, ease:'power4.in'}}, k);
    mouth(tl, 'e-c', 'smile', 'shock', k + 0.15);
    tl.fromTo('#e-cam', {{scale:1}}, {{scale:1.08, duration:0.5, ease:'power3.out'}}, k + 0.25);
    mouth(tl, 'e-c', 'shock', 'frown', k + 0.9);
""")

# ---------------------------------------------------------------- captions
NUM = {"elf": "11", "elf.": "11.", "drei": "3", "neun": "9", "fünfzehnhundert": "1.500", "hundertsiebzig": "170", "vierzehn": "14", "sechs": "6"}
GOLDW = {"11", "11.", "3", "9", "1.500", "170", "14", "6", "Dispo-Spirale."}
groups = []
def wt(w): return NUM.get(w["w"], w["w"])
for n in range(2, 22):
    words = S[n]["words"]; K = len(words)
    best = [0] + [1e9] * K; back = [0] * (K + 1)
    for j in range(1, K + 1):
        for k in range(1, 5):
            i = j - k
            if i < 0: break
            seg = words[i:j]
            txt = " ".join(wt(w) for w in seg)
            if len(txt) > 19 and k > 1: continue
            cost = {1: 6, 2: 0, 3: 0, 4: 1.5}[k]
            if j < K and seg[-1]["w"][-1] not in ",:": cost += 2.5   # break not at punctuation
            for w in seg[:-1]:
                if w["w"][-1] in ",:": cost += 3                      # punctuation inside group
            if best[i] + cost < best[j]:
                best[j] = best[i] + cost; back[j] = i
    cuts = []; j = K
    while j > 0: cuts.append((back[j], j)); j = back[j]
    for a, b in reversed(cuts):
        groups.append(dict(n=n, words=words[a:b], last=(b == K)))
for i, g in enumerate(groups):
    g["start"] = max(0.1, g["words"][0]["start"] - 0.06)
for i, g in enumerate(groups):
    nxt = groups[i + 1]["start"] if i + 1 < len(groups) else TOTAL
    if g["last"]:
        g["end"] = min(S[g["n"]]["end"] + 0.3, nxt)
    else:
        g["end"] = nxt
cap_html = ""; cap_js = ""
for i, g in enumerate(groups):
    spans = []
    for w in g["words"]:
        t = NUM.get(w["w"], w["w"])
        if t in GOLDW or t.rstrip(".,:") in GOLDW:
            spans.append(f'<span class="gp">{t}</span>')
        else:
            spans.append(f'<span class="w">{t}</span>')
    text = " ".join(spans)
    plain = " ".join(NUM.get(w["w"], w["w"]) for w in g["words"])
    eff = len(plain) + 2 * text.count('class="gp"')
    fs = 64 if eff <= 15 else max(50, int(64 * 15 / eff))
    dur = round(g["end"] - g["start"], 3)
    cap_html += f'    <div id="cap{i}" class="clip cap" data-start="{g["start"]:.3f}" data-duration="{dur}" data-track-index="0"><div class="cin" id="cin{i}" style="font-size:{fs}px">{text}</div></div>\n'
    cap_js += f"    tl.fromTo('#cin{i}', {{scale:0.86, y:14}}, {{scale:1, y:0, duration:0.16, ease:'back.out(2)'}}, {g['start']:.3f});\n"
files["captions"] = f"""<template>
  <style>
    #root {{ position:absolute; inset:0; pointer-events:none; }}
    .cap {{ position:absolute; left:120px; width:660px; top:1132px; height:100px; display:flex; align-items:center; justify-content:center; text-align:center; }}
    .cin {{ font-family:'Nunito', sans-serif; font-weight:900; line-height:1; color:{INK}; white-space:nowrap; transform-origin:50% 60%; }}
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

# ---------------------------------------------------------------- index
hosts = ""
for i, (cid, st) in enumerate(scene_starts):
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
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-fps="30" data-width="1080" data-height="1920">
      <div id="ground"></div>
{hosts}      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:100"></div>
      <audio id="voice" class="clip" src="assets/voice.wav" data-start="0" data-track-index="4" data-volume="1"></audio>
      <audio id="music" class="clip" src="assets/music.wav" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="0.12" data-fade-in="0.3" data-fade-out="3"></audio>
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
print(json.dumps(SC, indent=0))
print(len(groups), "caption groups")
for g in groups:
    print(f'{g["start"]:6.2f}-{g["end"]:6.2f}', " ".join(NUM.get(w["w"], w["w"]) for w in g["words"]))
