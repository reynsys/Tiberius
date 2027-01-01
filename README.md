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
- Icons for folders, files, weather and the system tray. Apps keep their own icons: I tried replacing them
  and couldn't tell which one was which
- Cursors
- Clock for the panel (with a calendar) and a HUD desktop clock with moon phase, mission time and day and year cycles; keyboard layout indicator
- Tiberius Astrometrics desktop widget: where the Sun, the Moon and the planets are right now (see below)
- HUD icons in app toolbars (back, forward, save, print, find, zoom, settings and more)
- A ready-made panel at the bottom, or on the left side if you prefer a vertical panel
- Splash screen: the HUD powers up while Plasma starts
- Lock screen with the Tiberius picture
- Login screen: the moving HUD on Plasma Login Manager, or a Tiberius SDDM theme on other distros (optional, see below)
- Konsole colour scheme: teal and orange terminal with an orange cursor
- Start-up menu (GRUB) with a live countdown, and a start-up animation (Plymouth): two separate downloads (see below)

![Start menu](media/tiberius-1-start-menu.png)

![Windows](media/tiberius-2-windows.png)

![App style](media/app-style.png)

### Tiberius Astrometrics

![Tiberius Astrometrics](media/astrometrics.png)

A desktop widget for the night sky: distance and light time to the Sun, the Moon and the planets, how high they
are in the sky where you live, which ones you can see right now and when they next rise or set, plus sunrise,
sunset, how much of the Moon is lit and the next full or new moon. The map shows which way each planet is from
the Sun. Everything is worked out on your computer, no internet needed. Add it from **Add or Manage Widgets**
(search "Tiberius"), then right-click > Configure to set your town's latitude and longitude.

### Start-up menu and start-up animation

![Start-up menu](media/startup-menu.png)

![Start-up animation](media/startup-animation.png)

See both in a short [film](media/tiberius-start.mp4). They are separate downloads and work with any desktop, not only Plasma.

