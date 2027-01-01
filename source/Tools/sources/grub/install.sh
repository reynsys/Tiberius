#!/bin/bash
# Tiberius GRUB theme: installer and undo. Made by Rey Osman, GPL 3 or later.
#   sudo bash install.sh                 puts the theme in (asks before it changes anything)
#   sudo bash install.sh --uninstall     takes it out and puts your old settings back
# Options: --size 1080|1440|2160 (otherwise chosen from your screen), --yes (no questions)
set -u
R=${TIBERIUS_TEST_ROOT:-}                       # only for testing in a pretend system
HERE=$(cd "$(dirname "$0")" && pwd); SIZE=; YES=; UNDO=
while [ $# -gt 0 ]; do case $1 in
    --uninstall) UNDO=1;; --yes) YES=1;; --size) shift; SIZE=${1:-};;
    *) echo "Unknown option: $1"; exit 1;; esac; shift; done
stop() { echo; echo "$*"; exit 1; }
ask() { [ -n "$YES" ] && return 0; read -rp "$1 [y/N] " a; [[ $a == [yY]* ]]; }
[ -n "$R" ] || [ "$(id -u)" = 0 ] || stop "Please start it like this:  sudo bash install.sh"
DEF=$R/etc/default/grub
if [ -f "$R/boot/grub2/grub.cfg" ]; then BOOT=/boot/grub2; G=grub2
elif [ -f "$R/boot/grub/grub.cfg" ]; then BOOT=/boot/grub; G=grub
else stop "GRUB was not found here. Your computer may use another start-up menu (for example systemd-boot). Nothing was changed."; fi
[ -f "$DEF" ] || stop "The file /etc/default/grub is missing. Nothing was changed."
[ -e "$R/run/ostree-booted" ] && stop "This kind of system (Silverblue, Kinoite, Bazzite) is not supported yet. Nothing was changed."
command -v $G-mkconfig >/dev/null || G=$([ $G = grub2 ] && echo grub || echo grub2)
command -v $G-mkconfig >/dev/null || stop "The command $G-mkconfig was not found. Nothing was changed."
CFG=$(readlink -f "$R$BOOT/grub.cfg"); THEME=$BOOT/themes/Tiberius; STATE=$R$BOOT/tiberius-menu-was-hidden

clean() {                                      # our block out, the old lines back in
    sed -i -e '/^# >>> Tiberius GRUB theme/,/^# <<< Tiberius GRUB theme/d' -e 's/^#tiberius-old# //' "$DEF"; }
rebuild() {                                    # the new menu is made beside the old one and checked before it is used
    local new=$CFG.tiberius-new
    $G-mkconfig -o "$new" >/dev/null 2>"$R/tmp/tiberius-grub.log" && [ -s "$new" ] && { ! command -v $G-script-check >/dev/null || $G-script-check "$new"; } \
        || { rm -f "$new" "$new.new"; return 1; }
    cat "$new" > "$CFG" && rm -f "$new"; }

if [ -n "$UNDO" ]; then
    cp "$DEF" "$DEF.tiberius-undo"; clean
    rebuild || { mv "$DEF.tiberius-undo" "$DEF"; stop "The start-up menu could not be rebuilt, so everything was left as it was. Details: /tmp/tiberius-grub.log"; }
    rm -f "$DEF.tiberius-undo"; rm -rf "$R$THEME"
    [ -f "$STATE" ] && { $G-editenv - set menu_auto_hide="$(cat "$STATE")"; rm -f "$STATE"; }
    echo "Done. The Tiberius start-up menu is gone and your old settings are back."; exit 0
fi

MODE=$(for c in "$R"/sys/class/drm/card*-*; do [ "$(cat "$c/status" 2>/dev/null)" = connected ] && head -1 "$c/modes"; done | head -1)
if [ -z "$SIZE" ]; then h=${MODE#*x}; h=${h%%[!0-9]*}; h=${h:-1080}
    if [ "$h" -ge 2000 ]; then SIZE=2160; elif [ "$h" -ge 1400 ]; then SIZE=1440; else SIZE=1080; fi; fi
SRC=$HERE/Tiberius-$SIZE; [ -f "$SRC/theme.txt" ] || stop "There is no size \"$SIZE\". Choose 1080, 1440 or 2160."
echo "Tiberius start-up menu"; echo "  Screen: ${MODE:-unknown}, theme size: $SIZE"
echo "  It goes in $THEME, and a few lines are added to /etc/default/grub."; echo "  Your systems and their order stay as they are. Undo: sudo bash install.sh --uninstall"
ask "Install it?" || stop "Nothing was changed."
need=$(du -sk "$SRC" | cut -f1); free=$(df -Pk "$R$BOOT" | awk 'NR==2{print $4}')
[ "$free" -gt $((need + 20480)) ] || stop "There is too little room on the start-up partition. Nothing was changed."

cp "$DEF" "$DEF.tiberius-undo"; [ -f "$DEF.before-tiberius" ] || cp -p "$DEF" "$DEF.before-tiberius"
clean
sed -i -E 's/^[[:space:]]*(export[[:space:]]+)?(GRUB_THEME|GRUB_BACKGROUND|GRUB_TERMINAL|GRUB_TERMINAL_OUTPUT|GRUB_TIMEOUT_STYLE)=/#tiberius-old# &/' "$DEF"
[ -z "$(tail -c1 "$DEF")" ] || echo >> "$DEF"
cat >> "$DEF" <<C
# >>> Tiberius GRUB theme (taken out again by: install.sh --uninstall)
GRUB_THEME="$THEME/theme.txt"
GRUB_TERMINAL_OUTPUT="gfxterm"
GRUB_TIMEOUT_STYLE="menu"
# <<< Tiberius GRUB theme
C
mkdir -p "$R$BOOT/themes"; rm -rf "$R$THEME"; cp -r "$SRC" "$R$THEME" && chmod -R u=rwX,go=rX "$R$THEME"
if [ $? != 0 ] || ! rebuild; then
    mv "$DEF.tiberius-undo" "$DEF"; rm -rf "$R$THEME"
    stop "The start-up menu could not be rebuilt, so your old settings were put back. Details: /tmp/tiberius-grub.log"; fi
rm -f "$DEF.tiberius-undo"
HID=$($G-editenv - list 2>/dev/null | sed -n 's/^menu_auto_hide=//p')
if [ -n "$HID" ] && [ "$HID" != 0 ]; then
    echo; echo "Your computer hides the start-up menu, so you would not see Tiberius."
    ask "Show the menu at every start?" && { echo "$HID" > "$STATE"; $G-editenv - unset menu_auto_hide; }
fi
echo; echo "Done. You will see it the next time you restart."
