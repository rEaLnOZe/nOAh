"""Thumbnail 1080x1920 im Bibel-Look. Nutzt die Figuren-Funktionen aus folge01/tools/build.py (nur Funktionen, ohne den Build auszuführen)."""
import ast, sys
import subprocess, os, tempfile
src = open(sys.argv[1]).read(); out = sys.argv[2]
tree = ast.parse(src); ns = {}
keep = [n for n in tree.body if isinstance(n, ast.FunctionDef) or (isinstance(n, ast.Assign) and all(isinstance(t, ast.Name) and t.id.isupper() for t in n.targets) and isinstance(n.value, ast.Constant))]
exec(compile(ast.Module(keep, []), "build", "exec"), ns)
card = ns["card"]; INK, PAPER, RED, GOLD, GREEN = ns["INK"], ns["PAPER"], ns["RED"], ns["GOLD"], ns["GREEN"]
html = f"""<!doctype html><html><head>
<link href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Nunito:wght@900&display=block" rel="stylesheet">
<style>
body{{margin:0;width:1080px;height:1920px;background:{PAPER};position:relative;overflow:hidden;font-family:'Archivo Black'}}
.sh{{filter:drop-shadow(8px 8px 0 {INK});overflow:visible}}
.t{{position:absolute;left:100px;width:880px;text-align:center;color:{INK};line-height:1.02}}
.pill{{display:inline-block;padding:6px 34px 12px;border:7px solid {INK};border-radius:999px;background:{GOLD};box-shadow:10px 10px 0 {INK}}}
</style></head><body>
<div class="t" style="top:250px;font-size:230px;color:{RED};white-space:nowrap">11&nbsp;%</div>
<div class="t" style="top:520px;font-size:112px;white-space:nowrap">Zinsen ohne</div>
<div class="t" style="top:640px;font-size:112px;white-space:nowrap">Antrag?</div>
<div style="position:absolute;left:190px;top:930px">{card('th', 700, 'shock')}</div>
<svg style="position:absolute;left:720px;top:770px" width="230" height="330" viewBox="0 0 230 330" class="sh">
 <path d="M105 205 Q90 260 120 320" stroke="{INK}" stroke-width="6" fill="none"/>
 <circle cx="110" cy="105" r="95" fill="{RED}" stroke="{INK}" stroke-width="7"/>
 <rect x="55" y="92" width="110" height="28" rx="14" fill="{PAPER}" stroke="{INK}" stroke-width="5"/></svg>
<div class="t" style="top:1450px;font-family:Nunito;font-weight:900;font-size:76px"><span class="pill">Dispo-Spirale</span></div>
</body></html>"""
h = os.path.join(tempfile.mkdtemp(), "thumb.html"); open(h, "w").write(html)
js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1920}}}});await p.goto('file://{h}');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);await p.screenshot({{path:'{os.path.abspath(out)}'}});await b.close();}})();"""
subprocess.run(["node", "-e", js], check=True)
print("ok", out)
