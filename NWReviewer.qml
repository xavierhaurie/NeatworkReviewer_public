import QtQuick 2.15
import QtQuick.Controls 2.15
import QtLocation 5.15
import QtPositioning 5.15

Rectangle {
    id: map_container
    anchors.fill: parent
         
    Plugin {
        id: osmPlugin
        name: "osm"
        // PluginParameter {
        //     name: "osm.useragent"
        //     value: "Agua Para La Vida - a NGO focused on provideing water distribution to poor rural areas in Nicaragua"
        // }
    }

    Map {
        id: map
        objectName: "main_map"
        anchors.fill: parent
        anchors.margins: 10
        plugin: osmPlugin
        center: QtPositioning.coordinate(coordinate_manager.latitude, coordinate_manager.longitude)
        MapItemView {
            model: segmentmodel
            delegate: MapPolyline {
                path: [
                    model.start,
                    model.end
                ]
                line.width: 4
                line.color: "red"
                // antialiasing: true  // doesn't seem to help
                // smooth: true  // doesn't seem to help
                opacity: 0.5  // transparency makes diagonal lines easier on the eyes
                MouseArea {
                    anchors.fill: parent
                    onClicked: {
                        console.log("clicked segment")
                        segmentText.text = model.text
                        segmentPopup.open()
                    }
                }
            }
        }
        MapItemView {
            model: markermodel
            delegate: MapQuickItem {
                coordinate: model.position
                anchorPoint.x: 0
                anchorPoint.y: 0
                sourceItem: Item {
                    Rectangle {
                        id: rectangle
                        anchors.centerIn: parent
                        color: model.color
                        width: model.color == 'blue' ? 20 : 10
                        height: model.color == 'blue' ? 20 : 10
                        radius: width / 2
                        border.color: "black"
                        border.width: 1
                        MouseArea {
                            anchors.fill: parent
                            onClicked: {
                                console.log("clicked marker")
                                markerText.text = model.text
                                markerPopup.open()
                            }
                        }
                    }
                    
                }
            }
        }
        MapItemView {
            model: markermodel
            delegate: MapQuickItem  {
                coordinate: model.position
                anchorPoint.x: -5
                anchorPoint.y: labelText.height / 2
                property int labelMinZoomLevel: 19
                visible: map.zoomLevel >= labelMinZoomLevel 
                sourceItem: Item {
                    
                    Rectangle {
                        anchors.fill: parent
                        color: "#000000"
                        opacity: 1.0
                        radius: 2
                    
                        Text {
                            id: labelText
                            text: model.name
                            font.pixelSize: 12
                            color: "black"
                            
                            MouseArea {
                                anchors.fill: parent
                                onClicked: {
                                    console.log("clicked marker label")
                                    markerText.text = model.text
                                    markerPopup.open()
                                }                    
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
        height: 80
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
        width: 300
        height: 120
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

    Connections {
        target: markermodel
        onItemAdded: {
            delayedFitViewport.start();
        }
    }

    Timer {
        id: delayedFitViewport
        objectName: "trigger_viewport_fit"
        interval: 500 // Delay in milliseconds
        repeat: false
        onTriggered: {
            map.forceActiveFocus(); // Ensure the map is active
            map.center = QtPositioning.coordinate(coordinate_manager.latitude, coordinate_manager.longitude);
            map.fitViewportToMapItems();
            console.log("Called fitViewportToMapItems() after " + interval + "ms delay");
            for (var i = 0; i < map.children.length; i++) {
                console.log("Map child:", map.children[i]);
            }
        }
    }

}
