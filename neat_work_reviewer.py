################################################################################
#                                                                              #
# neat_work_reviewer.py - NeatWork Reviewer                                    #
#                                                                              # 
# The Reviewer tool is a standalone program that works with .tpo, .dsg, and    #
# .sim files. It enables the analysis and modification ofdesign data and is    #
# used in conjunction with NeatWork.                                           #
#                                                                              #
# Reviewer performs the following operations:                                  #
#                                                                              #
# 1. It opens a .tpo, .dsg, or .sim file and generates a map representation    #
# of the network, including the attributes attached to nodes and arcs,         #
# provided that the .tpo file includes node coordinates expressed in           #
# longitude and latitude.                                                      #
#                                                                              #
# 2. It creates graphical representations based on NeatWork-4’s statistical    #
# simulation tables.                                                           #
#                                                                              #
# 3. It offers an innovative method for finding a more efficient design.       #
#                                                                              #
# 4. It corrects an error related to the constraint on hydrostatic pressure.   #
#                                                                              #
# 5. It exports to Graphic Information Systems (GIS) via shape files           #
#                                                                              #
# 6. It offers basic map navigation operations (pan, zoom, fit to screen,      #
# search node)                                                                 #
#                                                                              #
# For more information, please refer to the NeatWork documentation:            #
#                                                                              #
#   https://www.ordecsys.com/page/neatwork?lang=en                             #
#                                                                              #
# Reviewer is not integrated into NeatWork. Actions must alternate between     #
# NeatWork and Reviewer. This is a temporary solution.                         #
#                                                                              #
################################################################################


import sys
import os
from traceback import print_exc
from PyQt5 import QtCore, QtPositioning
from PyQt5.QtCore import QUrl, pyqtSlot
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QAction, QToolBar, QFileDialog, QInputDialog
from PyQt5.QtQuick import QQuickView
from PyQt5.QtCore import Qt
from geopy import distance, Point
from math import sqrt, atan2, degrees
from network import Network
from network_export import NetworkExport
from network_editor import NetworkEditor
from network_parser import NetworkParser
from sim_viewer import SimViewer
from widgets import ModalAlert, CoordinateDialog, MapCenterDialog, OkCancelDialog
import logging
from PyQt5.QtCore import QObject, pyqtProperty, pyqtSignal


# Configure logging
logging.basicConfig(
    filename="neat_work_reviewer.log",  # Log file name
    level=logging.DEBUG,         # Log level
    format="%(asctime)s - %(levelname)s - %(message)s"  # Log format
)
logging.info("=========================================================")
logging.info("NeatWork Reviewer application started")
logging.info("")
logging.info(f"Coordinates mode: {Network.COORDINATES_MODE}")
logging.info("")


