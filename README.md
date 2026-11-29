# Tiberius

Tiberius is a sci-fi HUD theme for KDE Plasma 6 in teal and orange that makes your desktop feel like the bridge
of a starship. It includes a moving HUD wallpaper, cut-corner windows, a matching panel, Start menu and popups,
HUD icons and cursors, a Kvantum app style, and an orange clock and keyboard layout indicator.

Yet another DAMN Project.

![Tiberius](media/tiberius-main.png)

There is a short [video](media/tiberius-desktop.mp4) too, to see the wallpaper moving.

## What you get

- Moving HUD wallpaper, plus a still one
- Window decoration with the cut corners
- Panel, start menu and popups to match
- Kvantum style for buttons, tabs, menus and so on
- Icons for folders, files and the system tray. Apps keep their own icons: I tried replacing them
  and couldn't tell which one was which
- Cursors
- Clock with a calendar, and a keyboard layout indicator
- Splash screen: the HUD powers up while Plasma starts
- Login screen in the Tiberius colours, icons and wallpaper (optional, see below)

![Start menu](media/tiberius-1-start-menu.png)

![Windows](media/tiberius-2-windows.png)

![App style](media/app-style.png)

### Cursors

![Cursors](media/cursors.png)

## Installing

You need Plasma 6, Kvantum, Aurorae and Qt Multimedia (for the moving wallpaper).

Fedora:

    sudo dnf install kvantum aurorae qt6-qtmultimedia

Arch:

    sudo pacman -S kvantum aurorae qt6-multimedia qt6-multimedia-ffmpeg

Debian/Ubuntu:

    sudo apt install qt-style-kvantum qml6-module-qtmultimedia

Then download the repo (Code > Download ZIP), unpack it, open a terminal in the folder and run

    bash install.sh

Log out, log back in, done. The moving wallpaper is set up too: Plasma can't play video wallpapers
by itself, so the installer adds the [Smart Video Wallpaper Reborn](https://github.com/luisbocanegra/plasma-smart-video-wallpaper-reborn)
add-on and points it at the Tiberius video. The clock and menu logo take a few extra clicks,
see [INSTRUCTIONS.txt](INSTRUCTIONS.txt).

Don't like it? `bash install.sh --uninstall` puts your old settings back.

### Login screen (optional)

The login screen runs as its own system user, so it can only use themes installed for the whole
computer. To use Tiberius there too, run

    bash install.sh --login-screen

It asks for your password and copies the Tiberius style, icons, cursors, colours, wallpaper and font to
`/usr/share`. Then open System Settings > Login Screen, pick the Tiberius wallpaper, click
**Apply Plasma Settings…** and **Apply**. Tested with Plasma Login Manager on Fedora; the layout of the
login screen itself can't be changed by a theme. To undo: `bash install.sh --login-screen remove`.

## Updating

There is no automatic update. When a new version comes out:

- **Installed with `install.sh`:** download the repo again (Code > Download ZIP), unpack it and run
  `bash install.sh` again, then log out and back in. Your settings from before the very first install
  stay saved, so `--uninstall` still brings them back.
- **Installed from System Settings or Discover (KDE Store):** Discover lists Tiberius under Updates,
  or open the same "Get New…" window and click Update.

Click **Watch > Custom > Releases** at the top of this page to get an email when there is a new version.

### Changes

- **1.3** Tiberius splash screen, optional Tiberius login screen (`install.sh --login-screen`),
  and HUD icons in Dolphin's right-click menu (cut, copy, paste, rename, delete, new, compress, properties, view and sort).
- **1.2** HUD icons for Recent Files, Recent Locations and Tags in Dolphin and file dialogs, and for
  History and Frequently Used in the Start menu.
- **1.1** HUD notification bell (normal, new, do not disturb), HUD expand arrow in the system tray,
  and HUD tray icons for low battery, power profiles, flight mode, touchpad, camera and microphone in use.
- **1.0** First release.

## Good to know

- So far it has only been tested on Fedora with Plasma 6.8. If it breaks on yours, open an issue and tell me what happened.
- The panel is made for a horizontal bar, 44 px or taller. Vertical panels aren't done yet.
- If windows look cut off at the bottom right, set the window border size to Very Large.
- Firefox, VSCode and a few others draw their own windows, so they won't change.

The scripts that generate everything are in [source/Tools](source/Tools).

## Licence

GPL 3 or later. The font is Oxanium (OFL 1.1), and the icon glyphs are Material Symbols by Google (Apache 2.0, modified).
The video wallpaper add-on is Smart Video Wallpaper Reborn by Luis Bocanegra (GPL 2 or later), included unchanged.

Rey Osman
