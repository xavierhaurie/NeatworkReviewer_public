import sys
from PyQt5 import QtCore, QtPositioning
from PyQt5.QtCore import QUrl, pyqtSlot
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QSplitter, QAction, QToolBar, QFileDialog, QTextEdit, QInputDialog
from PyQt5.QtQuick import QQuickView
from PyQt5.QtCore import Qt
from geopy import distance, Point
from math import sqrt, atan2, degrees
from Network import Network
from NetworkExport import NetworkExport
from NetworkEditor import NetworkEditor
from widgets import DisplayTextWindow 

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
        self.setGeometry(100, 100, 900, 900)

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
        self.layout = QVBoxLayout(central_widget)

        # Create the QML map view
        self.markermodel = MarkerModel(self)
        self.segmentmodel = SegmentModel(self)
        self.map_view = QQuickView()      
        self.map_view.setWidth(900)
        self.map_view.setHeight(900)  
        self.map_view.rootContext().setContextProperty("markermodel", self.markermodel)
        self.map_view.rootContext().setContextProperty("segmentmodel", self.segmentmodel)
        self.map_view.setSource(QUrl("NWReviewer.qml"))
        self.map_container = QWidget.createWindowContainer(self.map_view)
        self.layout.addWidget(self.map_container)


    def open_file(self, content):
        content = None
        options = QFileDialog.Options()
        file_name, _ = QFileDialog.getOpenFileName(self, "Open NeatWork Topographic or Design File", "", "NeatWork Design or Topography Files (*.tpo *.dsg *.sim);;All Files (*)", options=options)
        if file_name:
            with open(file_name, 'r') as file:
                content = file.read()
        file_extension = file_name.split('.')[-1]
        self.load_network_from_text(content, file_extension)


    def load_network_from_text(self, content, file_extension):
        print("in load_network_from_text()")

        # parse the data, for any file type (.tpo, .dsg, .sim)
        self.network = Network(content, file_extension)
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
        sf, ok = QInputDialog().getDouble(self, "Safety Factor (SF):", "Enter a number:", 1.2, 0, 1000.00, 2)
        if not ok: raise Exception("Did not get a valid numeric value for the safety factor")

        # display the value in the UI
        # self.doubleLabel.setText("Safety Factor: {}".format(sf))
            
        # robust_network = copy.deepcopy(self.network)  # this does not work. Clobber the network in memory for now (but 
        # leaves the file on disk the same).
        print("========================================================")
        print("original network:")
        text_orig = NetworkExport.to_string(self.network)
        # Create and show the dialog
        # save a reference to the window in the main window, otherwise it will get garbage-collected
        self.dialog_orig = DisplayTextWindow(text_orig, "Original network", 100)
        self.dialog_orig.show()
        # output to console for debugging
        print(text_orig)

        # TODO get sf value from user
        NetworkEditor.robustify(self.network, sf)
        print("========================================================")
        print("Robustified network:")
        text_sf = NetworkExport.to_string(self.network)
        # save a reference to the window in the main window, otherwise it will get garbage-collected
        self.dialog_sf = DisplayTextWindow(text_sf, f"Robustified network, SF = {sf}", 500)
        self.dialog_sf.show()
        # output to console for debugging
        print(text_sf)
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

 
    # temporary, for saving time spent manually testing
    
