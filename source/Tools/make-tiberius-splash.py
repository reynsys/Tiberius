#!/usr/bin/env python3
"""Tiberius splash screen (the screen shown while Plasma starts).

The splash is the wallpaper "powering up": the same background, triangle frame, side panels
and core, drawn by make-hud-wallpaper.py, appear in steps while Plasma loads. When the
splash closes, the moving wallpaper underneath has exactly the same layout, so the change
to the desktop is seamless.

Writes <look-and-feel-dir>/contents/splash/ (Splash.qml, images/, fonts/).
Usage: make-tiberius-splash.py <look-and-feel-dir>
"""
import os, shutil, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import importlib
hud = importlib.import_module("make-hud-wallpaper")

T = 0.2444                     # same moment as the still wallpaper / lock screen


def rgba(layer):
    """light-on-black layer -> transparent PNG that looks the same over a dark background"""
    a = np.asarray(layer, dtype=np.float32)
    alpha = a.max(axis=2, keepdims=True)
    rgb = np.where(alpha > 0, a * 255.0 / np.maximum(alpha, 1), 0)
    return Image.fromarray(np.concatenate([np.clip(rgb, 0, 255), alpha], 2).astype(np.uint8), "RGBA")


def add(*layers):
    img = layers[0]
    for l in layers[1:]:
        img = ImageChops.add(img, l)
    return img


def main(dst):
    W, H = hud.W, hud.H
    hud.init()
    out = os.path.join(dst, "contents", "splash")
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(os.path.join(out, "images")); os.makedirs(os.path.join(out, "fonts"))
    img = lambda n: os.path.join(out, "images", n)

    a = np.asarray(hud.BG, dtype=np.float32) + hud.NOISE
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(img("background.jpg"), quality=92)
    rgba(add(hud.STATIC, *hud.STATIC_GLOW)).save(img("frame.png"), optimize=True)
    dyn = hud.dynamic_layer(T).resize((W, H), Image.LANCZOS)
    rgba(add(dyn, *hud.glow(dyn, 0.35, 0.2))).save(img("panels.png"), optimize=True)
    core = hud.core_layer(T).resize((W, H), Image.LANCZOS)
    # the dark disc the core sits on, then the core itself
    rr = 190 * hud.CS * hud.K
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse([hud.SCX - rr, hud.SCY - rr, hud.SCX + rr, hud.SCY + rr], fill=170)
    disc = Image.new("RGBA", (W, H), (6, 14, 19, 0)); disc.putalpha(mask.filter(ImageFilter.GaussianBlur(30)))
    Image.alpha_composite(disc, rgba(core)).save(img("core.png"), optimize=True)
    shutil.copy(hud.FONT_FILE, os.path.join(out, "fonts", "Oxanium.ttf"))
    shutil.copy(os.path.join(os.path.dirname(hud.FONT_FILE), "OFL.txt"), os.path.join(out, "fonts", "OFL.txt"))

    qml = QML.replace("@W@", str(W)).replace("@H@", str(H)) \
             .replace("@CX@", f"{hud.SCX:.1f}").replace("@CY@", f"{hud.SCY:.1f}").replace("@R@", f"{rr:.1f}")
    with open(os.path.join(out, "Splash.qml"), "w") as f:
        f.write(qml)
    print("splash ->", out)


