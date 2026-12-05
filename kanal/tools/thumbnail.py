"""Usage: thumbnail.py <build.py> <out.png> <body.html.fstring>. Thumbnail 1080x1920 im Bibel-Look. Nutzt thumb_hero() (falls vorhanden, sonst card()) aus <build.py> (nur Funktionen, ohne den Build auszuführen)."""
import ast, sys
import subprocess, os, tempfile
src = open(sys.argv[1]).read(); out = sys.argv[2]
tree = ast.parse(src); ns = {}
keep = [n for n in tree.body if isinstance(n, ast.FunctionDef) or (isinstance(n, ast.Assign) and all(isinstance(t, ast.Name) and t.id.isupper() for t in n.targets) and isinstance(n.value, ast.Constant))]
exec(compile(ast.Module(keep, []), "build", "exec"), ns)
card = ns["card"]; INK, PAPER, RED = ns["INK"], ns["PAPER"], ns["RED"]; GOLD = ns.get("GOLD", INK)
hero = ns["thumb_hero"]() if "thumb_hero" in ns else card("th", 740, "frown")
import importlib.util as _u
spec = sys.argv[3] if len(sys.argv) > 3 else None
body = open(spec).read() if spec else ""
html = f"""<!doctype html><html><head>
<link href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Nunito:wght@900&family=Anton&family=Courier+Prime:wght@700&display=block" rel="stylesheet">
<style>
body{{margin:0;width:1080px;height:1920px;background:{PAPER};position:relative;overflow:hidden;font-family:'Archivo Black'}}
.sh{{filter:drop-shadow(8px 8px 0 {INK});overflow:visible}}
.t{{position:absolute;left:60px;width:960px;text-align:center;color:{INK};line-height:1.02;white-space:nowrap}}
.pill{{display:inline-block;padding:6px 34px 12px;border:7px solid {INK};border-radius:999px;background:{GOLD};box-shadow:10px 10px 0 {INK}}}
</style></head><body>""" + body.format(**{k: v for k, v in ns.items() if k.isupper()}, CARD=hero, HERO=hero) + "</body></html>"
h = os.path.join(tempfile.mkdtemp(), "thumb.html"); open(h, "w").write(html)
js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1920}}}});await p.goto('file://{h}');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);await p.screenshot({{path:'{os.path.abspath(out)}'}});await b.close();}})();"""
subprocess.run(["node", "-e", js], check=True)
print("ok", out)
