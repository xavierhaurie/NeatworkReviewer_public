import sys
from PyQt5 import QtCore, QtPositioning
from PyQt5.QtCore import QUrl, pyqtSlot
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QAction, QToolBar, QFileDialog, QInputDialog
from PyQt5.QtQuick import QQuickView
from PyQt5.QtCore import Qt
from geopy import distance, Point
from math import sqrt, atan2, degrees
from Network import Network
from NetworkExport import NetworkExport
from NetworkEditor import NetworkEditor
from SimViewer import SimViewer
from widgets import ModalAlert 
import logging
from PyQt5.QtCore import QObject, pyqtProperty, pyqtSignal


# Configure logging
logging.basicConfig(
    filename="NWReviewer.log",  # Log file name
    level=logging.INFO,         # Log level
    format="%(asctime)s - %(levelname)s - %(message)s"  # Log format
)
logging.info("=========================================================")
logging.info("NeatWork Reviewer application started")
logging.info("")


class MainWindow(QMainWindow):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        logging.info("Initializing MainWindow")

        # get rid of the annoying question mark in the titel bar of popup dialogs
        QApplication.setAttribute(Qt.ApplicationAttribute.AA_DisableWindowContextHelpButton)

        self.setWindowTitle("NeatWork Reviewer")
        self.setGeometry(100, 100, 900, 700)
        # start at the North Pole
        self.ref_latitude = 0.0
        self.ref_longitude = 0.0

        # Create the menu bar
        # menu_bar = self.menuBar()
        # file_menu = menu_bar.addMenu("File")
        
        open_action = QAction("Open...", self)
        open_action.triggered.connect(self.open_file)
        # file_menu.addAction(open_action)
        
        set_reference_action = QAction("Reference coordinates", self)
        set_reference_action.triggered.connect(self.set_reference_coordinates)
        # file_menu.addAction(center_action)

        clear_action = QAction("Clear", self)
        clear_action.triggered.connect(self.clear)
        # file_menu.addAction(clear_action)
        
        center_action = QAction("Re-Center", self)
        center_action.triggered.connect(self.recenter)
        # file_menu.addAction(center_action)

        export_action = QAction("Export to Shapes...", self)
        export_action.triggered.connect(self.export_to_shapes)
        # file_menu.addAction(open_action)
       
        improve_action = QAction("Improve design...", self)
        improve_action.triggered.connect(self.improve_design)
        # file_menu.addAction(open_action)
       
        plots_action = QAction("Simulation results...", self)
        plots_action.triggered.connect(self.show_plots)
        # file_menu.addAction(open_action)
       
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(QApplication.instance().quit)
        # file_menu.addAction(quit_action)

        # Create the toolbar
        toolbar = QToolBar("Main Toolbar")
        self.addToolBar(toolbar)
        toolbar.addAction(open_action)
        toolbar.addAction(set_reference_action)
        toolbar.addAction(clear_action)
        toolbar.addAction(center_action)
        toolbar.addAction(export_action)
        toolbar.addAction(improve_action)
        toolbar.addAction(plots_action)
        toolbar.addAction(quit_action)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        self.layout = QVBoxLayout(central_widget)

        # Create the QML map view
        self.markermodel = MarkerModel(self)
        self.segmentmodel = SegmentModel(self)
        self.coordinate_manager = CoordinateManager()

        self.map_view = QQuickView()      
        self.map_view.setWidth(900)
        self.map_view.setHeight(900)  
        self.map_view.rootContext().setContextProperty("markermodel", self.markermodel)
        self.map_view.rootContext().setContextProperty("segmentmodel", self.segmentmodel)
        self.map_view.rootContext().setContextProperty("coordinate_manager", self.coordinate_manager)
        self.map_view.setSource(QUrl("NWReviewer.qml"))
        self.map_container = QWidget.createWindowContainer(self.map_view)
        self.layout.addWidget(self.map_container)

 
    def set_reference_coordinates(self):
        self.ref_latitude, ok = QInputDialog().getDouble(self, "Reference coordinates", "Enter a value for the reference latitude:", self.ref_latitude, -90, 90.0, 10)
        if not ok: return        
        self.ref_longitude, ok = QInputDialog().getDouble(self, "Reference coordinates", "Enter a value for the reference longitude:", self.ref_longitude, -180, 180.0, 10)
        if not ok: return
        self.coordinate_manager.latitude = self.ref_latitude
        self.coordinate_manager.longitude = self.ref_longitude
        
        self.ref_point = Point(self.ref_latitude, self.ref_longitude)


    def recenter(self):
        # the following seems like it works..
        self.map_view.setSource(QUrl("NWReviewer.qml"))


    def open_file(self, content):
        content = None
        options = QFileDialog.Options()
        file_name, _ = QFileDialog.getOpenFileName(self, "Open NeatWork Topographic or Design File", "", "NeatWork Design or Topography Files (*.tpo *.dsg *.sim);;All Files (*)", options=options)
        if file_name:
            with open(file_name, 'r') as file:
                content = file.read()
        file_extension = file_name.split('.')[-1]
        # band-aid for not opening a file meant for design improvement
        if 'SF' in file_name:
            self.alert = ModalAlert(f"Cannot improve an already improved design.")
            self.alert.exec()
        else:
            file_name_root = '.'.join(file_name[0:-2])
            self.load_network_from_text(content, file_name_root, file_extension)


    def load_network_from_text(self, content, file_name_root, file_extension):
        logging.info("in load_network_from_text()")

        # parse the data, for any file type (.tpo, .dsg, .sim)
        self.network = Network(file_name_root, file_extension)
        self.network.parse(content, self.ref_point)
        # logging.info("\nParsed data:")
        # logging.info(parser.to_string())
        self.update_view(self.network.nodes, self.network.pipes)


    def update_view(self, nodes, pipes):
        
        for key in nodes.keys():
            self.add_marker(nodes[key])

        for segment in pipes:
            ### TODO: decide how to handle the redundancy of the pipe length -- also found by looking at delta of node positions 
            ### handle "composite" pipes (2 pipes of different lengths connected in series)
            self.add_segment(segment, nodes[segment.source], nodes[segment.dest])
        

    def export_to_shapes(self):        
        dlg = QInputDialog(self)
        dlg.setInputMode(QInputDialog.TextInput)
        dlg.setLabelText("Shape files' core name:")
        dlg.setWindowTitle("Export to shape files")
        dlg.setTextValue(self.network.file_name_root)
        dlg.setFixedSize(300, 150)
        ok = dlg.exec_()
        if not ok:
            pass
        else:
            core_file_name = dlg.textValue()

            message = NetworkExport.to_shape_files(self.network, core_file_name)
            if message: self.alert = ModalAlert(f"{message}")
            else: self.alert(ModalAlert(f"An error occurred and no files were saved."))
            self.alert.exec()
            

    def improve_design(self):  # default value of 1.0 means no change
        sf, ok = QInputDialog().getDouble(self, "Safety Factor (SF)", "Enter a value for the safety factor (SF):", 1.2, 0, 1000.00, 2)
        if not ok: return
        self.network.height_safety_factor = sf
        
        # leaves the file on disk the same).
        logging.info("========================================================")
        logging.info("original network:")
        text_orig = NetworkExport.to_string(self.network)
        # log the original design
        logging.info(text_orig)

        # TODO get sf value from user
        NetworkEditor.improve_design(self.network, sf)
        
        # log the improved design
        logging.info("========================================================")
        logging.info("improved network:")
        text_sf = NetworkExport.to_string_improved(self.network)
        logging.info(text_sf)
        logging.info("========================================================")
        
        # update the map (it's not visible at first, but we need to set the values 
        # that will appear in the popups now)
        self.clear()
        self.update_view(self.network.nodes, self.network.pipes)

        # save to a file
        proposed_filename = f"data_export/{self.network.file_name_root}_SF{sf:.3}.{self.network.file_extension}"
        options = QFileDialog.Options()
        options |= QFileDialog.DontUseNativeDialog
        file_name, _ = QFileDialog.getSaveFileName(self, "Save File", proposed_filename, "All Files(*);;Text Files(*.txt)", options=options)
        if file_name:
            with open(file_name, 'w') as f:
                f.write(text_sf)
                f.close
            self.alert = ModalAlert(f"{file_name} was saved.")
            self.alert.exec()
        else:
            pass # nothing to do, most likely the user clicked Cancel
            

    # show plots
    def show_plots(self):
        
        options = QFileDialog.Options()
        root_file, _ = QFileDialog.getOpenFileName(self, "Select any of the simulation results files", "", "Simulation results files (*.sim*.csv)", options=options)
        if root_file:
            logging.info(f"File selected: {root_file}")
            sim_file_root_path = '.'.join(root_file.split('.')[0:-2])
            self.simViewer = SimViewer(sim_file_root_path)
            self.simViewer.show_aggregate_plots(self)


    # clear
    def clear(self):
        self.markermodel.clear()
        self.segmentmodel.clear()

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

        node_text = f"{node.height}m ({node.improve_height:.2d}m)" if (node.improve_height != node.height) else f"{node.height}m"
        popupText = f"""{node.name}
h: {node_text}
pos: {node.delta_x}m, {node.delta_y}m
lat: {node.coord.latitude():.6f} deg
lon: {node.coord.longitude():.6f} deg"""
        
        self.markermodel.appendMarker({"position": node.coord , "source": source, "text": popupText})


    def add_segment(self, pipe, source, dest):

        # This calculation ignores the fact that the earth is round (elipsoid, really)
       
        x1 = source.delta_x
        y1 = source.delta_y
        x2 = dest.delta_x
        y2 = dest.delta_y
        
        original_point = self.ref_point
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

        popupText = f"""{pipe.source} - {pipe.dest}\nlength: {distanceToPoint2:.1f}m"""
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


