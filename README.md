# nekozame os

<p align="center"><img src="docs/logo.gif" alt="nekozame os logo: a pixelated catshark swimming above the chrome letters nekozame os and 猫鮫 in a bubble, underwater" width="640"></p>

Opinionated immutable distro.

- [niri](https://github.com/niri-wm/niri) with [DankMaterialShell](https://github.com/AvengeMedia/DankMaterialShell), login screen included
- Mac-style keys: Super works like Cmd (Super+C/V/X to copy and paste, Super+Q to close), and Super moves windows too (Super+F to maximize, Super+arrows to move between them), Alt+1-9 switches workspaces. The same on a Mac with [nekozame-mac](https://git.softnoise.space/nekozame-mac/), with Cmd. Super+Shift+/ shows them all
- Fonts to pick, all Nerd Fonts: the interface in the system's own or OpenDyslexic, code in JetBrains Mono, FiraCode, Hack or OpenDyslexic Mono (`ujust nekozame-fonts`, with a picture of each)
- Gaming, and emulation for a local library or one on a network share, saves synced between machines ([how it works](docs/emulation.md)) (and NVIDIA drivers on the NVIDIA image)
- Doom Emacs as `$EDITOR`, always running as a daemon, emacs keys (evil mode or another editor if you want)
- Low-latency audio with realtime priority for everyone, and music production on request: Bitwig, Reaper or Renoise (proprietary, paid), Ardour or LMMS (free software), a checklist of about 700 plugins from Audinux that every DAW finds, and yabridge for Microsoft Windows plugins
- Sunshine always on, so you can stream it from anywhere over Tailscale with Moonlight
- Zen, ready for privacy: Dark Reader, uBlock Origin, Privacy Badger, LibRedirect, Consent-O-Matic and nekojs (LibreJS made simple), DuckDuckGo, HTTPS-only, no telemetry, no WebRTC leaks (Helium optional, with the same)
- Microsoft Windows VMs with quickemu (`quickget windows 11`) on top of libvirt and virt-manager
- Other Linux distros' apps with distrobox (an Arch, Ubuntu or Debian box, its apps in your menu)
- A little catshark swimming as your boot screen and wallpaper, sharp on any screen shape, with the nekozame logo small, big or not at all (`ujust nekozame-wallpaper`) <3
- Game Mode, if you want: the catshark (or your own picture or video) behind Home, Library and Search, and a Home with only your games in the middle, without the news and store bits under them, and your own menu sounds and music from a sound set (`ujust nekozame-steam-look`)

On your first login, nekozame Setup opens, in five tabs:

- Applications: the apps nekozame sets up itself (Zen or Helium or both, Tauon, Discord with Vencord, Gemini and Gopher apps, Tor, I2P...). Discord can be its own app, which shows the game you're playing, or the Flathub one. Whatever you tick gets nekozame's settings; where one has to be the default (the browser, `$EDITOR`), a menu under them picks it.
- Music: DAWs (Bitwig, Reaper, Renoise, Ardour, LMMS) and about 700 plugins from Audinux, all native so every DAW sees every plugin. Sets (synths, guitar, mixing...) tick groups of them; the full list is searchable.
- Games: Heroic, Moonlight, Sunshine, and nekozame's emulation, with its questions in the window: where the games are (this computer, a folder or a NAS), saves, RetroAchievements, Steam.
- Containers: distrobox boxes ready for one kind of work (BlackArch, Kali, Parrot, REMnux, forensics, hardware hacking, radio, DaVinci Resolve, science, AI, web dev and more), sharing your home and colours. Each box's choices (BlackArch's tools, a root box or not) are made in the window. `nekozame-box list` shows them all.
- Tweaks: fonts, screens, the firewall, Wi-Fi and DNS privacy, and how strict the kernel is.

Open it again any time from the app menu; everything else is under `ujust`.

[All the software](PACKAGES.md)

## Install

Pick the image for your machine:

| Machine | Image |
|---|---|
| PC or laptop with AMD or Intel graphics | `nekozame-os` |
| PC with an NVIDIA GPU (GTX 16xx, RTX) | `nekozame-os-nvidia` |
| Steam Deck | `nekozame-os-deck`: boots into Game Mode. Desktop Mode is KDE with the nekozame look; `ujust nekozame-niri` adds niri. No DX dev tools. |

### From a USB stick

1. Download the ISO for your machine from [SourceForge](https://sourceforge.net/projects/nekozame-os/files/), or with its torrent from the [Installers](https://github.com/purplekairi1312/nekozame-os/releases/tag/installers) release. New ones come on the 1st and the 15th.
2. Check it against its `-CHECKSUM` file: `sha256sum -c nekozame-os.iso-CHECKSUM`.
3. Write it to a USB stick of 16 GB or more (Fedora Media Writer, balenaEtcher, or `dd`).
4. Start the computer from it. It needs UEFI: turn CSM or Legacy boot off. Secure Boot can stay on.

It starts nekozame os from the stick: try it, then pick **Install**. If the screen stays black, start again and pick **basic graphics** in the boot menu: it shows only the installer.

With Secure Boot on, the first start after installing shows a blue screen: pick **Enroll MOK** and type `universalblue` as the password.

### From another Fedora Atomic system

From any Universal Blue or Fedora Atomic image, switch to nekozame os. Your files, Flatpaks and settings stay.

```sh
IMAGE=nekozame-os   # or nekozame-os-nvidia, nekozame-os-deck

# Drop anything you layered yourself
sudo rpm-ostree reset

# First time: unsigned, then reboot
sudo rpm-ostree rebase ostree-unverified-registry:ghcr.io/purplekairi1312/$IMAGE:stable
systemctl reboot

# Then the signed image, then reboot
sudo rpm-ostree rebase ostree-image-signed:docker://ghcr.io/purplekairi1312/$IMAGE:stable
systemctl reboot
```

- The first rebase is unsigned because your system doesn't have nekozame's signing key yet; the image brings it. From then on, every update is checked against it.
- Going back: `sudo rpm-ostree rebase ostree-image-signed:docker://ghcr.io/ublue-os/bazzite-dx:stable` (or `bazzite-dx-nvidia`, `bazzite-deck`, matching your image).

## Customizing

- nekozame Setup (in the app menu, or `nekozame-setup`) opens the first-login setup again, for more apps or extras. Over ssh or without a desktop, `nekozame-setup --terminal` asks the same in the terminal. What it offers is in `/usr/share/nekozame-os/setup/catalog.yaml`.
- `ujust` lists everything else.
- niri: your config is `~/.config/niri/config.kdl`, and it's yours to change. nekozame's shortcuts are in `/usr/share/nekozame-os/niri/binds.kdl`, which it includes, so they update with the OS.
- Install apps with Flatpak (Bazaar), or Homebrew for command-line tools. Layering packages with rpm-ostree works too, but slows updates down.

## How it's built

- The [`Containerfile`](Containerfile) starts from Bazzite (`bazzite-dx`, `bazzite-dx-nvidia`, `bazzite-deck`) and runs [`build_files/build.sh`](build_files/build.sh). nekozame's own files are in [`system_files`](system_files).
- GitHub Actions builds the 3 images every day. Each build runs smoke tests before it's published as `:latest`.
- Once a week, the current `:latest` becomes `:stable`, which is what installs follow. That way a bad day upstream doesn't reach you.
- Images are signed with Cosign: `cosign verify --key cosign.pub ghcr.io/purplekairi1312/nekozame-os`
- When something breaks: [`MAINTENANCE.md`](MAINTENANCE.md).

## FAQ

**What does nekozame mean?**
猫鮫, catshark. I'm a catgirl, I love cats, sharks are my fav animal, and I'm a Sonic fan: the Sonic hedgehog protein (yes, named after Sonic) gets studied a lot in catsharks, which I find funny and that way im fusing 3 things i really like :D

## Credits

- Based on [Bazzite](https://bazzite.gg) and the Universal Blue [image template](https://github.com/ublue-os/image-template).
- The emulation frontend and its theme (the photos, the sharks and rays, the console photos, the music) credit their own: [nekozame-emu-frontend's credits](https://github.com/purplekairi1312/nekozame-emu-frontend/blob/main/nekozame/CREDITS.md).
- nekozame os's own art, one by one: [Credits](docs/credits.md).

## License

- Code: [GPL-3.0-or-later](LICENSE).
- Art (logo, catshark, boot animation, wallpapers): © 2026 purplekairi1312, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) ([LICENSE-ART](LICENSE-ART)).
