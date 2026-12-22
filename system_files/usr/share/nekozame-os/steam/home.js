// game mode's home with your games in the middle (an option: ~/.config/nekozame/steam.json,
// "home": "games"). what's new, friends' activity and steam's recommendations under them
// are tucked away, faded out; moving down to them brings them back in, sliding up, and
// going back up to the games tucks them away again. found by the games row itself
// (react-virtualized's grid, a stable name), not steam's hashed class names.
(function (key) {
  const doc = document;
  window.__nekozameHome = key;
  // where game mode is: its router's place (the window's own address doesn't follow it)
  const path = () => {
    try { return (window.opener || window).SteamUIStore.WindowStore.GamepadUIMainWindowInstance.m_history.location.pathname; }
    catch (e) { return location.pathname; }
  };
  const EASE = "cubic-bezier(.2,.8,.2,1)";
  if (!doc.getElementById("nekozame-home-style")) {
    const st = doc.createElement("style");
    st.id = "nekozame-home-style";
    st.textContent =
      "[data-nekozame-tucked]{transition:opacity .45s " + EASE + ",transform .45s " + EASE + ";}" +
      "body:not(.nekozame-home-open) [data-nekozame-tucked]{opacity:0;transform:translateY(48px);}" +
      "[data-nekozame-moved]{transition:transform .45s " + EASE + ";}" +
      "body.nekozame-home-open [data-nekozame-moved]{transform:none !important;}";
    (doc.head || doc.documentElement).appendChild(st);
  }
  const undo = () => {
    doc.body.classList.remove("nekozame-home-open");
    for (const e of doc.querySelectorAll("[data-nekozame-tucked]")) e.removeAttribute("data-nekozame-tucked");
    for (const e of doc.querySelectorAll("[data-nekozame-moved]")) { e.style.removeProperty("transform"); e.removeAttribute("data-nekozame-moved"); }
  };
  window.__nekozameHomeUndo = () => { undo(); doc.getElementById("nekozame-home-style")?.remove(); };
  let section = null;
  const apply = () => {
    const home = /\/library\/home/.test(path());
    const grid = home && doc.querySelector(".BasicUI .ReactVirtualized__Grid");
    if (!grid) { section = null; return undo(); }
    // up to the page's scroller: everything after the games' branch tucked away
    let e = grid;
    section = null;
    while (e.parentElement) {
      const p = e.parentElement;
      let after = false;
      for (const c of p.children) {
        if (c === e) { after = true; continue; }
        if (after && !c.hasAttribute("data-nekozame-tucked")) c.setAttribute("data-nekozame-tucked", "");
      }
      const ov = getComputedStyle(p).overflowY;
      if (ov === "auto" || ov === "scroll") { section = e; break; }
      e = p;
    }
    if (!section || doc.body.classList.contains("nekozame-home-open")) return;
    // the row in the middle of the screen
    const r = grid.getBoundingClientRect();
    const was = parseFloat(section.dataset.nekozameMoved || "0");
    const by = Math.round(was + (innerHeight - r.height) / 2 - r.top);
    if (Math.abs(by - was) > 2) { section.style.setProperty("transform", "translateY(" + by + "px)"); section.dataset.nekozameMoved = by; }
  };
  // where the controller's focus is: below the games, the rest comes in; on them, it goes
  if (!window.__nekozameHomeFocus) {
    window.__nekozameHomeFocus = ev => {
      if (!window.__nekozameHome || !section) return;
      const below = !!ev.target.closest?.("[data-nekozame-tucked]");
      doc.body.classList.toggle("nekozame-home-open", below);
    };
    doc.addEventListener("focusin", ev => window.__nekozameHomeFocus(ev), true);
  }
  if (window.__nekozameHomeObs) window.__nekozameHomeObs.disconnect();
  let t = 0;
  window.__nekozameHomeObs = new MutationObserver(() => { clearTimeout(t); t = setTimeout(apply, 150); });
  window.__nekozameHomeRoot = doc.querySelector(".BasicUI") || doc.body;
  window.__nekozameHomeObs.observe(window.__nekozameHomeRoot, { childList: true, subtree: true });
  apply();
  return "ok";
})
