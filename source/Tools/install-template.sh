#!/bin/bash
# TIBERIUS theme installer for KDE Plasma 6. Installs for your user only: no password needed.
#   ./install.sh             install and switch the theme on (your panels and desktop widgets are kept,
#                            unless you choose the Tiberius panel)
#   ./install.sh --uninstall switch back to your old settings and remove the theme
#   ./install.sh --login-screen   only the login screen (the installer also offers it at the end)
cd "$(dirname "$(readlink -f "$0")")" || exit 1
[ "$(id -u)" = 0 ] && { echo "Please run this as your normal user, not as root."; exit 1; }
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"; CONF="${XDG_CONFIG_HOME:-$HOME/.config}"
BACKUP="$DATA/tiberius-backup"
FILES="kdeglobals kwinrc kcminputrc plasmarc ksplashrc klaunchrc kscreenlockerrc konsolerc"
PANEL_FILES="plasma-org.kde.plasma.desktop-appletsrc plasmashellrc"   # the panel and desktop layout
QDBUS=$(command -v qdbus-qt6 || command -v qdbus6 || command -v qdbus)

VIDEO_ID=luisbocanegra.smart.video.wallpaper.reborn

reload() {
    [ -n "$QDBUS" ] && "$QDBUS" org.kde.KWin /KWin reconfigure >/dev/null 2>&1
}
# Runs a small script inside the desktop (plasmashell) and prints what it prints.
desktop_script() {
    [ -n "$QDBUS" ] && "$QDBUS" org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$1" 2>/dev/null
}
# Still picture on every desktop. $1 = picture file, or empty for the Plasma default.
set_picture() {
    desktop_script "desktops().forEach(function(d){d.wallpaperPlugin='org.kde.image';
        d.currentConfigGroup=['Wallpaper','org.kde.image','General'];
        d.writeConfig('Image', '$1' ? 'file://$1' : '');});" >/dev/null
}