test_content = """
!Nodes
Source,0.0,0.0,0.0,0.0,0.0,0
A,-10.0,100,20,0.0,0.0,1
B,-15.0,30,45,0.0,0.0,1
C,-20.0,-200,300,0.0,0.0,1
P2,-9.0,-500,340,0.0,0.0,1
P3,-18.0,400,1000,0.0,0.0,1
P2_a,-9.0,40,-960,0.00613021,0.0056,2
P2_b,-9.0,45,-1300,0.00613021,0.0056,2
P2_c,-9.0,10,-500,0.00613021,0.0056,2
P3_a,-18.0,12,-530,0.00360937,0.0037,2
P3_b,-18.0,-320,-100,0.00360937,0.0037,2
P1,-12.0,400,400,0.00442978,0.0044,2
P4,-50.0,500,500,0.0025316,0.0024,2
!Pipes
Source,A,20.0,20.0,D001,0.0,0,N
A,B,50.0,50.0,D001,0.0,0,N
A,C,70.0,70.0,D001,0.0,0,N
B,P2,8.0,8.0,D001,0.0,0,N
C,P3,9.0,9.0,D001,0.0,0,N
P2,P2_a,1.0,1.0,D001,0.0,0,N
P2,P2_b,1.0,1.0,D001,0.0,0,N
P2,P2_c,1.0,1.0,D001,0.0,0,N
P3,P3_a,1.0,1.0,D001,0.0,0,N
P3,P3_b,1.0,1.0,D001,0.0,0,N
B,P1,12.0,12.0,D001,0.0,0,N
C,P4,11.0,11.0,D001,0.0,0,N
!Default properties
servicequal,0.95
limitbudget,1.0E9
pipelength,6.0
faucetcoef,2.0E-8
watertemp,20.0
targetflow,0.12
seuil,0.06
opentaps,0.28
orifcoef,0.59
!loadfactor
P1,1.0,0
C,2.29,0
B,2.74,0
A,3.98,0
Source,3.98,0
P2_c,1.0,0
P2_b,1.0,0
P2_a,1.0,0
P4,1.0,0
P3_b,1.0,0
P3,1.82,0
P3_a,1.0,0
P2,2.29,0
!Diameters
D003,C,30.0,0.032,126.0,70.0,1,0.0015,N
D002,B,30.0,0.025,90.0,70.0,1,0.0015,N
D001,A,30.0,0.02,85.0,70.0,1,0.0015,N
D008,H,30.0,0.2,1315.0,70.0,1,0.0015,N
D007,G,30.0,0.15,974.0,70.0,1,0.0015,N
D006,F,30.0,0.1,580.0,70.0,1,0.0015,N
D005,E,30.0,0.075,391.0,70.0,1,0.0015,N
D004,D,30.0,0.05,277.0,70.0,1,0.0015,N
!Orifices
Global average,-,-,0.1336,-,?,4.19,0,0,-1
P1,43,0.1058,0.1305,0.1607,12.49,0,0,0,-1
P2_1,39,0.134,0.1701,0.1961,11.94,0,0,0,-1
P2_2,25,0.0895,0.1199,0.1515,15.61,20,0,0,-1
P2_3,9,0.0755,0.1006,0.1178,14.31,44.44,0,0,-1
P3_1,49,0.1263,0.1403,0.1521,5.41,0,0,0,-1
P3_2,11,0.1086,0.1255,0.1354,6,0,0,0,-1
P4,39,0.1045,0.1109,0.1149,2.4,0,0,0,-1
P1,43,0.1058,0.1133,0.1178,0.1284,0.1407,0.1589,0.1607,N,N
P2_1,39,0.134,0.1356,0.1495,0.1748,0.1848,0.1961,0.1961,N,N
P2_2,25,0.0895,0.099,0.1082,0.1107,0.1402,0.1429,0.1515,N,N
P2_3,9,0.0755,0.0755,0.0925,0.1081,0.1103,0.1178,0.1178,N,N
P3_1,49,0.1263,0.1299,0.1341,0.1414,0.1471,0.148,0.1521,N,N
P3_2,11,0.1086,0.1154,0.1209,0.1297,0.1305,0.1305,0.1354,N,N
P4,39,0.1045,0.1079,0.1087,0.1099,0.1127,0.1149,0.1149,N,N
Source -> A,100,1.11,1.94,-1
A -> B,100,0.67,1.24,-1
A -> C,100,0.44,1.11,-1
B -> P2,100,0.49,1.13,-1
C -> P3,100,0.31,0.86,-1
B -> P1,43,0.42,0.51,-1
P2 -> P2_1,39,0.54,0.62,-1
P2 -> P2_2,25,0.38,0.48,-1
P2 -> P2_3,9,0.32,0.38,-1
P3 -> P3_1,49,0.45,0.48,-1
P3 -> P3_2,11,0.4,0.43,-1
C -> P4,39,0.35,0.37,-1
Source,0,0,0
A,5.54,8.13,10
B,7.3,11.1,15
C,10.54,16.66,20
P2,0.99,5.22,9
P3,8.22,15.16,18
P1,-0,6.84,12
P2_a,-0,6.54,9
P2_b,-0,6.98,9
P2_c,-0,8.19,9
P3_a,-0,12.66,18
P3_b,-0,16.02,18
P4,-0,30.5,50
!properties
typeorifice,commercial,N
maxcriticalflow,0.3,N
simopentaps,0.4,N
typesimu,random,N
mincriticalflow,0.1,N
nbsim,100,N
targetflow,0.2,N
"""

window.load_network_from_text(test_content, 'sim')

sys.exit(app.exec_())
