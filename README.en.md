<img src="extension/icon.svg" width="72" alt="">

# Simply Images

**Google Images, simplified.** · Firefox 140+ · Chrome · [MIT](LICENSE)

[Español](README.md) · English

Open a Google Images result and browse with the arrow keys without losing your place. The grid blurs behind the photo and the controls follow your browser’s light or dark theme. The interface is in Spanish.

**Download 1.0.3** · [Firefox (XPI)](https://github.com/ds01100100/simply-images/releases/download/v1.0.3/Simply-Images-1.0.3-firmada.xpi) · [Chrome (ZIP)](https://github.com/ds01100100/simply-images/releases/download/v1.0.3/Simply-Images-1.0.3-chrome.zip)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/desktop-dark.png">
  <img src="docs/desktop.png" alt="Simply Images displaying a mountain landscape over a blurred grid">
</picture>

*Simulated results · [Firefox in light mode](docs/desktop.png) · [Chrome in dark mode](docs/desktop-dark.png) · [Narrow window](docs/narrow.png)*

## Install or update

### Firefox

Download the signed XPI. In desktop Firefox, open `about:addons`, click the gear and select **Install Add-on From File…**. Choose the XPI, confirm and reload [Google Images](https://www.google.com/imghp).

Mozilla signs the extension for unlisted distribution. Install [future releases](https://github.com/ds01100100/simply-images/releases/latest) manually.

### Chrome

Extract the Chrome ZIP into a folder you can keep. Open `chrome://extensions/`, enable **Developer mode**, click **Load unpacked** and select the folder containing `manifest.json`. Reload Google Images.

To update, replace the files in the same folder and click **Reload** on the Simply Images card.

## Controls

| Action | Shortcut |
|---|---|
| Browse | ← / → or swipe while fitted |
| Zoom | Wheel, + / − or double-click |
| Pan | Drag while zoomed |
| Fit | 0 or click the zoom percentage |
| Full screen / info / close | F / I / Esc |
| Close with the mouse | Click the photo or background |
| Copy or save | Right-click the image |

**Abrir imagen** opens the original and **Visitar** opens its source page. If the original is unavailable or uses HTTP, **Vista previa** indicates that only the thumbnail is available. Click **Simply Images** at the bottom right to restore Google's layout until you reload.

## Privacy

The viewer only runs on HTTPS image searches at `www.google.com/search` and `www.google.es/search` with `udm=2` or `tbm=isch`. Firefox displays access by domain. The extension requests no history, cookie, storage, download or clipboard permissions. It has no analytics or background process.

Opening a photo requests the HTTPS original without a referrer. The source server can see your IP and browser cookie policies apply. Hovering does not preload originals. Clicking Lens sends the image URL to Google Lens.

[Development and signing (Spanish)](docs/desarrollo.md) · [MIT license](LICENSE)

Independent project, unaffiliated with Google or Mozilla.
