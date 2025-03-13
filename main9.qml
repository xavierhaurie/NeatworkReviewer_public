import QtQuick 2.11
import QtPositioning 5.11
import QtLocation 5.11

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
                line.width: 8
                line.color: "blue"
            }
        }
        
        MapItemView {
            model: markermodel
            delegate: MapQuickItem {
                coordinate: model.position_marker
                anchorPoint.x: image.width/2
                anchorPoint.y: image.height/2
                sourceItem: Image {
                    id: image
                    source: model.source_marker
                }
            }
        }
 
    }
}