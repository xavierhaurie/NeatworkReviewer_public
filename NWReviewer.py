import sys
from PyQt5 import QtCore, QtPositioning
from PyQt5.QtCore import QUrl, pyqtSlot
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QSplitter, QAction, QToolBar, QFileDialog, QTextEdit
from PyQt5.QtQuick import QQuickView
from PyQt5.QtCore import Qt
from geopy import distance, Point
from math import sqrt, atan2, degrees
from Network import Network
from NetworkExport import NetworkExport
from NetworkEditor import NetworkEditor
import copy


class MainWindow(QMainWindow):

    # temporary reference point
    ref_latitude = 44.951
    ref_longitude = -93.192
    ref_zoom = 12
    ref_point = Point(ref_latitude, ref_longitude)

    def recenter(self):
        # the following seems like it works..
        self.map_view.setSource(QUrl("NWReviewer.qml"))
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setWindowTitle("PyQt5 Map Example")
        self.setGeometry(100, 100, 800, 600)

        # Create the menu bar
        # menu_bar = self.menuBar()
        # file_menu = menu_bar.addMenu("File")
        
        open_action = QAction("Open...", self)
        open_action.triggered.connect(self.open_file)
        # file_menu.addAction(open_action)
        
        clear_action = QAction("Clear", self)
        clear_action.triggered.connect(self.clear)
        # file_menu.addAction(clear_action)
        
        center_action = QAction("Re-Center", self)
        center_action.triggered.connect(self.recenter)
        # file_menu.addAction(center_action)

        export_action = QAction("Export to Shapes...", self)
        export_action.triggered.connect(self.export_to_shapes)
        # file_menu.addAction(open_action)
       
        robustify_action = QAction("Robustify...", self)
        robustify_action.triggered.connect(self.robustify)
        # file_menu.addAction(open_action)
       
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(QApplication.instance().quit)
        # file_menu.addAction(quit_action)

        # Create the toolbar
        toolbar = QToolBar("Main Toolbar")
        self.addToolBar(toolbar)
        toolbar.addAction(open_action)
        toolbar.addAction(clear_action)
        toolbar.addAction(center_action)
        toolbar.addAction(export_action)
        toolbar.addAction(robustify_action)
        toolbar.addAction(quit_action)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        splitter = QSplitter(Qt.Horizontal)

        # Create the QML map view
        self.markermodel = MarkerModel(self)
        self.segmentmodel = SegmentModel(self)
        self.map_view = QQuickView()        
        self.map_view.rootContext().setContextProperty("markermodel", self.markermodel)
        self.map_view.rootContext().setContextProperty("segmentmodel", self.segmentmodel)
        self.map_view.setSource(QUrl("NWReviewer.qml"))
        self.map_container = QWidget.createWindowContainer(self.map_view)
        splitter.addWidget(self.map_container)

        # Create the text area for displaying file content
        self.text_area = QTextEdit()
        splitter.addWidget(self.text_area)

        layout.addWidget(splitter)

    def open_file(self):
        content = None
        options = QFileDialog.Options()
        file_name, _ = QFileDialog.getOpenFileName(self, "Open NeatWork Topographic or Design File", "", "NeatWork Design or Topography Files (*.tpo *.dsg *.sim);;All Files (*)", options=options)
        if file_name:
            with open(file_name, 'r') as file:
                content = file.read()

        # Example parsing: simply display the content in the text area
        self.text_area.setPlainText(content)
        
        # parse the data, for any file type (.tpo, .dsg, .sim)
        self.network = Network(content, file_name.split('.')[-1])
        self.network.parse(content, self.ref_point)
        # print("\nParsed data:")
        # print(parser.to_string())

        nodeMap = dict
        nodes = self.network.nodes
        for key in nodes.keys():
            self.add_marker(nodes[key])

        for segment in self.network.pipes:
            ### TODO: decide how to handle the redundancy of the pipe length -- also found by looking at delta of node positions 
            ### handle "composite" pipes (2 pipes of different lengths connected in series)
            self.add_segment(segment, nodes[segment.source], nodes[segment.dest])

    def export_to_shapes(self):
        NetworkExport.to_shape_files(self.network, '_')
        

    def robustify(self):  # default value of 1.0 means no change
        # robust_network = copy.deepcopy(self.network)  # this does not work. Clobber the existing network for now.
        print("========================================================")
        print("original network:")
        print(NetworkExport.to_string(self.network))
        # TODO get sf value from user
        NetworkEditor.robustify(self.network, 1.2)
        print("========================================================")
        print("Robustified network:")
        print(NetworkExport.to_string(self.network))
        print("========================================================")


    # clear
    def clear(self):
        self.markermodel.clear()
        self.segmentmodel.clear()
        self.text_area.setPlainText('')

    # delta_x and delta_y in meters
    def add_marker(self, node):

        # some images used for free with attribution to <a href="https://www.flaticon.com/free-icons/location-marker" title="location marker icons">Location marker icons created by Earthz Stocker - Flaticon</a>
        # <a href="https://www.flaticon.com/free-icons/spot" title="spot icons">Spot icons created by meaicon - Flaticon</a>
        # <a href="https://www.flaticon.com/free-icons/google-maps" title="google maps icons">Google maps icons created by IDStudio - Flaticon</a>

        if node.delta_x == 0.0 and node.delta_y == 0.0:
            u = 'images/source.png'
            # u = "http://maps.gstatic.com/mapfiles/ridefinder-images/mm_20_red.png"
        else:
            u = "images/node.png"
        source = QtCore.QUrl(u)

        popupText = f"{node.name}\nh: {node.height}m\ncoord: ( {node.delta_x} , {node.delta_y} )"
        self.markermodel.appendMarker({"position": node.coord , "source": source, "text": popupText})


    def add_segment(self, pipe, source, dest):

        # This calculation ignores the fact that the earth is round (elipsoid, really)
       
        x1 = source.delta_x
        y1 = source.delta_y
        x2 = dest.delta_x
        y2 = dest.delta_y
        
        original_point = Point(self.ref_latitude, self.ref_longitude)
        distanceToPoint1 = sqrt(x1**2 + y1**2)
        bearingToPoint1 = degrees(atan2(y1, x1))

        dest_point1 = distance.distance(meters=distanceToPoint1).destination(original_point, bearingToPoint1)
        dest_latitude1 = dest_point1.latitude
        dest_longitude1 = dest_point1.longitude
        dest_coord1 = QtPositioning.QGeoCoordinate(dest_latitude1, dest_longitude1)
      
      ### !! delta_* does not have the same meaning here as in the markers context
      # not the same meaning
        delta_y = y2 - y1
        delta_x = x2 - x1

        distanceToPoint2 = sqrt(delta_x**2 + delta_y**2)
        bearingToPoint2 = degrees(atan2(delta_y, delta_x))

        dest_point2 = distance.distance(meters=distanceToPoint2).destination(dest_point1, bearingToPoint2)
        dest_latitude2 = dest_point2.latitude
        dest_longitude2 = dest_point2.longitude
        dest_coord2 = QtPositioning.QGeoCoordinate(dest_latitude2, dest_longitude2)

        popupText = f"""{pipe.source} - {pipe.dest}m\nlength: {distanceToPoint2}"""
