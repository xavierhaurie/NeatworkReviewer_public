import sys
import os
from PyQt5 import QtCore, QtPositioning
from PyQt5.QtCore import QUrl, pyqtSlot
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QAction, QToolBar, QFileDialog, QInputDialog, QDialog
from PyQt5.QtQuick import QQuickView
from PyQt5.QtCore import Qt
from geopy import distance, Point
from math import sqrt, atan2, degrees
from Network import Network
from NetworkExport import NetworkExport
from NetworkEditor import NetworkEditor
from SimViewer import SimViewer
from widgets import ModalAlert, CoordinateDialog 
import logging
from PyQt5.QtCore import QObject, pyqtProperty, pyqtSignal


# Configure logging
logging.basicConfig(
    filename="NWReviewer.log",  # Log file name
    level=logging.DEBUG,         # Log level
    format="%(asctime)s - %(levelname)s - %(message)s"  # Log format
)
logging.info("=========================================================")
logging.info("NeatWork Reviewer application started")
logging.info("")


class MainWindow(QMainWindow):

    
    def __init__(self, *args, **kwargs):

        logging.info("Initializing MainWindow")

        super().__init__(*args, **kwargs)

        logging.info("Setting up the GUI")

        # get rid of the annoying question mark in the titel bar of popup dialogs
        QApplication.setAttribute(Qt.ApplicationAttribute.AA_DisableWindowContextHelpButton)

        self.setGeometry(100, 100, 900, 700)
 
        # Create the menu bar
        # menu_bar = self.menuBar()
        # file_menu = menu_bar.addMenu("File")
        
        self.open_action = QAction("Open...", self)
        self.open_action.triggered.connect(self.open_file__)
        # file_menu.addAction(open_action)
        
        self.set_reference_action = QAction("Set Reference coordinates", self)
        self.set_reference_action.triggered.connect(self.set_reference_coordinates__)
        # file_menu.addAction(center_action)

        self.clear_action = QAction("Clear", self)
        self.clear_action.triggered.connect(self.clear_map__)
        # file_menu.addAction(clear_action)
        
        self.center_action = QAction("Re-Center", self)
        self.center_action.triggered.connect(self.recenter__)
        # file_menu.addAction(center_action)

        self.export_action = QAction("Export to GIS...", self)
        self.export_action.triggered.connect(self.export_to_shapes__)
        # file_menu.addAction(open_action)
       
        self.improve_action = QAction("Improve design...", self)
        self.improve_action.triggered.connect(self.improve_design__)
        # file_menu.addAction(open_action)
       
        self.plots_action = QAction("View simulation results...", self)
        self.plots_action.triggered.connect(self.show_plots__)
        # file_menu.addAction(open_action)
       
        self.quit_action = QAction("Quit", self)
        self.quit_action.triggered.connect(self.quit__)
        # file_menu.addAction(quit_action)

        # Create the toolbar
        toolbar = QToolBar("Main Toolbar")
        self.addToolBar(toolbar)
        toolbar.addAction(self.open_action)
        toolbar.addAction(self.set_reference_action)
        toolbar.addAction(self.clear_action)
        toolbar.addAction(self.center_action)
        toolbar.addAction(self.export_action)
        toolbar.addAction(self.improve_action)
        toolbar.addAction(self.plots_action)
        toolbar.addAction(self.quit_action)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        self.layout = QVBoxLayout(central_widget)
        self.show()

        logging.info("Setting up the map and its data models")

        self.init_or_clear_network() 
        self.init_or_clear_reference_coords()
        self.init_map_data_model()
        self.init_map_widget()
        # self.update_window_title()
        self.activate_menu_bar_items()
        self.set_reference_coordinates__() # will call self.activate_menu_bar_items() and update_view()


    def init_map_data_model(self):

        logging.info("Initializaing the map data model")

        self.coordinate_manager = CoordinateManager()
        self.coordinate_manager.latitude = 0.0
        self.coordinate_manager.longitude = 0.0
        self.markermodel = MarkerModel(self)
        self.segmentmodel = SegmentModel(self)
        

    def init_map_widget(self):

        logging.info("Creating the map widget")

        self.map_view = QQuickView()      
        self.map_view.rootContext().setContextProperty("coordinate_manager", self.coordinate_manager)
        self.map_view.rootContext().setContextProperty("markermodel", self.markermodel)
        self.map_view.rootContext().setContextProperty("segmentmodel", self.segmentmodel)
        self.map_view.setSource(self.qml_source('NWReviewer.qml'))
        self.map_container = QWidget.createWindowContainer(self.map_view)
        self.layout.addWidget(self.map_container)      


    def clear_map__(self):

        logging.info("clear the map when called from ui")

        # maybe we can remember the coordinates that we started with when the user entered them in the UI
        self.clear_map()

        self.update_window_title()
        self.activate_menu_bar_items()

        # self.set_reference_coordinates()


    def clear_map(self):

        logging.info("clearing markers and segments from map")

        self.markermodel.clear()
        self.segmentmodel.clear()
        # keep the reference coordinates as they are
        
        # if self.map_view:
        #     # self.map_view.setSource(self.qml_source('NWReviewer.qml'))
        #     object = self.map_view.rootObject().findChild(QObject, "trigger_viewport_fit")
        #     object.start()
        #     self.update_view()
      
    
    def init_or_clear_network(self):

        logging.info("setting up an empty network")

        self.file_name = None
        self.network = Network('empty', '---')
        
        # self.coordinate_manager.latitude = 0.0
        # self.coordinate_manager.longitude = 0.0


    # NOT USED
    def init_or_clear_reference_coords(self):

        logging.info("Initialize/clear the reference coordinates")
        
        self.ref_latitude = 0.0
        self.ref_longitude = 0.0
        self.ref_azimuth = 0.0
        

    def set_reference_coordinates__(self):

        logging.info("Interactively setting new reference coordinates, called from UI")
        
        dialog = CoordinateDialog(self.ref_latitude, self.ref_longitude, self.ref_azimuth)
        success = dialog.exec()

        if success:
            new_latitude, new_longitude, new_azimuth = dialog.getValues()
            self.ref_latitude = new_latitude
            self.ref_longitude = new_longitude
            self.ref_azimuth = new_azimuth
            self.coordinate_manager.latitude = self.ref_latitude
            self.coordinate_manager.longitude = self.ref_longitude
            self.ref_point = Point(self.ref_latitude, self.ref_longitude)
            logging.info(f"set reference coordinates: {self.ref_point.latitude}, {self.ref_point.longitude}, azymuth {self.ref_azimuth}")
            self.clear_map()
            self.add_elements_to_map()
            self.update_window_title()

        # self.activate_menu_bar_items()


    def add_elements_to_map(self):

        logging.info("update the map with new nodes and pipes:")

        if len(self.network.nodes.keys()) > 0:
            
            logging.info(f"first node: {list(self.network.nodes.keys())[0]}")
        
        else:
            
            logging.info("empty node list")
        
        if len(self.network.pipes) > 0:
            
            logging.info(f"first segment: {list(self.network.pipes)[0]}")
        
        else:
            
            logging.info("empty segment list")
        
        for key in self.network.nodes.keys():
            logging.debug(f"adding node '{key}'  -  {self.network.nodes[key]}")
            self.add_marker(self.network.nodes[key])
        
        logging.info(f"{len(self.network.nodes)} markers added")

        for key in self.network.pipes.keys():
            segment = self.network.pipes[key]
            logging.debug(f"adding segment '{key}'  -  {segment}")
            ### TODO: decide how to handle the redundancy of the pipe length -- also found by looking at delta of node positions 
            ### handle "composite" pipes (2 pipes of different lengths connected in series)
            self.add_segment(segment, self.network.nodes[segment.pred], self.network.nodes[segment.succ])
        
        logging.info(f"{len(self.network.pipes)} segments added")
        

    def update_window_title(self):

        logging.info("Updating the UI window title")

        ref_coords_str = f"reference: latitude = {self.ref_latitude}, longitude = {self.ref_longitude}, azimuth = {self.ref_azimuth}"
        if self.file_name:
            title = f"NeatWork Reviewer  -  {self.file_name.split('/')[-1]} - {ref_coords_str}"
            self.setWindowTitle(title)
            logging.info(f"set window title to {title}")
        else:
            title = f"NeatWork Reviewer  -  No network loaded - {ref_coords_str}"
            self.setWindowTitle(title)
            logging.info(f"set window title to {title}")
 

    def activate_menu_bar_items(self):

        logging.info("Setting the status of the menu bar items")

        self.open_action.setEnabled(True)
        self.set_reference_action.setEnabled(True)
        self.plots_action.setEnabled(True)
        if (self.file_name != None):
            self.clear_action.setEnabled(True)
            self.center_action.setEnabled(True)
            self.export_action.setEnabled(True)
            self.improve_action.setEnabled(True)
        else:
            self.clear_action.setEnabled(False)
            self.center_action.setEnabled(False)
            self.export_action.setEnabled(False)
            self.improve_action.setEnabled(False)
        

    def recenter__(self):

        logging.info("re-centering the map")

        object = self.map_view.rootObject().findChild(QObject, "trigger_viewport_fit")
        object.start()


    def open_file__(self):

        logging.info(f"Interactively opening file")

        content = None
        options = QFileDialog.Options()
        file_name, _ = QFileDialog.getOpenFileName(self, "Open NeatWork Topographic or Design File", "", "NeatWork Design or Topography Files (*.tpo *.dsg *.sim);;All Files (*)", options=options)
        if file_name:
            with open(file_name, 'r') as file:
                
                logging.info(f"opened {file_name}")
                content = file.read()
                
                logging.info("file content was read in:")
                logging.info(f"first 100 characters: {content[0:99]}")
        else:
            
            logging.info("file name not captured. Aborting loading a file.")
            
            return
        
        self.clear_map()
        self.init_or_clear_network()
        self.file_name = file_name
        file_name, file_extension = os.path.splitext(file_name)
        file_name_root = (file_name).split('/')[-1]  
        
        logging.info(f"file name extension: {file_extension}")
        logging.info(f"file name root: {file_name_root}")
        
        self.load_network_from_text(content, file_name_root, file_extension)
        self.update_window_title()
        self.activate_menu_bar_items()


    def load_network_from_text(self, content, file_name_root, file_extension):
        
        logging.info(f"parsing file content, with reference coordinates {self.ref_point}")
        logging.info("create an empty network")
        
        self.network = Network(file_name_root, file_extension)
        
        logging.info("parsing the content into network elements (nodes, pipes, etc.)")

        # parse the data, for any file type (.tpo, .dsg, .sim)
        try:
            self.network.parse(content)
        except ValueError as e:
            
            logging.error(f"Error parsing network data: {e}")
            
            print(f"Error parsing network data:\n{e}")
            
            self.alert = ModalAlert(f"Error parsing network data:\n{e}")
            self.alert.exec()
            sys.exit(1)
        except Exception as e:
            
            logging.error(f"Error parsing network data: {e}")
            
            print(f"Error parsing network data:\n{e}")
            
            self.alert = ModalAlert(f"Error parsing network data:\n{e}")
            self.alert.exec()
            sys.exit(1)
        
        logging.info("network parsed successfully")
        
        self.add_elements_to_map()


    def export_to_shapes__(self):   
        
        logging.info("exporting to shape files") 

        try:

            if len(self.network.nodes.keys()) == 0:

                logging.info("tried to export an empty network")

                self.alert = ModalAlert("tried to export an empty network.")
                self.alert.exec()

            else:

                logging.info("interactively setting file name")



                # proposed_filename = f"data_export/{self.network.file_name_root}_SF{sf:.3}{self.network.file_extension}"
                # options = QFileDialog.Options()
                # options |= QFileDialog.DontUseNativeDialog
                # file_name, _ = QFileDialog.getSaveFileName(self, "Save File", proposed_filename, "All Files(*);;Text Files(*.txt)", options=options)
                # if file_name:
                #     with open(file_name, 'w') as f:
                #         f.write(text_sf)
                #         f.close
                #     self.file_name = file_name
                #     self.alert = ModalAlert(f"{file_name} was saved.")
                #     self.alert.exec()
                #     # update the map (it's not visible at first, but we need to set the values 
                #     # that will appear in the popups now)
                #     self.add_elements_to_map()
                # else:
                #     pass # nothing to do, most likely the user clicked Cancel
         



                dlg = QInputDialog(self)
                dlg.setInputMode(QInputDialog.TextInput)
                dlg.setLabelText("Shape files' core name:")
                dlg.setWindowTitle("Export to shape files")
                dlg.setTextValue(self.network.file_name_root)
                dlg.setFixedSize(300, 150)
                ok = dlg.exec_()
                if not ok:

                    logging.error("Shapes file name wasn't captured")

                    self.alert = ModalAlert("Shapes file name wasn't captured, export aborted")
                    self.alert.exec()

                else:

                    core_file_name = dlg.textValue()

                    logging.info(f"setting shapes file core name to {core_file_name}")
                    
                    message = NetworkExport.to_shape_files(self.network, core_file_name)
                   
                    if message: 
                        
                        logging.info(f"result message of exporting network to shapes: {message}")
                        
                        self.alert = ModalAlert(f"{message}")
                        self.alert.exec()
                    
                    else:
                        
                        logging.info(f"an error occurred and no shapes files were saved")
                        
                        self.alert = ModalAlert(f"An error occurred and no files were saved.")
                        self.alert.exec()
                    

        except Exception as e:
            
            logging.info(f"export to shape files failed because:\n{e}")

            self.alert = ModalAlert(f"An error occurred and no files were saved:\n{e}")
            self.alert.exec()
            

    def improve_design__(self):  # default value of 1.0 means no change
         
        # band-aid for not opening a file meant for design improvement
        if 'SF' in self.file_name:
            self.alert = ModalAlert(f"Cannot improve an already improved design.")
            self.alert.exec()
            return
        sf, ok = QInputDialog().getDouble(self, "Safety Factor (SF)", "Enter a value for the safety factor (SF):", 1.2, 0, 1000.00, 2)
        if not ok: return
        self.network.height_safety_factor = sf
        
        # leaves the file on disk the same).
       
        logging.info("========================================================")
        logging.info("original network:")
        
        text_orig = NetworkExport.to_string(self.network)
        # log the original design
        logging.info(text_orig)

        # IMPORTANT, SIDE EFFECT: modifies self.network in place 
        NetworkEditor.improve_design(self.network, sf)
        
        # log the improved design
        
        logging.info("========================================================")
        logging.info("improved network:")
        
        text_sf = NetworkExport.to_string_improved(self.network)
        
        logging.info(text_sf)
        logging.info("========================================================")
        
        # save to a file
        proposed_filename = f"data_export/{self.network.file_name_root}_SF{sf:.3}{self.network.file_extension}"
        options = QFileDialog.Options()
        options |= QFileDialog.DontUseNativeDialog
        file_name, _ = QFileDialog.getSaveFileName(self, "Save File", proposed_filename, "All Files(*);;Text Files(*.txt)", options=options)
        if file_name:
            with open(file_name, 'w') as f:
                f.write(text_sf)
                f.close
            self.file_name = file_name
            self.alert = ModalAlert(f"{file_name} was saved.")
            self.alert.exec()
            # update the map (it's not visible at first, but we need to set the values 
            # that will appear in the popups now)
            self.add_elements_to_map()
        else:
            pass # nothing to do, most likely the user clicked Cancel
            
        
    # show plots
    def show_plots__(self):
        
        options = QFileDialog.Options()
        root_file, _ = QFileDialog.getOpenFileName(self, "Select any of the simulation results files", "", "Simulation results files (*.sim*.csv)", options=options)
        if root_file:
            
            logging.info(f"File selected: {root_file}")
            
            sim_file_root_path = '.'.join(root_file.split('.')[0:-2])
            self.simViewer = SimViewer(sim_file_root_path)
            self.simViewer.show_aggregate_plots(self)


    def quit__(self, _):

        logging.info("quitting")
        logging.info("")
        
        QApplication.instance().quit()


    # delta_x and delta_y in meters
    def add_marker(self, node):
        
        # calculate the geographic coordinates right away, as we will need them in multiple places
        delta_x = node.delta_x
        delta_y = node.delta_y

        # TODO: do the "correct" calculation instead -- some tpo files seem to refer to (0,0) terrestrial
        # coordinates, with "delta"s of thousands of kilometers
        d = sqrt(delta_x**2 + delta_y**2)
        bearing = degrees(atan2(delta_y, -delta_x))

        # TODO: the 'dest_' prefix is misleading. These variables are not about the destinatio of a pipe
        dest_point = distance.distance(meters=d).destination(self.ref_point, bearing)
        dest_latitude = dest_point.latitude
        dest_longitude = dest_point.longitude
        node.coord = QtPositioning.QGeoCoordinate(dest_latitude, dest_longitude)

        color = 'grey'
        
        logging.debug(f"adding marker to map: {node}")
        
        if node.is_source:
            logging.debug("node is source -- represented as blue")
            color = 'blue'
        elif node.is_faucet:
            logging.debug("node is faucet -- represented as green")
            color = 'green'
        else:
            logging.debug("node is intermediate node -- represented as black")
            color = 'black'

        node_text = f"{node.height:.1f}m ({node.improve_height:.1f}m)" if (node.improve_height != node.height) else f"{node.height:.1f}m"
        popup_text = f"{node.name}\nh: {node_text}"
