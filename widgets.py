from PyQt5.QtWidgets import QDialog, QLineEdit, QVBoxLayout, QLabel, QWidget, QTextEdit, QMessageBox, QFormLayout, QDoubleSpinBox, QDialogButtonBox 
from PyQt5 import Qt


class TextDialog(QDialog):


    def __init__(self, text, label):

        # not tested
        super().__init__(self)

        self.setWindowTitle(label)
        
        layout = QVBoxLayout()
        label = QLabel(text)
        layout.addWidget(label)
        
        self.setLayout(layout)


class DisplayTextWindow(QWidget):


    def __init__(self, text, title, x, y, w, h):

        super().__init__()
        self.setWindowTitle("title")
        self.setWindowTitle(title)
        self.setGeometry(x, y, w, h)

        # self.setWindowFlags(Qt.CustomizeWindowHint | Qt.WindowTitleHint | Qt.WindowCloseButtonHint)
        layout = QVBoxLayout()
        # self.button = QPushButton("Push for Window")
        # layout.addWidget(self.button)
        self.setLayout(layout)

        self.text_edit = QTextEdit()
        self.text_edit.setReadOnly(True)
        self.text_edit.setText(text)
        layout.addWidget(self.text_edit)
        self.show()


class ModalAlert(QMessageBox):


    def __init__(self, message):

        super().__init__()
        self.message = message
        self.setWindowTitle("Information")
        self.setText(message)
        self.setIcon(QMessageBox.Icon.Information)
    
class ModalQuestion(QMessageBox):


    def __init__(self, message):

        super().__init__()
        self.message = message
        self.setWindowTitle("Please Confirm")
        self.setText(message)
        self.setInformativeText("")
        self.setIcon(QMessageBox.Icon.Question)
        self.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        self.setDefaultButton(QMessageBox.StandardButton.No)


class CoordinateDialog(QDialog):

    def __init__(self, lat, lon, az):

        super().__init__()
        self.setWindowTitle("Reference coordinates")
        self.setGeometry(450, 350, 200, 130)

        layout = QFormLayout()

        self.label_lat = QLabel("Latitude:")
        self.input_lat = QDoubleSpinBox()
        self.input_lat.setMaximum(90.0)
        self.input_lat.setMinimum(-90.0)
        # set value AFTER setting boundaries. Otherwise the default boundaries
        # will be applied, namely 0 <= value < 100
        self.input_lat.setValue(lat)
        layout.addRow(self.label_lat, self.input_lat)
        
        self.label_lon = QLabel("Longitude:")
        self.input_lon = QDoubleSpinBox()
        self.input_lon.setMaximum(180.0)
        self.input_lon.setMinimum(-180.0)
        self.input_lon.setValue(lon)
        layout.addRow(self.label_lon, self.input_lon)
        
        self.label_az = QLabel("Azymuth (not functional yet):")
        self.input_az = QDoubleSpinBox()
        self.input_az.setToolTip("""The angle between a vertical line on your map and true north.
For example, when facing north, the azimuth is 0°; turning clockwise to face east increases 
the azimuth to 90°, south to 180°, and west to 270°"""
)
        self.input_az.setMaximum(360.0)
        self.input_az.setMinimum(0.0)
        self.input_az.setValue(az)  # will be applied, namely 0 <= value < 100
        layout.addRow(self.label_az, self.input_az)
        
        self.buttonBox = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.buttonBox.accepted.connect(self.accept)
        self.buttonBox.rejected.connect(self.reject)
        layout.addRow(self.buttonBox)

        self.buttonBox.accepted.connect(self.accept)
        self.buttonBox.rejected.connect(self.reject)

        self.setLayout(layout)
        self.setModal(True) 


    def getValues(self):

        return self.input_lat.value(), self.input_lon.value(), self.input_az.value()
    
class SpatialSeparationFactorDialog(QDialog):

    def __init__(self, spatial_separation_factor):

        super().__init__()
        self.setWindowTitle("Spatial Separation Factor")
        self.setGeometry(450, 350, 200, 130)

        layout = QFormLayout()

        self.label = QLabel("Spatial Separation Factor:")
        self.input = QDoubleSpinBox()
        self.input.setMinimum(0.0)
        self.input.setMaximum(1000.0)
        self.input.setValue(spatial_separation_factor)
        layout.addRow(self.label, self.input)

        self.buttonBox = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.buttonBox.accepted.connect(self.accept)
        self.buttonBox.rejected.connect(self.reject)
        layout.addRow(self.buttonBox)

        self.setLayout(layout)
        self.setModal(True)


    def getValue(self):

        return self.input.value()
     

class MapCenterDialog(QDialog):

    def __init__(self, name):

        super().__init__()
        self.setWindowTitle("Focus on node")
        self.setGeometry(450, 350, 200, 130)

        layout = QFormLayout()

        self.label_name = QLabel("Node name/id:")
        self.input_name = QLineEdit()
        self.input_name.setText(name)
        layout.addRow(self.label_name, self.input_name)
        
        self.buttonBox = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.buttonBox.accepted.connect(self.accept)
        self.buttonBox.rejected.connect(self.reject)
        layout.addRow(self.buttonBox)

        self.setLayout(layout)
        self.setModal(True) 


    def getValue(self):

        return self.input_name.text()
    

class OkCancelDialog(QDialog):

    def __init__(self, message):

        super().__init__()
        self.setWindowTitle("Please Confirm:")
        self.setGeometry(450, 350, 200, 130)

        layout = QFormLayout()

        self.label = QLabel(message)
        layout.addRow(self.label)
        
        self.buttonBox = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.buttonBox.accepted.connect(self.accept)
        self.buttonBox.rejected.connect(self.reject)
        layout.addRow(self.buttonBox)

        self.buttonBox.accepted.connect(self.accept)
        self.buttonBox.rejected.connect(self.reject)

        self.setLayout(layout)
        self.setModal(True) 

