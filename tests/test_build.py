"""Comprueba la paridad de los paquetes sin escribir en dist."""
import json
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import build


class Paquetes(unittest.TestCase):
    def test_dominios_de_imagenes(self):
        matches = build.manifest['content_scripts'][0]['matches']
        hosts = {'www.google.com', 'www.google.es'}
        self.assertCountEqual(matches, [
            f'https://{host}/search?{prefix}{query}*'
            for host in hosts for prefix in ('', '*&') for query in ('udm=2', 'tbm=isch')
        ])

    def test_chrome_y_firefox(self):
        try:
            import gi
        except ImportError:
            self.skipTest('La generación de iconos de Chrome requiere PyGObject')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.multiple(build, TARGET=root/'firefox.xpi', CHROME=root/'chrome',
                                CHROME_ZIP=root/'chrome.zip'):
                folder = build.build_chrome()
                with ZipFile(build.build()) as firefox, ZipFile(build.CHROME_ZIP) as chrome:
                    ff = json.loads(firefox.read('manifest.json'))
                    cr = json.loads(chrome.read('manifest.json'))
                    self.assertIn('browser_specific_settings', ff)
                    del ff['browser_specific_settings']
                    icons = cr.pop('icons')
                    del ff['icons']
                    self.assertEqual(ff, cr)
                    for name in ('viewer.js', 'results.js', 'viewer.css'):
                        self.assertEqual(chrome.read(name), firefox.read(name))
                    self.assertEqual(set(icons), {'16', '32', '48', '128'})
                    for size, name in icons.items():
                        png = chrome.read(name)
                        self.assertEqual(png[:8], b'\x89PNG\r\n\x1a\n')
                        self.assertEqual(struct.unpack('>II', png[16:24]), (int(size), int(size)))
                    self.assertEqual(set(chrome.namelist()), {'manifest.json', 'viewer.js',
                                     'results.js', 'viewer.css', *icons.values()})
                    for name in chrome.namelist():
                        self.assertEqual((folder/name).read_bytes(), chrome.read(name))
