// Cut-corner HUD button: optional icon, a small grey caption and a main label. Lights up on hover and focus.
import QtQuick
import QtQuick.Effects

FocusScope {
    id: b
    property alias text: label.text
    property string caption: ""
    property url icon: ""
    property string fontFamily: "Oxanium"
    property real s: 1                              // scale
    property bool accent: false                     // orange main button
    // main, bright, accent, accent text: set by Main.qml from the chosen colour set
    property var colors: ["#22d3c5", "#3fe0d0", "#f28c38", "#ffd2a8"]
    property color tint: "transparent"              // own colours: recolour the icon
    function a(c, alpha) { return Qt.rgba(c.r, c.g, c.b, alpha) }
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
        stroke: b.accent ? b.colors[2] : (b.lit ? b.colors[1] : b.a(Qt.color(b.colors[0]), 0.55))
        fill: b.accent ? b.a(Qt.color(b.colors[2]), b.lit ? 0.30 : 0.16)
                       : b.a(Qt.color(b.colors[0]), b.lit ? 0.18 : 0.06)
        accent: b.colors[2]; bright: b.colors[1]
        Behavior on fill { ColorAnimation { duration: 120 } }
    }
    Row {
        id: row
        anchors.centerIn: parent
        spacing: 10 * b.s
        Item {
            visible: b.icon != ""
            width: 32 * b.s; height: width
            anchors.verticalCenter: parent.verticalCenter
            Image {
                id: pic
                anchors.fill: parent
                source: b.icon
                sourceSize: Qt.size(64, 64)
                opacity: b.lit ? 1 : 0.85
                visible: b.tint.a === 0
            }
            MultiEffect {
                anchors.fill: pic; source: pic
                visible: b.tint.a > 0
                opacity: pic.opacity
                colorization: 1.0; colorizationColor: b.tint
            }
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
                color: b.accent ? b.colors[3] : (b.lit ? "#ffffff" : "#dce3e8")
            }
        }
    }
    MouseArea { id: mouse; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: b.clicked() }
    Keys.onReturnPressed: b.clicked()
    Keys.onEnterPressed: b.clicked()
    Keys.onSpacePressed: b.clicked()
}
