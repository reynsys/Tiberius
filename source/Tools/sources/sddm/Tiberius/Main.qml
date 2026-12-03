// TIBERIUS - SDDM login theme. Sci-fi HUD in teal and orange, matching the Tiberius Plasma theme.
// Author: Rey Osman. Licence: GPL-3.0-or-later. Font: Oxanium (SIL OFL 1.1).
// Icons: Tiberius HUD icons (glyphs from Material Symbols Sharp by Google, Apache-2.0, modified).
import QtQuick
import QtQuick.Shapes
import "components"

Rectangle {
    id: root
    width: 1920; height: 1080
    color: "#0c0e11"

    readonly property real s: Math.max(0.6, Math.min(width / 1920, height / 1080))
    readonly property color teal: "#22d3c5"
    readonly property color tealBright: "#3fe0d0"
    readonly property color orange: "#f28c38"
    readonly property color red: "#e85646"
    readonly property color text: "#dce3e8"
    readonly property color grey: "#8a949c"

    FontLoader { id: oxanium; source: "fonts/Oxanium.ttf" }
    readonly property string ff: oxanium.status == FontLoader.Ready ? oxanium.font.family : "sans-serif"

    // ---------- users, sessions, keyboard ----------
    Repeater { id: users; model: userModel
        delegate: Item { property string login: model.name; property string real: model.realName } }
    property int userIndex: userModel.lastIndex >= 0 ? userModel.lastIndex : 0
    readonly property var user: users.count > 0 ? users.itemAt(Math.min(userIndex, users.count - 1)) : null
    readonly property string userLogin: user ? user.login : (userModel.lastUser || "")
    readonly property string userShown: user && user.real ? user.real : userLogin

    Repeater { id: sessions; model: sessionModel
        delegate: Item { property string label: model.name } }
    property int sessionIndex: sessionModel.lastIndex >= 0 ? sessionModel.lastIndex : 0
    readonly property string sessionName: sessions.count > 0 && sessions.itemAt(sessionIndex) ? sessions.itemAt(sessionIndex).label : "Plasma"

    readonly property bool hasKeyboard: typeof keyboard !== "undefined" && keyboard && keyboard.layouts && keyboard.layouts.length > 0
    readonly property string layoutName: hasKeyboard && keyboard.layouts[keyboard.currentLayout]
                                         ? String(keyboard.layouts[keyboard.currentLayout].shortName).toUpperCase() : ""
    readonly property bool capsLock: typeof keyboard !== "undefined" && keyboard ? keyboard.capsLock : false

    // idle | busy | failed
    property string loginState: "idle"
    function login() {
        if (root.loginState === "busy") return
        root.loginState = "busy"
        sddm.login(root.userLogin, password.text, root.sessionIndex)
    }
    Connections {
        target: sddm
        function onLoginFailed() { root.loginState = "failed"; password.text = ""; shake.restart(); password.forceActiveFocus() }
        function onLoginSucceeded() { root.loginState = "busy" }
    }

    // ---------- background: the Tiberius HUD, dimmed and blurred so the panel reads ----------
    Image {
        anchors.fill: parent
        source: config.background || "background.jpg"
        fillMode: Image.PreserveAspectCrop
        asynchronous: false
    }
    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0.0; color: Qt.rgba(0.047, 0.055, 0.067, 0.70) }
            GradientStop { position: 0.5; color: Qt.rgba(0.047, 0.055, 0.067, 0.45) }
            GradientStop { position: 1.0; color: Qt.rgba(0.047, 0.055, 0.067, 0.80) }
        }
    }
    // scan line drifting down the screen
    Rectangle {
        id: scan
        width: parent.width; height: 2 * root.s
        color: Qt.rgba(0.247, 0.878, 0.816, 0.10)
        NumberAnimation on y { from: -10; to: root.height; duration: 9000; loops: Animation.Infinite }
    }

    // ---------- top-left: terminal header ----------
    Item {
        x: 48 * root.s; y: 40 * root.s
        width: 420 * root.s; height: 86 * root.s
        HudFrame { anchors.fill: parent; cut: 14 * root.s; line: 1.4 * root.s }
        Column {
            x: 26 * root.s; anchors.verticalCenter: parent.verticalCenter
            spacing: 6 * root.s
            Row {
                spacing: 10 * root.s
                Rectangle { width: 9 * root.s; height: width; color: root.orange; anchors.verticalCenter: parent.verticalCenter
                    SequentialAnimation on opacity { loops: Animation.Infinite
                        NumberAnimation { to: 0.2; duration: 700 } NumberAnimation { to: 1; duration: 700 } } }
                Text { text: "TIBERIUS // ACCESS TERMINAL"; color: root.text; font.family: root.ff
                       font.pixelSize: 18 * root.s; font.letterSpacing: 2 * root.s; font.weight: Font.DemiBold }
            }
            Text { text: "NODE  " + String(sddm.hostName || "localhost").toUpperCase() + "   ·   LINK ACTIVE"
                   color: root.teal; font.family: root.ff; font.pixelSize: 13 * root.s; font.letterSpacing: 1.5 * root.s }
        }
    }

    // ---------- top-right: clock ----------
    Column {
        anchors.right: parent.right; anchors.rightMargin: 56 * root.s
        y: 30 * root.s
        spacing: 0
        Text {
            id: clock
            anchors.right: parent.right
            color: root.orange; font.family: root.ff; font.pixelSize: 76 * root.s; font.weight: Font.DemiBold
            text: Qt.formatTime(new Date(), "hh:mm")
        }
        Text {
            id: date
            anchors.right: parent.right
            color: root.teal; font.family: root.ff; font.pixelSize: 17 * root.s; font.letterSpacing: 3 * root.s
            text: Qt.formatDate(new Date(), "ddd dd MMM yyyy").toUpperCase()
        }
        Row {                                   // segment bar under the date
            anchors.right: parent.right
            topPadding: 10 * root.s
            spacing: 4 * root.s
            Repeater { model: 14
                Rectangle { width: 10 * root.s; height: 4 * root.s
                            color: index < 4 ? root.orange : Qt.rgba(0.133, 0.827, 0.773, index < 10 ? 0.8 : 0.25) } }
        }
        Timer { interval: 1000; running: true; repeat: true
            onTriggered: { clock.text = Qt.formatTime(new Date(), "hh:mm"); date.text = Qt.formatDate(new Date(), "ddd dd MMM yyyy").toUpperCase() } }
    }

    // ---------- centre: login panel ----------
    Item {
        id: panel
        width: 540 * root.s; height: 560 * root.s
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.verticalCenter: parent.verticalCenter
        anchors.verticalCenterOffset: 10 * root.s

        SequentialAnimation {
            id: shake
            NumberAnimation { target: panel; property: "anchors.horizontalCenterOffset"; to: -14 * root.s; duration: 50 }
            NumberAnimation { target: panel; property: "anchors.horizontalCenterOffset"; to: 12 * root.s; duration: 60 }
            NumberAnimation { target: panel; property: "anchors.horizontalCenterOffset"; to: -8 * root.s; duration: 60 }
            NumberAnimation { target: panel; property: "anchors.horizontalCenterOffset"; to: 0; duration: 60 }
        }

        // side rulers
        Column {
            anchors.right: parent.left; anchors.rightMargin: 22 * root.s
            anchors.verticalCenter: parent.verticalCenter
            spacing: 7 * root.s
            Repeater { model: 24
                Rectangle { anchors.right: parent.right; height: 2 * root.s
                            width: (index % 6 == 0 ? 26 : 12) * root.s
                            color: index == 11 ? root.orange : Qt.rgba(0.133, 0.827, 0.773, index % 6 == 0 ? 0.8 : 0.35) } }
        }
        Column {
            anchors.left: parent.right; anchors.leftMargin: 22 * root.s
            anchors.verticalCenter: parent.verticalCenter
            spacing: 18 * root.s
            Repeater {
                model: [["SEC-LEVEL", "04"], ["CHANNEL", "7F"], ["SIGNAL", "98%"], ["UPLINK", "OK"]]
                Column {
                    spacing: 2 * root.s
                    Text { text: modelData[0]; color: root.grey; font.family: root.ff; font.pixelSize: 11 * root.s; font.letterSpacing: 1.5 * root.s }
                    Text { text: modelData[1]; color: index == 2 ? root.orange : root.text; font.family: root.ff; font.pixelSize: 16 * root.s }
                }
            }
        }

        HudFrame {
            anchors.fill: parent; cut: 26 * root.s; line: 1.6 * root.s
            fill: Qt.rgba(0.047, 0.055, 0.067, 0.82)
        }
        HudFrame {                               // inner thin frame
            anchors.fill: parent; anchors.margins: 9 * root.s; cut: 20 * root.s; line: 1 * root.s
            stroke: Qt.rgba(0.133, 0.827, 0.773, 0.25); fill: "transparent"; ticks: false
            accent: Qt.rgba(0.949, 0.549, 0.22, 0.5); bright: Qt.rgba(0.247, 0.878, 0.816, 0.4)
        }

        // header strip
        Item {
            id: header
            x: 34 * root.s; y: 26 * root.s
            width: parent.width - 68 * root.s; height: 30 * root.s
            Text { text: "IDENTIFY // TBR-AUTH"; color: root.tealBright; font.family: root.ff
                   font.pixelSize: 14 * root.s; font.letterSpacing: 2.5 * root.s; anchors.verticalCenter: parent.verticalCenter }
            Row {
                anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter
                spacing: 3 * root.s
                Repeater { model: 10
                    Rectangle { width: 7 * root.s; height: 12 * root.s; transform: Matrix4x4 { matrix: Qt.matrix4x4(1, -0.35, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1) }
                                color: index < 3 ? root.orange : Qt.rgba(0.133, 0.827, 0.773, index < 7 ? 0.85 : 0.25) } }
            }
            Rectangle { anchors.top: parent.bottom; width: parent.width; height: 1 * root.s; color: Qt.rgba(0.133, 0.827, 0.773, 0.35) }
        }

        // identity ring
        Item {
            id: ring
            width: 150 * root.s; height: width
            anchors.horizontalCenter: parent.horizontalCenter
            y: 78 * root.s
            Shape {                                  // outer rotating segments
                anchors.fill: parent
                layer.enabled: true; layer.samples: 4
                RotationAnimation on rotation { from: 0; to: 360; duration: 30000; loops: Animation.Infinite }
                ShapePath { strokeColor: root.teal; strokeWidth: 5 * root.s; fillColor: "transparent"; capStyle: ShapePath.FlatCap
                    PathAngleArc { centerX: ring.width / 2; centerY: ring.height / 2; radiusX: ring.width / 2 - 4 * root.s; radiusY: radiusX; startAngle: -80; sweepAngle: 110 } }
                ShapePath { strokeColor: root.orange; strokeWidth: 5 * root.s; fillColor: "transparent"; capStyle: ShapePath.FlatCap
                    PathAngleArc { centerX: ring.width / 2; centerY: ring.height / 2; radiusX: ring.width / 2 - 4 * root.s; radiusY: radiusX; startAngle: 50; sweepAngle: 24 } }
                ShapePath { strokeColor: Qt.rgba(0.133, 0.827, 0.773, 0.55); strokeWidth: 5 * root.s; fillColor: "transparent"; capStyle: ShapePath.FlatCap
                    PathAngleArc { centerX: ring.width / 2; centerY: ring.height / 2; radiusX: ring.width / 2 - 4 * root.s; radiusY: radiusX; startAngle: 100; sweepAngle: 150 } }
            }
            Shape {                                  // inner dashed ring, counter-rotating
                anchors.fill: parent; anchors.margins: 18 * root.s
                layer.enabled: true; layer.samples: 4
                RotationAnimation on rotation { from: 360; to: 0; duration: 45000; loops: Animation.Infinite }
                ShapePath { strokeColor: Qt.rgba(0.247, 0.878, 0.816, 0.7); strokeWidth: 1.5 * root.s; fillColor: Qt.rgba(0.133, 0.827, 0.773, 0.05)
                    strokeStyle: ShapePath.DashLine; dashPattern: [2, 3]
                    PathAngleArc { centerX: (ring.width - 36 * root.s) / 2; centerY: centerX; radiusX: centerX - 1; radiusY: radiusX; startAngle: 0; sweepAngle: 360 } }
            }
            Text {
                anchors.centerIn: parent
                text: root.userShown.length ? root.userShown.charAt(0).toUpperCase() : "?"
                color: root.tealBright; font.family: root.ff; font.pixelSize: 54 * root.s; font.weight: Font.DemiBold
            }
        }

        // user name with previous / next
        Item {
            id: who
            anchors.horizontalCenter: parent.horizontalCenter
            y: 244 * root.s
            width: parent.width - 80 * root.s; height: 56 * root.s
            HudButton { visible: users.count > 1; s: root.s; fontFamily: root.ff; text: "‹"; width: 40 * root.s
                        anchors.left: parent.left; anchors.verticalCenter: parent.verticalCenter
                        onClicked: { root.userIndex = (root.userIndex + users.count - 1) % users.count; password.forceActiveFocus() } }
            HudButton { visible: users.count > 1; s: root.s; fontFamily: root.ff; text: "›"; width: 40 * root.s
                        anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter
                        onClicked: { root.userIndex = (root.userIndex + 1) % users.count; password.forceActiveFocus() } }
            Column {
                anchors.centerIn: parent
                Text { anchors.horizontalCenter: parent.horizontalCenter; text: root.userShown.toUpperCase()
                       color: "#ffffff"; font.family: root.ff; font.pixelSize: 24 * root.s; font.letterSpacing: 3 * root.s; font.weight: Font.DemiBold }
                Text { anchors.horizontalCenter: parent.horizontalCenter; text: "OPERATOR  ·  " + root.userLogin
                       color: root.grey; font.family: root.ff; font.pixelSize: 12 * root.s; font.letterSpacing: 1.5 * root.s }
            }
        }

        // password
        Text { x: 50 * root.s; y: 318 * root.s; text: "ACCESS CODE"; color: root.grey; font.family: root.ff
               font.pixelSize: 11 * root.s; font.letterSpacing: 2 * root.s }
        Item {
            id: field
            x: 44 * root.s; y: 338 * root.s
            width: parent.width - 88 * root.s; height: 52 * root.s
            HudFrame {
                anchors.fill: parent; cut: 12 * root.s; line: 1.5 * root.s; ticks: false
                stroke: root.loginState === "failed" ? root.red : (password.activeFocus ? root.tealBright : Qt.rgba(0.133, 0.827, 0.773, 0.6))
                fill: Qt.rgba(0.133, 0.827, 0.773, password.activeFocus ? 0.09 : 0.04)
            }
            TextInput {
                id: password
                anchors.fill: parent; anchors.leftMargin: 20 * root.s; anchors.rightMargin: 20 * root.s
                verticalAlignment: TextInput.AlignVCenter
                echoMode: TextInput.Password; passwordCharacter: "•"
                color: "#ffffff"; selectionColor: root.teal; selectedTextColor: "#0c0e11"
                font.family: root.ff; font.pixelSize: 22 * root.s; font.letterSpacing: 4 * root.s
                cursorDelegate: Rectangle { width: 10 * root.s; color: root.orange
                    SequentialAnimation on opacity { loops: Animation.Infinite; running: password.activeFocus
                        NumberAnimation { to: 0; duration: 500 } NumberAnimation { to: 1; duration: 500 } } }
                focus: true
                onTextChanged: if (root.loginState === "failed" && text.length) root.loginState = "idle"
                Keys.onReturnPressed: root.login()
                Keys.onEnterPressed: root.login()
                Keys.onEscapePressed: text = ""
                Text {
                    visible: !password.text.length
                    anchors.verticalCenter: parent.verticalCenter
                    x: 18 * root.s                       // clear of the block cursor
                    text: "ENTER ACCESS CODE"; color: Qt.rgba(0.541, 0.58, 0.612, 0.6)
                    font.family: root.ff; font.pixelSize: 14 * root.s; font.letterSpacing: 2 * root.s
                }
            }
        }

        HudButton {
            id: engage
            s: root.s; fontFamily: root.ff; accent: true
            anchors.horizontalCenter: parent.horizontalCenter
            y: 412 * root.s
            width: 220 * root.s; height: 50 * root.s
            caption: "LOGIN"; text: root.loginState === "busy" ? "VERIFYING…" : "ENGAGE  ›"
            onClicked: root.login()
        }

        // status line
        Row {
            anchors.horizontalCenter: parent.horizontalCenter
            y: 488 * root.s
            spacing: 10 * root.s
            Rectangle {
                width: 8 * root.s; height: width; anchors.verticalCenter: parent.verticalCenter
                color: status.color
                SequentialAnimation on opacity { loops: Animation.Infinite
                    NumberAnimation { to: 0.25; duration: 600 } NumberAnimation { to: 1; duration: 600 } }
            }
            Text {
                id: status
                font.family: root.ff; font.pixelSize: 13 * root.s; font.letterSpacing: 2.5 * root.s
                text: root.loginState === "failed" ? "ACCESS DENIED  ·  TRY AGAIN"
                    : root.loginState === "busy" ? "VERIFYING IDENTITY"
                    : root.capsLock ? "CAPS LOCK ACTIVE" : "AWAITING AUTHORISATION"
                color: root.loginState === "failed" ? root.red : (root.capsLock && root.loginState === "idle" ? root.orange : root.teal)
            }
        }
    }

    // ---------- bottom bar ----------
    Rectangle {
        anchors.bottom: parent.bottom; anchors.bottomMargin: 104 * root.s
        x: 48 * root.s; width: parent.width - 96 * root.s; height: 1 * root.s
        color: Qt.rgba(0.133, 0.827, 0.773, 0.30)
        Rectangle { anchors.horizontalCenter: parent.horizontalCenter; width: 120 * root.s; height: 3 * root.s; y: -1 * root.s; color: root.orange }
    }
    Row {
        anchors.left: parent.left; anchors.leftMargin: 48 * root.s
        anchors.bottom: parent.bottom; anchors.bottomMargin: 36 * root.s
        spacing: 14 * root.s
        HudButton {
            s: root.s; fontFamily: root.ff; caption: "SESSION"; text: root.sessionName.toUpperCase()
            height: 54 * root.s
            onClicked: if (sessions.count > 0) root.sessionIndex = (root.sessionIndex + 1) % sessions.count
        }
        HudButton {
            visible: root.layoutName !== ""
            s: root.s; fontFamily: root.ff; caption: "LAYOUT"; text: root.layoutName
            height: 54 * root.s
            onClicked: keyboard.currentLayout = (keyboard.currentLayout + 1) % keyboard.layouts.length
        }
    }
    Row {
        anchors.right: parent.right; anchors.rightMargin: 48 * root.s
        anchors.bottom: parent.bottom; anchors.bottomMargin: 36 * root.s
        spacing: 14 * root.s
        HudButton { visible: sddm.canSuspend; s: root.s; fontFamily: root.ff; height: 54 * root.s
                    icon: Qt.resolvedUrl("icons/system-suspend.svg"); caption: "POWER"; text: "SLEEP"; onClicked: sddm.suspend() }
        HudButton { visible: sddm.canReboot; s: root.s; fontFamily: root.ff; height: 54 * root.s
                    icon: Qt.resolvedUrl("icons/system-reboot.svg"); caption: "POWER"; text: "RESTART"; onClicked: sddm.reboot() }
        HudButton { visible: sddm.canPowerOff; s: root.s; fontFamily: root.ff; height: 54 * root.s
                    icon: Qt.resolvedUrl("icons/system-shutdown.svg"); caption: "POWER"; text: "SHUT DOWN"; onClicked: sddm.powerOff() }
    }

    Component.onCompleted: password.forceActiveFocus()
}