QML = r'''/*
    Tiberius splash screen. SPDX-License-Identifier: GPL-3.0-or-later
    Made by Rey Osman. Font: Oxanium (SIL Open Font License 1.1, fonts/OFL.txt).
*/
import QtQuick
import QtQuick.Shapes

Rectangle {
    id: root
    color: "#070b0f"
    property int stage: 0
    // what Plasma is doing, one line per start-up stage
    readonly property var steps: ["POWER BUS", "CORE SYNC", "NAV LOCK", "SHIELD GRID", "HELM ONLINE", "ALL SYSTEMS NOMINAL"]
    readonly property int shown: Math.max(1, Math.min(stage, 6))
    readonly property color teal: "#22d3c5"
    readonly property color tealL: "#5ae8dc"
    readonly property color orange: "#f28c38"
    readonly property color dim: "#1e4e58"

    FontLoader { id: oxanium; source: "fonts/Oxanium.ttf" }

    // the artwork is 1920 x 1200; scale and crop it like the wallpaper does
    Item {
        id: board
        width: @W@; height: @H@
        anchors.centerIn: parent
        scale: Math.max(root.width / width, root.height / height)

        Image { id: bg; anchors.fill: parent; source: "images/background.jpg"; opacity: 0
            NumberAnimation on opacity { to: 1; duration: 500 } }

        // triangle frame: a wipe opening from the centre outwards
        Item {
            id: wipe
            property real open: 0
            width: parent.width * open; height: parent.height
            x: (parent.width - width) / 2
            clip: true
            Image { x: -wipe.x; width: board.width; height: board.height; source: "images/frame.png" }
            NumberAnimation on open { from: 0; to: 1; duration: 1100; easing.type: Easing.OutCubic
                running: root.stage >= 1 || introTimer.fired }
        }

        // side panels flicker on
        Image {
            id: panels; anchors.fill: parent; source: "images/panels.png"; opacity: 0
            SequentialAnimation on opacity {
                running: root.stage >= 3 || lateTimer.fired
                NumberAnimation { to: 0.7; duration: 60 } NumberAnimation { to: 0.1; duration: 70 }
                NumberAnimation { to: 0.9; duration: 60 } NumberAnimation { to: 0.3; duration: 90 }
                NumberAnimation { to: 1; duration: 220 }
            }
        }

        // the core grows in, then the scanner rings spin round it while Plasma loads
        Image {
            id: core; anchors.fill: parent; source: "images/core.png"; opacity: 0
            transform: Scale { origin.x: @CX@; origin.y: @CY@; xScale: core.grow; yScale: core.grow }
            property real grow: 0.82
            ParallelAnimation {
                running: true
                NumberAnimation { target: core; property: "opacity"; to: 1; duration: 700 }
                NumberAnimation { target: core; property: "grow"; to: 1; duration: 900; easing.type: Easing.OutBack }
            }
        }

        Item {
            id: scanner
            x: @CX@ - width / 2; y: @CY@ - height / 2
            width: (@R@ + 34) * 2; height: width
            opacity: root.stage >= 6 ? 0 : 1
            Behavior on opacity { NumberAnimation { duration: 500 } }
            Repeater {
                model: [
                    { r: @R@ + 22, w: 3, span: 70, gap: 180, col: "#5ae8dc", speed: 2600, dir: 1 },
                    { r: @R@ + 30, w: 2, span: 24, gap: 120, col: "#f28c38", speed: 1700, dir: -1 },
                    { r: @R@ + 14, w: 1.5, span: 150, gap: 180, col: "#22d3c5", speed: 4200, dir: 1 }
                ]
                delegate: Shape {
                    id: ringShape
                    required property var modelData
                    readonly property var ring: modelData
                    anchors.fill: parent
                    preferredRendererType: Shape.CurveRenderer
                    RotationAnimator on rotation {
                        from: 0; to: 360 * ringShape.ring.dir; duration: ringShape.ring.speed; loops: Animation.Infinite; running: true
                    }
                    ShapePath {
                        strokeColor: ringShape.ring.col; strokeWidth: ringShape.ring.w; fillColor: "transparent"
                        capStyle: ShapePath.FlatCap
                        PathAngleArc {
                            centerX: scanner.width / 2; centerY: scanner.height / 2
                            radiusX: ringShape.ring.r; radiusY: ringShape.ring.r
                            startAngle: 0 * ringShape.ring.gap; sweepAngle: ringShape.ring.span
                        }
                    }
                    ShapePath {
                        strokeColor: ringShape.ring.col; strokeWidth: ringShape.ring.w; fillColor: "transparent"
                        capStyle: ShapePath.FlatCap
                        PathAngleArc {
                            centerX: scanner.width / 2; centerY: scanner.height / 2
                            radiusX: ringShape.ring.r; radiusY: ringShape.ring.r
                            startAngle: 1 * ringShape.ring.gap; sweepAngle: ringShape.ring.span
                        }
                    }
                }
            }
        }

        // status line and segmented progress bar under the triangle
        Column {
            x: @CX@ - width / 2; y: 1036
            spacing: 12
            opacity: 0
            NumberAnimation on opacity { to: 1; duration: 600; running: true }

            Row {
                anchors.horizontalCenter: parent.horizontalCenter
                spacing: 14
                Text { text: "TBR // MK-IV"; color: root.dim; font.family: oxanium.name; font.pixelSize: 17; font.letterSpacing: 3 }
                Text {
                    id: status
                    text: root.steps[root.shown - 1] + (root.shown < 6 ? " ..." : "")
                    color: root.shown < 6 ? root.tealL : root.orange
                    font.family: oxanium.name; font.pixelSize: 17; font.weight: Font.DemiBold; font.letterSpacing: 3
                }
            }
            Row {
                anchors.horizontalCenter: parent.horizontalCenter
                spacing: 8
                Repeater {
                    model: 6
                    delegate: Shape {
                        width: 58; height: 10
                        readonly property bool done: index < root.shown - 1 || root.shown === 6
                        readonly property bool now: index === root.shown - 1 && root.shown < 6
                        opacity: now ? blink.v : 1
                        ShapePath {
                            strokeColor: done || now ? "transparent" : root.dim
                            fillColor: done ? root.teal : (now ? root.orange : "transparent")
                            strokeWidth: 1.2
                            // cut corners top-left and bottom-right, like the rest of Tiberius
                            startX: 6; startY: 0
                            PathLine { x: 58; y: 0 } PathLine { x: 58; y: 4 } PathLine { x: 52; y: 10 }
                            PathLine { x: 0; y: 10 } PathLine { x: 0; y: 6 } PathLine { x: 6; y: 0 }
                        }
                    }
                }
            }
        }
    }

    // blink for the active progress segment
    QtObject { id: blink; property real v: 1
        property SequentialAnimation a: SequentialAnimation {
            running: true; loops: Animation.Infinite
            NumberAnimation { target: blink; property: "v"; to: 0.25; duration: 380 }
            NumberAnimation { target: blink; property: "v"; to: 1; duration: 380 }
        }
    }
    // the intro also runs if Plasma reports its stages late
    Timer { id: introTimer; property bool fired: false; interval: 250; running: true; onTriggered: fired = true }
    Timer { id: lateTimer; property bool fired: false; interval: 1400; running: true; onTriggered: fired = true }
}
'''

if __name__ == "__main__":
    main(sys.argv[1])
