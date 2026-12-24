import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import "../code/astro.js" as Astro

PlasmoidItem {
    id: root

    // colours of the Tiberius theme
    readonly property color orange: "#f28c38"
    readonly property color teal: "#22d3c5"
    readonly property color tealLight: "#5ae8dc"
    readonly property color tealDim: "#1f4f57"
    readonly property color text: "#dce3e8"

    readonly property bool onDesktop: Plasmoid.formFactor === PlasmaCore.Types.Planar
                                      || Plasmoid.formFactor === PlasmaCore.Types.MediaCenter
                                      || Plasmoid.formFactor === PlasmaCore.Types.Application

    readonly property real lat: Math.max(-89.9, Math.min(89.9, Number(Plasmoid.configuration.latitude)))
    readonly property real lon: Number(Plasmoid.configuration.longitude)

    // everything is worked out once a minute (and when the place changes)
    property var sky: Astro.snapshot(Date.now(), lat, lon)
    function refresh() { sky = Astro.snapshot(Date.now(), lat, lon) }
    onLatChanged: refresh()
    onLonChanged: refresh()
    Timer {
        // first tick on the next whole minute, then every minute
        interval: 60000 - (Date.now() % 60000) + 200
        repeat: true; running: true
        onTriggered: { interval = 60000; root.refresh() }
    }

    preferredRepresentation: onDesktop ? fullRepresentation : compactRepresentation
    Plasmoid.backgroundHints: PlasmaCore.Types.DefaultBackground | PlasmaCore.Types.ConfigurableBackground
    toolTipMainText: i18n("Tiberius Astrometrics")
    toolTipSubText: {
        var up = []
        for (var i = 0; i < sky.bodies.length; i++)
            if (sky.bodies[i].status === "visible") up.push(sky.bodies[i].id.charAt(0).toUpperCase() + sky.bodies[i].id.slice(1))
        return up.length ? i18n("Visible now: %1", up.join(", ")) : i18n("Nothing bright above the horizon right now")
    }

    FontLoader { id: hudFont; source: "../fonts/Oxanium.ttf" }

    compactRepresentation: MouseArea {
        Kirigami.Icon { anchors.fill: parent; source: Plasmoid.icon }
        property bool wasExpanded: false
        onPressed: wasExpanded = root.expanded
        onClicked: root.expanded = !wasExpanded
    }

    fullRepresentation: Item {
        Layout.minimumWidth: Kirigami.Units.gridUnit * 14
        Layout.minimumHeight: Kirigami.Units.gridUnit * 10
        Layout.preferredWidth: Kirigami.Units.gridUnit * 36
        Layout.preferredHeight: Kirigami.Units.gridUnit * 17

        AstroView {
            anchors.fill: parent
            hud: root
            sky: root.sky
            fontName: hudFont.name
            place: Plasmoid.configuration.placeName
            unit: Plasmoid.configuration.distanceUnit
            showMap: Plasmoid.configuration.showMap
            animate: Plasmoid.configuration.animate
        }
    }
}
