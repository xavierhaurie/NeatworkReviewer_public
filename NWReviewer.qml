import QtQuick 2.15
import QtQuick.Controls 2.15
import QtLocation 5.15
import QtPositioning 5.15

Rectangle {
    width: 900
    height: 900

    Plugin {
        id: osmPlugin
        name: "osm"
    }

    Map {
        id: map
        anchors.fill: parent
        plugin: osmPlugin
        center: QtPositioning.coordinate(coordinate_manager.latitude, coordinate_manager.longitude)
        zoomLevel: 14

        MapItemView {
            model: segmentmodel
            delegate: MapPolyline {
                path: [
                    model.start_position_segment,
                    model.end_position_segment
                ]
                line.width: 10
                line.color: "blue"
                // antialiasing: true  // doesn't seem to help
                // smooth: true  // doesn't seem to help
                opacity: 0.4  // transparency makes diagonal lines easier for the eyes
                MouseArea {
                    anchors.fill: parent
                    onClicked: {
                        console.log("clicked segment")
                        segmentText.text = model.text_segment
                        segmentPopup.open()
                    }
                }
            }
        }
        MapItemView {
            model: markermodel
            delegate: MapQuickItem {
                coordinate: model.position_marker
                anchorPoint.x: image.width/2
                anchorPoint.y: image.height/2
                sourceItem: Item {
                    Image {
                        id: image
                        source: model.source_marker
                        MouseArea {
                            anchors.fill: parent
                            onClicked: {
                                console.log("clicked marker")
                                markerText.text = model.text_marker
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
        width: 250
        height: 150
        modal: false
        focus: true
        closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside
        Rectangle {
            width: parent.width
            height: parent.height
            color: "white"
            Text {
                id: markerText
                anchors.centerIn: parent
                text: 'not initialized'
                font.pixelSize: 14
                color: "green"
            }
        }
    }

    Popup {
        id: segmentPopup
        width: 200
        height: 80
        modal: false
        focus: true
        closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside
        Rectangle {
            width: parent.width
            height: parent.height
            Text {
                id: segmentText
                anchors.centerIn: parent
                font.pixelSize: 14
                text: 'not initialized'
                color: "blue"
            }
        }
    }

}
