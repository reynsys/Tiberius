// Tiberius HUD frame: cut top-left and bottom-right corners, orange accent on the bottom-right cut,
// bright teal on the top-left cut, an orange tick top-right and dash ticks bottom-left (same as the icons).
import QtQuick
import QtQuick.Shapes

Item {
    id: f
    property real cut: 16
    property real line: 1.6
    property color stroke: "#22d3c5"
    property color fill: Qt.rgba(stroke.r, stroke.g, stroke.b, 0.06)
    property color accent: "#f28c38"
    property color bright: "#3fe0d0"
    property bool ticks: true

    Shape {
        anchors.fill: parent
        layer.enabled: true; layer.samples: 4          // smooth lines on any Qt 6
        ShapePath {                                   // body
            strokeColor: f.stroke; strokeWidth: f.line; fillColor: f.fill; joinStyle: ShapePath.MiterJoin
            startX: f.cut; startY: 0
            PathLine { x: f.width; y: 0 }
            PathLine { x: f.width; y: f.height - f.cut }
            PathLine { x: f.width - f.cut; y: f.height }
            PathLine { x: 0; y: f.height }
            PathLine { x: 0; y: f.cut }
            PathLine { x: f.cut; y: 0 }
        }
        ShapePath {                                   // orange bottom-right cut
            strokeColor: f.accent; strokeWidth: f.line * 2; fillColor: "transparent"; capStyle: ShapePath.FlatCap
            startX: f.width; startY: f.height - f.cut
            PathLine { x: f.width - f.cut; y: f.height }
        }
        ShapePath {                                   // bright top-left cut
            strokeColor: f.bright; strokeWidth: f.line * 2; fillColor: "transparent"; capStyle: ShapePath.FlatCap
            startX: 0; startY: f.cut
            PathLine { x: f.cut; y: 0 }
        }
        ShapePath {                                   // orange tick top-right
            strokeColor: f.ticks ? f.accent : "transparent"; strokeWidth: f.line; fillColor: "transparent"
            startX: f.width - Math.min(70, f.width * 0.3); startY: 5
            PathLine { x: f.width - 6; y: 5 }
        }
        ShapePath {                                   // dash ticks bottom-left
            strokeColor: f.ticks ? Qt.rgba(f.stroke.r, f.stroke.g, f.stroke.b, 0.7) : "transparent"; strokeWidth: f.line; fillColor: "transparent"
            startX: 6; startY: f.height - 5
            PathLine { x: 12; y: f.height - 5 }
            PathMove { x: 16; y: f.height - 5 }
            PathLine { x: 22; y: f.height - 5 }
            PathMove { x: 26; y: f.height - 5 }
            PathLine { x: 32; y: f.height - 5 }
        }
    }
}
