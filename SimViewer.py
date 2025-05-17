from Sim import Flows, Percentiles, Speeds, Pressures
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure
import numpy as np
import matplotlib.pyplot as plt
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget
import logging

class SimViewer():

    # NOTE: when a Network parses a .sim file, it will create the flows, percentiles, speeds and pressures files
    # We'll just change its name so there is no confudion in the rest of the sim-related code

    def __init__(self, network, main_window):
        self.data = network
        self.main_window = main_window
        self.plts = []


    def show_all_plots(self):

        plt.close('all')

        self.show_avg_flow_plot()
        self.show_pct_too_low()
        self.show_flows_histogram()
         


    def show_avg_flow_plot(self):

        values = self.data.flows.values()

        sorted_flow = sorted(values, key=lambda x: x.flow_mean)
        n = [row.faucet for row in sorted_flow]
        avg = [row.flow_mean for row in sorted_flow]

        fig = plt.figure()
        fig.canvas.manager.window.setGeometry(100, 100, 800, 600)
        fig.suptitle('Average Flow at Faucets')
        
        axes = fig.add_axes([0.1, 0.1, 0.9, 0.9])
        axes.figure.canvas.parent = self.main_window

        axes.plot(n, avg, color='blue', label='Average faucet flow')
        axes.set_title('Average Flow at faucet')
        axes.set_xlabel('faucet id')
        axes.set_ylabel('L/sec')
        axes.legend()
        axes.grid(True)

        fig.show()


    def show_pct_too_low(self):
        
        values = self.data.flows.values()

        sorted_flow = sorted(values, key=lambda x: - x.below_low_threshold)
        
        n = [row.faucet for row in sorted_flow]

        flows = [row.below_low_threshold for row in sorted_flow]

        fig = plt.figure()
        fig.canvas.manager.window.setGeometry(150, 150, 800, 600)
        fig.suptitle(f"% Occurrence of faucet with flow below threshold")

        axes = fig.add_axes([0.1, 0.1, 0.9, 0.9])
        
        axes.figure.canvas.parent = self.main_window

        axes.plot(n, flows, marker='', label=f" < {0}")
        axes.set_title('% occurances of flow less than ' + f"{0}")
        axes.set_xlabel('faucet id')
        axes.axes.set_ylabel('% simulation cases')
        axes.legend()
        axes.grid(True)

        fig.show()


    def show_flows_histogram(self):

        values = self.data.flows.values()

        sorted_flow = sorted(values, key=lambda x: x.flow_mean)
        f_avg = [row.flow_mean for row in sorted_flow]
        f_min = [row.flow_min for row in sorted_flow]
        f_max = [row.flow_max for row in sorted_flow]
        
        range_max = max(max(f_min), max(f_avg), max(f_max)) + min(f_min)
        
        fig = plt.figure()
        fig.canvas.manager.window.setGeometry(100, 100, 800, 600)
        fig.suptitle('Histograms of min, average and max flow at faucets')

        fig, (ax1, ax2, ax3) = plt.subplots(3)
       
        ax1.hist(f_min, bins=30, label='Min', color='red', range=(0, range_max))
        ax2.hist(f_avg, bins=30, label='Avg', color='blue', range=(0, range_max))
        ax3.hist(f_max, bins=30, label='Max', color='green', range=(0, range_max))

        fig.suptitle('Histogram of min, average and max flow at faucets')
        ax1.set_title('Min faucet flow histogram')
        ax2.set_title('Mean faucet flow histogram')
        ax3.set_title('Max faucet flow histogram')
        ax1.set_xlabel('L/sec')
        ax2.set_xlabel('L/sec')
        ax3.set_xlabel('L/sec')
        ax1.set_ylabel('# Faucets')
        ax2.set_ylabel('# Faucets')
        ax3.set_ylabel('# Faucets')
        fig.subplots_adjust(hspace=1.2)

        fig.show()
        
        
    def show_percentiles_plot(self):
        pass


    def show_speeds_plot(self):
        pass


