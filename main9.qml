import QtQuick 2.11
import QtPositioning 5.11
import QtLocation 5.11
import QtQuick.Controls 2.11

Rectangle {
    width: 640
    height: 480

    Plugin {
        id: osmPlugin
        name: "osm"
    }

    Map {
        id: map
        anchors.fill: parent
        plugin: osmPlugin
        center: QtPositioning.coordinate(44.951, -93.192)
        zoomLevel: 10

        MapItemView {
            model: segmentmodel
            delegate: MapPolyline {
                path: [
                    model.start_position_segment,
                    model.end_position_segment
                ]
                line.width: 2
                line.color: "blue"
                MouseArea {
                    anchors.fill: parent
                    onClicked: {
                        console.log("clicked segment")
                        segmentText.text = "Segment from: " + model.start_position_segment.latitude + ", " + model.start_position_segment.longitude +
                                            " to: " + model.end_position_segment.latitude + ", " + model.end_position_segment.longitude
                        segmentPopup.open()
                    }
                }
            }
        }
        MapItemView {
            model: markermodel
            delegate: MapQuickItem {
                coordinate: model.position_marker
                anchorPoint.x: 0
                anchorPoint.y: 0
                sourceItem: Item {
                    Image {
                        id: image
                        source: model.source_marker
                        MouseArea {
                            anchors.fill: parent
                            onClicked: {
                                console.log("clicked marker")
                                markerText.text = "Marker at: " + model.position_marker.latitude + ", " + model.position_marker.longitude
                                markerPopup.open()
                            }
                        }
                    }
                }
            }
        }
        
    }

    Popup {
        id: markerPopup
        width: 200
        height: 100
        modal: true
        focus: true
        closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside
        Rectangle {
            width: parent.width
            height: parent.height
            color: "white"
            border.color: "black"
            Text {
                id: markerText
                anchors.centerIn: parent
                text: markerPopup.text
            }
        }
    }

    Popup {
        id: segmentPopup
        width: 300
        height: 100
        modal: true
        focus: true
        closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside
        Rectangle {
            width: parent.width
            height: parent.height
            color: "white"
            border.color: "black"
            Text {
                id: segmentText
                anchors.centerIn: parent
                font.pixelSize: 24
                text: segmentPopup.text
                color: "green"
            }
        }
    }

}