**Start-up menu (GRUB 2):** the dials turn while a HUD ring counts down the seconds and a launch bar fills. GRUB redraws
once a second, so it moves in steps. Full HD, 1440p and 4K; the installer picks the size. Download [Tiberius-grub.tar.gz](https://github.com/reynsys/Tiberius/releases/latest/download/Tiberius-grub.tar.gz),
then open a terminal where you saved it:

    tar xzf Tiberius-grub.tar.gz
    sudo bash Tiberius-grub/install.sh

**Start-up animation (Plymouth):** the whole scene moves while Linux loads: rings, side panels, gauges and signal bars. The
disk password box and the shutdown screen match. Full HD, 1440p and 4K. It needs Plymouth's small "script" part; on Fedora
and openSUSE the installer gets it from your distribution if it is missing. Download
[Tiberius-plymouth.tar.gz](https://github.com/reynsys/Tiberius/releases/latest/download/Tiberius-plymouth.tar.gz), then:

    tar xzf Tiberius-plymouth.tar.gz
    sudo bash Tiberius-plymouth/install.sh

Both ask before they change anything and remember your old settings. To take one out, run the same `install.sh` line
with `--uninstall` at the end. Both are used on Fedora. The installers also know Debian, Ubuntu, Arch and openSUSE, but
nobody has tried them there yet, so tell me how it goes. Not for systemd-boot, rEFInd, Silverblue, Kinoite or Bazzite.

### Cursors

![Cursors](media/cursors.png)

### Login screen (SDDM)

![Login screen](media/sddm-login.png)

Shows your profile picture (System Settings > Users). Colour sets: **Tiberius** (teal and orange), **Crimson**
(red and amber), **Ice** (blue and white) and **Toxic** (green and yellow). The installer asks; or set `colors=`
(or your own `primary=` and `accent=`) in `/usr/share/sddm/themes/Tiberius/theme.conf`.

![Login colour sets: Crimson, Ice, Toxic and your own colours](media/sddm-colour-sets.png)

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
add-on and points it at the Tiberius video. It also sets up the lock screen and Konsole. It asks two questions: what to do with
your panel, and whether to do the login screen too. **Your own panels and desktop widgets are kept** unless
you choose the Tiberius panel (Start logo, clock, keyboard layout, at the bottom or on the left), which
replaces them; apps pinned to your taskbar are kept then. A dated copy of your layout is always saved in
`~/.local/share/tiberius-layout-copies`.

Don't like it? `bash install.sh --uninstall` puts your old settings back.

### Login screen (optional)

The installer offers it at the end, or run it on its own:

    bash install.sh --login-screen

It asks for your password, because the login screen only sees themes installed for the whole computer.

- **Plasma Login Manager** (Fedora and others): the moving HUD becomes the login wallpaper. For the Tiberius
  colours and cursor there too, open System Settings > Login Screen, click **Apply Plasma Settings…** and **Apply**.
- **SDDM** (most other distros): installs and switches on the Tiberius SDDM login theme shown above.

To undo: `bash install.sh --login-screen remove`.

## Updating

There is no automatic update. When a new version comes out:

- **Installed with `install.sh`:** download the repo again (Code > Download ZIP), unpack it and run
  `bash install.sh` again, then log out and back in. Your settings from before the very first install
  stay saved, so `--uninstall` still brings them back.
- **Installed from System Settings or Discover (KDE Store):** Discover lists Tiberius under Updates,
  or open the same "Get New…" window and click Update.

Click **Watch > Custom > Releases** at the top of this page to get an email when there is a new version.

### Changes

- **January 2027** Two new separate downloads: the Tiberius start-up menu (GRUB) and start-up animation (Plymouth).
  The theme itself is still 1.8.
- **1.8** New desktop widget: Tiberius Astrometrics (Sun, Moon and planets: distance, light time, height in the
  sky, what you can see now, next rise and set, sunrise and sunset, moon phase, solar system map). New HUD weather
  icons for the weather widget: the same sun, moon, cloud, rain and snow pictures you know, in Tiberius colours
  and set in the HUD plate, for every weather (day and night).
- **1.7** New HUD desktop clock: add the Tiberius Clock to the desktop for a turning HUD ring with seconds,
  minutes and hours, plus mission time (how long the computer has been on), week, day of the year, the moon's
  phase, and day and year cycles. It grows with the widget, has its own settings (time format, orange or teal
  digits, seconds, ring animation) and turns into the calendar when clicked. Fixed: on scaled screens a
  maximised window showed the title line across the window buttons. HUD icons for NFC. Thanks for the reports!
- **1.6** Fixed: on scaled screens (like 2560x1600 at 150% or 200%) the window buttons showed four small
  copies of each button. HUD icons in the desktop and panel right-click menus (Icons submenu, Create New, Desktop
  and Wallpaper, Display Configuration, Show Alternatives, Locked). The SDDM login screen shows your profile
  picture and comes in four colour sets: Tiberius, Crimson, Ice and Toxic (or your own two colours).
  Thanks to everyone who reported these.
- **1.5** The installer no longer replaces your panels and desktop widgets unless you ask it to: keeping
  your own layout is now the default, and the Tiberius panel is an option. A dated copy of your layout is
  saved on every run. Thanks to the user who reported it. All Tiberius parts now share one version number.
- **1.4** The panel is set up for you (Start logo, clock, keyboard layout), at the bottom or on the left side
  (vertical panels now work). Window borders are set to Very Large automatically. Lock screen picture.
  HUD icons in app toolbars. Konsole colour scheme. Tiberius SDDM login theme, and the moving HUD on the
  Plasma Login Manager login screen. Installing from System Settings > Global Themes now brings in all the
  Tiberius parts too. Fixed: the global theme showed an old version number.
- **1.3** Tiberius splash screen, optional Tiberius login screen (`install.sh --login-screen`),
  and HUD icons in Dolphin's right-click menu (cut, copy, paste, rename, delete, new, compress, properties, view and sort).
- **1.2** HUD icons for Recent Files, Recent Locations and Tags in Dolphin and file dialogs, and for
  History and Frequently Used in the Start menu.
- **1.1** HUD notification bell (normal, new, do not disturb), HUD expand arrow in the system tray,
  and HUD tray icons for low battery, power profiles, flight mode, touchpad, camera and microphone in use.
- **1.0** First release.

## Good to know

- So far it has only been tested on Fedora with Plasma 6.8. If it breaks on yours, open an issue and tell me what happened.
- The panel is made for 44 px or more, at the bottom or on the left.
- Firefox and Chrome draw their own title bar. To give them the Tiberius window frame:
  - **Firefox:** menu > More tools > Customize Toolbar… > tick **Title Bar** (bottom left)
  - **Chrome:** Settings > Appearance > turn on **Use system title bar and borders**
- VSCode and a few other apps draw their own windows, so they won't change.

The scripts that generate everything are in [source/Tools](source/Tools).

## Licence

GPL 3 or later. The font is Oxanium (OFL 1.1), and the icon glyphs are Material Symbols by Google (Apache 2.0, modified).
The video wallpaper add-on is Smart Video Wallpaper Reborn by Luis Bocanegra (GPL 2 or later), included unchanged.

Rey Osman
