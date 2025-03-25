from Sim import Flows, Percentiles, Speeds, Pressures
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure
import numpy as np
import matplotlib.pyplot as plt
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget


class SimViewer():

    def __init__(self, sim_file_root_path):

        self.flow_file_path = sim_file_root_path + '.simf.csv'
        self.percentiles_file_path = sim_file_root_path + '.simpe.csv'
        self.speeds_file_path = sim_file_root_path + '.sims.csv'
        self.pressures_file_path = sim_file_root_path + '.simpr.csv'

        self.flows = Flows(self.flow_file_path)
        self.percentiles = Percentiles(self.percentiles_file_path)
        self.speeds = Speeds(self.speeds_file_path)
        self.pressures = Pressures(self.pressures_file_path)
        

    def show_aggregate_plots(self, window):
        
        # window.setWindowFlags(WindowStaysOnTopHint)
        # window.show()
        # window.setWindowFlags(Window)
        # window.show()
    



        figure = plt.figure()
        canvas = FigureCanvas(figure)
        # window.toolbar = NavigationToolbar(window.canvas, self)


        # Add a subplot to the figure
        ax = figure.add_subplot(111)
        ax.plot([1, 2, 3], [4, 5, 6])



        layout = QVBoxLayout()
        # layout.addWidget(window.toolbar)
        layout.addWidget(canvas)

        widget = QWidget()
        widget.setLayout(layout)
        # window.setCentralWidget(widget)

        window.show()







"""
# this works for text windows alerady

        self.setWindowTitle("title")
        self.setWindowTitle(title)
        self.setGeometry(x, y, w, h)

        # self.setWindowFlags(Qt.CustomizeWindowHint | Qt.WindowTitleHint | Qt.WindowCloseButtonHint)
        layout = QVBoxLayout()
        # self.button = QPushButton("Push for Window")
        # layout.addWidget(self.button)
        self.setLayout(layout)
















        categories = ['A', 'B', 'C', 'D']
        values1 = [3, 7, 8, 5]
        values2 = [4, 6, 7, 8]
        values3 = [5, 8, 6, 7]

        x = np.arange(len(categories))
        width = 0.2

        window.canvas.axes.clear()
        window.canvas.axes.bar(x - width, values1, width, label='Group 1')
        window.canvas.axes.bar(x, values2, width, label='Group 2')
        window.canvas.axes.bar(x + width, values3, width, label='Group 3')

        window.canvas.axes.set_xticks(x)
        window.canvas.axes.set_xticklabels(categories)
        window.canvas.axes.set_title('Multi-Bar Graph')
        window.canvas.axes.legend()
        window.canvas.draw()



        window.show()
"""