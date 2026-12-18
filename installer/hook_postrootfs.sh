#!/usr/bin/env bash
# Anaconda, set up to install the nekozame os image this ISO carries, and the live
# desktop quietened. From Bazzite's titanoboa_hook_postrootfs.sh (Apache-2.0, see NOTICE.md).
set -exo pipefail

dnf -qy versionlock clear
# the desktop stays the image's own: installing the installer's programs once swapped dms's
# quickshell for fedora's older one, and the live desktop came up black
dnf -qy versionlock add quickshell dms
dnf install -qy --enable-repo=fedora-cisco-openh264 --allowerasing firefox anaconda-live libblockdev-{btrfs,lvm,dm}
mkdir -p /var/lib/rpm-state  # for Anaconda's web interface
# its last page asks for feedback on Fedora's installer, with a QR code to Fedora's survey:
# not for nekozame os, so that part is hidden (cockpit serves the gzipped stylesheet as it is)
css=/usr/share/cockpit/anaconda-webui/index.css.gz
if [ -f "$css" ]; then
    { zcat "$css"; echo ".feedback-section{display:none!important}"; } | gzip -9 >/tmp/index.css.gz
    mv /tmp/index.css.gz "$css"
fi
# cage: what shows the installer with basic graphics (nekozame-live-session)
dnf install -qy --setopt=install_weak_deps=0 qrencode yad cage

imageref="$(podman images --format '{{ index .Names 0 }}\n' 'nekozame*' | head -1)"
imageref="${imageref##*://}"
imageref="${imageref%%:*}"
imagetag="$(podman images --format '{{ .Tag }}\n' "$imageref" | head -1)"
# nekozame os is built on Bazzite: the same kernel, signed with Universal Blue's key
sbkey='https://github.com/ublue-os/akmods/raw/main/certs/public_key.der'
SECUREBOOT_KEY="/usr/share/ublue-os/sb_pubkey.der"
SECUREBOOT_DOC_URL="https://docs.bazzite.gg/sb"
SECUREBOOT_DOC_URL_QR="/usr/share/ublue-os/secure_boot_qr.png"

# the installer's own name for what it installs: its first page ("Let's install nekozame os
# now", from os-release's NAME: only here, the installed system keeps Bazzite's for ujust),
# and the start of the new disk's label (from system-release: "nekozame_...", not "noi_...")
echo "nekozame" >/etc/system-release
sed -i 's/^NAME=.*/NAME="nekozame os"/' /usr/lib/os-release
mkdir -p /usr/share/ublue-os
curl -Lo "$SECUREBOOT_KEY" "$sbkey"

cat <<KS >>/usr/share/anaconda/interactive-defaults.ks
%pre
mkdir -p /tmp/anacoda_custom_logs
%end

# a BitLocker partition can stop the install: say so first (only Cancel stops it)
%pre --log=/tmp/anacoda_custom_logs/detect_bitlocker.log
if lsblk -o FSTYPE --json | jq -e '.blockdevices | map(select(.fstype == "BitLocker")) | . != []' >/dev/null; then
    /usr/libexec/nekozame-live-yad --on-top --title="nekozame os" --button="Continue anyway:0" --button="Cancel:10" \
        --text="Windows BitLocker is on, and the install can fail.\nTurn it off in Windows first, or unplug that drive."
    [ \$? -ne 10 ] || pkill liveinst
fi
%end

%pre-install --erroronfail
rm -rf /mnt/sysroot/boot/efi/EFI/fedora
%end

# the image is unpacked through /var/tmp, which is memory on a live system: on a 3 or 4 GB
# machine it filled it, and the desktop was killed for room. On the new disk instead
%pre-install --log=/tmp/anacoda_custom_logs/install-tmp.log
mkdir -p /mnt/sysroot/.nekozame-install-tmp &&
    mount --bind /mnt/sysroot/.nekozame-install-tmp /var/tmp || true
%end

%onerror
/usr/libexec/nekozame-live-yad --timeout=0 --text-info --title="nekozame os" --button="Close:0" --width=600 --height=400 \
    --text="The install failed. Please report it with this log:" \
    < /tmp/anaconda.log
%end

