import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PC
import org.kde.plasma.clock
import org.kde.plasma.workspace.calendar as PlasmaCalendar
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root

    // colours of the Tiberius theme
    readonly property color orange: "#f28c38"
    readonly property color teal: "#22d3c5"
    readonly property color tealLight: "#5ae8dc"
    readonly property color tealDim: "#1f4f57"
    readonly property color text: "#dce3e8"
    // "Digits" setting: orange (default) or teal; the other colour becomes the second one
    readonly property color primary: Plasmoid.configuration.accent === 1 ? tealLight : orange
    readonly property color secondary: Plasmoid.configuration.accent === 1 ? orange : teal

    readonly property bool vertical: Plasmoid.formFactor === PlasmaCore.Types.Vertical
    // on the desktop (or in a desktop-like container) the widget shows the big HUD clock itself
    readonly property bool onDesktop: Plasmoid.formFactor === PlasmaCore.Types.Planar
                                      || Plasmoid.formFactor === PlasmaCore.Types.MediaCenter
                                      || Plasmoid.formFactor === PlasmaCore.Types.Application

    readonly property bool localeTwelve: Qt.locale().timeFormat(Locale.ShortFormat).toLowerCase().indexOf("a") >= 0
    readonly property bool twelveHour: Plasmoid.configuration.timeFormat === 2
                                       || (Plasmoid.configuration.timeFormat === 0 && localeTwelve)
    readonly property string hhmm: Qt.formatTime(clock.dateTime, twelveHour ? "h:mm" : "hh:mm")
    readonly property string ampm: twelveHour ? Qt.formatTime(clock.dateTime, "AP") : ""
    readonly property string timeText: hhmm + (twelveHour ? " " + ampm : "")
    // vertical panel: hours above minutes, so the digits can be large in a narrow panel
    readonly property string stackedTime: Qt.formatTime(clock.dateTime, twelveHour ? "h" : "hh") + "\n" + Qt.formatTime(clock.dateTime, "mm")
    readonly property string dateText: Qt.formatDate(clock.dateTime, vertical ? "dd/MM" : Qt.locale().dateFormat(Locale.ShortFormat))

    preferredRepresentation: onDesktop ? fullRepresentation : compactRepresentation
    // the HUD clock draws its own frame inside the Tiberius widget background; users can still turn it off
    Plasmoid.backgroundHints: PlasmaCore.Types.DefaultBackground | PlasmaCore.Types.ConfigurableBackground
    toolTipMainText: Qt.formatDate(clock.dateTime, Qt.locale().dateFormat(Locale.LongFormat))
    toolTipSubText: timeText

    Clock {
        id: clock
        trackSeconds: root.onDesktop && (Plasmoid.configuration.showSeconds || Plasmoid.configuration.animateRing)
    }
    FontLoader { id: hudFont; source: "../fonts/Oxanium.ttf" }

    compactRepresentation: MouseArea {
        id: compact
        readonly property bool showDate: Plasmoid.configuration.panelShowDate
        Layout.minimumWidth: root.vertical ? 0 : Math.ceil(column.implicitWidth) + Kirigami.Units.smallSpacing * 4
        Layout.preferredWidth: Layout.minimumWidth
        Layout.minimumHeight: root.vertical ? Math.ceil(column.implicitHeight) : 0
        hoverEnabled: true
        Accessible.name: root.timeText + " " + root.dateText
        Accessible.role: Accessible.Button
        property bool wasExpanded: false
        onPressed: wasExpanded = root.expanded
        onClicked: root.expanded = !wasExpanded

        Column {
            id: column
            anchors.centerIn: parent
            // the digits keep the same width, so the panel doesn't shift every minute
            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: root.vertical ? root.stackedTime : root.timeText
                horizontalAlignment: Text.AlignHCenter
                lineHeight: root.vertical ? 0.9 : 1
                color: compact.containsMouse ? Qt.lighter(root.primary, 1.2) : root.primary
                font { family: hudFont.name; weight: Font.DemiBold; features: { "tnum": 1 }
                       pixelSize: root.vertical ? Math.round(Math.min(compact.width * 0.5, 22))
                                                : Math.round(Math.min(compact.height * (compact.showDate ? 0.5 : 0.62), compact.showDate ? 22 : 28)) }
                height: root.vertical ? implicitHeight : Math.ceil(font.pixelSize * 1.0)
                verticalAlignment: Text.AlignVCenter
            }
            Text {
                visible: compact.showDate
                anchors.horizontalCenter: parent.horizontalCenter
                text: root.dateText
                color: root.primary
                font { family: hudFont.name; weight: Font.DemiBold; features: { "tnum": 1 }
                       pixelSize: root.vertical ? Math.round(Math.min(compact.width * 0.27, 14)) : Math.round(Math.min(compact.height * 0.4, 17)) }
                height: visible ? (root.vertical ? implicitHeight + 4 : Math.ceil(font.pixelSize * 1.0)) : 0
                verticalAlignment: root.vertical ? Text.AlignBottom : Text.AlignVCenter
            }
        }
    }

    // calendar: the panel popup, and the "back side" of the desktop clock
    Component {
        id: calendarView
        ColumnLayout {
            spacing: Kirigami.Units.smallSpacing
            Text {
                Layout.leftMargin: Kirigami.Units.largeSpacing
                Layout.topMargin: Kirigami.Units.smallSpacing
                text: root.timeText
                color: root.primary
                font { family: hudFont.name; weight: Font.DemiBold; pixelSize: 40; features: { "tnum": 1 } }
            }
            PC.Label {
                Layout.leftMargin: Kirigami.Units.largeSpacing
                text: root.toolTipMainText
                color: root.tealLight
                font.family: hudFont.name
            }
            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 1
                color: root.teal
                opacity: 0.6
                Rectangle { width: 40; height: 3; color: root.orange }
            }
            PlasmaCalendar.MonthView {
                Layout.fillWidth: true
                Layout.fillHeight: true
                today: clock.dateTime
                eventPluginsManager: PlasmaCalendar.EventPluginsManager {}
                firstDayOfWeek: Qt.locale().firstDayOfWeek
            }
        }
    }

    fullRepresentation: Item {
        id: full
        property bool calendarShown: false
        Layout.minimumWidth: root.onDesktop ? Kirigami.Units.gridUnit * 7 : Kirigami.Units.gridUnit * 20
        Layout.minimumHeight: root.onDesktop ? Kirigami.Units.gridUnit * 7 : Kirigami.Units.gridUnit * 23
        Layout.preferredWidth: root.onDesktop ? Kirigami.Units.gridUnit * 26 : Kirigami.Units.gridUnit * 20
        Layout.preferredHeight: root.onDesktop ? Kirigami.Units.gridUnit * 12 : Kirigami.Units.gridUnit * 23

        DesktopClock {
            anchors.fill: parent
            visible: root.onDesktop && !full.calendarShown
            hud: root
            dateTime: clock.dateTime
            timeZoneCode: clock.timeZoneCode
            fontName: hudFont.name
        }
        Loader {
            anchors.fill: parent
            active: !root.onDesktop || full.calendarShown
            visible: active
            sourceComponent: calendarView
        }
        // desktop: click the clock to flip to the calendar and back (the calendar itself stays clickable)
        MouseArea {
            visible: root.onDesktop && !full.calendarShown
            anchors.fill: parent
            cursorShape: Qt.PointingHandCursor
            onClicked: full.calendarShown = true
        }
        Text {
            visible: root.onDesktop && full.calendarShown
            anchors { top: parent.top; right: parent.right; margins: Kirigami.Units.smallSpacing }
            text: "◂ " + i18n("CLOCK")
            color: back.containsMouse ? root.orange : root.teal
            font { family: hudFont.name; weight: Font.DemiBold; pixelSize: 13 }
            MouseArea { id: back; anchors.fill: parent; anchors.margins: -6; hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor; onClicked: full.calendarShown = false }
        }
    }
}