#diameter: {pipe.diameter if pipe.diameter > 0 else ''}"""

        self.segmentmodel.appendSegment({"start": dest_coord1, "end": dest_coord2, "text": popupText})


class MarkerModel(QtCore.QAbstractListModel):
    PositionRole, SourceRole, TextRole = range(QtCore.Qt.UserRole, QtCore.Qt.UserRole + 3)

    def __init__(self, parent=None):
        super(MarkerModel, self).__init__(parent)
        self._markers = []

    def clear(self):
        self._markers = []
        self.layoutChanged.emit()
        
    def rowCount(self, parent=QtCore.QModelIndex()):
        return len(self._markers)

    def data(self, index, role=QtCore.Qt.DisplayRole):
        if 0 <= index.row() < self.rowCount():
            if role == MarkerModel.PositionRole:
                return self._markers[index.row()]["position"]
            elif role == MarkerModel.SourceRole:
                return self._markers[index.row()]["source"]
            elif role == MarkerModel.TextRole:
                return self._markers[index.row()]["text"]
        return QtCore.QVariant()

    def roleNames(self):
        return {MarkerModel.PositionRole: b"position_marker", MarkerModel.SourceRole: b"source_marker", MarkerModel.TextRole: b"text_marker"}

    @pyqtSlot(str, float, float, float)
    def appendMarker(self, marker):
        self.beginInsertRows(QtCore.QModelIndex(), self.rowCount(), self.rowCount())
        self._markers.append(marker)
        self.endInsertRows()


class SegmentModel(QtCore.QAbstractListModel):
    StartPositionRole, EndPositionRole, TextRole = range(QtCore.Qt.UserRole, QtCore.Qt.UserRole + 3)

    def __init__(self, parent=None):
        super(SegmentModel, self).__init__(parent)
        self._segments = []

    def clear(self):
        self._segments = []
        self.layoutChanged.emit()

    def rowCount(self, parent=QtCore.QModelIndex()):
        return len(self._segments)

    def data(self, index, role=QtCore.Qt.DisplayRole):
        if 0 <= index.row() < self.rowCount():
            if role == SegmentModel.StartPositionRole:
                return self._segments[index.row()]["start"]
            elif role == SegmentModel.EndPositionRole:
                return self._segments[index.row()]["end"]
            elif role == MarkerModel.TextRole:
                return self._segments[index.row()]["text"]
        return QtCore.QVariant()

    def roleNames(self):
        return {
            SegmentModel.StartPositionRole: b"start_position_segment",
            SegmentModel.EndPositionRole: b"end_position_segment",
            SegmentModel.TextRole: b"text_segment"
        }

    @pyqtSlot(float, float, float, float)
    def appendSegment(self, segment):
        self.beginInsertRows(QtCore.QModelIndex(), self.rowCount(), self.rowCount())
        self._segments.append(segment)
        self.endInsertRows()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()

    sys.exit(app.exec_())
