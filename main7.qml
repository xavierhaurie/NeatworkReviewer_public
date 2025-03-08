import QtQuick 2.15
import QtQuick.Controls 2.15
import QtLocation 5.15
import QtPositioning 5.15

Rectangle {
    width: 800
    height: 600

    Map {
        id: map
        objectName: "map"
        anchors.fill: parent
        plugin: Plugin {
            name: "osm"  // OpenStreetMap plugin
        }
        center {
            latitude: 37.7749
            longitude: -122.4194
        }
        zoomLevel: 14
   
    }
}
