import sys
from PyQt5 import QtCore, QtWidgets, QtQuickWidgets, QtPositioning
from PyQt5.QtCore import QUrl, QObject, pyqtSlot, QPointF
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QSplitter, QAction, QMenuBar, QToolBar, QFileDialog, QTextEdit
from PyQt5.QtQuick import QQuickView, QQuickItem
from PyQt5.QtQml import QQmlComponent, QQmlEngine, QQmlApplicationEngine
from PyQt5.QtCore import Qt
from geopy import distance, Point
from math import sqrt, atan2, degrees
from parser import Parser

class MarkerModel(QtCore.QAbstractListModel):
    PositionRole, SourceRole = range(QtCore.Qt.UserRole, QtCore.Qt.UserRole + 2)

    def __init__(self, parent=None):
        super(MarkerModel, self).__init__(parent)
        self._markers = []

    def rowCount(self, parent=QtCore.QModelIndex()):
        return len(self._markers)

    def data(self, index, role=QtCore.Qt.DisplayRole):
        if 0 <= index.row() < self.rowCount():
            if role == MarkerModel.PositionRole:
                return self._markers[index.row()]["position"]
            elif role == MarkerModel.SourceRole:
                return self._markers[index.row()]["source"]
        return QtCore.QVariant()

    def roleNames(self):
        return {MarkerModel.PositionRole: b"position_marker", MarkerModel.SourceRole: b"source_marker"}

    @pyqtSlot(float, float)
    def appendMarker(self, marker):

        self.beginInsertRows(QtCore.QModelIndex(), self.rowCount(), self.rowCount())
        self._markers.append(marker)
        self.endInsertRows()


class MainWindow(QMainWindow):

    ref_latitude = 44.951
    ref_longitude = -93.192

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setWindowTitle("PyQt5 Map Example")
        self.setGeometry(100, 100, 800, 600)

        # Create the menu bar
        menu_bar = self.menuBar()
        file_menu = menu_bar.addMenu("File")
        
        open_action = QAction("Open .tpo, .dsg or .sim File", self)
        open_action.triggered.connect(self.open_file)
        file_menu.addAction(open_action)
        
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(QApplication.instance().quit)
        file_menu.addAction(quit_action)

        # Create the toolbar
        toolbar = QToolBar("Main Toolbar")
        self.addToolBar(toolbar)
        toolbar.addAction(open_action)
        toolbar.addAction(quit_action)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        splitter = QSplitter(Qt.Horizontal)

        # Create the QML map view
        self.model = MarkerModel(self)

                        # self.map_view.rootContext().contextProperty("markermodel").appendMarker({"position": coord, "source": source})

        self.map_view = QQuickView()        
        self.map_view.rootContext().setContextProperty("markermodel", self.model)
        self.map_view.setSource(QUrl("main9.qml"))
        self.map_container = QWidget.createWindowContainer(self.map_view)
        splitter.addWidget(self.map_container)

        # Create the text area for displaying file content
        self.text_area = QTextEdit()
        splitter.addWidget(self.text_area)

        layout.addWidget(splitter)

        # test
        self.add_marker(0.0, 0.0)
        self.add_marker(100.0, 100.0)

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
        parser = Parser(content, file_name.split('.')[-1])
        parser.parse(content)
        print("\nParsed data:")
        print(parser.to_string())

        for node in parser.nodes:
            self.add_marker(node.delta_x, node.delta_y)

    # delta_x and delta_y in meters
    def add_marker(self, delta_x, delta_y):

        # This calculation ignores the fact that the earth is round (elipsoid, really)
        original_point = Point(self.ref_latitude, self.ref_longitude)
        d = sqrt(delta_x**2 + delta_y**2)
        bearing = degrees(atan2(delta_y, delta_x))

        dest_point = distance.distance(meters=d).destination(original_point, bearing)
        dest_latitude = dest_point.latitude
        dest_longitude = dest_point.longitude
        dest_coord = QtPositioning.QGeoCoordinate(dest_latitude, dest_longitude)
      
        # some oimages used for free with attribution to <a href="https://www.flaticon.com/free-icons/location-marker" title="location marker icons">Location marker icons created by Earthz Stocker - Flaticon</a>
        # <a href="https://www.flaticon.com/free-icons/spot" title="spot icons">Spot icons created by meaicon - Flaticon</a>
        # <a href="https://www.flaticon.com/free-icons/google-maps" title="google maps icons">Google maps icons created by IDStudio - Flaticon</a>

       
       
        if delta_x == 0.0 and delta_y == 0.0:
            u = 'node.png'
            # u = "http://maps.gstatic.com/mapfiles/ridefinder-images/mm_20_red.png"
        else:
            u = "node.png"
    
        source = QtCore.QUrl(u)

        self.model.appendMarker({"position": dest_coord , "source": source})


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()

    sys.exit(app.exec_())