class MainWindow(QMainWindow):

    
    def __init__(self, *args, **kwargs):

        logging.info("Initializing MainWindow")

        super().__init__(*args, **kwargs)

        logging.info("Setting up the GUI")

        # get rid of the annoying question mark in the titel bar of popup dialogs
        QApplication.setAttribute(Qt.ApplicationAttribute.AA_DisableWindowContextHelpButton)

        self.setGeometry(100, 100, 900, 700)
 
        # Create the menu bar. Functions whose name ends in '__', except for
        # __init__, are the event handlers associated with the menu items.
        # Note that the menu bar has no drop-down items. Drop-downs are not needed.
        
        self.open_action = QAction("Open...", self)
        self.open_action.triggered.connect(self.open_file__)
        
        self.set_reference_action = QAction("Set Reference coordinates", self)
        self.set_reference_action.triggered.connect(self.set_reference_coordinates__)

        self.clear_action = QAction("Clear", self)
        self.clear_action.triggered.connect(self.clear_map__)
        
        self.fit_map_action = QAction("Fit map", self)
        self.fit_map_action.triggered.connect(self.fit_map__)

        self.center_map_action = QAction("Set center", self)
        self.center_map_action.triggered.connect(self.set_center_node__)

        self.export_action = QAction("Export to GIS...", self)
        self.export_action.triggered.connect(self.export_to_GIS__)
       
        self.improve_action = QAction("Improve design...", self)
        self.improve_action.triggered.connect(self.improve_design__)
       
        self.plots_action = QAction("View simulation results...", self)
        self.plots_action.triggered.connect(self.show_sims__)
       
        self.quit_action = QAction("Quit", self)
        self.quit_action.triggered.connect(self.quit__)

        # Create the toolbar
        toolbar = QToolBar("Main Toolbar")
        self.addToolBar(toolbar)
        toolbar.addAction(self.open_action)
        toolbar.addAction(self.set_reference_action)
        toolbar.addAction(self.clear_action)
        toolbar.addAction(self.fit_map_action)
        toolbar.addAction(self.center_map_action)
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
        if Network.COORDINATES_MODE == Network.COORDINATES_MODE_CARTESIAN:
            self.init_or_clear_reference_coords()
        elif Network.COORDINATES_MODE == Network.COORDINATES_MODE_UTM:
            self.init_or_clear_utm_reference_zone()
    
        self.init_map_data_model()
        self.init_map_widget()
        # self.update_window_title()
        self.activate_menu_bar_items()

        if Network.COORDINATES_MODE == Network.COORDINATES_MODE_CARTESIAN:
            self.coordinate_manager.latitude = self.ref_latitude
            self.coordinate_manager.longitude = self.ref_longitude
            self.set_reference_coordinates__() # will call self.activate_menu_bar_items() and update_view()
        elif Network.COORDINATES_MODE == Network.COORDINATES_MODE_UTM:
            # TODO: create a dialog and associated state for UTM zone number and letter
            pass
        else:
            self.coordinate_manager.latitude = 0.0
            self.coordinate_manager.longitude = 0.0

        # this has to do with the positioning of fictitious nodes used to improve
        # the design
        self.set_spatial_separation_factor__()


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
        
        # The QML source file implements a great part of the functionality in the map area
        # below the menu bar. See comments in the source file.
        self.map_view.setSource(self.qml_source('neat_work_reviewer.qml'))
        self.map_container = QWidget.createWindowContainer(self.map_view)
        self.layout.addWidget(self.map_container)      


    def clear_map__(self):

        logging.info("cleared the map when called from UI")

        self.file_name = None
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
        #     # self.map_view.setSource(self.qml_source('neat_work_reviewer.qml'))
        #     object = self.map_view.rootObject().findChild(QObject, "trigger_viewport_fit")
        #     object.start()
        #     self.update_view()
      
    
    def init_or_clear_network(self):

        logging.info("setting up an empty network")

        self.file_name = None
        self.network = Network('empty', '---')
        self.network_fib = Network('empty', '---')

        # self.coordinate_manager.latitude = 0.0
        # self.coordinate_manager.longitude = 0.0


    # NOT USED
    def init_or_clear_reference_coords(self):

        logging.info("Initialize/clear the reference coordinates")
        
        self.ref_latitude = 0.0
        self.ref_longitude = 0.0
        self.ref_azimuth = 0.0
        

    # not implemented, hence the use of 'None' below
    def init_or_clear_utm_reference_zone(self):

        logging.info("Initialize/clear the UTM reference zone")

        self.utm_zone_number = None   # TODO: get this from a dialog or a data file
        self.utm_zone_letter = None

        # example:
        self.utm_zone_number = 16    
        self.utm_zone_letter = 'N'   # right now this is a point in Nicaragua
            

    # TODO: change to handle UTM coordinates as well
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
            
            # self.clear_map()
            self.add_elements_to_map()
            self.update_window_title()
        else:
            raise RuntimeError("Reference coordinates not set")
        

    def set_spatial_separation_factor__(self):

        logging.info("Setting the spatial separation factor as a constant")

        # a value of 1.0 generates fictitious nodes 0.1m away from the original nodes 
        self.spatial_separation_factor = 10
        
        logging.info(f"Set spatial separation factor to {self.spatial_separation_factor}")
        
        return

        # logging.info("Interactively setting spatial factor, called from UI")

        # dialog = SpatialSeparationFactorDialog(1.0)
        # success = dialog.exec()

        # if success:
        #     new_spatial_separation_factor = dialog.getValue()
        #     self.spatial_separation_factor = new_spatial_separation_factor
        #     logging.info(f"set spatial separationfactor: {self.spatial_separation_factor}")
        # else:
        #     raise RuntimeError("Spatial separation factor not set")
        

    def set_center_node__(self):

        logging.info("Interactively setting the center of the map to a node")

        try:

            dialog = MapCenterDialog('')
            success = dialog.exec()

            if success:
                node_name = dialog.getValue()
                node = self.network.nodes.get(node_name)
                if node is None:
                    logging.error(f"node {node_name} not found")
                    self.alert = ModalAlert(f"Node {node_name} not found")
                    self.alert.exec()
                    return False
                else:
                    self.center_map__(node)
        except Exception as e:
            logging.error(f"Error setting center node: {e}")
            self.alert = ModalAlert(f"Error setting center node: {e}")
            self.alert.exec()
            return False

        return True
    
    
    def add_elements_to_map(self):

        ####### !!!!!! at this point it is assumed that the nodes have been cleared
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
            pipe = self.network.pipes[key]
            logging.debug(f"adding segment '{key}'  -  {pipe}")
            ### TODO: decide how to handle the redundancy of the pipe length -- also found by looking at delta of node positions 
            ### TODO: handle "composite" pipes (2 pipes of different lengths connected in series)
            self.add_segment(pipe)
        
        logging.info(f"{len(self.network.pipes)} segments added")
        

    def update_window_title(self):

        logging.info("Updating the UI window title")

        if Network.COORDINATES_MODE == Network.COORDINATES_MODE_CARTESIAN:
            ref_coords_str = f"reference: latitude = {self.ref_latitude}, longitude = {self.ref_longitude}, azimuth = {self.ref_azimuth}"
        elif Network.COORDINATES_MODE == Network.COORDINATES_MODE_UTM:
            ref_coords_str = f"reference: UTM zone = {self.utm_zone_number}{self.utm_zone_letter}"    
        else:
            ref_coords_str = "absolute lat/long coordinates provided"
        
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
        if Network.COORDINATES_MODE == Network.COORDINATES_MODE_CARTESIAN:
            self.set_reference_action.setVisible(True)
        else: 
            self.set_reference_action.setVisible(False)
            # TODO: missing a popup for UTM zone number and letter
        
        if (self.file_name != None):
            self.clear_action.setEnabled(True)
            self.fit_map_action.setEnabled(True)
            self.center_map_action.setEnabled(True)
            self.export_action.setEnabled(True)
            if 'SF' in self.file_name:
                self.improve_action.setEnabled(False)
            else:
                self.improve_action.setEnabled(True)
        else:
            self.clear_action.setEnabled(False)
            self.fit_map_action.setEnabled(False)
            self.center_map_action.setEnabled(False)
            self.export_action.setEnabled(False)
            self.improve_action.setEnabled(False)
        if self.network.file_name_extension == '.sim':
            self.plots_action.setEnabled(True)
        else:
            self.plots_action.setEnabled(False)

                  
    def fit_map__(self):

        logging.info("fitting the network to the visible area of the map")

        object = self.map_view.rootObject().findChild(QObject, "trigger_viewport_fit")
        object.start()


    def center_map__(self, node):

        logging.info(f"positioning the network so node {node.name} is at the center of the window")

        node_coordinates = self.get_node_coordinates(node)
        self.coordinate_manager.center_latitude = node_coordinates.latitude()
        self.coordinate_manager.center_longitude = node_coordinates.longitude()
        self.coordinate_manager.zoom_level = 17.0
        object = self.map_view.rootObject().findChild(QObject, "trigger_center_at_node")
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

                file.close()
        else:
            
            logging.info("file name not captured. Aborting loading a file.")
            
            return
        
        self.clear_map()
        self.init_or_clear_network()
        self.file_name = file_name
        file_name, file_name_extension = os.path.splitext(file_name)
        file_name_root = (file_name).split('/')[-1]  
        
        logging.info(f"file name extension: {file_name_extension}")
        logging.info(f"file name root: {file_name_root}")
        logging.info("""create 2 empty networks. A "regular" network, and its fibbed version (with the extra nodes
and pipes for dealing with the pressure constraint when a pipe goes uphill)""")
        
        self.network = Network(file_name_root, file_name_extension)
        
        logging.info("populating the 'regular' network")
        
        self.populate_network_from_text(self.network, content)
        
        if (file_name_extension == '.tpo'):
            # Make a copy of the network to be fibbed later. It's simpler than copying network later
            
            logging.info("populating the 'fibbed' network, ahead of time.")
            
            self.network_fib = Network(file_name_root, file_name_extension)
            self.populate_network_from_text(self.network_fib, content)
            if not 'SF' in self.file_name:
                # The following modifies the network in place
                NetworkEditor.insert_temporary_nodes_for_pressure_constraints(self.network_fib, self.spatial_separation_factor)
            # if 'SF' is in the file name, it means we'just loaded a fibbed and imporived network.
            # It's something a `user should not do, but if they do they will see node names like "node^^" and "node^"
            # which should alert them to the fact that they are trying to fib + improve
            # an already fibbed + improved network
        elif (file_name_extension == '.sim'):
            pass

        elif (file_name_extension != '.dsg'):
            
            logging.info(f"Tried to clean-up a file that is not a .dsg or .sim file: {file_name}")

        else: # it's a .dsg file
            
            text_dsg_NW = NetworkExport.export_to_string(self.network)
            
            logging.info("========================================================")
            logging.info(".dsg network from NeatWork:")
            logging.info(text_dsg_NW)
            logging.info("")
            logging.info("========================================================")

            NetworkEditor.remove_temporary_nodes_for_pressure_constraints(self.network)
            NetworkEditor.remove_load_factors_for_temporary_nodes(self.network)
            text_dsg_clean = NetworkExport.export_to_string(self.network)

            logging.info("========================================================")
            logging.info(text_dsg_clean)
            logging.info("")
            logging.info("========================================================")
            
            
            # save to a file
            # assume the file that was read in has been closed
            with open(file_name + file_name_extension, 'w') as f:
                f.write(text_dsg_clean)
                f.close
                self.alert = ModalAlert(f"{file_name + file_name_extension} was automatically cleaned up and saved.")
                self.alert.exec()

        self.clear_map()
        self.add_elements_to_map()
        self.update_window_title()  
        self.activate_menu_bar_items()


    def populate_network_from_text(self, network, content):
        
        logging.info(f"parsing file content: {network.file_name_root}{network.file_name_extension}")
        
        self.sim_viewer = SimViewer(network, self.window)

        logging.info("parsing the content into network elements (nodes, pipes, etc.)")

        # parse the data, for any file type (.tpo, .dsg, .sim)
        try:

            NetworkParser.ParseNetwork(network, content)

        except ValueError as e:
            
            logging.error(f"Error parsing network data: {e}\nExiting")
            logging.exception()

            print(f"Error parsing network data:\n{e}\nExiting")
            
            print_exc()

            self.alert = ModalAlert(f"Error parsing network data:\n{e}\nExiting")
            self.alert.exec()
            sys.exit(1)

        except Exception as e:
            
            logging.error(f"Error parsing network data: {e}\nExiting")
            
            print(f"Error parsing network data:\n{e}\nExiting")
            
            self.alert = ModalAlert(f"Error parsing network data:\n{e}\nExiting")
            self.alert.exec()
            sys.exit(1)
        
        logging.info("network parsed successfully")
        

    def export_to_GIS__(self):   
        
        logging.info("exporting to GIS files") 

        try:

            if len(self.network.nodes.keys()) == 0:

                logging.info("tried to export an empty network")

                self.alert = ModalAlert("tried to export an empty network.")
                self.alert.exec()

            else:

                logging.info("interactively setting directory and file name")

                dir_name = QFileDialog.getExistingDirectory(self, "Select Directory for exporting GIS files (10 in total)", os.getcwd())
                
                logging.info(f"directory selected: {dir_name}")

                if not dir_name:
                    self.alert = ModalAlert("No directory selected, export aborted")
                else:
                    dlg = QInputDialog(self)
                    dlg.setInputMode(QInputDialog.TextInput)
                    dlg.setLabelText("GIS files' core name:")
                    dlg.setWindowTitle("Export to GIS files")
                    dlg.setTextValue(self.network.file_name_root)
                    dlg.setFixedSize(300, 150)
                    ok = dlg.exec_()
                    if not ok:

                        logging.error("GIS file name wasn't captured")

                        self.alert = ModalAlert("GIS file name wasn't captured, export aborted")
                        self.alert.exec()
                    else:
                        core_file_name = dlg.textValue()
                        
                        logging.info(f"setting GIS file core name to {core_file_name}")
                        
                        dialog = OkCancelDialog(f"Exporting to GIS files will overwrite any existing files with the same base name and in the same directory.\n\nDo you want to continue?")
                        success = dialog.exec()
                        if success:
                            message = NetworkExport.to_GIS_files(self.network, dir_name, core_file_name)
                            if message: 
                                
                                logging.info(f"result message of exporting network to GIS: {message}")
                                
                                self.alert = ModalAlert(f"{message}")
                                self.alert.exec()
                            else:
                                
                                logging.info(f"an error occurred. Some GIS files may have been created. saved")
                                
                                self.alert = ModalAlert(f"An error occurred and no GIS files were saved.")
                                self.alert.exec()
                    

        except Exception as e:
            
            logging.info(f"export to GIS files failed because:\n{e}")

            self.alert = ModalAlert(f"An error occurred and no files were saved:\n{e}")
            self.alert.exec()

        except Exception as e:

            logging.info(f"export to fibbed topology files failed because:\n{e}")

            self.alert = ModalAlert(f"An error occurred and no files were saved:\n{e}")
            self.alert.exec()
    

    def improve_design__(self):  # default value of 1.0 means no change
         
        # band-aid for preventing the application of the design improvement algorithm to a network
        # which was already modified accordingly
        if 'SF' in self.file_name:
            self.alert = ModalAlert(f"Cannot improve an already improved design.")
            self.alert.exec()
            return
        sf, ok = QInputDialog().getDouble(self, "Safety Factor (SF)", "Enter a value for the safety factor (SF):", 1.2, 0, 1000.00, 2)
        if not ok: return
        self.network_fib.height_safety_factor = sf
        
        # leaves the file on disk the same).
       
        logging.info("========================================================")
        logging.info("original network:")
        
        text_orig = NetworkExport.export_to_string(self.network)
        # log the original design. It can be a few thousand lines, but invaluable for debugging
        logging.info(text_orig)

        # IMPORTANT, SIDE EFFECT: modifies self.network in place
          
        
        NetworkEditor.improve_design(self.network_fib, sf)

        # log the improved design
        
        logging.info("========================================================")
        logging.info("improved network:")
        
        text_sf = NetworkExport.export_to_string(self.network_fib)

        logging.info(text_sf)
        logging.info("========================================================")
        
        # save to a file
        proposed_filename = f"{self.network_fib.file_name_root}_SF{sf:.3}{self.network_fib.file_name_extension}"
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
        else:
            logging.info("Export of improved design was cancelled")
            
        
    # show plots
    def show_sims__(self):
        
        self.sim_viewer.show_all_plots()
        

    def quit__(self, _):

        logging.info("quitting")
        logging.info("")
        
        QApplication.instance().quit()


    def get_node_coordinates(self, node):
        # delta_x and delta_y inteterpreted according to coordinate system used
        # calculate the geographic coordinates right away, as we will need them in multiple places        
        if Network.COORDINATES_MODE == Network.COORDINATES_MODE_CARTESIAN:
            delta_x = node.delta_x
            delta_y = node.delta_y
            # TODO: do the "correct" calculation instead -- some tpo files seem to refer to (0,0) terrestrial
            # coordinates, with "delta"s of thousands of kilometers
            d = sqrt(delta_x**2 + delta_y**2)
            bearing = degrees(atan2(delta_y, -delta_x))
            # TODO: the 'dest_' prefix is misleading. These variables are not about the destinatio of a pipe
            # 'dest' here means the result of the calculation involving location, bearing and distance
            dest_point = distance.distance(meters=d).destination(self.ref_point, bearing)
            dest_latitude = dest_point.latitude
            dest_longitude = dest_point.longitude
            node.coordinates = QtPositioning.QGeoCoordinate(dest_latitude, dest_longitude)
        elif Network.COORDINATES_MODE == Network.COORDINATES_MODE_UTM:
            node.coordinates = QtPositioning.QGeoCoordinate(node.utm_latitude, node.utm_longitude)
        elif Network.COORDINATES_MODE == Network.COORDINATES_MODE_LAT_LONG:
            node.coordinates = QtPositioning.QGeoCoordinate(node.latitude, node.longitude)
        else:

            logging.error(f"unknown coordinates mode: {Network.COORDINATES_MODE}")

            raise ValueError(f"unknown coordinates mode: {Network.COORDINATES_MODE}")   
        
        return node.coordinates


    def add_marker(self, node):
        
        node_coordinates = self.get_node_coordinates(node)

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

        node_text =  f"{node.height:.1f}m"
        popup_text = f"{node.name}\nh: {node_text}"
        if self.network.file_name_extension != '.tpo' and node.is_faucet:
                popup_text += f"\norifice = {node.commercial_orifice}m"
        
        logging.debug(f"node coordinates: {node_coordinates}")
        logging.debug(f"popup text:\n{popup_text}")    
            
        self.markermodel.appendMarker({"position": node_coordinates, "color": color, "text": popup_text, "name": node.name})
        

    def add_segment(self, pipe):

        node_pred = self.network.nodes[pipe.pred]
        node_succ = self.network.nodes[pipe.succ]

        popupText = f"{pipe.pred} - {pipe.succ}\nlength: {pipe.length:.3f}m"
        ext = self.network.file_name_extension
        if ext != ".tpo":
            diameter_1 = self.network.diameters[pipe.diameter_id_1].diameter
            popupText += f"\n{pipe.diameter_id_1} : dist = {pipe.length_1}m, diam = {diameter_1}m"
            # kludge here: sometims the pipe data row has a 0.0 length followed by a 5 for a 2nd pipe's length and diameter id
            # is skipping that row the correct behavior?
            if pipe.diameter_id_2 != '0' and pipe.length_2 != 0.0:
                diameter_2 = self.network.diameters[pipe.diameter_id_2].diameter
                popupText += f"\n{pipe.diameter_id_2} : dist = {pipe.length_2}m, diam = {diameter_2}m"
        self.segmentmodel.appendSegment({"start": node_pred.coordinates, "end": node_succ.coordinates, "text": popupText})
    
        logging.debug(f"adding segment to map: {pipe}")
        logging.debug(f"segment coordinates: {node_pred.coordinates}, {node_succ.coordinates}")
        logging.debug(f"popup text:\n{popupText}")


    def qml_source(self, file_name):

        logging.info(f"creating URL object for loading QML file: {file_name}")
        
        current_directory = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(current_directory, file_name)
        q_url = QUrl.fromLocalFile(file_path)
        
        logging.info(f"URL of source QML: {q_url.toString()}")
        
        return q_url


