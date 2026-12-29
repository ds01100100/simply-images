"use strict";

(() => {
  const R = SimplyResults;
  // Firefox puede conservar el DOM inyectado en pestañas abiertas al actualizar.
  for (const id of ["simply-images", "lupa"]) {
    document.querySelectorAll(`body > button#${id}-switch[aria-pressed], body > dialog#${id}-view`)
      .forEach(node => node.remove());
  }
  if (!R.active()) return;

  const icons = {
    previous: "M15 5l-7 7 7 7", next: "M9 5l7 7-7 7", close: "M6 6l12 12M6 18L18 6",
    plus: "M5 12h14M12 5v14", minus: "M5 12h14",
    full: "M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5",
    exit: "M8 4v5H3M21 9h-5V4M16 20v-5h5M3 15h5v5",
    info: "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0M12 11v5m0-9v.3",
    open: "M5 12H19M12 5l7 7-7 7",
    external: "M14 4h6v6M20 4l-9 9M9 5H5a1 1 0 0 0-1 1v13a1 1 0 0 0 1 1h13a1 1 0 0 0 1-1v-4",
    link: "M10 14l4-4M7 11l-2 2a4.25 4.25 0 0 0 6 6l2-2M11 7l2-2a4.25 4.25 0 0 1 6 6l-2 2",
    lens: "M4 10V7a2 2 0 0 1 2-2h3l1-2h4l1 2h3a2 2 0 0 1 2 2v3M4 14v4a2 2 0 0 0 2 2h4M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0M18 18h2v2h-2z",
  };
  function el(tag, parent, cls = "", text = "") {
    const n = document.createElement(tag);
    if (cls) n.className = "lp-" + cls;
    if (text) n.textContent = text;
    parent.append(n);
    return n;
  }
  function icon(parent, name) {
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("viewBox", "0 0 24 24");
    svg.setAttribute("aria-hidden", "true");
    if (name === "logo") {
      svg.setAttribute("viewBox", "0 -4 64 64");
      svg.setAttribute("class", "lp-mark");
      for (const [fill, d] of [
        ["#f0fff9", "M1 7Q1 3 5 3H21Q25 3 25 7V13H19Q11 13 11 21H5Q1 21 1 17ZM27 7Q27 3 31 3H46Q50 3 50 7V13H27ZM1 27Q1 23 5 23H11V43H5Q1 43 1 39Z"],
        ["#55e4b7", "M14 22Q14 16 20 16H57Q63 16 63 22V48Q63 54 57 54H20Q14 54 14 48Z"],
        ["#102b3b", "M32 27A5 5 0 1 1 22 27A5 5 0 1 1 32 27M14 48L24 40Q26 38 28 40L33 44L47 33Q49 31 51 33L63 43V48Q63 54 57 54H20Q14 54 14 48Z"]
      ]) {
        const part = document.createElementNS(svg.namespaceURI, "path");
        part.setAttribute("fill", fill);
        part.setAttribute("d", d);
        svg.append(part);
      }
      parent.append(svg);
      return;
    }
    const path = document.createElementNS(svg.namespaceURI, "path");
    path.setAttribute("d", icons[name]);
    svg.append(path);
    parent.append(svg);
    return path;
  }
  function control(parent, name, label, action, text = "") {
    const n = el(action ? "button" : "a", parent, name);
    n.title = label;
    n.setAttribute("aria-label", label);
    icon(n, name);
    if (text) el("span", n, "", text);
    if (action) {
      n.type = "button";
      n.addEventListener("click", action);
    } else {
      n.target = "_blank";
      n.rel = "noopener noreferrer";
    }
    return n;
  }

  let enabled = true, current = null, origin = null, image, serial = 0, scale = 1;
  let ownFullscreen = false;
  let retry, toastTimer, pending, lastUrl = location.href;
  const toggle = control(document.body, "logo", "Activar o desactivar el visor en esta página", () => {
    enabled = !enabled;
    toggle.setAttribute("aria-pressed", String(enabled));
    toggle.lastChild.textContent = enabled ? "Simply Images" : "Activar Simply Images";
    if (!enabled) R.reset();
    else R.arrange();
  }, "Simply Images");
  toggle.id = "simply-images-switch";
  toggle.setAttribute("aria-pressed", "true");

  const dialog = el("dialog", document.body);
  dialog.id = "simply-images-view";
  dialog.setAttribute("aria-label", "Visor de imágenes");
  const bar = el("div", dialog, "bar");
  const brand = el("div", bar, "brand");
  icon(brand, "logo");
  const count = el("span", bar, "count");
  const zoomGroup = el("div", bar, "zoom");
  zoomGroup.setAttribute("role", "group");
  zoomGroup.setAttribute("aria-label", "Zoom");
  const zoomOut = control(zoomGroup, "minus", "Alejar (−)", () => zoom(scale / 1.4));
  const reset = el("button", zoomGroup, "reset");
  reset.title = "Ajustar a la ventana (0)";
  reset.onclick = () => zoom(1);
  const zoomIn = control(zoomGroup, "plus", "Acercar (+)", () => zoom(scale * 1.4));
  const info = control(bar, "info", "Mostrar u ocultar detalles (I)", details);
  info.setAttribute("aria-pressed", "true");
  const full = control(bar, "full", "Pantalla completa (F)", fullscreen);
  const close = control(bar, "close", "Cerrar (Esc)", finish);

  const canvas = el("div", dialog, "canvas");
  const frame = el("div", canvas, "frame");
  const stage = el("div", frame, "stage");
  const prev = control(canvas, "previous", "Anterior (←)", () => move(-1));
  const next = control(canvas, "next", "Siguiente (→)", () => move(1));
  const footer = el("div", dialog, "footer");
  const meta = el("div", footer, "meta");
  const title = el("strong", meta);
  const detailsLine = el("div", meta, "details");
  const domain = el("span", detailsLine);
  const status = el("span", detailsLine);
  status.setAttribute("role", "status");
  const actions = el("div", footer, "actions");
  const copy = control(actions, "link", "Copiar enlace de la imagen", async () => {
    try {
      await navigator.clipboard.writeText(openImage.href);
      notify("Enlace copiado");
    } catch { notify("Usa el botón derecho sobre «Abrir imagen» para copiar el enlace."); }
  });
  const lens = control(actions, "lens", "Buscar por imagen en Google Lens");
  const source = control(actions, "external", "Visitar la página de origen", null, "Visitar");
  const openImage = control(actions, "open", "Abrir imagen en otra pestaña", null, "Abrir imagen");
  const toast = el("div", dialog, "toast");
  toast.setAttribute("role", "status");

  function notify(text) {
    clearTimeout(toastTimer);
    toast.textContent = text;
    toastTimer = setTimeout(() => { toast.textContent = ""; }, 3000);
  }
  function link(node, href) {
    node.hidden = !href;
    if (href) node.href = href;
    else node.removeAttribute("href");
  }
  function links(data) {
    const url = data.original;
    domain.textContent = data.source ? new URL(data.source).hostname.replace(/^www\./, "") : "";
    link(source, data.source);
    link(openImage, url);
    link(lens, url ? "https://lens.google.com/uploadbyurl?url=" + encodeURIComponent(url) : "");
    copy.hidden = !url;
  }

  // Permite arrastrar los extremos de la foto fuera de las barras del visor.
  function extendImage(box) {
    const bounds = dialog.getBoundingClientRect();
    const left = box.left - bounds.left, top = box.top - bounds.top;
    const inset = [top, bounds.right - box.right, bounds.bottom - box.bottom, left];
    frame.style.setProperty("--lp-inset", inset.map(n => -n + "px").join(" "));
    stage.style.padding = inset.map(n => n + "px").join(" ");
  }

  const overlays = [bar, footer, prev, next];
  let idleTimer;

  function hideOverlaps() {
    const photo = image.getBoundingClientRect();
    for (const control of overlays) {
      if (control.hidden) continue;
      const rect = control.getBoundingClientRect();
      const overlaps = photo.left < rect.right && photo.right > rect.left &&
        photo.top < rect.bottom && photo.bottom > rect.top;
      control.classList.toggle("lp-idle", overlaps);
    }
  }

  function wakeControls() {
    clearTimeout(idleTimer);
    for (const control of overlays) control.classList.remove("lp-idle");
    if (scale > 1 && dialog.open && !dialog.inert) {
      idleTimer = setTimeout(hideOverlaps, 1500);
    }
  }

  dialog.addEventListener("pointermove", wakeControls);
  dialog.addEventListener("pointerup", wakeControls);
  dialog.addEventListener("focusin", wakeControls);

  const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
  let opening;
  const collapsed = { opacity: 0, transform: "scale(0.94)" };
  let displayedScale = 1, zoomFrame = 0, lastDraw = 0, slide;

  function zoom(value, x = frame.clientWidth / 2, y = frame.clientHeight / 2, animate = true) {
    // Las ráfagas de rueda pueden llegar antes de cada fotograma.
    const begin = zoomFrame ? lastDraw : performance.now();
    cancelAnimationFrame(zoomFrame);
    zoomFrame = 0;
    if (animate) {
      opening?.cancel();
      slide?.cancel();
    }
    const old = image.getBoundingClientRect();
    const box = frame.getBoundingClientRect();
    const fx = (box.left + x - old.left) / (old.width || 1);
    const fy = (box.top + y - old.top) / (old.height || 1);
    const aspect = (image.naturalWidth || 1) / (image.naturalHeight || 1);
    const fit = Math.min(frame.clientWidth, frame.clientHeight * aspect);
    const start = displayedScale;
    scale = Math.max(1, Math.min(6, value));
    wakeControls();
    zoomOut.disabled = scale <= 1;
    zoomIn.disabled = scale >= 6;
    reset.textContent = Math.round(scale * 100) + "%";

    // Conserva el punto de la foto bajo el cursor durante todo el gesto.
    function draw(size) {
      displayedScale = size;
      const w = fit * size;
      stage.classList.toggle("lp-zoomed", size > 1);
      if (size > 1) extendImage(box);
      else stage.style.padding = "";
      image.style.width = w + "px";
      image.style.height = w / aspect + "px";
      stage.scrollLeft = w * fx - x;
      stage.scrollTop = w / aspect * fy - y;
    }

    if (!animate || reducedMotion.matches || start === scale) return draw(scale);
    lastDraw = begin;
    function step(now) {
      const t = Math.max(0, (now - begin) / 200);
      lastDraw = now;
      if (t >= 1) {
        zoomFrame = 0;
        return draw(scale);
      }
      draw(scale + (start - scale) * (1 - t) ** 3);
      zoomFrame = requestAnimationFrame(step);
    }
    zoomFrame = requestAnimationFrame(step);
  }

  function layoutImage(value) {
    zoom(value, undefined, undefined, false);
  }

  function show(tile, list) {
    const data = R.read(tile);
    if (!data) return;
    current = tile;
    const token = ++serial;
    clearTimeout(retry);
    notify("");
    const idx = list.indexOf(tile);
    count.textContent = (idx + 1) + " / " + list.length;
    prev.disabled = idx <= 0;
    next.disabled = idx === list.length - 1;
    title.textContent = title.title = data.title;
    links(data);
    status.textContent = "Buscando original…";
    if (!dialog.open) {
      dialog.showModal();
      close.focus({ preventScroll: true });
      if (!reducedMotion.matches) {
        opening = dialog.animate([collapsed, { opacity: 1, transform: "scale(1)" }], {
          duration: 300, easing: "cubic-bezier(0.05, 0.7, 0.1, 1)"
        });
      }
    }
    // Draw the existing thumbnail while the chosen original loads.
    const preview = new Image();
    preview.alt = data.title;
    preview.draggable = false;
    preview.referrerPolicy = "no-referrer";
    if (data.preview) preview.src = data.preview;
    if (image) image.removeAttribute("src");
    stage.replaceChildren(preview);
    image = preview;
    image.onload = () => { if (image === preview) layoutImage(scale); };
    layoutImage(1);
    if (!data.original) R.reveal(tile);

    function resolve(attempt) {
      if (token !== serial) return;
      const updated = R.read(tile);
      if (updated) links(updated);
      const url = updated?.original;
      if (!url && attempt < 8) {
        retry = setTimeout(() => resolve(attempt + 1), 120);
        return;
      }
      if (!url?.startsWith("https://")) {
        status.textContent = "Vista previa · Original no disponible";
        return;
      }
      const large = new Image();
      large.referrerPolicy = "no-referrer";
      large.alt = data.title;
      large.draggable = false;
      status.textContent = "Cargando original…";
      pending = large;
      large.onload = () => {
        if (token !== serial) return;
        pending = null;
        stage.replaceChildren(large);
        image = large;
        status.textContent = large.naturalWidth + " × " + large.naturalHeight;
        layoutImage(scale);
      };
      large.onerror = () => {
        if (token !== serial) return;
        pending = null;
        status.textContent = "Vista previa · No se pudo cargar el original";
      };
      large.src = url;
    }
    if (pending) pending.removeAttribute("src");
    pending = null;
    resolve(0);
  }

  function move(delta) {
    const list = R.tiles();
    const idx = list.indexOf(current);
    if (idx < 0 || !list[idx + delta]) return;
    slide?.cancel();
    show(list[idx + delta], list);
    if (reducedMotion.matches) return;
    slide = stage.animate([
      { opacity: 0, transform: `translateX(${delta * 30}px)` },
      { opacity: 1, transform: "translateX(0)" }
    ], { duration: 250, easing: "cubic-bezier(0.2, 0, 0, 1)" });
  }
  async function finish() {
    if (!dialog.open || dialog.inert) return;
    dialog.inert = true;
    clearTimeout(idleTimer);
    clearTimeout(closeTimer);
    drag = null;
    ++serial;
    clearTimeout(retry);
    if (ownFullscreen && document.fullscreenElement === document.documentElement) document.exitFullscreen().catch(() => {});
    cancelAnimationFrame(zoomFrame);
    zoomFrame = 0;
    if (!reducedMotion.matches && !document.hidden) {
      // Si se cierra durante la entrada, continúa desde la escala y opacidad actuales.
      const style = getComputedStyle(dialog);
      const from = { opacity: style.opacity, transform: style.transform };
      opening?.cancel();
      const exit = dialog.animate([from, collapsed], {
        duration: 150, easing: "cubic-bezier(0.3, 0, 0.8, 0.15)", fill: "forwards"
      });
      await exit.finished.catch(() => {});
      exit.cancel();
    }
    opening?.cancel();
    slide?.cancel();
    dialog.close();
    dialog.inert = false;
    if (pending) pending.removeAttribute("src");
    pending = null;
    stage.replaceChildren();
    image = null;
    current = null;
    origin?.focus({ preventScroll: true });
  }
  function details() {
    footer.hidden = !footer.hidden;
    info.setAttribute("aria-pressed", String(!footer.hidden));
  }
  async function fullscreen() {
    try {
      if (ownFullscreen && document.fullscreenElement === document.documentElement) await document.exitFullscreen();
      else { ownFullscreen = true; await document.documentElement.requestFullscreen(); }
    } catch {
      ownFullscreen = false;
      notify("Usa F11 para la pantalla completa del navegador.");
    }
  }
  document.addEventListener("fullscreenchange", () => {
    if (!document.fullscreenElement) ownFullscreen = false;
    const on = ownFullscreen && document.fullscreenElement === document.documentElement;
    full.querySelector("path").setAttribute("d", icons[on ? "exit" : "full"]);
    full.title = on ? "Salir de pantalla completa (F)" : "Pantalla completa (F)";
    full.setAttribute("aria-label", full.title);
  });
  new ResizeObserver(() => { if (dialog.open && !dialog.inert && image) layoutImage(scale); }).observe(frame);
  dialog.addEventListener("cancel", e => { e.preventDefault(); finish(); });
  stage.addEventListener("wheel", e => {
    if (e.ctrlKey || !e.deltaY) return;
    e.preventDefault();
    opening?.cancel();
    const b = frame.getBoundingClientRect();
    const pixels = e.deltaY * (e.deltaMode === 1 ? 32 : e.deltaMode === 2 ? 100 : 1);
    const steps = Math.max(-1, Math.min(1, pixels / 100));
    zoom(scale * 1.2 ** -steps, e.clientX - b.left, e.clientY - b.top);
  }, { passive: false });
  let drag, closeTimer;
  // El escenario captura el puntero para distinguir clics de gestos.
  dialog.addEventListener("click", e => {
    if (!e.target.closest("button, a") && !stage.contains(e.target)) finish();
  });
  const cancelClose = () => clearTimeout(closeTimer);
  dialog.addEventListener("pointerdown", cancelClose, true);
  stage.addEventListener("wheel", cancelClose, { passive: true });
  stage.addEventListener("dblclick", () => {
    cancelClose();
    zoom(scale > 1 ? 1 : 2);
  });
  stage.addEventListener("pointerdown", e => {
    if (e.button !== 0 || !e.isPrimary) return;
    if (displayedScale !== scale) layoutImage(displayedScale);
    const reveal = e.pointerType === "touch" && overlays.some(c => c.classList.contains("lp-idle"));
    wakeControls();
    drag = { x: e.clientX, y: e.clientY, left: stage.scrollLeft, top: stage.scrollTop,
      blank: e.target === stage, reveal };
    stage.setPointerCapture(e.pointerId);
  });
  stage.addEventListener("pointermove", e => {
    if (!drag || !e.isPrimary) return;
    if (Math.hypot(e.clientX - drag.x, e.clientY - drag.y) >= 5) drag.moved = true;
    if (scale === 1) return;
    stage.scrollLeft = drag.left + drag.x - e.clientX;
    stage.scrollTop = drag.top + drag.y - e.clientY;
  });
  stage.addEventListener("pointercancel", () => { drag = null; });
  stage.addEventListener("pointerup", e => {
    if (!drag || !e.isPrimary) return;
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    const { blank, moved, reveal } = drag;
    drag = null;
    if (scale === 1 && Math.abs(dx) > 55 && Math.abs(dx) > 1.5 * Math.abs(dy)) move(dx > 0 ? -1 : 1);
    else if (!reveal && !moved && Math.hypot(dx, dy) < 5) {
      if (blank) finish();
      else closeTimer = setTimeout(finish, 350);
    }
  });

  window.addEventListener("keydown", e => {
    if (!dialog.open || dialog.inert || e.ctrlKey || e.metaKey || e.altKey) return;
    wakeControls();
    const actions = new Map([
      ["escape", finish], ["arrowleft", () => move(-1)], ["arrowright", () => move(1)],
      ["i", details], ["f", fullscreen], ["+", () => zoom(scale * 1.4)],
      ["=", () => zoom(scale * 1.4)], ["-", () => zoom(scale / 1.4)], ["0", () => zoom(1)]
    ]);
    cancelClose();
    const fn = actions.get(e.key.toLowerCase());
    if (fn) { e.preventDefault(); e.stopImmediatePropagation(); fn(); }
  }, true);
  window.addEventListener("click", e => {
    if (!e.isTrusted || !enabled || dialog.open || e.button !== 0 ||
        e.ctrlKey || e.shiftKey || e.metaKey || e.altKey || !R.active()) return;
    const target = e.target;
    if (target.closest("button, [role=menuitem], [aria-haspopup=menu], #simply-images-switch")) return;
    const tile = R.tileOf(target);
    const img = R.photo(tile);
    if (!img) return;
    const box = img.getBoundingClientRect();
    if (e.detail && (e.clientX < box.left || e.clientX > box.right || e.clientY < box.top || e.clientY > box.bottom)) return;
    if (!e.detail && !target.contains(img)) return;
    const list = R.tiles();
    if (!list.includes(tile)) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    origin = document.activeElement;
    show(tile, list);
  }, true);

  let queued = false;
  function refresh() {
    queued = false;
    if (lastUrl !== location.href) {
      lastUrl = location.href;
      finish();
    }
    toggle.hidden = !R.active();
    if (toggle.hidden || !enabled) R.reset();
    else R.arrange();
  }
  function schedule() {
    if (!queued) {
      queued = true;
      setTimeout(refresh, 90);
    }
  }
  new MutationObserver(changes => {
    if (changes.some(c => !dialog.contains(c.target) && !toggle.contains(c.target))) schedule();
  }).observe(document.body, { childList: true, subtree: true });
  window.addEventListener("popstate", schedule);
  window.addEventListener("pageshow", schedule);
  document.addEventListener("load", e => {
    if (e.target.tagName === "IMG" && !dialog.contains(e.target)) schedule();
  }, true);
  refresh();
})();
