"""Comprobaciones sin red ni credenciales reales."""
from pathlib import Path
import tempfile
import json
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import firma


class FirmaTest(unittest.TestCase):
    def test_formato_de_mozilla_sin_cambios_de_permisos(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'prueba.xpi'
            for change in (False, True):
                manifest = dict(firma.manifest)
                if change:
                    manifest['permissions'] = ['tabs']
                with ZipFile(path, 'w') as package:
                    for name in firma.FILES:
                        data = (firma.EXT/name).read_bytes()
                        if name == 'manifest.json':
                            data = json.dumps(manifest, indent=2).encode('ascii')
                        package.writestr(name, data)
                    package.writestr('META-INF/mozilla.rsa', b'')
                if change:
                    with self.assertRaises(SystemExit):
                        firma.verify_contents(path)
                else:
                    firma.verify_contents(path)

    @patch('firma.subprocess.run')
    def test_solo_privado(self, run):
        run.return_value.returncode = 0
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp)/'extension'
            with patch.dict('os.environ', {'WEB_EXT_CHANNEL':'listed', 'WEB_EXT_AMO_BASE_URL':'https://example.invalid/'}):
                firma.web_ext('sign', src, Path(tmp)/'out', ('emisor-de-prueba', 'valor-de-prueba'))
        args = run.call_args.args[0]
        self.assertEqual(args[args.index('--channel')+1], 'unlisted')
        self.assertIn('--no-config-discovery', args)
        self.assertNotIn('valor-de-prueba', args)
        env = run.call_args.kwargs['env']
        self.assertNotIn('WEB_EXT_CHANNEL', env)
        self.assertNotIn('WEB_EXT_AMO_BASE_URL', env)
        self.assertEqual(env['WEB_EXT_API_SECRET'], 'valor-de-prueba')

    @patch('firma.test_firefox')
    def test_rechaza_paquetes_incorrectos(self, test):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'prueba.xpi'
            for mode in ('sin firma', 'alterado', 'extra'):
                with ZipFile(path,'w') as package:
                    for name in firma.FILES:
                        data = (firma.EXT/name).read_bytes()
                        if mode == 'alterado' and name == 'viewer.js':
                            data += b'// cambio'
                        package.writestr(name, data)
                    if mode != 'sin firma':
                        package.writestr('META-INF/mozilla.rsa', b'')
                    if mode == 'extra':
                        package.writestr('extra.js', b'')
                with self.assertRaises(SystemExit):
                    firma.accept(path)
        test.assert_not_called()

    @patch('firma.test_firefox')
    @patch('firma.web_ext')
    @patch('firma.keyring')
    def test_contenido_del_envio(self, keyring, web_ext, test):
        def check(command, source, out, credentials=None):
            self.assertEqual(command, 'lint')
            self.assertEqual(sorted(p.name for p in source.iterdir()), sorted(firma.FILES))
            self.assertNotEqual(source, firma.EXT)
            for name in firma.FILES:
                self.assertEqual((source/name).read_bytes(), (firma.EXT/name).read_bytes())
        web_ext.side_effect = check
        firma.prepare(False)
        test.assert_called_once_with()
        keyring.assert_not_called()


if __name__ == '__main__':
    unittest.main()
