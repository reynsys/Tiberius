import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property alias cfg_placeName: place.text
    property real cfg_latitude
    property real cfg_longitude
    property alias cfg_distanceUnit: unit.currentIndex
    property alias cfg_showMap: showMap.checked
    property alias cfg_animate: animate.checked

    Kirigami.FormLayout {
        QQC2.TextField {
            id: place
            Kirigami.FormData.label: i18n("Place name:")
            placeholderText: i18n("Shown in the header")
        }
        QQC2.TextField {
            id: latField
            Kirigami.FormData.label: i18n("Latitude:")
            validator: DoubleValidator { bottom: -90; top: 90; decimals: 4; notation: DoubleValidator.StandardNotation; locale: "C" }
            Component.onCompleted: text = cfg_latitude.toFixed(4)
            onTextEdited: if (acceptableInput) cfg_latitude = parseFloat(text)
        }
        QQC2.TextField {
            id: lonField
            Kirigami.FormData.label: i18n("Longitude:")
            validator: DoubleValidator { bottom: -180; top: 180; decimals: 4; notation: DoubleValidator.StandardNotation; locale: "C" }
            Component.onCompleted: text = cfg_longitude.toFixed(4)
            onTextEdited: if (acceptableInput) cfg_longitude = parseFloat(text)
        }
        QQC2.Label {
            Layout.maximumWidth: Kirigami.Units.gridUnit * 22
            wrapMode: Text.Wrap
            font: Kirigami.Theme.smallFont
            opacity: 0.8
            text: i18n("North and east are positive, south and west are negative. Example: London is 51.51 and -0.13. Any map app shows the numbers for your town.")
        }

        Item { Kirigami.FormData.isSection: true }

        QQC2.ComboBox {
            id: unit
            Kirigami.FormData.label: i18n("Distances in:")
            model: [i18n("AU (Earth–Sun distances)"), i18n("Million kilometres"), i18n("Million miles")]
        }
        QQC2.CheckBox { id: showMap; Kirigami.FormData.label: i18n("Show:"); text: i18n("Map of the solar system (when there is room)") }
        QQC2.CheckBox { id: animate; text: i18n("Turning ring around the map") }
        QQC2.Label {
            Layout.maximumWidth: Kirigami.Units.gridUnit * 22
            wrapMode: Text.Wrap
            font: Kirigami.Theme.smallFont
            opacity: 0.8
            text: i18n("Worked out on your computer, no internet needed. VISIBLE means above the horizon while the sky is dark enough (the Moon is always shown when it is up). Point at a row to see that planet's line of sight on the map.")
        }
    }
}