# pos: {node.delta_x:.1f}m, {node.delta_y:.1f}m"""
        if self.network.file_extension != '.tpo' and node.is_faucet:
            popup_text += f"\norifice = {node.ideal_orifice}m ({node.commercial_orifice}m)"
        logging.debug(f"node coordinates: {node.coord}")
        logging.debug(f"popup text:\n{popup_text}")
        
        self.markermodel.appendMarker({"position": node.coord , "color": color, "text": popup_text})


    def add_segment(self, pipe, pred, succ):

        # This calculation ignores the fact that the earth is round (elipsoid, really)
       
        x1 = pred.delta_x
        y1 = pred.delta_y
        x2 = succ.delta_x
        y2 = succ.delta_y
        
        original_point = self.ref_point
        distanceToPoint1 = sqrt(x1**2 + y1**2)
        bearingToPoint1 = degrees(atan2(y1, -x1))

        dest_point1 = distance.distance(meters=distanceToPoint1).destination(original_point, bearingToPoint1)
        dest_latitude1 = dest_point1.latitude
        dest_longitude1 = dest_point1.longitude
        dest_coord1 = QtPositioning.QGeoCoordinate(dest_latitude1, dest_longitude1)
      
        ### !! delta_* does not have the same meaning here as in the markers context
        delta_y = y2 - y1
        delta_x = x2 - x1

        distanceToPoint2 = sqrt(delta_x**2 + delta_y**2)
        bearingToPoint2 = degrees(atan2(delta_y, -delta_x))

        dest_point2 = distance.distance(meters=distanceToPoint2).destination(dest_point1, bearingToPoint2)
        dest_latitude2 = dest_point2.latitude
        dest_longitude2 = dest_point2.longitude
        dest_coord2 = QtPositioning.QGeoCoordinate(dest_latitude2, dest_longitude2)

        popupText = f"{pipe.pred} - {pipe.succ}\ndistance: {distanceToPoint2:.1f}m"
        ext = self.network.file_extension
        if ext == ".dsg" or ext == ".sim":
            diameter_1 = self.network.diameters[pipe.diameter_id_1].diameter
            popupText += f"\n{pipe.diameter_id_1} : dist = {pipe.length_1}m: , diam = {diameter_1}m"
            if pipe.diameter_id_2 != '0':
                diameter_2 = self.network.diameters[pipe.diameter_id_2].diameter
                popupText += f"\n{pipe.diameter_id_2} : dist = {pipe.length_2}m: , diam = {diameter_2}m"
        self.segmentmodel.appendSegment({"start": dest_coord1, "end": dest_coord2, "text": popupText})


    def qml_source(self, file_name):

        logging.info(f"creating URL object for loading QML file: {file_name}")
        
        current_directory = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(current_directory, file_name)
        q_url = QUrl.fromLocalFile(file_path)
        
        logging.info(f"URL of source QML: {q_url.toString()}")
        
        return q_url


