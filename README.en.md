<img src="extension/icon.svg" width="72" alt="">

# Simply Images

Firefox 140+ · Chrome · [MIT](LICENSE)

[Español](README.md) · English

## Summary

Open Google Images results in a larger viewer and browse with the arrow keys. No preloading of originals or tracking.

## Description

Looking for the right photo among dozens of results? Open a thumbnail and compare images with the arrow keys without switching tabs.

The viewer follows your browser’s light or dark theme. The controls are in Spanish.

- Browse with ← and → or the side buttons.
- Zoom with the wheel or a double-click. Drag to explore details and press 0 to fit the image.
- When zoomed in, controls covering the photo fade out after 1.5 seconds of inactivity. Move the pointer or tap the screen to bring them back.
- Press F for full screen and I to show or hide image information.
- Copy the link, visit the source page or open the image in another tab.
- Press Esc or click the background to return to the grid.

Simply Images rearranges supported rows and hides ad blocks and related searches it recognizes. Select Simply Images in the bottom right corner to restore Google’s view until you reload.

Works on image results at www.google.com and www.google.es. Selecting a photo asks your browser to load the original from its host when available. If the host blocks it, the preview stays visible. Choosing Google Lens sends the full image URL to Google to find matches. No separate account or tracking.

An independent open-source project, unaffiliated with Google or Mozilla.

## Install from the official stores

- **Chrome** · [Install from the Chrome Web Store](https://chromewebstore.google.com/detail/simply-images/ikddahlpfddmblmghhgcgfnbcfpeiokj)
- **Firefox** · [Install from Firefox Add-ons](https://addons.mozilla.org/en-US/firefox/addon/simply-images/)

You can also follow the [manual installation instructions](#manual-installation).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/desktop-dark.png">
  <img src="docs/desktop.png" alt="Simply Images displaying a mountain landscape over a blurred grid">
</picture>

*Simulated results · [Firefox in light mode](docs/desktop.png) · [Chrome in dark mode](docs/desktop-dark.png) · [Narrow window](docs/narrow.png)*

## Manual installation

**1.2.1** · [Chrome (ZIP)](https://github.com/ds01100100/simply-images/releases/download/v1.2.1/Simply-Images-1.2.1-chrome.zip) · [Firefox (signed XPI)](https://github.com/ds01100100/simply-images/releases/download/v1.2.1/Simply-Images-1.2.1.xpi) · [Privacy policy](https://ds01100100.github.io/simply-images/privacy/)

### Firefox

Download `Simply-Images-1.2.1.xpi`, open `about:addons` in Firefox and click the gear icon. Choose **Install Add-on From File…**, select the XPI and click **Add**. Mozilla has signed the package and the extension stays installed after Firefox restarts.

For a permanent installation, download the [signed 1.0.3 release](https://github.com/ds01100100/simply-images/releases/tag/v1.0.3) from GitHub and select **Install Add-on From File…** in `about:addons`.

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

**Abrir imagen** opens the original and **Visitar** opens its source page. If the original is unavailable or uses HTTP, **Vista previa** indicates that only the thumbnail is available.

## Privacy

The viewer only runs on HTTPS image searches at `www.google.com/search` and `www.google.es/search` with `udm=2` or `tbm=isch`. Firefox displays access by domain. The extension requests no history, cookie, storage, download or clipboard permissions. It has no analytics or background process.

Opening a photo requests the HTTPS original without a referrer. The source server can see your IP and browser cookie policies apply. Hovering does not preload originals. Clicking Lens sends the image URL to Google Lens.

## Changelog

### 1.2.1 · December 29, 2026

- Smoother, more precise zoom.
- Material 3 animations for opening and closing the viewer and switching images.
- When zoomed in, controls covering the image hide automatically after 1.5 seconds of inactivity.
- Improved layout in narrow windows and support for reduced motion.

<details>
<summary><strong>Previous versions</strong></summary>

### 1.1.0 · December 28, 2026

- New visual identity for Simply Images.
- Support for Chrome and Firefox.
- Redesigned viewer with light and dark themes, a blurred background and floating controls.
- Documentation in English and Spanish.

### 1.0.0 · December 26, 2026

- First Firefox release, originally called Lupa.
- Image viewer with navigation, zoom and full-screen mode.

</details>

## Project

[Development and signing (Spanish)](docs/desarrollo.md) · [MIT license](LICENSE)