# Login screen (Plasma Login Manager): it runs as its own system user and only sees themes installed for
# the whole computer, so this copies the Tiberius parts to /usr/share and sets the moving HUD video as the
# login wallpaper in /etc/plasmalogin.conf (asks for your password). The old file is kept and put back on remove.
PLM=/etc/plasmalogin.conf; PLM_OLD=/etc/plasmalogin.conf.before-tiberius
SYS_VIDEO=/usr/share/plasma/wallpapers/$VIDEO_ID
SDDM_PARTS="/usr/share/sddm/themes/Tiberius /etc/sddm.conf.d/zz-tiberius.conf"
has_plm() { command -v plasmalogin >/dev/null || [ -f "$PLM" ]; }
has_sddm() { command -v sddm >/dev/null || [ -d /usr/share/sddm/themes ]; }
SYS_PARTS="/usr/share/plasma/desktoptheme/Tiberius /usr/share/icons/Tiberius /usr/share/icons/Tiberius-cursors"
SYS_PARTS="$SYS_PARTS /usr/share/color-schemes/Tiberius.colors /usr/share/wallpapers/Tiberius /usr/share/fonts/tiberius"
login_screen() {
    if [ "$1" = remove ]; then
        echo "Removing Tiberius from the login screen (needs your password)..."
        sudo sh -c "rm -rf $SYS_PARTS $SDDM_PARTS
            [ -f '$SYS_VIDEO/.installed-by-tiberius' ] && rm -rf '$SYS_VIDEO'
            if [ -f '$PLM_OLD' ]; then mv '$PLM_OLD' '$PLM'; fi; true" \
            && echo "Done. The login screen is back to how it was."
        return
    fi
    if ! has_plm; then
        has_sddm || { echo "No Plasma Login Manager or SDDM found, so the login screen was left as it is."; return 1; }
        # colour set for the login screen; TIBERIUS_LOGIN_COLOURS=Tiberius|Crimson|Ice|Toxic skips the question
        COLOURS=${TIBERIUS_LOGIN_COLOURS:-}
        if [ -t 0 ] && [ -z "$COLOURS" ]; then
            echo "Login screen colours:"
            echo "  1) Tiberius - teal and orange"
            echo "  2) Crimson  - red and amber"
            echo "  3) Ice      - blue and white"
            echo "  4) Toxic    - green and yellow"
            read -r -p "Choose 1, 2, 3 or 4 [1]: " a
            case "$a" in 2) COLOURS=Crimson ;; 3) COLOURS=Ice ;; 4) COLOURS=Toxic ;; esac
        fi
        case "$COLOURS" in Crimson|Ice|Toxic) ;; *) COLOURS=Tiberius ;; esac
        echo "Installing the Tiberius SDDM login theme (needs your password)..."
        sudo sh -c "set -e; mkdir -p /usr/share/sddm/themes /etc/sddm.conf.d; rm -rf /usr/share/sddm/themes/Tiberius
            tar xzf files/Tiberius-sddm.tar.gz -C /usr/share/sddm/themes --no-same-owner
            sed -i 's/^colors=.*/colors=$COLOURS/' /usr/share/sddm/themes/Tiberius/theme.conf
            printf '[Theme]\\nCurrent=Tiberius\\n' > /etc/sddm.conf.d/zz-tiberius.conf
            chmod -R a+rX /usr/share/sddm/themes/Tiberius /etc/sddm.conf.d/zz-tiberius.conf" \
            || { echo "Nothing was changed."; return 1; }
        echo "Login screen: Tiberius (SDDM), colours: $COLOURS. You will see it the next time you log out."
        echo "It shows your profile picture (System Settings > Users). Other colours: run  bash install.sh --login-screen"
        echo "To undo:   bash install.sh --login-screen remove"
        return
    fi
    echo "Copying Tiberius for the login screen (needs your password)..."
    T=$(mktemp -d) || return 1
    for p in icons cursors plasma-style; do mkdir "$T/$p"; tar xzf "files/Tiberius-$p.tar.gz" -C "$T/$p" || return 1; done
    mkdir "$T/video"; tar xzf files/smart-video-wallpaper-reborn.tar.gz -C "$T/video" || return 1
    tar xzf files/Tiberius-global-theme.tar.gz -C "$T" org.tiberius.desktop/contents/splash/fonts || return 1
    VW=/usr/share/wallpapers/Tiberius
    sudo sh -c "set -e
        mkdir -p /usr/share/plasma/desktoptheme /usr/share/icons /usr/share/color-schemes $VW/contents/images /usr/share/fonts/tiberius /usr/share/plasma/wallpapers
        rm -rf /usr/share/plasma/desktoptheme/Tiberius /usr/share/icons/Tiberius /usr/share/icons/Tiberius-cursors
        cp -r '$T/icons/Tiberius' '$T/cursors/Tiberius-cursors' /usr/share/icons/
        cp -r '$T/plasma-style/Tiberius' /usr/share/plasma/desktoptheme/
        cp files/Tiberius.colors /usr/share/color-schemes/
        cp files/Tiberius-wallpaper.png $VW/contents/images/1920x1200.png
        cp files/Tiberius-wallpaper-video.webm $VW/tiberius-hud.webm
        printf '{\"KPlugin\":{\"Id\":\"Tiberius\",\"Name\":\"Tiberius\",\"Authors\":[{\"Name\":\"Rey Osman\"}],\"License\":\"GPL-3.0-or-later\"}}\n' > $VW/metadata.json
        cp '$T/org.tiberius.desktop/contents/splash/fonts/'* /usr/share/fonts/tiberius/
        if [ ! -d '$SYS_VIDEO' ]; then cp -r '$T/video' '$SYS_VIDEO'; touch '$SYS_VIDEO/.installed-by-tiberius'; fi
        [ -f '$PLM_OLD' ] || { if [ -f '$PLM' ]; then cp '$PLM' '$PLM_OLD'; else touch '$PLM'; cp '$PLM' '$PLM_OLD'; fi; }
        W='kwriteconfig6 --file $PLM --group Greeter'
        \$W --key WallpaperPluginId '$VIDEO_ID'
        G=\"\$W --group Wallpaper --group $VIDEO_ID --group General\"
        \$G --key VideoUrls '[{\"filename\":\"file://$VW/tiberius-hud.webm\",\"enabled\":true,\"duration\":0,\"customDuration\":0,\"playbackRate\":0,\"alternativePlaybackRate\":0,\"loop\":true,\"dayNightCycleAssignment\":0}]'
        \$G --key LastVideo 'file://$VW/tiberius-hud.webm'
        \$G --key BackgroundColor '#0c0e11'; \$G --key FillMode 2; \$G --key PauseMode 3; \$G --key MuteMode 5
        \$G --key BatteryPausesVideo --type bool false
        \$W --group Wallpaper --group org.kde.image --group General --key Image 'file://$VW/contents/images/1920x1200.png'
        chmod 644 '$PLM'; chmod -R a+rX $SYS_PARTS '$SYS_VIDEO'" || { rm -rf "$T"; echo "Nothing was changed."; return 1; }
    rm -rf "$T"; fc-cache -f >/dev/null 2>&1
    echo
    echo "Login screen: the moving Tiberius HUD is set. For the Tiberius colours and cursor there too:"
    echo "  System Settings > Login Screen > Apply Plasma Settings... (top right), then Apply."
    echo "To undo:   bash install.sh --login-screen remove"
}
if [ "$1" = "--login-screen" ]; then login_screen "$2"; exit $?; fi

