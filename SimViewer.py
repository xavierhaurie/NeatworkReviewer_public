from Sim import Flows, Percentiles, Speeds, Pressures
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure
import numpy as np
import matplotlib.pyplot as plt
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget


class SimViewer():

    def __init__(self, sim_file_root_path):

        self.flows_file_path = sim_file_root_path + '.simf.csv'
        self.percentiles_file_path = sim_file_root_path + '.simpe.csv'
        self.speeds_file_path = sim_file_root_path + '.sims.csv'
        self.pressures_file_path = sim_file_root_path + '.simpr.csv'

        self.flows = Flows(self.flows_file_path)
        self.percentiles = Percentiles(self.percentiles_file_path)
        self.speeds = Speeds(self.speeds_file_path)
        self.pressures = Pressures(self.pressures_file_path)
        

    def show_aggregate_plots(self):
    
        self.flows_fig = plt.figure("Flows at the faucets")
        plt.get_current_fig_manager().window.setGeometry(100, 100, 800, 600)

        self.percentilesfig = plt.figure("Percentiles")
        plt.get_current_fig_manager().window.setGeometry(200, 200, 800, 600)

        self.speeds_fig = plt.figure("Speeds in the pipes")
        plt.get_current_fig_manager().window.setGeometry(300, 300, 800, 600)

        self.pressures_fig = plt.figure("Pressures at the faucets")
        plt.get_current_fig_manager().window.setGeometry(400, 400, 800, 600)
        
        plt.show()
        # plt.pause(1e-9)
        # fig.canvas.manager.window.activateWindow()
        # fig.canvas.manager.window.raise_()
