"""Assemble index.html autonome : app.html + three.js + OrbitControls + données intégrées."""
import sys,os
src,vendor,out=sys.argv[1],sys.argv[2],sys.argv[3]   # dossier app (app.html, corps.json, corps.b64.txt), dossier vendor (three.min.js, orbit.js)
h=open(os.path.join(src,'app.html'),encoding='utf-8').read()
three=open(os.path.join(vendor,'three.min.js'),encoding='utf-8').read(); orb=open(os.path.join(vendor,'orbit.js'),encoding='utf-8').read()
js=open(os.path.join(src,'corps.json'),encoding='utf-8').read(); b64=open(os.path.join(src,'corps.b64.txt')).read().strip()
t1='<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>'
t2='<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>'
f="Promise.all([fetch('corps.json').then(r=>r.json()),fetch('corps.b64.txt').then(r=>r.text()).then(t=>{const bin=atob(t.trim())"
for x in (t1,t2,f): assert h.count(x)==1,x[:40]
h=h.replace(f,"Promise.all([Promise.resolve(JSON.parse(document.getElementById('d-json').textContent)),Promise.resolve(document.getElementById('d-b64').textContent).then(t=>{const bin=atob(t.trim())")
data=f'<script type="application/json" id="d-json">{js}</script>\n<script type="text/plain" id="d-b64">{b64}</script>\n'
h=h.replace(t1,data+'<script>'+three.replace('</script','<\\/script')+'</script>').replace(t2,'<script>'+orb+'</script>')
out_h='<!doctype html>\n<html lang="fr">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="theme-color" content="#f7f6f2">\n'+h
open(out,'w',encoding='utf-8').write(out_h)
print(round(len(out_h.encode())/1e6,2),'Mo')