if [ "$1" = "--uninstall" ]; then
    echo "Restoring your old settings..."
    plasma-apply-lookandfeel -a org.kde.breezedark.desktop >/dev/null 2>&1
    for f in $FILES; do
        if [ -f "$BACKUP/$f" ]; then cp "$BACKUP/$f" "$CONF/$f"
        elif [ -f "$BACKUP/.absent-$f" ]; then rm -f "$CONF/$f"; fi
    done
    if [ -f "$BACKUP/plasma-org.kde.plasma.desktop-appletsrc" ]; then    # your old panel
        kquitapp6 plasmashell >/dev/null 2>&1; sleep 2
        for f in $PANEL_FILES; do [ -f "$BACKUP/$f" ] && cp "$BACKUP/$f" "$CONF/$f"; done
        (kstart plasmashell >/dev/null 2>&1 || setsid plasmashell >/dev/null 2>&1 &)
        for i in 1 2 3 4 5 6 7 8 9 10; do sleep 1; desktop_script "print(1)" | grep -q 1 && break; done
    fi
    OLD=$(cat "$BACKUP/wallpaper.txt" 2>/dev/null)
    case "$OLD" in file://*Tiberius*|"") set_picture "" ;; file://*) set_picture "${OLD#file://}" ;; esac
    if [ -f "$BACKUP/.installed-video-addon" ]; then rm -rf "$DATA/plasma/wallpapers/$VIDEO_ID"; fi
    [ -f "$BACKUP/kvantum.kvconfig" ] && cp "$BACKUP/kvantum.kvconfig" "$CONF/Kvantum/"
    [ -f "$BACKUP/.absent-kvantum.kvconfig" ] && rm -f "$CONF/Kvantum/kvantum.kvconfig"
    rm -rf "$DATA/icons/Tiberius" "$DATA/icons/Tiberius-cursors" "$HOME/.icons/Tiberius-cursors" \
        "$DATA/plasma/desktoptheme/Tiberius" "$DATA/plasma/look-and-feel/org.tiberius.desktop" \
        "$DATA/plasma/plasmoids/org.tiberius.clock" "$DATA/plasma/plasmoids/org.tiberius.keyboard" "$DATA/plasma/plasmoids/org.tiberius.astro" \
        "$DATA/aurorae/themes/Tiberius" "$CONF/Kvantum/Tiberius" "$DATA/color-schemes/Tiberius.colors" \
        "$DATA/wallpapers/Tiberius" "$DATA/konsole/Tiberius.colorscheme" "$DATA/konsole/Tiberius.profile" "$BACKUP" "${XDG_CACHE_HOME:-$HOME/.cache}"/plasma_theme_Tiberius*.kcache
    reload
    { [ -d /usr/share/wallpapers/Tiberius ] || [ -d /usr/share/sddm/themes/Tiberius ]; } && echo "The login screen still uses Tiberius. To undo that too:  bash install.sh --login-screen remove"
    echo "Done. Log out and back in to finish."
    exit 0
