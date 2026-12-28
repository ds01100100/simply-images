"""Empaqueta únicamente los archivos del visor, sin dependencias externas."""
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
EXT = ROOT / 'extension'
FILES = ('manifest.json', 'icon.svg', 'viewer.css', 'results.js', 'viewer.js')
manifest = json.loads((EXT / 'manifest.json').read_text())
TARGET = ROOT / 'dist' / ('Simply-Images-' + manifest['version'] + '.xpi')


def build():
    TARGET.parent.mkdir(exist_ok=True)
    with ZipFile(TARGET, 'w', compression=ZIP_DEFLATED) as out:
        for name in FILES:
            out.write(EXT / name, name)
    return TARGET


if __name__ == '__main__':
    print(build())
