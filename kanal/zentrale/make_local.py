"""Baut dist/Zentrale-lokal.zip: index.html mit eingebetteten Daten + Video + Bilder. Lokal per Doppelklick nutzbar."""
import os, zipfile, json
Z=os.path.dirname(os.path.abspath(__file__)); K=os.path.dirname(Z)
html=open(os.path.join(Z,'index.html')).read()
data=open(os.path.join(Z,'data.json')).read().replace('</','<\\/')
html=html.replace('</head>',f'<script id="inline-data" type="application/json">{data}</script>\n</head>',1)
os.makedirs(os.path.join(Z,'dist'),exist_ok=True); out=os.path.join(Z,'dist','Zentrale-lokal.zip')
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('Zentrale/index.html',html)
    z.write(os.path.join(K,'ep01-minimum-payment/out/ep01.mp4'),'Zentrale/ep01.mp4')
    z.write(os.path.join(K,'ep01-minimum-payment/out/thumbnail.png'),'Zentrale/thumbnail.png')
    for f in sorted(os.listdir(os.path.join(Z,'look'))): z.write(os.path.join(Z,'look',f),'Zentrale/look/'+f)
    for f in sorted(os.listdir(os.path.join(K,'brand/out'))): z.write(os.path.join(K,'brand/out',f),'Zentrale/branding-vollaufloesung/'+f)
print(out, os.path.getsize(out)//1024, 'KB')
