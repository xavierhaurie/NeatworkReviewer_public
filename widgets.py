from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QWidget, QTextEdit, QMessageBox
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