fi

command -v plasma-apply-lookandfeel >/dev/null || { echo "This needs KDE Plasma 6. Nothing was changed."; exit 1; }
VER=$(plasmashell --version 2>/dev/null | grep -oE '[0-9]+\.[0-9]+' | head -1)
[ "${VER%%.*}" = 6 ] || { echo "This needs KDE Plasma 6 (found: ${VER:-none}). Nothing was changed."; exit 1; }

find_plugin() { find /usr/lib* /usr/local/lib* -path "*$1" -print -quit 2>/dev/null; }
KV=$(find_plugin "plugins/styles/libkvantum.so"); AU=$(find_plugin "org.kde.kdecoration3/org.kde.kwin.aurorae.v2.so")
MM=$(find_plugin "qt6/qml/QtMultimedia/qmldir")
MISSING=""
[ -z "$KV" ] && MISSING="$MISSING kvantum"
[ -z "$AU" ] && MISSING="$MISSING aurorae"
[ -z "$MM" ] && MISSING="$MISSING qt-multimedia(moving-wallpaper)"
if [ -n "$MISSING" ]; then
    echo "These helper programs are not installed:$MISSING"
    echo "  Fedora:            sudo dnf install kvantum aurorae qt6-qtmultimedia"
    echo "  Arch / CachyOS:    sudo pacman -S kvantum aurorae qt6-multimedia qt6-multimedia-ffmpeg"
    echo "  Debian / Ubuntu:   sudo apt install qt-style-kvantum qml6-module-qtmultimedia   (look for an aurorae package too)"
    echo "Without qt-multimedia you get the still wallpaper instead of the moving one."
    read -r -p "Continue without those parts? [y/N] " a
    [ "$a" = y ] || [ "$a" = Y ] || { echo "Nothing was changed."; exit 1; }
fi

# Your own panels and desktop widgets are kept unless you pick the Tiberius panel, which REPLACES them
# (a copy is kept and --uninstall puts it back). TIBERIUS_PANEL=keep|bottom|left bash install.sh  skips the question.
PANEL_SIDE=${TIBERIUS_PANEL:-keep}
if [ -t 0 ] && [ -z "$TIBERIUS_PANEL" ]; then
    echo "Panel:"
    echo "  1) Keep my own panels and desktop widgets as they are (recommended)"
    echo "  2) Tiberius panel at the bottom   } these REPLACE your panels and desktop widgets;"
    echo "  3) Tiberius panel on the left     } bash install.sh --uninstall brings them back"
    read -r -p "Choose 1, 2 or 3 [1]: " a
    case "$a" in 2) PANEL_SIDE=bottom ;; 3) PANEL_SIDE=left ;; *) PANEL_SIDE=keep ;; esac
fi
case "$PANEL_SIDE" in bottom|left) ;; *) PANEL_SIDE=keep ;; esac

echo "1/4 Saving your current settings..."
if [ ! -d "$BACKUP" ]; then            # never overwrite the first backup
    mkdir -p "$BACKUP"
    for f in $FILES; do if [ -f "$CONF/$f" ]; then cp "$CONF/$f" "$BACKUP/$f"; else touch "$BACKUP/.absent-$f"; fi; done
    if [ -f "$CONF/Kvantum/kvantum.kvconfig" ]; then cp "$CONF/Kvantum/kvantum.kvconfig" "$BACKUP/"; else touch "$BACKUP/.absent-kvantum.kvconfig"; fi
    desktop_script "desktops().forEach(function(d,i){if(i)return;
        d.currentConfigGroup=['Wallpaper','org.kde.image','General'];
        print(d.wallpaperPlugin=='org.kde.image' ? d.readConfig('Image','') : '');});" > "$BACKUP/wallpaper.txt"
fi
MORE=$FILES; [ "$PANEL_SIDE" != keep ] && MORE="$FILES $PANEL_FILES"   # the layout is only saved when it gets replaced
for f in $MORE; do          # files added in newer versions: back up what is there now
    [ -f "$BACKUP/$f" ] || [ -f "$BACKUP/.absent-$f" ] || { [ -f "$CONF/$f" ] && cp "$CONF/$f" "$BACKUP/$f"; }
