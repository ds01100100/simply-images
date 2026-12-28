"""Tests in Firefox ESR using a local HTTPS server and synthetic results."""
import html
import http.server
from pathlib import Path
import ssl
import subprocess
import sys
import tempfile
import threading
import time
from urllib.parse import urlencode, urlsplit

from firefox import Firefox
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build import build, manifest, ROOT

hits = []


class Results(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        path = urlsplit(self.path).path
        if path.startswith('/search'):
            base = f'https://images.example:{self.server.server_port}'
            cards = []
            for i in range(6):
                url = base + f'/foto{i}'
                if i == 4:
                    url = 'javascript:void(0)'
                params = urlencode(dict(imgurl=url, imgrefurl=base+'/origen'))
                href = '/imgres?' + html.escape(params)
                if i == 2:
                    href = '#" data-delay="' + href
                photo = (f'<img width="220" height="165" src="/mini{i}" '
                         f'alt="Paisaje {i+1} en la montaña · Una descripción muy larga de un paisaje al amanecer con vistas al mar y al cielo">')
                if 'tbm=isch' in self.path:
                    cards.append(f'<div data-docid="d{i}" data-attrid="images universal"><div><a href="{href}">{photo}</a></div></div>')
                else:
                    cards.append(f'<a href="{href}" data-docid="d{i}">{photo}</a>')
            body = ('<!doctype html><meta charset=utf-8><title>Prueba</title><style>body{margin:16px;background:#eee}</style><main>' + ''.join(cards) +
                    '</main><aside aria-label="Búsquedas relacionadas">Más temas</aside><script>document.querySelector("[data-delay]").onmouseover=function(){setTimeout(()=>this.href=this.dataset.delay,180)}</script>')
            mime = 'text/html'
        elif path.startswith(('/foto','/mini')) and path != '/foto3':
            w,h = (640,960) if path.endswith('1') else (1400,850)
            fill = ['#faac70','#81cac4','#dca58d','#88b5d7','#fac070','#7981bf'][int(path[-1])]
            mime = 'image/svg+xml'
            body = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 640 400" preserveAspectRatio="xMidYMid slice"><rect width="640" height="400" fill="{fill}"/><circle cx="340" cy="170" r="95" fill="#fff3c7"/><path d="M0 50L380 380 640 180V400H0" fill="#31556c"/><path d="M0 380L640 130V400H0" fill="#16293a"/></svg>'
        else:
            body, mime = '', 'text/plain'
        hits.append((path, self.headers.get('Referer')))
        self.send_response(200 if body else 404)
        self.send_header('Content-Type', mime)
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body.encode())


