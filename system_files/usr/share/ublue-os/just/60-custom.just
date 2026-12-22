# nekozame os recipes (bazzite imports this file)

# Run the setup again
[group('nekozame')]
nekozame-setup:
    /usr/bin/nekozame-setup

# Set up emulation
[group('nekozame')]
nekozame-emulation:
    /usr/bin/nekozame-emulation

# Install game ports and decompilations
[group('nekozame')]
nekozame-ports:
    /usr/bin/nekozame-ports

# Audio latency: low, normal or status
[group('nekozame')]
nekozame-audio LATENCY="status":
    /usr/bin/nekozame-audio {{ LATENCY }}

# Game Mode's home: a background (nekozame's wallpaper or your own) and only your games in the middle
[group('nekozame')]
nekozame-steam-look *ARGS:
    /usr/bin/nekozame-steam-look {{ ARGS }}

# Install or update Decky and its plugins
[group('nekozame')]
nekozame-decky:
    pkexec /usr/libexec/nekozame-decky

# Set up music production: DAWs and plugins
[group('nekozame')]
nekozame-music-production:
    /usr/bin/nekozame-music-production

# Display settings: scale, refresh rate, pointer and bar size
[group('nekozame')]
nekozame-display:
    /usr/bin/nekozame-display

# Pick the interface and code fonts
[group('nekozame')]
nekozame-fonts:
    /usr/bin/nekozame-fonts

# Pick the editor: doom, neovim, helix, micro, nano or any command
[group('nekozame')]
nekozame-editor EDITOR="":
    /usr/bin/nekozame-editor {{ EDITOR }}

# Install or sync Doom Emacs: --evil or --no-evil for vim keys
[group('nekozame')]
nekozame-doom FLAG="":
    /usr/bin/nekozame-doom {{ FLAG }}

# Automatic login: on, off or status
[group('nekozame')]
nekozame-autologin ACTION="status":
    /usr/bin/nekozame-autologin {{ ACTION }}

# Apply the nekozame theme to Zen, Discord and Bitwig
[group('nekozame')]
nekozame-apps-theme APPS="":
    /usr/bin/nekozame-apps-theme {{ APPS }}

# Wallpaper: small, big, none (logo size) or stop
[group('nekozame')]
nekozame-wallpaper VARIANT="small":
    /usr/bin/nekozame-wallpaper {{ VARIANT }}

# Turn on Sunshine, to stream this PC to Moonlight
[group('nekozame')]
nekozame-sunshine:
    /usr/bin/nekozame-sunshine

# Apply the nekozame shortcuts
[group('nekozame')]
nekozame-keys:
    /usr/bin/nekozame-keys

# Install or update the Helium browser
[group('nekozame')]
nekozame-helium:
    /usr/bin/nekozame-helium

# Set up virtual machines
[group('nekozame')]
nekozame-vm ACTION="": (setup-virtualization ACTION)

# Tailscale: status | enable | disable
[group('nekozame')]
nekozame-tailscale ACTION="": (tailscale ACTION)

# SSH: status | enable | disable | start
[group('nekozame')]
nekozame-ssh ACTION="": (ssh ACTION)

# Free disk space
[group('nekozame')]
nekozame-clean: clean-system

# Show logs: this boot, or last
[group('nekozame')]
nekozame-logs BOOT="this":
    /usr/bin/ujust logs-{{ BOOT }}-boot

# Make a new distrobox
[group('nekozame')]
nekozame-distrobox IMAGE="prompt" NAME="prompt": (distrobox-new IMAGE NAME)

# Set up virtual audio channels
[group('nekozame')]
nekozame-virtual-audio ACTION="": (setup-virtual-channels ACTION)

# Install more fonts from Homebrew
[group('nekozame')]
nekozame-more-fonts: install-fonts

# Restart into the UEFI settings
[group('nekozame')]
nekozame-bios: bios
