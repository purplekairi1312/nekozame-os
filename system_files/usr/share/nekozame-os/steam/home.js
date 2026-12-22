// game mode's home with only your games, in the middle of the screen (an option:
// ~/.config/nekozame/steam.json, "home": "games"). what's new, friends' activity and
// steam's recommendations and sales under them are hidden. found by the games row
// itself (react-virtualized's grid, a stable name), not steam's hashed class names.
(function (key) {
  const doc = document;
  window.__nekozameHome = key;
  const undo = () => {
    for (const e of doc.querySelectorAll("[data-nekozame-hidden]")) { e.style.removeProperty("display"); e.removeAttribute("data-nekozame-hidden"); }
    for (const e of doc.querySelectorAll("[data-nekozame-moved]")) { e.style.removeProperty("transform"); e.removeAttribute("data-nekozame-moved"); }
  };
  const apply = () => {
    const home = /\/routes\/library\/home/.test(location.href);
    const grid = home && doc.querySelector(".BasicUI .ReactVirtualized__Grid");
    if (!grid) return undo();
    // up to the page's scroller: everything after the games' branch hidden
    let e = grid, section = null;
    while (e.parentElement) {
      const p = e.parentElement;
      let after = false;
      for (const c of p.children) {
        if (c === e) { after = true; continue; }
        if (after && !c.hasAttribute("data-nekozame-hidden")) { c.style.setProperty("display", "none", "important"); c.setAttribute("data-nekozame-hidden", ""); }
      }
      const ov = getComputedStyle(p).overflowY;
      if (ov === "auto" || ov === "scroll") { section = e; break; }
      e = p;
    }
    if (!section) return;
    // the row in the middle of the screen
    const r = grid.getBoundingClientRect();
    const was = parseFloat(section.dataset.nekozameMoved || "0");
    const by = Math.round(was + (innerHeight - r.height) / 2 - r.top);
    if (Math.abs(by - was) > 2) { section.style.setProperty("transform", "translateY(" + by + "px)"); section.dataset.nekozameMoved = by; }
  };
  if (window.__nekozameHomeObs) window.__nekozameHomeObs.disconnect();
  let t = 0;
  window.__nekozameHomeObs = new MutationObserver(() => { clearTimeout(t); t = setTimeout(apply, 150); });
  window.__nekozameHomeObs.observe(doc.querySelector(".BasicUI") || doc.body, { childList: true, subtree: true });
  apply();
  return "ok";
})
