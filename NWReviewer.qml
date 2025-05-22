/******************************************************************************
*                                                                             * 
*  This QML file sets up most of the functionality of the map object:         * 
*                                                                             * 
*  1. Identifies the tile server to use                                       * 
*                                                                             * 
*  2. In the following order, diplays segments, nodes, and node labels (such  * 
*  that segments are at the bottom while node labels are at the top)          * 
*                                                                             * 
*  3. sets up handlers/hooks for showing popup info boxes for nodes and       * 
*  properties (i.e. pipes) when they are clicked                              * 
*                                                                             * 
*  4. Fit-to-screen and center-to-a-node functionalities, which require       * 
*  slightly sophisticated and/or kludgey handlers involving timers to ensure  * 
*  that the map is fully loaded before these actions are undertaken           * 
*                                                                             * 
******************************************************************************/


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
        //         name: "osm.mapping.providersrepository.address"; 
        //         value: "https://tile.thunderforest.com/landscape/{z}/{x}/{y}.png?apikey=3bd6f8f6a22642fca20239662f8e69a2";
        //         // value: "https://tile.thunderforest.com/transport/{z}/{x}/{y}.png?apikey=3bd6f8f6a22642fca20239662f8e69a2";
        //         // keep track of usage here: https://manage.thunderforest.com/dashboard, even though we are hiding the map with a rectangle
        // }
        // PluginParameter {
        //     name: "osm.useragent";
        //     value: "Agua Para La Vida - a NGO focused on providing water distribution to poor rural areas in Nicaragua"
        // }
        // PluginParameter {
        //     name: "osm.mapping.custom.host"
        //     value: "https://tile.thunderforest.com/landscape/{z}/{x}/{y}.png?apikey=3bd6f8f6a22642fca20239662f8e69a2"
        // }
    }

    Map {
        id: map
        objectName: "main_map"
        anchors.fill: parent
        anchors.margins: 10
        plugin: osmPlugin
        center: QtPositioning.coordinate(coordinate_manager.latitude, coordinate_manager.longitude)
        Rectangle {
            anchors.fill: parent
            color: "white" 
            z: 1 // Ensure the Rectangle is above the map
        }
        MapItemView {
            z: 2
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
            z: 3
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
            z: 4
            model: markermodel
            delegate: MapQuickItem  {
                coordinate: model.position
                anchorPoint.x: -10
                anchorPoint.y: labelText.height / 2
                property real labelMinZoomLevel: 17.0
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
                            font.pixelSize: 20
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
            // for (var i = 0; i < map.children.length; i++) {
            //     console.log("Map child:", map.children[i]);
            // }
        }
    }

     Timer {
        id: delayedCenterAtNode
        objectName: "trigger_center_at_node"
        interval: 500 // Delay in milliseconds
        repeat: false
        onTriggered: {
            console.log("Called delayedCenterAtNode() after " + interval + "ms delay");
            console.log("Centering at node: " + coordinate_manager.latitude + ", " + coordinate_manager.center_longitude);
            // Explicitly read values from the coordinate_manager
            var targetLat = coordinate_manager.center_latitude;
            var targetLon = coordinate_manager.center_longitude;
            var targetZoom = coordinate_manager.zoom_level;
            map.forceActiveFocus(); // Ensure the map is active
            map.center = QtPositioning.coordinate(targetLat, targetLon);
            map.zoomLevel = targetZoom;
            console.log("Map center and zoomLevel properties assigned.");
            // console.log("Called .......() after " + interval + "ms delay");
        }
    }

}
