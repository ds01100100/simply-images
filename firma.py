"""Firma privada de Simply Images con la herramienta de Mozilla y el llavero de sesión."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile, BadZipFile

from build import EXT, FILES, ROOT, TARGET, build, manifest

ID = 'simply-images@ds01100100.github.io'
WEB_EXT = ROOT / 'tools/node_modules/web-ext/bin/web-ext.js'
NODE = shutil.which('node') or Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node'
SIGNED = TARGET.with_name(TARGET.stem + '-firmada.xpi')
# La clave del llavero es local e independiente del ID firmado.
ATTRS = {'extension': 'lupa-images@local.invalid', 'servicio': 'addons.mozilla.org'}


def keyring(store=False):
    import gi
    gi.require_version('Secret', '1')
    from gi.repository import GLib, Secret
    schema = Secret.Schema.new('org.lupa.Mozilla', Secret.SchemaFlags.NONE,
                               {k: Secret.SchemaAttributeType.STRING for k in ATTRS})
    try:
        if not store:
            value = Secret.password_lookup_sync(schema, ATTRS, None)
            if not value:
                raise SystemExit('Falta el acceso de Mozilla. Ejecuta python3 firma.py configurar.')
            return json.loads(value)
        values = []
        for field in ('JWT issuer (emisor)', 'JWT secret (secreto)'):
            answer = subprocess.run(['kdialog', '--title', 'Simply Images · Firma privada de Mozilla',
                                     '--password', f'Pega el {field} de addons.mozilla.org.\n'
                                     'Se guardará en el llavero del escritorio.'],
                                    capture_output=True, text=True)
            data = answer.stdout.strip()
            if answer.returncode or not data or any(c.isspace() for c in data):
                raise SystemExit('Configuración cancelada o incompleta. No se guardó ningún cambio.')
            values.append(data)
        if not Secret.password_store_sync(schema, ATTRS, Secret.COLLECTION_DEFAULT,
                                          'Simply Images · Firma privada de Mozilla', json.dumps(values), None):
            raise SystemExit('El llavero no guardó las credenciales.')
        print('Credenciales de Simply Images guardadas en el llavero.')
    except GLib.Error:
        raise SystemExit('No se pudo acceder al llavero de la sesión de escritorio.') from None


def web_ext(command, source, out, credentials=None):
    if not WEB_EXT.is_file() or not Path(NODE).is_file():
        raise SystemExit('Falta Node o web-ext. Consulta el README.')
    # Entorno explícito para que ninguna opción externa cambie el canal o el servidor.
    env = {'PATH':os.defpath, 'HOME':str(source.parent), 'NO_UPDATE_NOTIFIER':'1',
           'CI':'1', 'LANG':'C.UTF-8'}
    args = [str(NODE), str(WEB_EXT), command, '--source-dir', str(source),
            '--artifacts-dir', str(out), '--no-input', '--no-config-discovery']
    if command == 'sign':
        issuer, secret = credentials
        env.update(WEB_EXT_API_KEY=issuer, WEB_EXT_API_SECRET=secret)
        args.extend(['--channel', 'unlisted', '--approval-timeout', '300000'])
    elif command != 'lint':
        raise ValueError(command)
    result = subprocess.run(args, cwd=source.parent, env=env, capture_output=True, text=True)
    if command == 'lint':
        print(result.stdout)
        if result.returncode:
            raise SystemExit('La validación de Mozilla falló. No se enviará el paquete.')
    elif result.returncode:
        # No imprimir mensajes de la API que pudieran incluir datos de autenticación.
        msg = (result.stdout + result.stderr).lower()
        if '401' in msg or 'unauthorized' in msg:
            raise SystemExit('Mozilla rechazó las credenciales. Comprueba el emisor y el secreto.')
        if 'already exists' in msg or 'duplicate' in msg:
            raise SystemExit('La versión ya existe. Comprueba el panel de Mozilla antes de repetir.')
        raise SystemExit('No se completó la firma. Revisa el estado de la versión en el panel de Mozilla.')


def verify_contents(path):
    with ZipFile(path) as xpi:
        entries = xpi.namelist()
        if len(entries) != len(set(entries)) or set(entries) - set(FILES) - {
            'META-INF/manifest.mf', 'META-INF/mozilla.sf', 'META-INF/mozilla.rsa',
            'META-INF/cose.sig', 'META-INF/cose.manifest', 'META-INF/'
        }:
            raise SystemExit('El archivo incluye elementos inesperados.')
        if 'META-INF/mozilla.rsa' not in entries:
            raise SystemExit('Falta la firma de Mozilla.')
        for name in FILES:
            allowed = [(EXT/name).read_bytes()]
            if name == 'manifest.json':
                # AMO reescribe el JSON con dos espacios y escapes Unicode.
                allowed.append(json.dumps(manifest, indent=2).encode('ascii'))
            if name not in entries or xpi.read(name) not in allowed:
                raise SystemExit(f'Contenido distinto al revisado en {name}.')


def test_firefox(path=None):
    args = [sys.executable, str(ROOT/'tests/check.py')]
    if path:
        args += ['--firmado', str(path)]
    if subprocess.run(args, cwd=ROOT).returncode:
        raise SystemExit('Firefox no aceptó el paquete o fallaron las pruebas del visor.')


def accept(path):
    try:
        verify_contents(path)
    except BadZipFile:
        raise SystemExit('Archivo XPI inválido.') from None
    # Firefox valida la firma en una instalación no temporal en un perfil desechable.
    test_firefox(path)
    if path.resolve() != SIGNED.resolve():
        if SIGNED.exists():
            raise SystemExit('Ya hay una copia firmada. No se sobrescribió.')
        with SIGNED.open('xb') as dest, path.open('rb') as src:
            shutil.copyfileobj(src, dest)
    print('Paquete firmado y probado:', SIGNED)


def recover():
    if SIGNED.exists():
        return accept(SIGNED)
    credentials = keyring()
    result = subprocess.run(
        [str(NODE), str(ROOT/'tools/recuperar.mjs'), manifest['version']],
        input=json.dumps(credentials).encode(), env={}, stdout=subprocess.PIPE,
    )
    if result.returncode:
        raise SystemExit(result.returncode)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'simply-images.xpi'
        path.write_bytes(result.stdout)
        accept(path)


def prepare(sign):
    if manifest['browser_specific_settings']['gecko']['id'] != ID:
        raise SystemExit('El identificador ha cambiado. Revisa el manifiesto.')
    if sign and SIGNED.exists():
        return accept(SIGNED)
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp)/'extension'
        src.mkdir()
        # Nunca pasar la raíz del proyecto a web-ext.
        for name in FILES:
            if (EXT/name).is_symlink():
                raise SystemExit('Enlace simbólico inesperado en la extensión.')
            shutil.copyfile(EXT/name, src/name)
        work = Path(tmp)/'out'
        web_ext('lint', src, work)
        build()
        test_firefox()
        if any((src/n).read_bytes() != (EXT/n).read_bytes() for n in FILES):
            raise SystemExit('La extensión cambió durante las pruebas. Vuelve a comprobarla.')
        print('Validado:', TARGET, flush=True)
        if not sign:
            return
        credentials = keyring()
        folder = ROOT/'dist'/'pendiente'/manifest['version']
        if folder.is_dir() and list(folder.glob('*.xpi')):
            raise SystemExit('Hay una descarga pendiente. Usa verificar antes de volver a enviar.')
        folder.mkdir(parents=True, exist_ok=True)
        print('Solicitando firma privada a Mozilla (unlisted)…', flush=True)
        web_ext('sign', src, folder, credentials)
        candidates = list(folder.glob('*.xpi'))
        if len(candidates) != 1:
            raise SystemExit('Falta la descarga. Comprueba la revisión en el panel de Mozilla.')
        accept(candidates[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    for name in ('configurar', 'comprobar', 'firmar', 'recuperar'):
        sub.add_parser(name)
    sub.add_parser('verificar').add_argument('archivo', type=Path)
    args = parser.parse_args()
    if args.action == 'configurar':
        keyring(store=True)
    elif args.action == 'recuperar':
        recover()
    elif args.action == 'verificar':
        accept(args.archivo)
    else:
        prepare(args.action == 'firmar')


if __name__ == '__main__':
    main()
