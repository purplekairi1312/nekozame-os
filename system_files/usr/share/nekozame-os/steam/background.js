// nekozame's background behind game mode's home, library and search, for
// nekozame-steam-theme (an option: ~/.config/nekozame/steam.json, "background"). steam's
// class names are hashed and change with each update, so none are used: the page's
// full-window layers are found by their size and made see-through.
(function (src, kind, dim, key) {
  const ROUTES = /^(\/routes)?\/(library|search)/;
  // where game mode is: its router's place (the window's own address doesn't follow it)
  const path = () => {
    try { return (window.opener || window).SteamUIStore.WindowStore.GamepadUIMainWindowInstance.m_history.location.pathname; }
    catch (e) { return location.pathname; }
  };
  const doc = document, root = doc.querySelector(".BasicUI");
  if (!root) return "no BasicUI";
  let bg = doc.getElementById("nekozame-bg");
  // (steam draws its interface anew now and then: a background left beside an old one, out)
  if (bg && bg.nextElementSibling !== root) { bg.remove(); bg = null; }
  if (!bg) {
    bg = doc.createElement("div");
    bg.id = "nekozame-bg";
    bg.style.cssText = "position:fixed;inset:0;z-index:0;pointer-events:none;background:#1f1a29;display:none";
    const media = doc.createElement(kind === "video" ? "video" : "img");
    if (kind === "video") { media.autoplay = media.loop = media.muted = true; media.playsInline = true; }
    media.style.cssText = "width:100%;height:100%;object-fit:cover;image-rendering:pixelated";
    bg.appendChild(media);
    const shade = doc.createElement("div");
    shade.style.cssText = "position:absolute;inset:0";
    bg.appendChild(shade);
    root.parentNode.insertBefore(bg, root);
    root.style.position = "relative";
    root.style.zIndex = "1";
  }
  const media = bg.firstChild;
  if (media.src !== src) media.src = src;
  if (bg.firstChild.tagName !== (kind === "video" ? "VIDEO" : "IMG")) { bg.remove(); window.__nekozameBg = null; return "again"; }
  bg.lastChild.style.background = "rgba(0,0,0," + dim + ")";
  window.__nekozameBg = key;
  const W = () => innerWidth * 0.9, H = () => innerHeight * 0.5;
  const clear = () => {
    const on = ROUTES.test(path());
    bg.style.display = on ? "block" : "none";
    if (kind === "video") on ? media.play().catch(() => {}) : media.pause();
    for (const e of root.querySelectorAll("[data-nekozame-clear]")) {
      if (!on) {
        for (const p of ["background", "backdrop-filter", "visibility"]) e.style.removeProperty(p);
        e.removeAttribute("data-nekozame-clear");
      }
    }
    if (!on) return;
    // full-window layers: their colour, blur and the last game's big picture out of the way
    for (const e of root.querySelectorAll("div, img")) {
      if (e.hasAttribute("data-nekozame-clear")) continue;
      const r = e.getBoundingClientRect();
      if (r.width < W() || r.height < H()) continue;
      const cs = getComputedStyle(e);
      let hit = false;
      if (e.tagName === "IMG") { e.style.setProperty("visibility", "hidden", "important"); hit = true; }
      if (cs.backgroundImage !== "none" || cs.backgroundColor !== "rgba(0, 0, 0, 0)") {
        e.style.setProperty("background", "transparent", "important"); hit = true;
      }
      if (cs.backdropFilter !== "none" && /blur\((?!0px)/.test(cs.backdropFilter)) {
        e.style.setProperty("backdrop-filter", "none", "important"); hit = true;
      }
      if (hit) e.setAttribute("data-nekozame-clear", "");
    }
  };
  window.__nekozameBgObs?.disconnect();
  let t = 0;
  window.__nekozameBgObs = new MutationObserver(() => { clearTimeout(t); t = setTimeout(clear, 150); });
  window.__nekozameBgObs.observe(root, { childList: true, subtree: true });
  clear();
  return "ok " + root.querySelectorAll("[data-nekozame-clear]").length;
})
