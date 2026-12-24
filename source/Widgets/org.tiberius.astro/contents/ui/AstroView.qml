// The desktop view: a map of the solar system (real directions of the planets around the Sun)
// and a table with distance, light time, height in the sky, what you can see now and the next rise or set.
// Wide widget: map left, table right. Tall widget: map on top. Small or map turned off: table only.
import QtQuick
import QtQuick.Shapes

Item {
    id: av
    required property var hud
    required property var sky
    property string fontName: ""
    property string place: ""
    property int unit: 0              // 0 AU, 1 million km, 2 million miles
    property bool showMap: true
    property bool animate: true
    property string highlight: ""     // body under the mouse in the table

    readonly property bool twelve: Qt.locale().timeFormat(Locale.ShortFormat).toLowerCase().indexOf("a") >= 0
    // header, footer and spacing follow the height of a wide widget, so a tall one does not get giant bars
    readonly property real base: Math.min(height, width / 1.6)
    readonly property real gap: Math.max(4, base * 0.025)
    readonly property real pad: Math.max(6, base * 0.04)
    readonly property bool wide: showMap && width >= height * 1.35 && height >= 160
    readonly property bool tall: showMap && !wide && height >= width * 0.85 && width >= 240

    readonly property var names: ({
        sun: i18n("SUN"), moon: i18n("MOON"), mercury: i18n("MERCURY"), venus: i18n("VENUS"), earth: i18n("EARTH"),
        mars: i18n("MARS"), jupiter: i18n("JUPITER"), saturn: i18n("SATURN"), uranus: i18n("URANUS"), neptune: i18n("NEPTUNE")
    })

    // ---------- text helpers ----------
    function pad2(n) { return (n < 10 ? "0" : "") + n }
    function fmtTime(ms) { return (ms === null || ms === undefined) ? "--:--" : Qt.formatTime(new Date(ms), twelve ? "h:mm AP" : "hh:mm") }
    function dayDiff(ms) {
        var a = new Date(sky.ms), b = new Date(ms)
        return Math.round((new Date(b.getFullYear(), b.getMonth(), b.getDate()) - new Date(a.getFullYear(), a.getMonth(), a.getDate())) / 86400000)
    }
    function group(n) { return Number(n).toLocaleString(Qt.locale(), 'f', 0) }
    function distText(b) {
        if (b.id === "moon") return unit === 2 ? group(b.km * 0.621371) + " mi" : group(b.km) + " km"
        if (unit === 1) { var mk = b.km / 1e6; return (mk < 100 ? mk.toFixed(1) : group(mk)) + " M km" }
        if (unit === 2) { var mm = b.km * 0.621371 / 1e6; return (mm < 100 ? mm.toFixed(1) : group(mm)) + " M mi" }
        return b.dist.toFixed(b.dist < 10 ? 3 : 2) + " AU"
    }
    function lightText(b) {
        var s = b.dist * 499.004784
        if (s < 60) return s.toFixed(2) + " s"
        if (s < 3600) return Math.floor(s / 60) + "m " + pad2(Math.round(s % 60) % 60) + "s"
        return Math.floor(s / 3600) + "h " + pad2(Math.round(s % 3600 / 60) % 60) + "m"
    }
    function altText(a) { var r = Math.round(a); return (r > 0 ? "+" : (r < 0 ? "−" : "")) + Math.abs(r) + "°" }
    function statusText(s) {
        return ({ day: i18n("DAY"), twilight: i18n("TWILIGHT"), night: i18n("NIGHT"), below: i18n("BELOW"),
                  visible: i18n("VISIBLE"), scope: i18n("TELESCOPE"), daylight: i18n("DAYLIGHT") })[s] || s
    }
    function statusColor(s) {
        if (s === "visible" || s === "day") return hud.orange
        if (s === "scope" || s === "daylight" || s === "twilight") return hud.tealLight
        return Qt.rgba(0.55, 0.62, 0.66, 1)
    }
    function nextText(b) {
        if (!b.next) return b.up ? i18n("UP ALL DAY") : i18n("DOWN ALL DAY")
        var d = dayDiff(b.next.ms)
        return (b.next.rise ? i18n("RISE") : i18n("SET")) + " " + fmtTime(b.next.ms) + (d > 0 ? " +" + d : "")
    }
    function hoursText(ms) { var m = Math.round(ms / 60000); return Math.floor(m / 60) + "h " + pad2(m % 60) + "m" }
    function dateText(ms) {
        if (ms === null) return "--"
        var d = dayDiff(ms)
        if (d === 0) return i18n("TODAY") + " " + fmtTime(ms)
        if (d === 1) return i18n("TOMORROW")
        return Qt.formatDate(new Date(ms), "dd MMM").toUpperCase()
    }
    readonly property string lstText: { var h = sky.lst / 15; return pad2(Math.floor(h)) + ":" + pad2(Math.floor(h % 1 * 60)) }
    readonly property string coordText: Math.abs(sky.lat).toFixed(2) + "°" + (sky.lat >= 0 ? "N" : "S") + "  "
                                        + Math.abs(sky.lon).toFixed(2) + "°" + (sky.lon >= 0 ? "E" : "W")

    // ---------- pieces ----------
    component CutBox: Shape {
        id: box
        property real cut: 6
        property color stroke: hud.teal
        property real strokeOpacity: 0.6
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
    component Cell: Text {
        property real frac: 0.1
        width: table.width * frac - table.cellGap
        height: table.rowH
        verticalAlignment: Text.AlignVCenter
        fontSizeMode: Text.HorizontalFit
        minimumPixelSize: 5
        font { family: av.fontName; pixelSize: table.fontPx; features: { "tnum": 1 } }
    }

    // ================= header =================
    Item {
        id: header
        x: av.pad; y: av.pad
        width: av.width - av.pad * 2
        height: Math.max(14, av.base * 0.085)
        Rectangle { id: mark; anchors.verticalCenter: parent.verticalCenter; width: parent.height * 0.35; height: parent.height * 0.6; color: hud.orange }
        Text {
            id: title
            anchors { left: mark.right; leftMargin: parent.height * 0.3; verticalCenter: parent.verticalCenter }
            width: Math.min(implicitWidth, parent.width * 0.55)
            height: parent.height
            text: i18n("TIBERIUS ASTROMETRICS")
            color: hud.tealLight
            verticalAlignment: Text.AlignVCenter
            fontSizeMode: Text.HorizontalFit
            minimumPixelSize: 6
            font { family: av.fontName; weight: Font.DemiBold; pixelSize: parent.height * 0.72; letterSpacing: parent.height * 0.05 }
        }
        Text {
            anchors { left: title.right; leftMargin: parent.height * 0.6; right: parent.right; verticalCenter: parent.verticalCenter }
            height: parent.height * 0.8
            text: (av.place ? av.place.toUpperCase() + "   " : "") + av.coordText + "   " + i18n("LST") + " " + av.lstText
            color: hud.teal
            horizontalAlignment: Text.AlignRight
            verticalAlignment: Text.AlignVCenter
            fontSizeMode: Text.HorizontalFit
            minimumPixelSize: 5
            font { family: av.fontName; pixelSize: header.height * 0.48; letterSpacing: header.height * 0.02; features: { "tnum": 1 } }
        }
    }
    Rectangle {
        id: rule
        x: av.pad; y: header.y + header.height + av.gap * 0.4
        width: header.width; height: 1; color: hud.teal; opacity: 0.6
        Rectangle { anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter
                    width: parent.width * 0.16; height: Math.max(2, av.base * 0.008); color: hud.orange }
    }

    // ================= footer: Sun and Moon =================
    Row {
        id: footer
        x: av.pad
        width: av.width - av.pad * 2
        height: Math.max(26, av.base * 0.14)
        y: av.height - av.pad - height
        spacing: av.gap
        readonly property var plates: {
            var st = av.sky.sunToday
            var full = av.sky.nextFull, nw = av.sky.nextNew
            var fullFirst = full !== null && (nw === null || full < nw)
            var light = (st.rise !== null && st.set !== null) ? av.hoursText(st.set - st.rise)
                                                              : (st.upAtStart ? i18n("ALL DAY") : i18n("NONE"))
            return [[i18n("SUNRISE"), av.fmtTime(st.rise), hud.orange],
                    [i18n("SUNSET"), av.fmtTime(st.set), hud.orange],
                    [i18n("DAYLIGHT"), light, hud.text],
                    [i18n("MOON LIT"), Math.round(av.sky.moon.lit * 100) + "% " + (av.sky.moon.waxing ? "▲" : "▼"), hud.tealLight],
                    [fullFirst ? i18n("FULL MOON") : i18n("NEW MOON"), av.dateText(fullFirst ? full : nw), hud.text]]
        }
        Repeater {
            model: footer.plates
            CutBox {
                width: (footer.width - footer.spacing * 4) / 5
                height: footer.height
                cut: height * 0.22
                Column {
                    anchors { fill: parent; leftMargin: parent.height * 0.18; rightMargin: parent.height * 0.18 }
                    topPadding: parent.height * 0.1
                    Text {
                        width: parent.width; height: footer.height * 0.36
                        text: modelData[0]; color: hud.teal
                        verticalAlignment: Text.AlignVCenter
                        fontSizeMode: Text.HorizontalFit; minimumPixelSize: 5
                        font { family: av.fontName; pixelSize: footer.height * 0.27; letterSpacing: footer.height * 0.015 }
                    }
                    Text {
                        width: parent.width; height: footer.height * 0.44
                        text: modelData[1]; color: modelData[2]
                        verticalAlignment: Text.AlignVCenter
                        fontSizeMode: Text.HorizontalFit; minimumPixelSize: 5
                        font { family: av.fontName; weight: Font.DemiBold; pixelSize: footer.height * 0.36; features: { "tnum": 1 } }
                    }
                }
                Rectangle { anchors { right: parent.right; bottom: parent.bottom; rightMargin: parent.cut + 2 }
                            width: parent.width * 0.18; height: Math.max(2, footer.height * 0.05); color: hud.orange; opacity: index < 2 ? 1 : 0.6 }
            }
        }
    }

    // ================= middle: map + table =================
    Item {
        id: mid
        x: av.pad
        y: rule.y + av.gap
        width: av.width - av.pad * 2
        height: footer.y - av.gap - y

        // ---------- solar system map ----------
        Item {
            id: map
            visible: av.wide || av.tall
            width: av.wide ? Math.min(mid.height, mid.width * 0.45) : mid.width
            height: av.wide ? mid.height : mid.height * 0.4
            readonly property real rad: Math.min(width, height) / 2 - 2
            readonly property real cx: width / 2
            readonly property real cy: height / 2

            // slow turning dashed ring around the map
            Item {
                width: map.rad * 2; height: map.rad * 2
                x: map.cx - map.rad; y: map.cy - map.rad
                RotationAnimator on rotation { from: 0; to: 360; duration: 240000; loops: Animation.Infinite; running: av.animate && av.visible && map.visible }
                Repeater {
                    model: 72
                    Item {
                        anchors.fill: parent
                        rotation: index * 5
                        Rectangle {
                            x: (parent.width - width) / 2; y: 0
                            width: Math.max(1, map.rad * 0.012); height: index % 6 === 0 ? map.rad * 0.06 : map.rad * 0.03
                            color: index % 18 === 0 ? hud.orange : hud.teal
                            opacity: index % 6 === 0 ? 0.85 : 0.35
                        }
                    }
                }
            }

            Canvas {
                id: orbits
                anchors.fill: parent
                property var skyRef: av.sky
                property string hl: av.highlight
                onSkyRefChanged: requestPaint()
                onHlChanged: requestPaint()
                onWidthChanged: requestPaint()
                onHeightChanged: requestPaint()
                onPaint: {
                    var c = getContext("2d")
                    c.reset()
                    var s = av.sky
                    if (!s) return
                    var R = map.rad * 0.84, cx = map.cx, cy = map.cy
                    var order = ["mercury", "venus", "earth", "mars", "jupiter", "saturn", "uranus", "neptune"]
                    var status = {}
                    for (var i = 0; i < s.bodies.length; i++) status[s.bodies[i].id] = s.bodies[i].status
                    function radius(k) { return R * (0.18 + 0.82 * k / 7) }
                    function pos(name) {
                        var k = order.indexOf(name), a = s.helio[name] * Math.PI / 180, r = radius(k)
                        return [cx + r * Math.cos(a), cy - r * Math.sin(a)]
                    }
                    // orbits (evenly spaced: a map of directions, not to scale)
                    for (var k = 0; k < order.length; k++) {
                        c.beginPath(); c.arc(cx, cy, radius(k), 0, 2 * Math.PI)
                        c.lineWidth = order[k] === "earth" ? 1.2 : 1
                        c.strokeStyle = order[k] === "earth" ? "rgba(90,232,220,0.5)" : "rgba(34,211,197,0.2)"
                        c.stroke()
                    }
                    // direction of the spring equinox (0 degrees)
                    c.beginPath(); c.moveTo(cx + R * 0.12, cy); c.lineTo(cx + R * 1.02, cy)
                    c.strokeStyle = "rgba(34,211,197,0.15)"; c.lineWidth = 1; c.stroke()
                    // Sun
                    var g = c.createRadialGradient(cx, cy, 0, cx, cy, R * 0.12)
                    g.addColorStop(0, "rgba(255,190,110,1)"); g.addColorStop(0.45, "rgba(242,140,56,0.9)"); g.addColorStop(1, "rgba(242,140,56,0)")
                    c.fillStyle = g; c.beginPath(); c.arc(cx, cy, R * 0.12, 0, 2 * Math.PI); c.fill()
                    // line of sight from Earth to the planet under the mouse
                    var e = pos("earth")
                    if (av.highlight && order.indexOf(av.highlight) >= 0 && av.highlight !== "earth") {
                        var t = pos(av.highlight)
                        c.beginPath(); c.moveTo(e[0], e[1]); c.lineTo(t[0], t[1])
                        c.strokeStyle = "rgba(242,140,56,0.8)"; c.lineWidth = 1.2; c.stroke()
                    } else if (av.highlight === "sun") {
                        c.beginPath(); c.moveTo(e[0], e[1]); c.lineTo(cx, cy)
                        c.strokeStyle = "rgba(242,140,56,0.8)"; c.lineWidth = 1.2; c.stroke()
                    }
                    // planets: dots first, then labels (hot one and Earth first; a label that would
                    // overlap another one tries the other side of its dot, else it is left out)
                    var fpx = Math.max(9, R * 0.1)
                    c.font = "600 " + Math.round(fpx) + "px \"" + av.fontName + "\""
                    var dots = {}
                    for (var n = 0; n < order.length; n++) {
                        var name = order[n], p = pos(name)
                        var isEarth = name === "earth", hot = name === av.highlight
                        var seen = status[name] === "visible" || status[name] === "scope"
                        var dot = Math.max(2, R * (isEarth ? 0.035 : (n >= 4 && n <= 5 ? 0.04 : 0.028))) * (hot ? 1.5 : 1)
                        dots[name] = [p[0], p[1], dot]
                        if (isEarth || hot) {
                            c.beginPath(); c.arc(p[0], p[1], dot * 2.1, 0, 2 * Math.PI)
                            c.strokeStyle = hot ? "rgba(242,140,56,0.9)" : "rgba(90,232,220,0.8)"; c.lineWidth = 1; c.stroke()
                        }
                        c.beginPath(); c.arc(p[0], p[1], dot, 0, 2 * Math.PI)
                        c.fillStyle = hot || seen ? "#f28c38" : (isEarth ? "#5ae8dc" : "#9fdcd6")
                        c.fill()
                    }
                    var placed = []
                    function free(r) {
                        if (r[0] < 0 || r[1] < 0 || r[0] + r[2] > map.width || r[1] + r[3] > map.height) return false
                        for (var q = 0; q < placed.length; q++) {
                            var o = placed[q]
                            if (r[0] < o[0] + o[2] && o[0] < r[0] + r[2] && r[1] < o[1] + o[3] && o[1] < r[1] + r[3]) return false
                        }
                        return true
                    }
                    var labelOrder = order.slice().reverse()
                    labelOrder.sort(function (x, y) {
                        function rank(v) { return v === av.highlight ? 0 : (v === "earth" ? 1 : 2) }
                        return rank(x) - rank(y)
                    })
                    c.textBaseline = "middle"
                    c.textAlign = "left"
                    for (var m = 0; m < labelOrder.length; m++) {
                        var nm = labelOrder[m], d = dots[nm], ang = s.helio[nm] * Math.PI / 180
                        var label = av.names[nm].substring(0, 3)
                        var tw = c.measureText(label).width, th = fpx
                        // outward from the Sun first, then inward, then straight above / below the dot
                        var dirs = [[Math.cos(ang), -Math.sin(ang)], [-Math.cos(ang), Math.sin(ang)], [0, -1], [0, 1]]
                        for (var k2 = 0; k2 < dirs.length; k2++) {
                            var dx = dirs[k2][0], dy = dirs[k2][1], off = d[2] * 2.4 + 2
                            var lx = d[0] + dx * off + (dx >= 0 ? 0 : -tw) - (Math.abs(dx) < 0.3 ? tw / 2 : 0)
                            var ly = d[1] + dy * off - th / 2 + (Math.abs(dy) > 0.7 ? dy * th * 0.3 : 0)
                            var rect = [lx - 2, ly - 1, tw + 4, th + 2]
                            if (free(rect) || ((nm === av.highlight || nm === "earth") && k2 === dirs.length - 1)) {
                                placed.push(rect)
                                c.fillStyle = nm === av.highlight ? "#f28c38" : (nm === "earth" ? "#5ae8dc" : "rgba(220,227,232,0.75)")
                                c.fillText(label, lx, ly + th / 2)
                                break
                            }
                        }
                    }
                }
            }
            Text {
                anchors { left: parent.left; bottom: parent.bottom }
                text: i18n("SYSTEM MAP")
                color: hud.teal; opacity: 0.8
                font { family: av.fontName; pixelSize: Math.max(8, map.rad * 0.08); letterSpacing: 1 }
            }
        }

        // ---------- table ----------
        Item {
            id: table
            x: av.wide ? map.width + av.gap * 1.5 : 0
            y: av.tall ? map.height + av.gap : 0
            width: mid.width - x
            height: mid.height - y
            readonly property var cols: [0.17, 0.19, 0.14, 0.1, 0.17, 0.23]
            readonly property int rows: 1 + av.sky.bodies.length
            readonly property real rowH: height / rows
            readonly property real cellGap: Math.max(2, width * 0.008)
            readonly property real fontPx: Math.max(6, Math.min(rowH * 0.6, width / 34))

            Row {
                id: head
                width: table.width; height: table.rowH
                spacing: table.cellGap
                Repeater {
                    model: [i18n("OBJECT"), i18n("DISTANCE"), i18n("LIGHT"), i18n("ALT"), i18n("SKY NOW"), i18n("NEXT")]
                    Cell {
                        frac: table.cols[index]
                        text: modelData
                        color: hud.teal
                        horizontalAlignment: index === 0 ? Text.AlignLeft : (index === 4 ? Text.AlignHCenter : Text.AlignRight)
                        font.pixelSize: table.fontPx * 0.85
                        font.letterSpacing: table.fontPx * 0.06
                    }
                }
            }
            Rectangle { y: table.rowH - 1; width: table.width; height: 1; color: hud.teal; opacity: 0.45 }

            Repeater {
                model: av.sky.bodies
                Item {
                    id: rowItem
                    readonly property var b: modelData
                    readonly property bool hot: av.highlight === b.id
                    y: table.rowH * (index + 1)
                    width: table.width; height: table.rowH
                    Rectangle {
                        anchors.fill: parent
                        color: rowItem.hot ? Qt.rgba(0.95, 0.55, 0.22, 0.14) : (index % 2 ? Qt.rgba(0.13, 0.83, 0.77, 0.04) : "transparent")
                    }
                    Row {
                        anchors.fill: parent
                        spacing: table.cellGap
                        Item {
                            width: table.width * table.cols[0] - table.cellGap; height: table.rowH
                            Rectangle {
                                id: tag
                                anchors.verticalCenter: parent.verticalCenter
                                width: Math.max(3, table.rowH * 0.18); height: table.rowH * 0.5
                                color: av.statusColor(rowItem.b.status)
                            }
                            Cell {
                                anchors { left: tag.right; leftMargin: table.rowH * 0.25 }
                                width: parent.width - tag.width - table.rowH * 0.25
                                text: av.names[rowItem.b.id]
                                color: rowItem.hot ? hud.orange : hud.text
                                font.weight: Font.DemiBold
                                font.letterSpacing: table.fontPx * 0.04
                            }
                        }
                        Cell { frac: table.cols[1]; text: av.distText(rowItem.b); color: hud.text; horizontalAlignment: Text.AlignRight }
                        Cell { frac: table.cols[2]; text: av.lightText(rowItem.b); color: hud.tealLight; opacity: 0.85; horizontalAlignment: Text.AlignRight }
                        Cell { frac: table.cols[3]; text: av.altText(rowItem.b.alt); color: rowItem.b.up ? hud.text : Qt.rgba(0.55, 0.62, 0.66, 1); horizontalAlignment: Text.AlignRight }
                        Cell { frac: table.cols[4]; text: av.statusText(rowItem.b.status); color: av.statusColor(rowItem.b.status); horizontalAlignment: Text.AlignHCenter; font.weight: Font.DemiBold; font.pixelSize: table.fontPx * 0.85 }
                        Cell { frac: table.cols[5]; text: av.nextText(rowItem.b); color: hud.text; opacity: 0.9; horizontalAlignment: Text.AlignRight }
                    }
                    MouseArea {
                        anchors.fill: parent
                        hoverEnabled: true
                        onEntered: av.highlight = rowItem.b.id
                        onExited: if (av.highlight === rowItem.b.id) av.highlight = ""
                    }
                }
            }
        }
    }
}
