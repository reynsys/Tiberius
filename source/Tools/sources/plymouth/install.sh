#!/bin/bash
# Tiberius start-up animation (Plymouth): installer and undo. Made by Rey Osman, GPL 3 or later.
#   sudo bash install.sh                 puts it in (asks first)
#   sudo bash install.sh --uninstall     takes it out and puts your old animation back
# Options: --size 1080|1440|2160 (otherwise chosen from your screen), --yes (no questions)
set -u
R=${TIBERIUS_TEST_ROOT:-}                       # only for testing in a pretend system
HERE=$(cd "$(dirname "$0")" && pwd); YES=; UNDO=; SIZE=
while [ $# -gt 0 ]; do case $1 in --uninstall) UNDO=1;; --yes) YES=1;; --size) shift; SIZE=${1:-};; *) echo "Unknown option: $1"; exit 1;; esac; shift; done
stop() { echo; echo "$*"; exit 1; }
[ -n "$R" ] || [ "$(id -u)" = 0 ] || stop "Please start it like this:  sudo bash install.sh"
DIR=$R/usr/share/plymouth/themes; T=$DIR/Tiberius; OLD=$R/var/lib/tiberius-old-plymouth-theme; LOG=$R/tmp/tiberius-plymouth.log
command -v plymouth-set-default-theme >/dev/null && [ -d "$DIR" ] || stop "Plymouth (the start-up animation) is not installed here. Nothing was changed."
[ -e "$R/run/ostree-booted" ] && stop "This kind of system (Silverblue, Kinoite, Bazzite) is not supported yet. Nothing was changed."
plugin() { [ -n "$(ls "$R"/usr/lib*/plymouth/script.so "$R"/usr/lib/*/plymouth/script.so 2>/dev/null)" ]; }   # the part of Plymouth that plays it

rebuild() {  # puts the chosen animation into the start-up file
    : > "$LOG"
    if command -v dracut >/dev/null; then       # Fedora, openSUSE: only the newest Linux version, older ones stay as a safety net
        local kv img new
        kv=$(ls "$R/lib/modules" | while read -r k; do [ -e "$R/boot/vmlinuz-$k" ] && echo "$k"; done | sort -V | tail -1)
        for img in "$R/boot/initramfs-$kv.img" "$R/boot/initrd-$kv"; do [ -n "$kv" ] && [ -f "$img" ] && break; img=; done
        if [ -z "$img" ]; then echo "start-up file not found" >> "$LOG"; return 1; fi
        new=$img.tiberius-new; echo "  Linux version: $kv"
        [ "$(df -Pk "$R/boot" | awk 'NR==2{print $4}')" -gt $(($(du -k "$img" | cut -f1) + 40000)) ] || { echo "too little room in /boot" | tee -a "$LOG"; return 1; }
        dracut --force "$new" "$kv" >> "$LOG" 2>&1 && [ -s "$new" ] && lsinitrd "$new" > "$LOG.list" 2>>"$LOG" && grep -q "plymouth/themes/$1/" "$LOG.list" && { [ "$1" != Tiberius ] || grep -q "plymouth/script.so" "$LOG.list"; } || { rm -f "$new"; return 1; }
        chmod --reference="$img" "$new"; mv -f "$new" "$img"
    elif command -v update-initramfs >/dev/null; then update-initramfs -u >> "$LOG" 2>&1       # Debian, Ubuntu
    elif command -v mkinitcpio >/dev/null; then                                                # Arch
        grep -qE '^HOOKS=.*plymouth' "$R/etc/mkinitcpio.conf" || { echo "add plymouth to HOOKS in /etc/mkinitcpio.conf first" | tee -a "$LOG"; return 1; }
        mkinitcpio -P >> "$LOG" 2>&1
    else echo "no known start-up file maker" >> "$LOG"; return 1; fi; }

NOW=$(plymouth-set-default-theme 2>/dev/null)
if [ -n "$UNDO" ]; then
    back=$(cat "$OLD" 2>/dev/null); [ -n "$back" ] && [ -d "$DIR/$back" ] || back=bgrt; [ -d "$DIR/$back" ] || back=spinner
    plymouth-set-default-theme "$back" >/dev/null || stop "Your old animation ($back) could not be chosen. Nothing was changed."
    echo "Putting \"$back\" back. This takes about a minute..."
    rebuild "$back" || { plymouth-set-default-theme "$NOW"; stop "The start-up file could not be rebuilt, so everything was left as it was. Details: $LOG"; }
    rm -rf "$T" "$OLD"; echo "Done. Your old start-up animation is back."; exit 0
fi
if [ -z "$SIZE" ]; then                          # the biggest mode of the first screen that is on
    for d in "$R"/sys/class/drm/card*-*/; do [ "$(cat "$d/status" 2>/dev/null)" = connected ] && MODE=$(head -1 "$d/modes" 2>/dev/null) && [ -n "$MODE" ] && break; done
    h=${MODE:-}; h=${h#*x}; h=${h%%[!0-9]*}; h=${h:-1080}
    if [ "$h" -ge 2000 ]; then SIZE=2160; elif [ "$h" -ge 1400 ]; then SIZE=1440; else SIZE=1080; fi; fi
SRC=$HERE/Tiberius-$SIZE; [ -f "$SRC/Tiberius.plymouth" ] || stop "There is no size \"$SIZE\" beside this file. Choose 1080, 1440 or 2160. Nothing was changed."
echo "Tiberius start-up animation"; echo "  Your animation now: ${NOW:-none}"; echo "  Theme size: $SIZE"; plugin || echo "  Also installs: plymouth-plugin-script, a small part of Plymouth, from your own distribution"; echo "  Undo: sudo bash install.sh --uninstall"
[ -n "$YES" ] || { read -rp "Install it? [y/N] " a; [[ $a == [yY]* ]] || stop "Nothing was changed."; }
if ! plugin; then
    echo "Installing the Plymouth part..."
    if command -v dnf >/dev/null; then dnf install -y plymouth-plugin-script > "$LOG" 2>&1; elif command -v zypper >/dev/null; then zypper --non-interactive install plymouth-plugin-script > "$LOG" 2>&1; fi
    plugin || stop "The Plymouth part \"script\" could not be installed (is the internet on?). Nothing else was changed. Details: $LOG"
fi
rm -rf "$T"; cp -r "$SRC" "$T" && chmod -R u=rwX,go=rX "$T" || stop "The files could not be copied."
[ "$NOW" = Tiberius ] || { mkdir -p "${OLD%/*}"; echo "$NOW" > "$OLD"; }
plymouth-set-default-theme Tiberius >/dev/null || { rm -rf "$T" "$OLD"; stop "The animation could not be chosen. Nothing was changed."; }
echo "Building the start-up file. This takes about a minute, please wait..."
if ! rebuild Tiberius; then
    [ "$NOW" = Tiberius ] || { [ -n "$NOW" ] && plymouth-set-default-theme "$NOW"; rm -rf "$T" "$OLD"; }
    stop "The start-up file could not be rebuilt, so your old animation was put back. Details: $LOG"; fi
echo; echo "Done. You will see it the next time you restart."
