# What's in nekozame os

## Desktop

- [niri](https://github.com/niri-wm/niri) (window manager)
- [DankMaterialShell](https://github.com/AvengeMedia/DankMaterialShell) (shell: bar, launcher, notifications, settings, login screen)
- [cava](https://github.com/karlstav/cava) (audio visualizer on the bar, and on tmux's status bar)
- [Ghostty](https://ghostty.org) (terminal)
- [fuzzel](https://codeberg.org/dnkl/fuzzel) (launcher)
- [Thunar](https://docs.xfce.org/xfce/thunar/start) (file manager)
- [yazi](https://yazi-rs.github.io) (terminal file manager)
- [Doom Emacs](https://github.com/doomemacs/doomemacs) (`$EDITOR`)
- [mg](https://github.com/hboetes/mg) (the small Emacs-like editor from OpenBSD, an `$EDITOR` choice)
- [Zen](https://zen-browser.app) (browser)
- [Helium](https://helium.computer) (browser, optional)
- [xremap](https://github.com/xremap/xremap) (Super works like Cmd on a Mac: Super+C/V/X in every app)
- [gum](https://github.com/charmbracelet/gum) (the setup's menus)

On the Steam Deck image, Desktop Mode is [KDE Plasma](https://kde.org/plasma-desktop/) and niri is optional.

## Look

- [nekozame theme](https://git.softnoise.space/nekozame-theme/)
- [animated catshark boot screen](system_files/usr/share/plymouth/themes/nekozame)
- [animated catshark wallpaper](system_files/usr/share/backgrounds/nekozame)

## Browser

- [Dark Reader](https://darkreader.org) (dark mode on every site)
- [uBlock Origin](https://github.com/gorhill/uBlock) (ad and tracker blocker)
- [Privacy Badger](https://privacybadger.org) (tracker blocker)
- [LibRedirect](https://github.com/libredirect/browser_extension) (privacy frontends for YouTube, Reddit and more)
- [ClearURLs](https://github.com/ClearURLs/Addon) (strips tracking from links)
- [Consent-O-Matic](https://consentomatic.au.dk) (rejects cookie banners)
- [nekojs](https://git.softnoise.space/nekojs/) (LibreJS made simple: blocks non-free JavaScript, off until you turn it on)
- [DuckDuckGo](https://duckduckgo.com) (search)
- [HTTPS-only, strict tracking protection, no telemetry, no WebRTC leaks](system_files/usr/share/nekozame-os/zen/policies/policies.json)

## Audio

- [PipeWire](https://pipewire.org) (low latency, realtime priority)
- [qpwgraph](https://gitlab.freedesktop.org/rncbc/qpwgraph) (patchbay)

## Music production (optional)

- [Bitwig](https://www.bitwig.com), [Reaper](https://www.reaper.fm), [Renoise](https://www.renoise.com), [Ardour](https://ardour.org) or [LMMS](https://lmms.io) (DAWs, native)
- [Audinux](https://audinux.github.io) (a checklist of about 700 plugins and audio apps, every format each one comes in)
- [Carla](https://kx.studio/Applications:Carla) (plugin host)
- [yabridge](https://github.com/robbert-vdh/yabridge) (Microsoft Windows plugins)

## Streaming

- [Tailscale](https://tailscale.com) (private network between your machines)
- [Sunshine](https://app.lizardbyte.dev/Sunshine/) (game streaming, always on over Tailscale)

## Small web, Tor and I2P

- [Telescope](https://telescope-browser.org) (Gemini, Gopher and Finger in the terminal)
- [Offpunk](https://offpunk.net) (Gemini, Gopher and the web, offline first, in the terminal)
- [Lagrange](https://gmi.skyjake.fi/lagrange/) and [Bombadillo](https://tildegit.org/sloum/bombadillo) (optional, from nekozame Setup)
- [Tor](https://www.torproject.org), [torsocks](https://gitlab.torproject.org/tpo/core/torsocks) and [proxychains-ng](https://github.com/rofl0r/proxychains-ng) (off until you pick Tor; Tor Browser comes with it)
- [i2pd](https://i2pd.website) (I2P router, off until you pick I2P)

## Containers

- [distrobox](https://distrobox.it) with nekozame-box: ready-made boxes for hacking (BlackArch, Kali, Parrot, REMnux, forensics, hardware), radio, DaVinci Resolve (through [davincibox](https://github.com/zelikos/davincibox)), science, writing, AI, web dev, DevOps, engineering, game dev and other distributions, all optional

## Microsoft Windows

- [Wine](https://www.winehq.org) (Microsoft Windows apps)
- [quickemu](https://github.com/quickemu-project/quickemu) (Microsoft Windows VMs)

## VMs

- [virt-manager](https://virt-manager.org) (any VM)

## System

- [greenboot](https://github.com/fedora-iot/greenboot) (rolls back an update that doesn't reach the login screen)
- firewall closed to the local network with Tailscale open, Wi-Fi and DNS privacy, kernel hardening (picked in nekozame Setup); no Fedora countme and no connectivity check
- [signed daily builds, `:stable` weekly](MAINTENANCE.md)
