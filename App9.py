import sys
from PyQt5 import QtCore, QtWidgets, QtQuickWidgets, QtPositioning
from PyQt5.QtCore import QUrl, QObject, pyqtSlot, QPointF
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QSplitter, QAction, QMenuBar, QToolBar, QFileDialog, QTextEdit
from PyQt5.QtQuick import QQuickView, QQuickItem
from PyQt5.QtQml import QQmlComponent, QQmlEngine, QQmlApplicationEngine
from PyQt5.QtCore import Qt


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
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setWindowTitle("PyQt5 Map Example")
        self.setGeometry(100, 100, 800, 600)

        # Create the menu bar
        menu_bar = self.menuBar()
        file_menu = menu_bar.addMenu("File")
        
        open_action = QAction("Open", self)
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
        model = MarkerModel(self)
        self.map_view = QQuickView()
        self.map_view.rootContext().setContextProperty("markermodel", model)
        self.map_view.setSource(QUrl("main9.qml"))
        self.map_container = QWidget.createWindowContainer(self.map_view)
        splitter.addWidget(self.map_container)

        # Create the text area for displaying file content
        self.text_area = QTextEdit()
        splitter.addWidget(self.text_area)

        layout.addWidget(splitter)

        # Expose the MapLayer object to QML
        # self.map_layer = MapLayer(self.map_view.rootObject())
        # self.map_layer = MapLayer(self.map_view)
        # self.map_view.rootContext().setContextProperty("mapLayer", self.map_layer)

        # test
        # self.add_marker(44.951, -93.192)
        u = "http://maps.gstatic.com/mapfiles/ridefinder-images/mm_20_red.png"
        source = QtCore.QUrl(u)
        coord = QtPositioning.QGeoCoordinate(44.951, -93.192)
        model.appendMarker({"position": coord , "source": source})


    def open_file(self):
        options = QFileDialog.Options()
        file_name, _ = QFileDialog.getOpenFileName(self, "Open NeatWork Topographic or Design File", "", "NeatWork Design or Topography Files (*.tpo *.dsg);;All Files (*)", options=options)
        if file_name:
            with open(file_name, 'r') as file:
                content = file.read()
                self.parse_content(content)

    def parse_content(self, content):
        # Example parsing: simply display the content in the text area
        self.text_area.setPlainText(content)
        
        # Add markers to the map
       

    def add_marker(self, latitude, longitude):
        self.map_layer.add_marker(latitude, longitude)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()

    sys.exit(app.exec_())