import sys
from PyQt5.QtCore import QUrl
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QPushButton, QSplitter
from PyQt5.QtQuick import QQuickView
from PyQt5.QtCore import Qt

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("PyQt5 Map Example")
        self.setGeometry(100, 100, 800, 600)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        splitter = QSplitter(Qt.Horizontal)

        # Create the QML map view
        map_view = QQuickView()
        map_view.setSource(QUrl("main4.qml"))
        map_container = QWidget.createWindowContainer(map_view)
        splitter.addWidget(map_container)

        # Create the "Quit" button
        button_widget = QWidget()
        button_layout = QVBoxLayout(button_widget)
        quit_button = QPushButton("Quit")
        quit_button.clicked.connect(QApplication.instance().quit)
        button_layout.addWidget(quit_button)
        splitter.addWidget(button_widget)

        layout.addWidget(splitter)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
    