class CoordinateManager(QObject):
    coordinatesChanged = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._latitude = 0.0
        self._longitude = 0.0

    @pyqtProperty(float, notify=coordinatesChanged)
    def latitude(self):
        return self._latitude

    @latitude.setter
    def latitude(self, value):
        if self._latitude != value:
            self._latitude = value
            self.coordinatesChanged.emit()

    @pyqtProperty(float, notify=coordinatesChanged)
    def longitude(self):
        return self._longitude

    @longitude.setter
    def longitude(self, value):
        if self._longitude != value:
            self._longitude = value
            self.coordinatesChanged.emit()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    window.set_reference_coordinates()

 
# temporary, for saving time spent manually testing    
text_content = """!Nodes
Source,0.0,0.0,0.0,0.0,0.0,0
A,-5.0,0.0,0.0,500.0,0.0,1
B,-15.0,-800.0,300.0,0.0,0.0,1
C,-20.0,-800.0,-300.0,0.0,0.0,1
P2,-16.0,-800.0,350.0,0.0,0.0,1
P3,-25.0,-1000.0,-300.0,0.0,0.0,1
P2_a,-19.0,-1200.0,400.0,0.00613021,0.0056,2
P2_b,-17.0,-1200.0,350.0,0.00613021,0.0056,2
P2_c,-55.0,-1200.0,300.0,0.00613021,0.0056,2
P3_a,-60.0,-1200.0,-200.0,0.00360937,0.0037,2
P3_b,-65.0,-1200.0,-400.0,0.00360937,0.0037,2
P1,-22.0,-900.0,250.0,0.00442978,0.0044,2
P4,-50.0,-800.0,-400.0,0.0025316,0.0024,2
!Pipes
A,C,70.0,70.0,D001,0.0,0,N
A,B,50.0,50.0,D001,0.0,0,N
P2,P2_b,1.0,1.0,D001,0.0,0,N
P2,P2_c,1.0,1.0,D001,0.0,0,N
Source,A,20.0,20.0,D001,0.0,0,N
C,P3,9.0,9.0,D001,0.0,0,N
B,P1,12.0,12.0,D001,0.0,0,N
B,P2,8.0,8.0,D001,0.0,0,N
P3,P3_b,1.0,1.0,D001,0.0,0,N
P2,P2_a,1.0,1.0,D001,0.0,0,N
C,P4,11.0,11.0,D001,0.0,0,N
P3,P3_a,1.0,1.0,D001,0.0,0,N
!Default properties
limitbudget,1000000000.0
faucetcoef,2e-08
orifcoef,0.59
opentaps,0.28
pipelength,6.0
watertemp,20.0
servicequal,0.95
seuil,0.06
targetflow,0.12
!loadfactor
P3,1.82,0
P3_a,1.0,0
P3_b,1.0,0
P4,1.0,0
A,3.98,0
P2_a,1.0,0
P2_b,1.0,0
P2_c,1.0,0
Source,3.98,0
P2,2.29,0
C,2.29,0
P1,1.0,0
B,2.74,0
!Diameters
D003,C,30.0,30.0,126.0,70.0,1,0.0015,N
D002,B,30.0,30.0,90.0,70.0,1,0.0015,N
D001,A,30.0,30.0,85.0,70.0,1,0.0015,N
D008,H,30.0,30.0,1315.0,70.0,1,0.0015,N
D007,G,30.0,30.0,974.0,70.0,1,0.0015,N
D006,F,30.0,30.0,580.0,70.0,1,0.0015,N
D005,E,30.0,30.0,391.0,70.0,1,0.0015,N
D004,D,30.0,30.0,277.0,70.0,1,0.0015,N
!Orifices
!properties
"""

window.load_network_from_text(text_content, 'auto_test_data', 'tpo')

sys.exit(app.exec_())
