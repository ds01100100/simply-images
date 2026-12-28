"use strict";

const SimplyResults = (() => {
  function active() {
    const params = new URLSearchParams(location.search);
    return location.pathname === "/search" &&
      (params.has("udm") ? params.get("udm") === "2" : params.get("tbm") === "isch");
  }

  const card = '[data-docid], [data-attrid="images universal"], .ivg-i, [data-ri][data-ved]';
  const direct = 'a[href*="imgurl="]';
  const exclude = 'nav, header, [role="navigation"], [role="dialog"], .pla-unit, [data-text-ad]';

  const extras = [
    '[data-attrid="related searches"]', '[data-attrid="images related searches"]',
    '[aria-label="Búsquedas relacionadas"]', '[aria-label="Related searches"]',
    '.pla-unit', '[data-text-ad]'
  ].join(", ");

  function tileOf(element) {
    return element.closest(card) || element.closest(direct);
  }

  function photo(tile) {
    if (!tile || tile.closest(exclude)) return null;
    let best = null, area = 0;
    for (const img of tile.querySelectorAll("img")) {
      if (img.width < 48 || img.height < 40) continue;
      if (img.width * img.height > area) {
        area = img.width * img.height;
        best = img;
      }
    }
    return best;
  }

  function tiles() {
    const found = new Set();
    for (const node of document.querySelectorAll(card + ", " + direct)) {
      const img = photo(node);
      if (img && img.getClientRects().length) found.add(tileOf(img));
    }
    return [...found];
  }

  // Reject credentials, non-web schemes and obvious local addresses. Only
  // HTTPS is used for automatic image loads. HTTP links remain manual.
  function web(value) {
    if (!value) return "";
    try {
      const url = new URL(value);
      const host = url.hostname.replace(/\.$/, "");
      if (!["https:", "http:"].includes(url.protocol) || url.username || url.password ||
          !host.includes(".") || /(?:^|\.)(?:localhost|local|internal|lan|home|arpa)$/.test(host) ||
          /^\d+\.\d+\.\d+\.\d+$/.test(host) || host.startsWith("[")) return "";
      return url.href;
    } catch { return ""; }
  }

  function read(tile) {
    const img = photo(tile);
    if (!img) return null;
    const links = [...tile.querySelectorAll("a[href]")];
    const parentLink = tile.closest("a[href]");
    if (parentLink) links.unshift(parentLink);
    let original = "", source = "", fallback = "";
    for (const a of links) {
      let url;
      try { url = new URL(a.href); } catch { continue; }
      original ||= web(url.searchParams.get("imgurl"));
      source ||= web(url.searchParams.get("imgrefurl"));
      if (!/(^|\.)google\.(com|es)$/.test(url.hostname)) fallback ||= web(a.href);
    }
    original ||= web(tile.dataset.ou) || web(img.dataset.iurl) || web(img.dataset.ou);
    source ||= web(tile.dataset.lpage) || web(tile.dataset.ru) || fallback;
    const title = img.alt?.trim() || tile.getAttribute("aria-label") || "Imagen";
    const src = img.currentSrc || img.src;
    const preview = /^data:image\//i.test(src) || src.startsWith("blob:") ? src : web(src);
    return { img, preview, original, source, title };
  }

  // Some Google layouts populate the link only upon entering the result.
  // Trigger that UI only for the item explicitly selected by the user.
  function reveal(tile) {
    const img = photo(tile);
    if (!img) return;
    img.dispatchEvent(new PointerEvent("pointerover", { bubbles: true }));
    img.dispatchEvent(new MouseEvent("mouseover", { bubbles: true }));
  }

  // Keep the search page intact. Only regular, contiguous groups qualify
  // for the grid. Mixed rows keep Google's layout and lazy loading.
  function arrange() {
    for (const extra of document.querySelectorAll(extras)) {
      if (!extra.closest("header,nav,form") && !extra.hasAttribute("data-simply-images-extra")) {
        extra.setAttribute("data-simply-images-extra", "");
      }
    }
    const marks = [];
    for (const node of document.querySelectorAll(card + ", " + direct)) {
      if (node.querySelector("[data-simply-images-photo]")) continue;
      const img = photo(node);
      if (!img || tileOf(img) !== node) continue;
      marks.push([node, img]);
    }
    for (const [node, img] of marks) {
      node.setAttribute("data-simply-images-card", "");
      img.setAttribute("data-simply-images-photo", "");
    }
    const parents = new Set([...document.querySelectorAll("[data-simply-images-card]")].map(n => n.parentElement));
    for (const row of parents) {
      const items = [...row.children].filter(n => !n.matches("script, style, [data-simply-images-extra]"));
      row.toggleAttribute("data-simply-images-grid", items.length >= 3 && items.every(n => n.hasAttribute("data-simply-images-card")));
    }
  }

  function reset() {
    for (const key of ["grid", "card", "photo", "extra"]) {
      const attr = "data-simply-images-" + key;
      document.querySelectorAll("[" + attr + "]").forEach(n => n.removeAttribute(attr));
    }
  }
  return { active, tileOf, tiles, photo, read, reveal, arrange, reset };
})();
