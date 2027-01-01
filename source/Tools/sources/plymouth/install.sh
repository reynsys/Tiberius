#!/bin/bash
# Tiberius start-up animation (Plymouth): installer and undo. Made by Rey Osman, GPL 3 or later.
#   sudo bash install.sh                 puts it in (asks first)
#   sudo bash install.sh --uninstall     takes it out and puts your old animation back
# Option: --yes (no questions)
set -u
R=${TIBERIUS_TEST_ROOT:-}                       # only for testing in a pretend system
HERE=$(cd "$(dirname "$0")" && pwd); YES=; UNDO=
for a in "$@"; do case $a in --uninstall) UNDO=1;; --yes) YES=1;; *) echo "Unknown option: $a"; exit 1;; esac; done
stop() { echo; echo "$*"; exit 1; }
[ -n "$R" ] || [ "$(id -u)" = 0 ] || stop "Please start it like this:  sudo bash install.sh"
DIR=$R/usr/share/plymouth/themes; T=$DIR/Tiberius; OLD=$R/var/lib/tiberius-old-plymouth-theme; LOG=$R/tmp/tiberius-plymouth.log
command -v plymouth-set-default-theme >/dev/null && [ -d "$DIR" ] || stop "Plymouth (the start-up animation) is not installed here. Nothing was changed."
[ -e "$R/run/ostree-booted" ] && stop "This kind of system (Silverblue, Kinoite, Bazzite) is not supported yet. Nothing was changed."
[ -n "$(ls "$R"/usr/lib*/plymouth/two-step.so "$R"/usr/lib/*/plymouth/two-step.so 2>/dev/null)" ] || stop "The Plymouth \"two-step\" part is missing. Nothing was changed."

rebuild() {  # puts the chosen animation into the start-up file
    : > "$LOG"
    if command -v dracut >/dev/null; then       # Fedora, openSUSE: only the newest Linux version, older ones stay as a safety net
        local kv img new
        kv=$(ls "$R/lib/modules" | while read -r k; do [ -e "$R/boot/vmlinuz-$k" ] && echo "$k"; done | sort -V | tail -1)
        for img in "$R/boot/initramfs-$kv.img" "$R/boot/initrd-$kv"; do [ -n "$kv" ] && [ -f "$img" ] && break; img=; done
        if [ -z "$img" ]; then echo "start-up file not found" >> "$LOG"; return 1; fi
        new=$img.tiberius-new; echo "  Linux version: $kv"
        [ "$(df -Pk "$R/boot" | awk 'NR==2{print $4}')" -gt $(($(du -k "$img" | cut -f1) + 40000)) ] || { echo "too little room in /boot" | tee -a "$LOG"; return 1; }
        dracut --force "$new" "$kv" >> "$LOG" 2>&1 && [ -s "$new" ] && lsinitrd "$new" 2>>"$LOG" | grep -q "plymouth/themes/$1/" || { rm -f "$new"; return 1; }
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
[ -f "$HERE/Tiberius/Tiberius.plymouth" ] || stop "The Tiberius folder is missing beside this file. Nothing was changed."
echo "Tiberius start-up animation"; echo "  Your animation now: ${NOW:-none}"; echo "  Undo: sudo bash install.sh --uninstall"
[ -n "$YES" ] || { read -rp "Install it? [y/N] " a; [[ $a == [yY]* ]] || stop "Nothing was changed."; }
rm -rf "$T"; cp -r "$HERE/Tiberius" "$T" && chmod -R u=rwX,go=rX "$T" || stop "The files could not be copied."
[ "$NOW" = Tiberius ] || { mkdir -p "${OLD%/*}"; echo "$NOW" > "$OLD"; }
plymouth-set-default-theme Tiberius >/dev/null || { rm -rf "$T" "$OLD"; stop "The animation could not be chosen. Nothing was changed."; }
echo "Building the start-up file. This takes about a minute, please wait..."
if ! rebuild Tiberius; then
    [ "$NOW" = Tiberius ] || { [ -n "$NOW" ] && plymouth-set-default-theme "$NOW"; rm -rf "$T" "$OLD"; }
    stop "The start-up file could not be rebuilt, so your old animation was put back. Details: $LOG"; fi
echo; echo "Done. You will see it the next time you restart."
