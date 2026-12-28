"""Genera paquetes de Firefox y Chrome a partir del mismo visor."""
import argparse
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


CHROME = ROOT / 'dist' / 'chrome'
CHROME_ZIP = TARGET.with_name(TARGET.stem + '-chrome.zip')


def build_chrome():
    # Solo Chrome necesita rasterizar el icono. Firefox sigue usando el SVG.
    import gi
    gi.require_version('GdkPixbuf', '2.0')
    from gi.repository import GdkPixbuf

    config = manifest.copy()
    config.pop('browser_specific_settings')
    config['icons'] = {}
    files = {name: (EXT / name).read_bytes() for name in FILES
             if name not in ('manifest.json', 'icon.svg')}
    for size in (16, 32, 48, 128):
        name = f'icon-{size}.png'
        config['icons'][str(size)] = name
        icon = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(EXT / 'icon.svg'), size, size, True)
        files[name] = icon.save_to_bufferv('png', [], [])[1]
    files['manifest.json'] = (json.dumps(config, ensure_ascii=False, indent=2) + '\n').encode()
    CHROME.mkdir(parents=True, exist_ok=True)
    with ZipFile(CHROME_ZIP, 'w', compression=ZIP_DEFLATED) as out:
        for name, data in files.items():
            (CHROME / name).write_bytes(data)
            out.writestr(name, data)
    return CHROME


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('browser', choices=('firefox', 'chrome', 'all'), nargs='?', default='firefox')
    browser = parser.parse_args().browser
    if browser in ('firefox', 'all'):
        print(build())
    if browser in ('chrome', 'all'):
        print(build_chrome())
        print(CHROME_ZIP)
