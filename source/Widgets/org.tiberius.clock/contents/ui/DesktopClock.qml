// The big HUD clock for the desktop: a turning ring with seconds, minutes and hour segments,
// and (when the widget is wide) a readout panel. Everything is sized from the widget's own size.
import QtQuick
import QtQuick.Shapes
import org.kde.plasma.plasmoid
import org.kde.plasma.plasma5support as P5Support

Item {
    id: dc
    required property var hud            // the PlasmoidItem (colours, settings, time strings)
    required property date dateTime
    property string timeZoneCode: ""
    property string fontName: ""

    readonly property var cfg: Plasmoid.configuration
    readonly property bool showSeconds: cfg ? cfg.showSeconds : true
    readonly property bool animate: cfg ? cfg.animateRing : true
    readonly property bool wide: (cfg ? cfg.showReadouts : true) && width > height * 1.45 && height >= 150

    readonly property real ringSize: wide ? Math.min(height, width * 0.48) : Math.min(width, height)
    readonly property real r: ringSize / 2

    readonly property int sec: dateTime.getSeconds()
    readonly property int min: dateTime.getMinutes()
    readonly property int hour: dateTime.getHours()

    // ---------- small helpers ----------
    function pad(n, w) { var s = "" + n; while (s.length < w) s = "0" + s; return s }
    readonly property var yearStart: new Date(dateTime.getFullYear(), 0, 1)
    readonly property int daysInYear: (new Date(dateTime.getFullYear(), 11, 31) - yearStart) / 86400000 + 1
    readonly property int dayOfYear: Math.floor((new Date(dateTime.getFullYear(), dateTime.getMonth(), dateTime.getDate()) - yearStart) / 86400000) + 1
    readonly property real dayFraction: (hour * 3600 + min * 60 + sec) / 86400
    readonly property real yearFraction: (dayOfYear - 1 + dayFraction) / daysInYear
    readonly property int isoWeek: {
        var d = new Date(Date.UTC(dateTime.getFullYear(), dateTime.getMonth(), dateTime.getDate()))
        var day = d.getUTCDay() || 7
        d.setUTCDate(d.getUTCDate() + 4 - day)
        var y0 = new Date(Date.UTC(d.getUTCFullYear(), 0, 1))
        return Math.ceil(((d - y0) / 86400000 + 1) / 7)
    }

    // an arc around the ring centre (angles in degrees, 0 = 12 o'clock, clockwise)
    component Arc: Shape {
        id: arc
        property real radius: 10
        property real start: 0
        property real sweep: 90
        property color color: "white"
        property real thickness: 1
        anchors.fill: parent
        preferredRendererType: Shape.CurveRenderer
        ShapePath {
            strokeColor: arc.color
            strokeWidth: arc.thickness
            fillColor: "transparent"
            capStyle: ShapePath.FlatCap
            PathAngleArc {
                centerX: arc.width / 2; centerY: arc.height / 2
                radiusX: arc.radius; radiusY: arc.radius
                startAngle: arc.start - 90
                sweepAngle: arc.sweep
            }
        }
    }

    // a Tiberius plate: 45-degree cuts top-left and bottom-right
    component CutBox: Shape {
        id: box
        property real cut: 6
        property color stroke: hud.teal
        property real strokeOpacity: 0.7
        property color fill: "#0d1a20"
        preferredRendererType: Shape.CurveRenderer
        ShapePath {
            strokeColor: Qt.rgba(box.stroke.r, box.stroke.g, box.stroke.b, box.strokeOpacity)
            strokeWidth: 1
            fillColor: box.fill
            joinStyle: ShapePath.MiterJoin
            PathPolyline {
                path: [Qt.point(box.cut, 0.5), Qt.point(box.width - 0.5, 0.5), Qt.point(box.width - 0.5, box.height - box.cut),
                       Qt.point(box.width - box.cut, box.height - 0.5), Qt.point(0.5, box.height - 0.5), Qt.point(0.5, box.cut),
                       Qt.point(box.cut, 0.5)]
            }
        }
    }

    // a segmented bar like the ones on the Tiberius wallpaper
    component SegBar: Row {
        id: bar
        property real value: 0.5
        property int count: 20
        property real h: 8
        property color on: hud.teal
        spacing: Math.max(1, h * 0.25)
        Repeater {
            model: bar.count
            Rectangle {
                width: (bar.width - bar.spacing * (bar.count - 1)) / bar.count
                height: bar.h
                color: index < Math.round(bar.value * bar.count) ? bar.on : hud.tealDim
                opacity: index < Math.round(bar.value * bar.count) ? 0.95 : 0.55
                transform: Matrix4x4 { matrix: Qt.matrix4x4(1, -0.35, 0, bar.h * 0.35, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1) }
            }
        }
    }

    // ================= the ring =================
    Item {
        id: ring
        width: dc.ringSize; height: dc.ringSize
        x: dc.wide ? 0 : (dc.width - width) / 2
        y: (dc.height - height) / 2

        // outer hairline + 12 o'clock marker
        Arc { radius: dc.r * 0.985; start: 0; sweep: 360; color: Qt.rgba(0.13, 0.83, 0.77, 0.3); thickness: 1 }
        Arc { radius: dc.r * 0.985; start: -14; sweep: 28; color: hud.orange; thickness: Math.max(2, dc.r * 0.018) }

        // 60 ticks; every fifth is long, the current second is orange
        Repeater {
            model: 60
            Item {
                anchors.fill: parent
                rotation: index * 6
                readonly property bool major: index % 5 === 0
                readonly property bool now: dc.showSeconds && index === dc.sec
                Rectangle {
                    x: (parent.width - width) / 2
                    y: dc.r * 0.05
                    width: major ? Math.max(2, dc.r * 0.02) : Math.max(1, dc.r * 0.01)
                    height: major ? dc.r * 0.09 : dc.r * 0.045
                    color: now ? hud.orange : (major ? hud.tealLight : hud.teal)
                    opacity: now ? 1 : (major ? 0.9 : 0.4)
                }
            }
        }

        // seconds arc
        Arc { visible: dc.showSeconds; radius: dc.r * 0.82; start: 0; sweep: 360; color: hud.tealDim; thickness: Math.max(1.5, dc.r * 0.022) }
        Arc { visible: dc.showSeconds; radius: dc.r * 0.82; start: 0; sweep: dc.sec * 6; color: hud.orange; thickness: Math.max(1.5, dc.r * 0.022) }

        // turning ring: three teal segments with orange tips
        Item {
            anchors.fill: parent
            RotationAnimator on rotation {
                from: 0; to: 360; duration: 60000; loops: Animation.Infinite
                running: dc.animate && dc.visible
            }
            Repeater {
                model: 3
                Item {
                    anchors.fill: parent
                    rotation: index * 120
                    Arc { radius: dc.r * 0.745; start: 8; sweep: 62; color: Qt.rgba(0.13, 0.83, 0.77, 0.55); thickness: dc.r * 0.035 }
                    Arc { radius: dc.r * 0.745; start: 72; sweep: 5; color: hud.orange; thickness: dc.r * 0.035 }
                    Arc { radius: dc.r * 0.7; start: 8; sweep: 30; color: Qt.rgba(0.13, 0.83, 0.77, 0.35); thickness: 1 }
                }
            }
        }

        // dashed ring turning the other way
        Item {
            anchors.fill: parent
            RotationAnimator on rotation {
                from: 360; to: 0; duration: 120000; loops: Animation.Infinite
                running: dc.animate && dc.visible
            }
            Repeater {
                model: 48
                Item {
                    anchors.fill: parent
                    rotation: index * 7.5
                    Rectangle {
                        x: (parent.width - width) / 2; y: dc.r * 0.335
                        width: Math.max(1, dc.r * 0.012); height: dc.r * 0.025
                        color: hud.teal; opacity: index % 4 === 0 ? 0.8 : 0.3
                    }
                }
            }
        }

        // hour segments (12 or 24), lit up to the current hour
        Repeater {
            model: hud.twelveHour ? 12 : 24
            Arc {
                readonly property int n: hud.twelveHour ? 12 : 24
                readonly property int lit: hud.twelveHour ? (dc.hour % 12 === 0 ? 12 : dc.hour % 12) : dc.hour
                radius: dc.r * 0.6
                start: index * 360 / n + 1.2
                sweep: 360 / n - 2.4
                thickness: dc.r * 0.05
                color: index < lit ? hud.teal : hud.tealDim
                opacity: index < lit ? 0.85 : 0.5
            }
        }

        // minutes arc
        Arc { radius: dc.r * 0.535; start: 0; sweep: 360; color: hud.tealDim; thickness: Math.max(1.5, dc.r * 0.018) }
        Arc { radius: dc.r * 0.535; start: 0; sweep: Math.max(0.5, (dc.min + dc.sec / 60) * 6); color: hud.tealLight; thickness: Math.max(1.5, dc.r * 0.018) }

        // centre readout
        Column {
            anchors.centerIn: parent
            spacing: dc.r * 0.01
            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: Qt.locale().dayName(dc.dateTime.getDay(), Locale.LongFormat).toUpperCase()
                color: hud.secondary
                font { family: dc.fontName; weight: Font.DemiBold; pixelSize: Math.max(8, dc.r * 0.085); letterSpacing: dc.r * 0.012 }
            }
            Row {
                anchors.horizontalCenter: parent.horizontalCenter
                spacing: dc.r * 0.02
                Text {
                    text: hud.hhmm
                    color: hud.primary
                    font { family: dc.fontName; weight: Font.DemiBold; pixelSize: Math.max(12, dc.r * (hud.twelveHour ? 0.27 : 0.3)); features: { "tnum": 1 } }
                }
                Column {
                    anchors.bottom: parent.bottom
                    anchors.bottomMargin: dc.r * 0.045
                    Text {
                        visible: hud.twelveHour
                        text: hud.ampm
                        color: hud.secondary
                        font { family: dc.fontName; weight: Font.DemiBold; pixelSize: Math.max(7, dc.r * 0.08) }
                    }
                    Text {
                        visible: dc.showSeconds
                        text: dc.pad(dc.sec, 2)
                        color: hud.orange
                        font { family: dc.fontName; weight: Font.DemiBold; pixelSize: Math.max(7, dc.r * 0.1); features: { "tnum": 1 } }
                    }
                }
            }
            Rectangle {
                anchors.horizontalCenter: parent.horizontalCenter
                width: dc.r * 0.62; height: 1
                color: hud.teal; opacity: 0.6
                Rectangle { anchors.verticalCenter: parent.verticalCenter; width: parent.width * 0.22; height: Math.max(2, dc.r * 0.014); color: hud.orange }
            }
            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: Qt.formatDate(dc.dateTime, "dd MMM yyyy").toUpperCase()
                color: hud.text
                font { family: dc.fontName; pixelSize: Math.max(7, dc.r * 0.08); letterSpacing: dc.r * 0.008; features: { "tnum": 1 } }
            }
        }
    }

    // ================= mission time (system uptime) =================
    // /proc/uptime is read once (and again every 10 minutes); the clock's own seconds do the counting
    property double bootMs: 0
    P5Support.DataSource {
        id: uptimeSource
        engine: "executable"
        connectedSources: ["cat /proc/uptime"]
        onNewData: (source, data) => {
            var up = parseFloat(data["stdout"])
            if (!isNaN(up)) dc.bootMs = Date.now() - up * 1000
            disconnectSource(source)
        }
    }
    Timer {
        interval: 600000; repeat: true; running: dc.visible
        onTriggered: uptimeSource.connectSource("cat /proc/uptime")
    }
    readonly property string missionText: {
        if (bootMs <= 0) return "--"
        var t = Math.max(0, Math.floor((dateTime.getTime() - bootMs) / 1000))
        var d = Math.floor(t / 86400), h = Math.floor(t % 86400 / 3600), m = Math.floor(t % 3600 / 60), sc = t % 60
        return pad(d, 2) + "D " + pad(h, 2) + ":" + pad(m, 2) + (showSeconds ? ":" + pad(sc, 2) : "")
    }

    // ================= moon (real phase, from the mean synodic month) =================
    readonly property real moonAge: {
        var days = (dateTime.getTime() - Date.UTC(2000, 0, 6, 18, 14)) / 86400000   // a known new moon
        var a = days % 29.530588853
        return a < 0 ? a + 29.530588853 : a
    }
    readonly property real moonPhase: moonAge / 29.530588853                       // 0 new, 0.5 full
    readonly property real moonLit: (1 - Math.cos(2 * Math.PI * moonPhase)) / 2
    readonly property string moonName: {
        var p = moonPhase
        if (p < 0.0339 || p >= 0.9661) return i18n("NEW MOON")
        if (p < 0.2161) return i18n("WAXING CRESCENT")
        if (p < 0.2839) return i18n("FIRST QUARTER")
        if (p < 0.4661) return i18n("WAXING GIBBOUS")
        if (p < 0.5339) return i18n("FULL MOON")
        if (p < 0.7161) return i18n("WANING GIBBOUS")
        if (p < 0.7839) return i18n("LAST QUARTER")
        return i18n("WANING CRESCENT")
    }

    // label on the left, value on the right; the value shrinks instead of running into the label
    component Readout: Item {
        id: ro
        property string label
        property string value
        property color valueColor: hud.text
        property real labelSize: 10
        property real valueSize: 14
        property bool bold: true
        Text {
            id: lab
            anchors { left: parent.left; verticalCenter: parent.verticalCenter }
            text: ro.label
            color: hud.teal
            font { family: dc.fontName; pixelSize: ro.labelSize; letterSpacing: ro.labelSize * 0.1 }
        }
        Text {
            anchors { left: lab.right; leftMargin: ro.labelSize * 0.6; right: parent.right; verticalCenter: parent.verticalCenter }
            height: parent.height
            text: ro.value
            color: ro.valueColor
            horizontalAlignment: Text.AlignRight
            verticalAlignment: Text.AlignVCenter
            fontSizeMode: Text.HorizontalFit
            minimumPixelSize: 6
            font { family: dc.fontName; weight: ro.bold ? Font.DemiBold : Font.Normal; pixelSize: ro.valueSize; features: { "tnum": 1 } }
        }
    }

    // ================= readout panel (wide widgets) =================
    Item {
        id: panel
        visible: dc.wide
        readonly property real u: height / 100        // 1% of the height
        // text size follows the height, but never more than the width allows
        readonly property real t: Math.min(u, width / 62)
        anchors { left: ring.right; leftMargin: dc.r * 0.12; right: parent.right; rightMargin: dc.height * 0.05; top: parent.top; bottom: parent.bottom
                  topMargin: dc.height * 0.05; bottomMargin: dc.height * 0.05 }

        Column {
            anchors.fill: parent
            spacing: panel.u * 2.2

            // header
            Item {
                width: parent.width; height: panel.u * 8
                Rectangle { id: hdrMark; anchors.verticalCenter: parent.verticalCenter
                            width: panel.u * 3; height: panel.u * 5; color: hud.orange }
                Row {
                    id: dots
                    anchors { right: parent.right; verticalCenter: parent.verticalCenter }
                    spacing: panel.u
                    Repeater {
                        model: 4
                        Rectangle {
                            width: panel.u * 2; height: panel.u * 2
                            color: index === dc.sec % 4 ? hud.orange : hud.teal
                            opacity: index === dc.sec % 4 ? 1 : 0.35
                        }
                    }
                }
                Text {
                    anchors { left: hdrMark.right; leftMargin: panel.u * 2.5; right: dots.left; rightMargin: panel.u * 2; verticalCenter: parent.verticalCenter }
                    height: parent.height
                    text: i18n("TIBERIUS CHRONOMETER")
                    color: hud.tealLight
                    verticalAlignment: Text.AlignVCenter
                    fontSizeMode: Text.HorizontalFit
                    minimumPixelSize: 6
                    font { family: dc.fontName; weight: Font.DemiBold; pixelSize: panel.t * 6.5; letterSpacing: panel.t * 0.4 }
                }
            }
            Rectangle {
                width: parent.width; height: 1; color: hud.teal; opacity: 0.6
                Rectangle { anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter
                            width: parent.width * 0.18; height: Math.max(2, panel.u * 0.8); color: hud.orange }
            }

            // mission time = how long the computer has been running
            Readout {
                width: parent.width; height: panel.u * 12
                label: i18n("MISSION TIME")
                labelSize: panel.t * 5
                value: dc.missionText
                valueColor: hud.primary
                valueSize: panel.t * 9
            }

            // week / day plates
            Row {
                width: parent.width; height: panel.u * 12
                spacing: panel.u * 3
                Repeater {
                    model: [[i18n("WEEK"), dc.pad(dc.isoWeek, 2)], [i18n("DAY"), dc.pad(dc.dayOfYear, 3) + "/" + dc.daysInYear]]
                    CutBox {
                        width: (parent.width - parent.spacing) / 2; height: parent.height
                        cut: panel.u * 3.5
                        Readout {
                            anchors { fill: parent; leftMargin: panel.u * 3.5; rightMargin: panel.u * 3.5 }
                            label: modelData[0]
                            labelSize: panel.t * 4.5
                            value: modelData[1]
                            valueSize: panel.t * 6.5
                        }
                        Rectangle { anchors { right: parent.right; bottom: parent.bottom; rightMargin: panel.u * 3.5 + 2 }
                                    width: panel.u * 5; height: Math.max(2, panel.u * 0.8); color: hud.orange }
                    }
                }
            }

            // weekday strip, starting on the locale's first day of the week
            Row {
                width: parent.width; height: panel.u * 9
                spacing: panel.u * 1.2
                Repeater {
                    model: 7
                    Item {
                        readonly property int wd: (Qt.locale().firstDayOfWeek + index) % 7
                        readonly property bool today: wd === dc.dateTime.getDay()
                        width: (parent.width - parent.spacing * 6) / 7; height: parent.height
                        CutBox {
                            anchors.fill: parent
                            cut: panel.u * 2.2
                            stroke: today ? hud.orange : hud.teal
                            strokeOpacity: today ? 1 : 0.45
                            fill: today ? Qt.rgba(0.95, 0.55, 0.22, 0.18) : "#0d1a20"
                        }
                        Text {
                            anchors.fill: parent
                            horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
                            text: Qt.locale().dayName(wd, Locale.ShortFormat).toUpperCase().substring(0, 2)
                            color: today ? hud.orange : hud.tealLight
                            opacity: today ? 1 : 0.75
                            fontSizeMode: Text.HorizontalFit
                            minimumPixelSize: 5
                            font { family: dc.fontName; weight: Font.DemiBold; pixelSize: Math.min(panel.u * 4.5, width * 0.42) }
                        }
                    }
                }
            }

            // moon: the drawn moon, phase name, how much is lit, age in days
            Item {
                width: parent.width; height: panel.u * 13
                Canvas {
                    id: moon
                    width: parent.height; height: parent.height
                    property real phase: dc.moonPhase
                    onPhaseChanged: requestPaint()
                    onPaint: {
                        var c = getContext("2d"), r = width / 2 - 1.5, cx = width / 2, cy = height / 2
                        c.reset()
                        c.beginPath(); c.arc(cx, cy, r, 0, 2 * Math.PI); c.fillStyle = "#2a1e14"; c.fill()
                        // lit part: a half disc on the lit side plus an ellipse that adds or removes light
                        var waxing = phase < 0.5
                        var k = Math.cos(2 * Math.PI * phase)          // 1 new, -1 full
                        c.fillStyle = "#d9944f"
                        c.beginPath()
                        c.arc(cx, cy, r, -Math.PI / 2, Math.PI / 2, !waxing)   // right half when waxing
                        c.save(); c.translate(cx, cy); c.scale(Math.max(0.001, Math.abs(k)), 1)
                        // back along the terminator: bulges into the dark side before full, into the lit side after
                        c.arc(0, 0, r, Math.PI / 2, -Math.PI / 2, (k > 0) === waxing)
                        c.restore()
                        c.fill()
                        c.beginPath(); c.arc(cx, cy, r, 0, 2 * Math.PI); c.lineWidth = 1.2; c.strokeStyle = "#22d3c5"; c.stroke()
                    }
                }
                Column {
                    anchors { left: moon.right; leftMargin: panel.u * 3; right: parent.right; verticalCenter: parent.verticalCenter }
                    spacing: panel.u * 0.8
                    Readout {
                        width: parent.width; height: panel.u * 6
                        label: i18n("MOON")
                        labelSize: panel.t * 4.5
                        value: dc.moonName
                        valueColor: hud.tealLight
                        valueSize: panel.t * 5
                    }
                    Readout {
                        width: parent.width; height: panel.u * 5
                        label: i18n("LIT %1%", Math.round(dc.moonLit * 100))
                        labelSize: panel.t * 4
                        value: i18n("AGE %1 D", dc.moonAge.toFixed(1))
                        valueSize: panel.t * 4.2
                        bold: false
                    }
                }
            }

            // year and day cycles: 0% at midnight on 1 January / at midnight, 100% at the end of the year / day
            Repeater {
                model: [[i18n("YEAR CYCLE"), dc.yearFraction, hud.teal], [i18n("DAY CYCLE"), dc.dayFraction, hud.orange]]
                Item {
                    width: parent.width; height: panel.u * 10
                    Readout {
                        width: parent.width; height: panel.u * 5
                        label: modelData[0]
                        labelSize: panel.t * 4.2
                        value: (modelData[1] * 100).toFixed(1) + "%"
                        valueSize: panel.t * 4.2
                        bold: false
                    }
                    SegBar {
                        anchors.bottom: parent.bottom
                        width: parent.width
                        h: panel.u * 3.5
                        count: 24
                        value: modelData[1]
                        on: modelData[2]
                    }
                }
            }
        }
    }
}
