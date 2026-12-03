// Cut-corner HUD button: optional icon, a small grey caption and a main label. Lights up on hover and focus.
import QtQuick

FocusScope {
    id: b
    property alias text: label.text
    property string caption: ""
    property url icon: ""
    property string fontFamily: "Oxanium"
    property real s: 1                              // scale
    property bool accent: false                     // orange main button
    signal clicked()

    implicitWidth: row.implicitWidth + 34 * s
    implicitHeight: 44 * s
    activeFocusOnTab: true
    readonly property bool lit: mouse.containsMouse || activeFocus

    HudFrame {
        anchors.fill: parent
        cut: 10 * b.s
        line: 1.4 * b.s
        ticks: false
        stroke: b.accent ? "#f28c38" : (b.lit ? "#3fe0d0" : Qt.rgba(0.133, 0.827, 0.773, 0.55))
        fill: b.accent ? Qt.rgba(0.949, 0.549, 0.22, b.lit ? 0.30 : 0.16)
                       : Qt.rgba(0.133, 0.827, 0.773, b.lit ? 0.18 : 0.06)
        Behavior on fill { ColorAnimation { duration: 120 } }
    }
    Row {
        id: row
        anchors.centerIn: parent
        spacing: 10 * b.s
        Image {
            visible: b.icon != ""
            source: b.icon
            width: 32 * b.s; height: width
            sourceSize: Qt.size(64, 64)
            anchors.verticalCenter: parent.verticalCenter
            opacity: b.lit ? 1 : 0.85
        }
        Column {
            anchors.verticalCenter: parent.verticalCenter
            Text {
                visible: b.caption != ""
                text: b.caption
                font.family: b.fontFamily; font.pixelSize: 10 * b.s; font.letterSpacing: 1.5 * b.s
                color: "#8a949c"
            }
            Text {
                id: label
                font.family: b.fontFamily; font.pixelSize: 15 * b.s; font.letterSpacing: 1.2 * b.s
                font.weight: Font.DemiBold
                color: b.accent ? "#ffd2a8" : (b.lit ? "#ffffff" : "#dce3e8")
            }
        }
    }
    MouseArea { id: mouse; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: b.clicked() }
    Keys.onReturnPressed: b.clicked()
    Keys.onEnterPressed: b.clicked()
    Keys.onSpacePressed: b.clicked()
}
