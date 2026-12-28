"""Small Marionette client for a disposable Firefox test profile."""
import base64
import json
from pathlib import Path
import socket
import subprocess
import time


class Firefox:
    def __init__(self, temporary_profile):
        self.profile = Path(temporary_profile)

    def __enter__(self):
        profile = self.profile
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0))
            port = sock.getsockname()[1]
        prefs = {
            'marionette.port': port, 'browser.shell.checkDefaultBrowser': False,
            'browser.startup.page': 0, 'browser.aboutwelcome.enabled': False,
            'datareporting.policy.dataSubmissionEnabled': False,
            'network.captive-portal-service.enabled': False,
            'network.connectivity-service.enabled': False,
            'network.trr.mode': 5, 'browser.tabs.warnOnClose': False,
            'browser.newtabpage.enabled': False, 'network.proxy.type': 0,
            'xpinstall.signatures.required': True, 'extensions.enabledScopes': 1, 'app.normandy.enabled': False, 'extensions.update.enabled': False,
        }
        # Firefox desktop normally imposes a 500px minimum window width.
        prefs['toolkit.legacyUserProfileCustomizations.stylesheets'] = True
        (profile/'chrome').mkdir(exist_ok=True)
        (profile/'chrome/userChrome.css').write_text(':root, #main-window { min-width: 0 !important; }')
        prefs['network.dns.localDomains'] = 'www.google.com,www.google.es,www.google.fr,www.google.co.jp,www.google.com.br,www.google.cat,www.google.com.example,images.example,other.example'
        (profile/'user.js').write_text(''.join(f'user_pref("{k}", {json.dumps(v)});\n' for k,v in prefs.items()))
        self.proc = subprocess.Popen(['firefox-esr','-headless','-no-remote','-profile',str(profile),'-marionette','about:blank'], stdout=subprocess.DEVNULL)
        for _ in range(120):
            try:
                self.sock = socket.create_connection(('127.0.0.1',port), timeout=30)
                break
            except OSError:
                if self.proc.poll() is not None:
                    raise RuntimeError('Firefox startup failed')
                time.sleep(.1)
        self.stream = self.sock.makefile('rb')
        self.read()
        self.id = 0
        self.call('WebDriver:NewSession', {'acceptInsecureCerts':True,'pageLoadStrategy':'eager'})
        return self

    def read(self):
        size = b''
        while (c := self.stream.read(1)) != b':':
            if not c:
                raise EOFError
            size += c
        return json.loads(self.stream.read(int(size)))

    def call(self, cmd, params=None):
        self.id += 1
        data = json.dumps([0,self.id,cmd,params or {}]).encode()
        self.sock.sendall(str(len(data)).encode()+b':'+data)
        _, _, err, res = self.read()
        if err:
            raise RuntimeError(err)
        return res.get('value',res) if isinstance(res, dict) else res

    def goto(self, url):
        self.call('WebDriver:Navigate', {'url':url})

    def js(self, code, *args):
        return self.call('WebDriver:ExecuteScript', {'script':code, 'args':list(args),'sandbox':None,'newSandbox':True,'line':1,'filename':'check.js'})

    def screenshot(self, path):
        data = self.call('WebDriver:TakeScreenshot', {'full':False})
        Path(path).write_bytes(base64.b64decode(data))

    def install(self, path, temporary=True):
        return self.call('Addon:Install',{'path':str(Path(path).resolve()), 'temporary':temporary})

    def __exit__(self, *exc):
        try:
            self.call('Marionette:Quit', {'flags':['eForceQuit']})
            self.proc.wait(timeout=6)
        except Exception:
            self.proc.terminate()
            self.proc.wait(timeout=5)
        self.stream.close()
        self.sock.close()
