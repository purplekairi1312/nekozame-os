// a sound set for game mode, for nekozame-steam-theme (an option: ~/.config/nekozame/steam.json,
// "sounds": a folder with a soundset.json; set with nekozame-steam-look). It runs in steam's
// shared page, where game mode's own menu sounds are played: the set's player (an audio
// worklet registered as "soundset") gets the set's files, game mode's menu sounds named in
// the set's "nav" go to the set instead, and the set's music (if it has one, and you turned
// it on) plays while home, the library or search is on screen, never in a game, and pauses
// while other music plays (nekozame-tunes, a browser: nekozame-steam-theme tells it).
// the files were handed over before this runs: window.__nekozameSndFiles, name -> bytes.
(function (key, cfg) {
  const st = (window.__nekozameSnd ||= {});
  if (st.key === key) return "same";
  st.off?.();
  const files = window.__nekozameSndFiles || {};
  if (!files[cfg.worklet]) return "no player";
  const audio = SteamUIStore.m_GamepadUIAudioStore;
  const mgr = audio.m_AudioPlaybackManager;
  const ctx = new AudioContext();
  let node = null, ready = false, playing = false, error = null;
  const url = URL.createObjectURL(new Blob([files[cfg.worklet]], { type: "text/javascript" }));
  ctx.audioWorklet.addModule(url).then(() => {
    node = new AudioWorkletNode(ctx, "soundset", { numberOfInputs: 0, outputChannelCount: [2] });
    node.connect(ctx.destination);
    node.port.onmessage = (e) => {
      if (e.data?.type === "ready") ready = true;
      if (e.data?.type === "error") error = e.data.message;
    };
    const out = {}, move = [];
    for (const n of cfg.files) { const b = files[n].slice().buffer; out[n] = b; move.push(b); }
    node.port.postMessage({ type: "load", files: out }, move);
  }).catch((e) => { error = String(e); console.error("nekozame sounds:", e); });

  // game mode's menu sounds: the ones the set names are played by the set instead
  const nav = cfg.nav || {};
  mgr.PlayAudioURL = function (u, ...rest) {
    const m = /sounds\/(deck_ui_[a-z0-9_]+)\.wav/.exec(u || "");
    if (m && nav[m[1]] && ready) {
      ctx.resume();
      node.port.postMessage({ type: "sfx", name: nav[m[1]] });
      return { url: u, StopPlayback() {}, RegisterOnPlaybackFinished() {} };
    }
    return Object.getPrototypeOf(mgr).PlayAudioURL.call(this, u, ...rest);
  };

  // the music: only on home, library and search, and not while a game runs
  const ROUTES = /^(\/routes)?\/(library|search)/;
  const where = () => {
    try { return SteamUIStore.WindowStore.GamepadUIMainWindowInstance.m_history.location.pathname; }
    catch (e) { return ""; }
  };
  const inGame = () => { try { return SteamUIStore.RunningApps.length > 0; } catch (e) { return false; } };
  const tick = () => {
    const want = !!(cfg.music && st.music && !st.other && ready && ROUTES.test(where()) && !inGame());
    if (want !== playing) {
      playing = want;
      if (want) ctx.resume();
      node.port.postMessage({ type: "music", on: want });
    }
  };
  const timer = setInterval(tick, 500);

  st.key = key;
  st.music = !!cfg.musicOn;
  st.other = false;
  st.setMusic = (on) => { st.music = !!on; tick(); };
  st.setOther = (on) => { if (st.other !== !!on) { st.other = !!on; tick(); } };
  st.state = () => ({ ready, playing, error, context: ctx.state });  // for checking from outside
  st.off = () => {
    clearInterval(timer);
    delete mgr.PlayAudioURL;  // steam's own menu sounds back
    try { node?.disconnect(); } catch (e) {}
    ctx.close();
    URL.revokeObjectURL(url);
    st.key = null; st.off = null; st.setMusic = null; st.setOther = null; st.state = null;
  };
  return "ok";
})
