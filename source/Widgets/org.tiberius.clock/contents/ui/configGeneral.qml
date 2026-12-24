import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property alias cfg_timeFormat: timeFormat.currentIndex
    property alias cfg_showSeconds: showSeconds.checked
    property alias cfg_accent: accent.currentIndex
    property alias cfg_panelShowDate: panelShowDate.checked
    property alias cfg_showReadouts: showReadouts.checked
    property alias cfg_animateRing: animateRing.checked

    Kirigami.FormLayout {
        QQC2.ComboBox {
            id: timeFormat
            Kirigami.FormData.label: i18n("Time format:")
            model: [i18n("Like the system"), i18n("24-hour"), i18n("12-hour")]
        }
        QQC2.ComboBox {
            id: accent
            Kirigami.FormData.label: i18n("Digits:")
            model: [i18n("Orange"), i18n("Teal")]
        }
        Item { Kirigami.FormData.isSection: true; Kirigami.FormData.label: i18n("On the panel") }
        QQC2.CheckBox { id: panelShowDate; text: i18n("Show the date under the time") }
        Item { Kirigami.FormData.isSection: true; Kirigami.FormData.label: i18n("On the desktop") }
        QQC2.CheckBox { id: showSeconds; text: i18n("Show seconds") }
        QQC2.CheckBox { id: showReadouts; text: i18n("Show the readout panel when the widget is wide") }
        QQC2.CheckBox { id: animateRing; text: i18n("Turning HUD ring") }
        QQC2.Label {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            opacity: 0.7
            text: i18n("Make the widget bigger or smaller by dragging its edge; everything scales with it. Click the clock to show the calendar, click again to go back.")
        }
    }
}