class MarkerModel(QtCore.QAbstractListModel):


    PositionRole, ColorRole, TextRole = range(QtCore.Qt.UserRole, QtCore.Qt.UserRole + 3)

    # Define the signal
    itemAdded = QtCore.pyqtSignal()

    def __init__(self, parent=None):
        super(MarkerModel, self).__init__(parent)
        self._markers = []

    def clear(self):
        self._markers = []
        
        logging.info("map markers data cleared")
        
        self.layoutChanged.emit()
        
    def rowCount(self, anything=None):
        
        logging.debug(f"Row count for markers: {len(self._markers)}")
        
        return len(self._markers)

    def data(self, index, role=QtCore.Qt.DisplayRole):
        if 0 <= index.row() < self.rowCount():
            if role == MarkerModel.PositionRole:
                d = self._markers[index.row()]["position"]
                
                logging.debug(f"QML requested marker position at index{index.row()}: {d}")
                
                return d
            elif role == MarkerModel.ColorRole:
                d = self._markers[index.row()]["color"]
                
                logging.debug(f"QML requested marker color at index{index.row()}: {d}")
                
                return d
            elif role == MarkerModel.TextRole:
                d = self._markers[index.row()]["text"]
                
                logging.debug(f"QML requested marker text at index{index.row()}: {d}")
                
                return d
        return QtCore.QVariant()


    def roleNames(self):

        return {MarkerModel.PositionRole: b"position", MarkerModel.ColorRole: b"color", MarkerModel.TextRole: b"text"}


    @pyqtSlot(str, float, float, float)
    def appendMarker(self, marker):

        logging.debug(f"adding marker to map data: {marker}")
       
        self.beginInsertRows(QtCore.QModelIndex(), self.rowCount(), self.rowCount())
        self._markers.append(marker)
        self.endInsertRows()
        self.itemAdded.emit()
        
        logging.debug(f"marker added to map data, triggered itemAdded signal")