def check(f, port):
    def load(query, host='www.google.com'):
        f.goto(f'https://{host}:{port}/search?{query}')
        time.sleep(.25)

    def test(expr, timeout=2):
        end = time.time() + timeout
        while not f.js('return ' + expr):
            if time.time() > end:
                raise AssertionError((expr, f.js('return [document.title, location.host,document.images.length,document.querySelector("#simply-images-view")?.innerText]')))
            time.sleep(.08)

    def click(selector):
        item = f.call('WebDriver:FindElement', {'using':'css selector', 'value':selector})
        f.call('WebDriver:ElementClick', {'id':next(iter(item.values()))})
        time.sleep(.15)

    def tap(x, y, times=1):
        f.call('WebDriver:PerformActions', {'actions':[{
            'id':'tap', 'type':'pointer', 'parameters':{'pointerType':'mouse'},
            'actions':[{'type':'pointerMove','x':x,'y':y}] + [
                {'type':'pointerDown','button':0}, {'type':'pointerUp','button':0}
            ] * times
        }]})

    def key(value):
        f.call('WebDriver:PerformActions', {'actions':[{'id':'keyboard','type':'key','actions':[{'type':'keyDown','value':value},{'type':'keyUp','value':value}]}]})
        time.sleep(.15)

    def width(size):
        f.call('WebDriver:SetWindowRect',{'width':size,'height':820})
        time.sleep(.25)
        print('Viewport', f.js('return [innerWidth,innerHeight]'))
        assert f.js('return innerWidth') == size

    def layout():
        test("""(() => {
            const bar = document.querySelector('.lp-footer');
            const b = bar.getBoundingClientRect(), a = bar.querySelector('.lp-open').getBoundingClientRect();
            const top = getComputedStyle(bar).flexDirection === 'column'
                ? bar.querySelector('.lp-meta').getBoundingClientRect().bottom : b.top + bar.clientTop;
            const gaps = [a.top - top, b.right - a.right - bar.clientLeft, b.bottom - a.bottom - bar.clientTop];
            return Math.max(...gaps) - Math.min(...gaps) < 0.5;
        })()""")
        test('getComputedStyle(document.querySelector(".lp-open")).backgroundColor === (matchMedia("(prefers-color-scheme: dark)").matches ? "rgb(85, 228, 183)" : "rgb(0, 107, 85)")')
        test('document.querySelector(".lp-zoom").getAttribute("role") === "group"')
        test('document.querySelector(".lp-actions").scrollWidth <= document.querySelector(".lp-actions").clientWidth')
        test('document.querySelector(".lp-brand svg").getBoundingClientRect().width > 0')
        test('document.querySelector(".lp-bar").scrollWidth <= document.querySelector(".lp-bar").clientWidth')
        test('[...document.querySelectorAll("#simply-images-view button, #simply-images-view a")].every(n=>{const b=n.getBoundingClientRect();return b.width===0||(b.x>=0&&b.right<=innerWidth&&b.top>=0&&b.bottom<=innerHeight&&b.height>=(matchMedia("(min-width:761px) and (not (pointer:coarse))").matches?34:44)&&b.width>=36)})')
        test('document.querySelector(".lp-footer").scrollWidth <= document.querySelector(".lp-footer").clientWidth')

    signed = len(sys.argv) == 3 and sys.argv[1] == '--firmado'
    assert manifest['browser_specific_settings']['gecko']['id'] == 'simply-images@ds01100100.github.io'
    previous = ROOT / 'dist/Simply-Images-1.0.2-firmada.xpi'
    upgrade = signed and previous.is_file() and manifest['version'] == '1.0.3'
    if upgrade:
        assert f.install(previous, temporary=False) == manifest['browser_specific_settings']['gecko']['id']
        load('q=prueba&udm=2')
        test('document.querySelector("#simply-images-view") && !document.querySelector(".lp-zoom")')
    installed = f.install(sys.argv[2] if signed else build(), temporary=not signed)
    assert installed == manifest['browser_specific_settings']['gecko']['id']
    print('Installed:', installed, 'signed' if signed else 'temporary')
    if upgrade:
        test('document.querySelectorAll("#simply-images-switch").length === 1 && document.querySelectorAll("#simply-images-view").length === 1 && !!document.querySelector(".lp-zoom")')
        print('Signed upgrade 1.0.2 to 1.0.3 OK with an open tab')
    for query,host in [('q=prueba','www.google.com'), ('udm=20','www.google.es'),('udm=2','other.example'), ('udm=2','www.google.com.example'), ('udm=1&tbm=isch','www.google.es'),('q=prueba&tbm=vid','www.google.com')]:
        load(query,host)
        test('document.images.length===6 && !document.querySelector("#simply-images-switch")')
    print('Ordinary searches and unrelated hosts excluded')
    width(1280)
    load('q=prueba&udm=2&hl=es')
    test('document.querySelectorAll("[data-simply-images-card]").length===6')
    test('document.querySelector("main").hasAttribute("data-simply-images-grid")')
    test('document.querySelector("aside").offsetWidth===0')
    assert not any(path.startswith('/foto') for path,_ in hits)
    click('main img')
    test('document.querySelector(".lp-details").textContent.includes("1400 × 850")')
    assert [(p,r) for p,r in hits if p.startswith('/foto')] == [('/foto0',None)]
    test('document.querySelector(".lp-open").href.endsWith("/foto0")')
    test('document.querySelector(".lp-footer .lp-external").href.endsWith("/origen")')
    test('new URL(document.querySelector(".lp-lens").href).searchParams.get("url").endsWith("/foto0")')
    layout()
    test('document.querySelector(".lp-brand").textContent === "" && document.querySelector(".lp-brand svg").getBoundingClientRect().width > 0')
    test('getComputedStyle(document.querySelector("dialog")).backgroundColor === "rgba(0, 0, 0, 0)"')
    f.screenshot(ROOT/'work/desktop.png')
    test('document.querySelector(".lp-bar").offsetHeight === document.querySelector(".lp-footer").offsetHeight')
    test('getComputedStyle(document.querySelector(".lp-close")).backgroundColor === "rgba(0, 0, 0, 0)"')
    print('Bar, photo, footer', f.js('return [".lp-bar",".lp-stage img",".lp-footer"].map(s=>document.querySelector(s).offsetHeight)'))
    test('document.querySelector(".lp-stage img").offsetHeight >= 610')
    for x,y in [(25,120), (85,120), (640,20), (260,706), (640,350)]:
        tap(x,y)
        test('!document.querySelector("dialog").open')
        click('main img')
        test('document.querySelector(".lp-details").textContent.includes("1400 × 850")')
    tap(640,350,2)
    time.sleep(.45)
    test('document.querySelector("dialog").open && document.querySelector(".lp-reset").textContent==="200%"')
    key('0')
    print('Margins, bars, image and double click OK')
    key('\ue014')
    test('document.querySelector(".lp-details").textContent.includes("640 × 960")')
    click('.lp-plus')
    test('document.querySelector(".lp-reset").textContent==="140%"')
    key('0')
    key('i')
    test('document.querySelector(".lp-footer").hidden')
    key('i')
    key('f')
    test('!!document.fullscreenElement')
    key('f')
    test('!document.fullscreenElement')
    click('.lp-next')
    test('document.querySelector(".lp-stage img").src.endsWith("foto2")')
    click('.lp-next')
    test('document.querySelector(".lp-details").textContent.includes("No se pudo")')
    click('.lp-next')
    test('document.querySelector(".lp-open").hidden')
    key('\ue00c')
    test('!document.querySelector("#simply-images-view").open')
    test('getComputedStyle(document.body).filter === "none"')
    click('#simply-images-switch')
    test('!document.querySelector("[data-simply-images-card]") && document.querySelector("aside").offsetWidth>0')
    click('#simply-images-switch')
    test('!!document.querySelector("[data-simply-images-card]")')
    print('Navigation, zoom, fullscreen, fallback, switch OK')
    for host, query in [('www.google.fr', 'udm=2&q=test'), ('www.google.co.jp', 'q=test&udm=2'),
                        ('www.google.com.br', 'q=test&tbm=isch'), ('www.google.cat', 'tbm=isch')]:
        load(query, host)
        test('document.images.length===6 && !document.querySelector("#simply-images-switch")')
    print('Other Google domains excluded')
    load('tbm=isch&q=prueba','www.google.es')
    width(360)
    click('main img')
    test('document.querySelector("#simply-images-view").open')
    f.js("document.body.style.background='#101823'")
    test('getComputedStyle(document.body).filter.includes("blur")')
    layout()
    f.screenshot(ROOT/'work/mobile.png')
    width(320)
    layout()
    f.call('WebDriver:PerformActions', {'actions':[{
        'id':'swipe','type':'pointer','parameters':{'pointerType':'mouse'},
        'actions':[
            {'type':'pointerMove','x':230,'y':310},
            {'type':'pointerDown','button':0},
            {'type':'pointerMove','x':90,'y':310,'duration':200},
            {'type':'pointerUp','button':0}
        ]
    }]})
    test('document.querySelector(".lp-count").textContent === "2 / 6"')
    test('document.querySelector(".lp-details").textContent.includes("640 × 960")')
    layout()
    f.screenshot(ROOT/'work/narrow.png')
    click('.lp-close')
    f.js('const n=document.querySelector("main > div").cloneNode(true);n.removeAttribute("data-simply-images-card");n.querySelector("img").removeAttribute("data-simply-images-photo");document.querySelector("main").append(n)')
    test('document.querySelectorAll("[data-simply-images-card]").length===7')
    click('main > div:last-child img')
    test('document.querySelector(".lp-count").textContent === "7 / 7"')
    test('document.querySelector(".lp-next").disabled')
    click('.lp-close')
    f.js('history.pushState(null,"","/search?q=otra");document.body.append(document.createElement("br"))')
    test('document.querySelector("#simply-images-switch").hidden && !document.querySelector("[data-simply-images-card]")')
    print('Narrow viewports, swipe and dynamic results OK')


