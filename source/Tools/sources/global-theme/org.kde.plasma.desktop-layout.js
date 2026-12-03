// Tiberius desktop layout: one floating 46 px panel at the bottom with the Tiberius Start logo,
// taskbar, tray, keyboard layout, clock and Show Desktop, and the Tiberius still picture on desktop and lock screen.
// Plasma runs this when "Desktop and window layout" is ticked in Global Themes (or --resetLayout).
var known = knownWidgetTypes;
function has(w) { return known.indexOf(w) >= 0; }

var panel = new Panel;
panel.location = "bottom";
panel.height = 46;
panel.alignment = "center";
panel.lengthMode = "fill";
panel.hiding = "none";
panel.floating = true;

var menu = panel.addWidget("org.kde.plasma.kickoff");
menu.currentConfigGroup = ["General"];
menu.writeConfig("icon", "tiberius-logo");
panel.addWidget("org.kde.plasma.pager");
var tasks = panel.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", ["applications:systemsettings.desktop", "applications:org.kde.konsole.desktop",
                                "preferred://filemanager", "preferred://browser"]);
panel.addWidget("org.kde.plasma.marginsseparator");
var tray = panel.addWidget("org.kde.plasma.systemtray");
// Keyboard layout indicator only when more than one layout is set up. It replaces Plasma's own
// indicator in the tray: marking that one as known but not enabled keeps it switched off.
var kb = ConfigFile("kxkbrc", "Layout").readEntry("LayoutList");
if (has("org.tiberius.keyboard") && String(kb || "").indexOf(",") >= 0) {
    panel.addWidget("org.tiberius.keyboard");
    var off = "org.kde.plasma.keyboardlayout";
    tray.currentConfigGroup = ["General"];
    var trayKnown = String(tray.readConfig("knownItems", "") || "").split(",").filter(Boolean);
    var extra = String(tray.readConfig("extraItems", "") || "").split(",").filter(Boolean);
    if (trayKnown.indexOf(off) < 0) trayKnown.push(off);
    tray.writeConfig("knownItems", trayKnown);
    tray.writeConfig("extraItems", extra.filter(function (x) { return x != off; }));
}
panel.addWidget(has("org.tiberius.clock") ? "org.tiberius.clock" : "org.kde.plasma.digitalclock");
panel.addWidget("org.kde.plasma.showdesktop");
var gap = panel.addWidget("org.kde.plasma.panelspacer");
gap.currentConfigGroup = ["General"];
gap.writeConfig("expanding", false);
gap.writeConfig("length", 12);

// Still picture: from the installer (wallpapers/Tiberius) or from Get New (wallpapers/Tiberius-wallpaper.png)
var pics = ["wallpapers/Tiberius/tiberius-hud.png", "wallpapers/Tiberius-wallpaper.png"];
var pic = "";
for (var i = 0; i < pics.length && !pic; i++)
    if (fileExists(userDataPath("data", pics[i]))) pic = "file://" + userDataPath("data", pics[i]);

var desktopsArray = desktopsForActivity(currentActivity());
for (var j = 0; j < desktopsArray.length; j++) {
    desktopsArray[j].wallpaperPlugin = "org.kde.image";
    if (pic) {
        desktopsArray[j].currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
        desktopsArray[j].writeConfig("Image", pic);
    }
}
if (pic) {
    var lock = ConfigFile(ConfigFile(ConfigFile(ConfigFile("kscreenlockerrc", "Greeter"), "Wallpaper"), "org.kde.image"), "General");
    lock.writeEntry("Image", pic);
    lock.writeEntry("PreviewImage", pic);
}