class SegmentModel(QtCore.QAbstractListModel):

    StartPositionRole, EndPositionRole, TextRole = range(QtCore.Qt.UserRole, QtCore.Qt.UserRole + 3)

    
    def __init__(self, parent=None):
        super(SegmentModel, self).__init__(parent)
        self._segments = []


    def clear(self):
        self._segments = []
        
        logging.info("map segments data cleared")
        
        self.layoutChanged.emit()


    def rowCount(self, anything=None):
        
        logging.debug(f"Row count for segments: {len(self._segments)}")
        
        return len(self._segments)
    

    def data(self, index, role=QtCore.Qt.DisplayRole):
        if 0 <= index.row() < self.rowCount():
            if role == SegmentModel.StartPositionRole:
                d = self._segments[index.row()]["start"]
                
                logging.debug(f"QML requested segment start node at index{index.row()}: {d}")
                
                return d
            elif role == SegmentModel.EndPositionRole:
                d = self._segments[index.row()]["end"]
                
                logging.debug(f"QML requested segment end node at index{index.row()}: {d}")
                
                return d
            elif role == MarkerModel.TextRole:
                d = self._segments[index.row()]["text"]
                
                logging.debug(f"QML requested segment text at index{index.row()}: {d}")
                
                return d
        return QtCore.QVariant()


    def roleNames(self):

        return {
            SegmentModel.StartPositionRole: b"start",
            SegmentModel.EndPositionRole: b"end",
            SegmentModel.TextRole: b"text"
        }


    @pyqtSlot(float, float, float, float)
    def appendSegment(self, segment):

        logging.debug(f"adding segment to map data: {segment}")
        
        self.beginInsertRows(QtCore.QModelIndex(), self.rowCount(), self.rowCount())
        self._segments.append(segment)
        self.endInsertRows()
        
        logging.debug(f"segment added to map data")