if __name__ == '__main__':
    assert not any(manifest.get(k) for k in ('permissions','host_permissions','optional_permissions','optional_host_permissions','background'))
    (ROOT/'work').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp, http.server.ThreadingHTTPServer(('127.0.0.1',0),Results) as srv:
        crt, key = Path(tmp)/'cert.pem', Path(tmp)/'key.pem'
        subprocess.run(['openssl','req','-new','-newkey','rsa:2048','-x509','-days','1','-nodes','-subj','/CN=www.google.com','-keyout',key,'-out',crt],check=True,stderr=subprocess.DEVNULL)
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain(crt,key)
        srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        with tempfile.TemporaryDirectory() as profile:
            with Firefox(profile) as browser:
                check(browser, srv.server_port)
            if sys.argv[1:2] == ['--firmado']:
                with Firefox(profile) as restarted:
                    restarted.goto(f'https://www.google.com:{srv.server_port}/search?q=prueba&udm=2')
                    for _ in range(40):
                        if restarted.js('return document.querySelectorAll("[data-simply-images-card]").length === 6 && document.querySelector(".lp-brand svg") && !document.querySelector(".lp-brand strong")'):
                            break
                        time.sleep(.1)
                    else:
                        raise AssertionError('El visor no se activó tras reiniciar Firefox.')
                    print('Signed extension active after Firefox restart without reinstalling')
        srv.shutdown()