done
# An extra dated copy of your panel and desktop layout, never overwritten (kept after --uninstall too)
SNAP="$DATA/tiberius-layout-copies/$(date +%Y%m%d-%H%M%S)"; mkdir -p "$SNAP"
for f in $PANEL_FILES; do [ -f "$CONF/$f" ] && cp "$CONF/$f" "$SNAP/"; done
# Apps pinned to your taskbar, so the new panel keeps them
LAUNCHERS=""
[ "$PANEL_SIDE" != keep ] && LAUNCHERS=$(desktop_script "panels().forEach(function(p){p.widgets('org.kde.plasma.icontasks').concat(
    p.widgets('org.kde.plasma.taskmanager')).forEach(function(w){w.currentConfigGroup=['General'];
    var l=w.readConfig('launchers',''); if(l&&String(l).length) print(String(l)+'\\n');});});" | head -1)

echo "2/4 Copying the theme..."
put() { mkdir -p "$2"; tar xzf "files/$1" -C "$2" || { echo "Could not unpack $1"; exit 1; }; }
put Tiberius-icons.tar.gz "$DATA/icons"
put Tiberius-cursors.tar.gz "$DATA/icons"
put Tiberius-plasma-style.tar.gz "$DATA/plasma/desktoptheme"
put Tiberius-global-theme.tar.gz "$DATA/plasma/look-and-feel"
put Tiberius-window-decoration.tar.gz "$DATA/aurorae/themes"
put Tiberius-kvantum.tar.gz "$CONF/Kvantum"
mkdir -p "$DATA/konsole"; tar xzf files/Tiberius-konsole.tar.gz -C "$DATA/konsole" --strip-components=1
mkdir -p "$DATA/color-schemes" "$DATA/wallpapers/Tiberius" "$HOME/.icons"
cp files/Tiberius.colors "$DATA/color-schemes/"
cp files/Tiberius-wallpaper.png "$DATA/wallpapers/Tiberius/tiberius-hud.png"
cp files/Tiberius-wallpaper-video.webm "$DATA/wallpapers/Tiberius/tiberius-hud.webm"
ln -sfn "$DATA/icons/Tiberius-cursors" "$HOME/.icons/Tiberius-cursors"
for w in clock keyboard astro; do
    d="$DATA/plasma/plasmoids/org.tiberius.$w"; rm -rf "$d"; mkdir -p "$d"; tar xzf "files/org.tiberius.$w.tar.gz" -C "$d"
done
# Video wallpaper add-on (Smart Video Wallpaper Reborn, GPL 2+). Kept as is if you already have it.
if [ ! -d "$DATA/plasma/wallpapers/$VIDEO_ID" ] && [ ! -d "/usr/share/plasma/wallpapers/$VIDEO_ID" ]; then
    put smart-video-wallpaper-reborn.tar.gz "$DATA/plasma/wallpapers/$VIDEO_ID"
    touch "$BACKUP/.installed-video-addon"
fi

echo "3/4 Switching it on..."
[ -n "$KV" ] && printf '[General]\ntheme=Tiberius\n' > "$CONF/Kvantum/kvantum.kvconfig"
if [ "$PANEL_SIDE" = keep ]; then
    plasma-apply-lookandfeel -a org.tiberius.desktop >/dev/null 2>&1                 # the look only, layout untouched
else
    plasma-apply-lookandfeel -a org.tiberius.desktop --resetLayout >/dev/null 2>&1   # theme + Tiberius panel
fi
sleep 2
if [ "$PANEL_SIDE" = left ]; then                # vertical panel: same panel, moved to the left edge.
    PID=$(desktop_script "var p=panels()[0]; p.location='left'; print(p.id);")
    # Plasma only accepts the narrow 46 px width once it has loaded the panel on the side, so the
    # width is written while the desktop is stopped, then the desktop starts again.
    sleep 2; kquitapp6 plasmashell >/dev/null 2>&1; sleep 2
    [ -n "$PID" ] && kwriteconfig6 --file plasmashellrc --group PlasmaViews --group "Panel $PID" --group Defaults --key thickness 46
    (kstart plasmashell >/dev/null 2>&1 || setsid plasmashell >/dev/null 2>&1 &)
    for i in 1 2 3 4 5 6 7 8 9 10; do sleep 1; desktop_script "print(1)" | grep -q 1 && break; done