ostreecontainer --url=$imageref:$imagetag --transport=containers-storage --no-signature-verification
%include /usr/share/anaconda/post-scripts/follow-the-signed-image.ks
%include /usr/share/anaconda/post-scripts/disable-fedora-flatpak.ks
%include /usr/share/anaconda/post-scripts/restore-selinux-labels.ks
%include /usr/share/anaconda/post-scripts/secureboot-enroll-key.ks
%include /usr/share/anaconda/post-scripts/secureboot-docs.ks

# (and gone from the new disk once it's installed)
%post --nochroot --log=/tmp/anacoda_custom_logs/install-tmp-cleanup.log
if mountpoint -q /var/tmp && [ -d /mnt/sysroot/.nekozame-install-tmp ]; then
    umount /var/tmp || umount -l /var/tmp
fi
rm -rf /mnt/sysroot/.nekozame-install-tmp
%end
KS

# after installing, it updates from the signed image on GitHub, like a rebase
cat <<KS >/usr/share/anaconda/post-scripts/follow-the-signed-image.ks
%post --erroronfail --log=/tmp/anacoda_custom_logs/bootc-switch.log
bootc switch --mutate-in-place --enforce-container-sigpolicy --transport registry $imageref:$imagetag
%end
KS

cat <<KS >/usr/share/anaconda/post-scripts/secureboot-enroll-key.ks
%post --erroronfail --nochroot --log=/tmp/anacoda_custom_logs/secureboot-enroll-key.log
set -oue pipefail
readonly ENROLLMENT_PASSWORD="universalblue"
readonly SECUREBOOT_KEY="$SECUREBOOT_KEY"
[[ -d /sys/firmware/efi ]] || exit 0
[[ -f "\$SECUREBOOT_KEY" ]] || exit 0
SYS_ID="\$(cat /sys/devices/virtual/dmi/id/product_name)"
[[ ":Jupiter:Galileo:Fremont:" =~ ":\$SYS_ID:" ]] && exit 0  # a Steam Deck: no secure boot
mokutil --timeout -1 || :
echo -e "\$ENROLLMENT_PASSWORD\n\$ENROLLMENT_PASSWORD" | mokutil --import "\$SECUREBOOT_KEY" || :
%end
KS

cat <<KS >/usr/share/anaconda/post-scripts/secureboot-docs.ks
%post --nochroot --log=/tmp/anacoda_custom_logs/secureboot-docs.log
LC_ALL=C mokutil -t "$SECUREBOOT_KEY" | grep -q "is already in the enrollment request" && \
    /usr/libexec/nekozame-live-yad --timeout=0 --on-top --title="nekozame os" --button=OK:0 --image="$SECUREBOOT_DOC_URL_QR" \
        --text="<b>Secure Boot</b>\nOn the next start, pick <b>Enroll MOK</b> and type the password <b>universalblue</b>.\nMore: $SECUREBOOT_DOC_URL"
%end
KS
qrencode -o "$SECUREBOOT_DOC_URL_QR" "$SECUREBOOT_DOC_URL"

# the live desktop: none of the installed system's background work
(
    set +e
    for s in rpm-ostree-countme.service tailscaled.service bazzite-hardware-setup.service \
        ublue-hardware-setup.service bootloader-update.service brew-upgrade.timer brew-update.timer \
        brew-setup.service rpm-ostreed-automatic.timer uupd.timer ublue-guest-user.service \
        ublue-os-media-automount.service ublue-system-setup.service bazzite-flatpak-manager.service \
        ublue-flatpak-manager.service flatpak-add-fedora-repos.service greenboot-set-rollback-trigger.service \
        greenboot-healthcheck.service input-remapper.service switcheroo-control.service check-sb-key.service; do
        if systemctl list-unit-files "$s" >/dev/null 2>&1; then systemctl disable "$s"; fi
    done
    for s in podman-auto-update.timer bazzite-user-setup.service ublue-user-setup.service; do
        if systemctl --global list-unit-files "$s" >/dev/null 2>&1; then systemctl --global disable "$s"; fi
    done
)
rm -vf /etc/skel/.config/autostart/steam*.desktop
dnf -yq remove steam lutris bazaar waydroid || :
rm -vf /etc/profile.d/verify_motd.sh
rm -f /usr/share/applications/bbrew.desktop /usr/share/applications/bazzite-steam*.desktop
rm -f /usr/bin/rpm-ostree  # never on a live system
dnf -yq install gparted
