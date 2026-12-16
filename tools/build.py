"""Build all versions from src/app.html + questions.json.
Outputs:
  index.html                 -> phone web app (GitHub Pages, installable, offline)
  build/artifact/index.html  -> Claude link version (fetches questions.json)
  leben-in-deutschland.html  -> single offline file (data inside)
Run: python tools/build.py
"""
import os, re, json, hashlib
from PIL import Image, ImageDraw
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(R, 'src/app.html'), encoding='utf-8').read()
data = open(os.path.join(R, 'questions.json'), encoding='utf-8').read()
json.loads(data)
FETCH = "fetch('questions.json').then(r=>r.json()).then(d=>{"
assert FETCH in src
ver = hashlib.sha1((src + data).encode()).hexdigest()[:10]
HEAD = ('<!DOCTYPE html>\n<html lang="de"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n')

# 1) Claude artifact version
os.makedirs(os.path.join(R, 'build/artifact'), exist_ok=True)
open(os.path.join(R, 'build/artifact/index.html'), 'w', encoding='utf-8').write(src)

# 2) GitHub Pages web app
pwa = (HEAD + '<link rel="manifest" href="manifest.webmanifest">'
       '<link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="icon-192.png">'
       '<meta name="mobile-web-app-capable" content="yes">\n</head><body>\n' + src +
       "\n<script>if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});</script>\n</body></html>")
open(os.path.join(R, 'index.html'), 'w', encoding='utf-8').write(pwa)
open(os.path.join(R, 'sw.js'), 'w', encoding='utf-8').write(f"""const C='lid-{ver}';
const FILES=['./','index.html','questions.json','manifest.webmanifest','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>{{e.waitUntil(caches.open(C).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))}});
self.addEventListener('activate',e=>{{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n!==C).map(n=>caches.delete(n)))).then(()=>self.clients.claim()))}});
self.addEventListener('fetch',e=>{{if(e.request.method!=='GET')return;
  e.respondWith(caches.match(e.request,{{ignoreSearch:true}}).then(r=>r||fetch(e.request)))}});
""")
json.dump({"name": "Leben in Deutschland Trainer", "short_name": "Einbürgerung",
           "description": "Practice all 460 questions of the German citizenship test.",
           "start_url": "./", "scope": "./", "display": "standalone", "orientation": "portrait",
           "background_color": "#f5f6f8", "theme_color": "#1d3557", "lang": "de",
           "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
                     {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
                     {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]},
          open(os.path.join(R, 'manifest.webmanifest'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# icons: blue square, black-red-gold card, white tick (drawn, no fonts)
for size in (192, 512):
    k = size / 512
    im = Image.new('RGB', (size, size), '#1d3557'); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 128 * k, 150 * k, 384 * k, 330 * k
    h = (y1 - y0) / 3
    for n, c in enumerate(['#111111', '#dd0000', '#ffce00']):
        d.rectangle([x0, y0 + n * h, x1, y0 + (n + 1) * h], fill=c)
    d.ellipse([300 * k, 270 * k, 410 * k, 380 * k], fill='#ffffff')
    d.line([(328 * k, 326 * k), (350 * k, 348 * k), (386 * k, 302 * k)], fill='#15803d', width=max(3, int(14 * k)))
    im.save(os.path.join(R, f'icon-{size}.png'))

# 3) single offline file
off = HEAD + '</head><body>\n<script>window.QDATA=' + data + ';</script>\n' + src.replace(FETCH, "Promise.resolve(window.QDATA).then(d=>{") + '\n</body></html>'
open(os.path.join(R, 'leben-in-deutschland.html'), 'w', encoding='utf-8').write(off)
print('built', ver)