fi
if [ -n "$LAUNCHERS" ]; then
    desktop_script "panels().forEach(function(p){p.widgets('org.kde.plasma.icontasks').forEach(function(w){
        w.currentConfigGroup=['General']; w.writeConfig('launchers','$LAUNCHERS'.split(','));});});" >/dev/null
fi
LOCK=(--file kscreenlockerrc --group Greeter --group Wallpaper --group org.kde.image --group General)
kwriteconfig6 "${LOCK[@]}" --key Image "file://$DATA/wallpapers/Tiberius/tiberius-hud.png"           # lock screen
kwriteconfig6 "${LOCK[@]}" --key PreviewImage "file://$DATA/wallpapers/Tiberius/tiberius-hud.png"
plasma-apply-colorscheme Tiberius >/dev/null 2>&1
plasma-apply-desktoptheme Tiberius >/dev/null 2>&1
plasma-apply-cursortheme Tiberius-cursors >/dev/null 2>&1
kwriteconfig6 --file kdeglobals --group Icons --key Theme Tiberius
kwriteconfig6 --file konsolerc --group "Desktop Entry" --key DefaultProfile Tiberius.profile   # Tiberius terminal
kwriteconfig6 --file klaunchrc --group FeedbackStyle --key BusyCursor --type bool false
STYLE=Breeze; [ -n "$KV" ] && STYLE=kvantum
kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle --notify "$STYLE"
if [ -n "$AU" ]; then
    kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.kwin.aurorae.v2
    kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme __aurorae__svg__Tiberius
    kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key BorderSize VeryLarge
    kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key BorderSizeAuto --type bool false
else
    kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.breeze
    kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme Breeze
fi
reload

echo "4/4 Setting the wallpaper..."
PIC="$DATA/wallpapers/Tiberius/tiberius-hud.png"; VID="$DATA/wallpapers/Tiberius/tiberius-hud.webm"
set_picture "$PIC"
WP=still
if [ -n "$MM" ]; then
    desktop_script "desktops().forEach(function(d){d.wallpaperPlugin='$VIDEO_ID';
        d.currentConfigGroup=['Wallpaper','$VIDEO_ID','General'];
        d.writeConfig('VideoUrls', JSON.stringify([{filename:'file://$VID',enabled:true,duration:0,
            customDuration:0,playbackRate:0,alternativePlaybackRate:0,loop:true,dayNightCycleAssignment:0}]));
        d.writeConfig('LastVideo','file://$VID');
        d.writeConfig('BackgroundColor','#0c0e11'); d.writeConfig('FillMode',2);
        d.writeConfig('PauseMode',0); d.writeConfig('MuteMode',5);
        d.writeConfig('BatteryPausesVideo',false);});" >/dev/null
    [ "$(desktop_script "print(desktops()[0].wallpaperPlugin)")" = "$VIDEO_ID" ] && WP=moving
fi
[ "$WP" = still ] && plasma-apply-wallpaperimage "$PIC" >/dev/null 2>&1
echo
if [ "$WP" = moving ]; then echo "Wallpaper: the moving Tiberius video is on."
else echo "Wallpaper: the still picture is on (the moving one needs qt-multimedia, see above, then run install.sh again)."; fi
if [ -t 0 ] && { has_plm || has_sddm; }; then
    echo
    read -r -p "Also put Tiberius on the login screen? It needs your password. [y/N] " a
    if [ "$a" = y ] || [ "$a" = Y ]; then login_screen; fi
fi
echo
echo "Tiberius is installed. Now LOG OUT and back in."
if [ "$PANEL_SIDE" = keep ]; then
    echo "Your own panels and desktop widgets were kept. Want the Tiberius ones too? Right-click the panel >"
    echo "Add Widgets (Tiberius Clock, Tiberius Keyboard), or run the installer again and choose 2 or 3."
fi
echo "Your old settings are saved in $BACKUP"
echo "To go back:   bash install.sh --uninstall"