class MarkerModel(QtCore.QAbstractListModel):


    PositionRole, ColorRole, TextRole, NameRole = range(QtCore.Qt.UserRole, QtCore.Qt.UserRole + 4)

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
            elif role == SegmentModel.TextRole:
                d = self._markers[index.row()]["text"]
                
                logging.debug(f"QML requested marker text at index{index.row()}: {d}")
                
                return d
            elif role == MarkerModel.NameRole:
                d = self._markers[index.row()]["name"]
                
                logging.debug(f"QML requested marker name at index{index.row()}: {d}")
                
                return d
        return QtCore.QVariant()


    def roleNames(self):

        return {MarkerModel.PositionRole: b"position", MarkerModel.ColorRole: b"color", MarkerModel.TextRole: b"text", MarkerModel.NameRole: b"name"}


    @pyqtSlot(dict)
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
            elif role == SegmentModel.TextRole:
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
    centerCoordinatesChanged = pyqtSignal()
    zoomLevelChanged = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._latitude = 0.0
        self._longitude = 0.0
        self._center_latitude = 0.0
        self._center_longitude = 0.0
        self._zoom_level = 10.0 # Default zoom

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


    @pyqtProperty(float, notify=centerCoordinatesChanged)
    def center_latitude(self):
        return self._center_latitude


    @center_latitude.setter
    def center_latitude(self, value):
        if self._center_latitude != value:
            self._center_latitude = value
            logging.info(f"Center latitude set to {self._center_latitude}")
            self.centerCoordinatesChanged.emit() # Emit signal


    @pyqtProperty(float, notify=centerCoordinatesChanged)
    def center_longitude(self):
        return self._center_longitude


    @center_longitude.setter
    def center_longitude(self, value):
        if self._center_longitude != value:
            self._center_longitude = value
            logging.info(f"Center longitude set to {self._center_longitude}")
            self.centerCoordinatesChanged.emit() # Emit signal


    @pyqtProperty(float, notify=zoomLevelChanged)
    def zoom_level(self):
        return self._zoom_level


    @zoom_level.setter
    def zoom_level(self, value):
        if self._zoom_level != value:
            self._zoom_level = value
            logging.info(f"Zoom level set to {self._zoom_level}")
            self.zoomLevelChanged.emit() # Emit signal


@staticmethod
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


@staticmethod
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
        sys.exit(app.exec_())
            
    except (Exception ) as e:

        logging.error(f"An error occurred while running the application: {e}")
        print_exc()

        print("An error occurred:")
        print(e)
        window = MainWindow()
        if ('window' in locals()): window.alert = ModalAlert(
f"""An error occurred while running the application:

{e}

Some incomplete changes to your data may have been performed.

Please check your data. See neat_work_reviewer.log for additional details. Send neat_work_reviewer.log along with any information you may have about this error to the NeatWork team.""")
        window.alert.exec()

        # Uncomment the following line to pause the script and allow looking at the state of the application using the debugger
        # input()
        
        sys.exit(1)
        
