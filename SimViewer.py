from Sim import Flows, Percentiles, Speeds, Pressures
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure
import numpy as np
import matplotlib.pyplot as plt
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget
import logging

class SimViewer():

    # def __init__(self, sim_file_root_path):

    #     self.flows_file_path = sim_file_root_path + '.simf.csv'
    #     self.percentiles_file_path = sim_file_root_path + '.simpe.csv'
    #     self.speeds_file_path = sim_file_root_path + '.sims.csv'
    #     self.pressures_file_path = sim_file_root_path + '.simpr.csv'

    #     self.flows = Flows(self.flows_file_path)
    #     self.percentiles = Percentiles(self.percentiles_file_path)
    #     self.speeds = Speeds(self.speeds_file_path)
    #     self.pressures = Pressures(self.pressures_file_path)
        

    # NOTE: when a Network parses a .sim file, it will create the flows, percentiles, speeds and pressures files
    # We'll just change its name so there is no confudion in the rest of the sim-related code

    def __init__(self, network, main_window):
        self.data = network
        self.main_window = main_window


    def show_all_plots(self):
        
        # self.flows_fig = plt.figure("Flows at the faucets")
        # self.flows_fig.canvas.manager.window.setGeometry(100, 100, 800, 600)
        # self.flows_fig.canvas.manager.window.activateWindow()
        self.show_flows_plot()
        self.show_flow_stats_plot()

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
        
    def show_flows_plot(self):

        values = self.data.flows.values()

        sorted_flow = sorted(values, key=lambda x: x.flow_mean)
        n = [row.faucet for row in sorted_flow]
        avg = [row.flow_mean for row in sorted_flow]
        
        fig = plt.figure()
        fig.canvas.manager.window.setGeometry(100, 100, 800, 600)

        axes = fig.add_axes([0.1, 0.1, 0.9, 0.9])
        axes.figure.canvas.parent = self.main_window

        axes.plot(n, avg, marker='x', label='Avg faucet flow')
        axes.set_title('Average faucet flow')
        axes.set_xlabel('faucet id')
        axes.axes.set_ylabel('Flow')
        axes.legend()
        axes.grid(True)

        fig.show()


    def show_flow_stats_plot(self):
        
        values = self.data.flows.values()

        sorted_flow = sorted(values, key=lambda x: x.variability)

        n = [row.faucet for row in sorted_flow]
        var = [row.variability for row in sorted_flow]
        ltpt1 = [row.ltpt1 for row in sorted_flow]
        gtpt3 = [row.gtpt3 for row in sorted_flow]
        failures = [row.num_failures for row in sorted_flow]

        fig = plt.figure()
        fig.canvas.manager.window.setGeometry(150, 150, 800, 600)

        axes = fig.add_axes([0.1, 0.1, 0.9, 0.9])
        
        axes.figure.canvas.parent = self.main_window

        axes.plot(n, var, marker='', label='Variability')
        axes.plot(n, ltpt1, marker='', label='< 0.1')
        axes.plot(n, gtpt3, marker='', label='> 0.3')
        axes.plot(n, failures, marker='x', label='failures')
        axes.set_title('Faucet flow variability, etc.')
        axes.set_xlabel('faucet id')
        axes.axes.set_ylabel('%')
        axes.legend()
        axes.grid(True)


# self.canvas.draw()
    def show_percentiles_fig(self):
        pass

    def show_speeds_fig(self):
        pass

    def show_pressures_fig(self):
        pass


    def plot_sorted_columns(flow, axes):
        pass
       