class CoordinateManager(QObject):

    coordinatesChanged = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._latitude = 0.0
        self._longitude = 0.0
        
        logging.info("initialized coordinates manager")

    
    @pyqtProperty(float, notify=coordinatesChanged)
    def latitude(self):
        
        logging.info(f"reference latitude: {self._latitude}")
        
        return self._latitude

    
    @latitude.setter
    def latitude(self, value):
        if self._latitude != value:
            self._latitude = value
            
            logging.info(f"reference latitude set to {self._latitude}")
            
            self.coordinatesChanged.emit()
        else:
            
            logging.info("no need to update reference latitude (updating to current value)")

    
    @pyqtProperty(float, notify=coordinatesChanged)
    def longitude(self):
        
        logging.info(f"reference longitude: {self._longitude}")
        
        return self._longitude

    
    @longitude.setter
    def longitude(self, value):
        if self._longitude != value:
            self._longitude = value
            
            logging.info(f"reference longitude set to {self._longitude}")
            
            self.coordinatesChanged.emit()
        else:
            
            logging.info("no need to update reference longitude (updating to current value)")


def travelByCartesianCoords(start, delta_x, delta_y):
    
    pass
    # the following is javascript code
    # function calculatePoint2(latitude1, longitude1, x, y) {
    # const R = 6371000; // Earth's radius in meters
    # const latitude2 = latitude1 + (y / R) * (Math.PI / 180);
    # const longitude2 = longitude1 + (x / (R * Math.cos(latitude1 * Math.PI / 180))) * (Math.PI / 180);
    # return [latitude2 * (180 / Math.PI), longitude2 * (180 / Math.PI)];
    #
    # also: https://www.movable-type.co.uk/scripts/latlong.html
    # 


def travelByDistanceAndBearing(start, distance, bearing):
    # from https://www.movable-type.co.uk/scripts/latlong.html:
    # JavaScript:
    # (all angles
    # in radians)
    # const φ2 = Math.asin( Math.sin(φ1)*Math.cos(d/R) +
    #                     Math.cos(φ1)*Math.sin(d/R)*Math.cos(brng) );
    # const λ2 = λ1 + Math.atan2(Math.sin(brng)*Math.sin(d/R)*Math.cos(φ1),
    #                         Math.cos(d/R)-Math.sin(φ1)*Math.sin(φ2))
    pass


if __name__ == "__main__":
    
    try:
        app = QApplication(sys.argv)
        window = MainWindow()
        try:
            sys.exit(app.exec_())
        except Exception as e:
            
            logging.error(f"An error occurred while running the application: {e}")
            
            print("An error occurred:")
            print(e)
            window.alert = ModalAlert(f"An error occurred while running the application:\n{e}")
            window.alert.exec()
            sys.exit(1)
    except Exception as e:
        
        logging.error(f"An error occurred while starting the application: {e}")
        
        print("An error occurred while starting the application:")
        print(e)
        sys.exit(1)
        
    sys.exit(0)
