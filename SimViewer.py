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
        

    def show_aggregate_plots(self, main_window):
    
        # self.flows_fig = plt.figure("Flows at the faucets")
        # self.flows_fig.canvas.manager.window.setGeometry(100, 100, 800, 600)
        # self.flows_fig.canvas.manager.window.activateWindow()
        self.show_flows_plot(main_window)

        # self.percentiles_fig = plt.figure("Percentiles")
        # self.percentiles_fig.canvas.manager.window.setGeometry(150, 150, 800, 600)
        # self.percentiles_fig.canvas.manager.window.activateWindow()

        # self.speeds_fig = plt.figure("Speeds in the pipes")
        # self.speeds_fig.canvas.manager.window.setGeometry(200, 200, 800, 600)
        # self.speeds_fig.canvas.manager.window.activateWindow()

        # self.pressures_fig = plt.figure("Pressures at the faucets")
        # self.pressures_fig.canvas.manager.window.setGeometry(250, 250, 800, 600)
        # self.pressures_fig.canvas.manager.window.activateWindow()
        
        plt.show()
        
    def show_flows_plot(self, main_window):
        
        sorted_flow = sorted(self.flows.flows, key=lambda x: x.avg)
        n = [row.faucet_id for row in sorted_flow]
        avg = [row.avg for row in sorted_flow]
        min = [row.min for row in sorted_flow]
        max = [row.max for row in sorted_flow]

        fig = plt.figure()

        axes = fig.add_axes([0.1, 0.1, 0.9, 0.9])
        
        axes.figure.canvas.parent = main_window
        # axes.figure.canvas.parent = self.flows_fig

        axes.plot(n, avg, marker='', label='Avg faucet flow')
        axes.plot(n, min, marker='', label='Min faucet flow')
        axes.plot(n, max, marker='', label='Max faucet flow')
        axes.set_title('Average faucet flow')
        axes.set_xlabel('faucet id')
        axes.axes.set_ylabel('Flow')
        axes.legend()
        axes.grid(True)
        # self.flows_fig.canvas.draw()
        # self.flows_fig.canvas.manager.window.activateWindow()
        # self.flows_fig.show()


# self.canvas.draw()
    def show_percentiles_fig(self):
        pass

    def show_speeds_fig(self):
        pass

    def show_pressures_fig(self):
        pass


    def plot_sorted_columns(flow, axes):
        pass
       
