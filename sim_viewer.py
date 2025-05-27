from sim import Flows, Percentiles, Speeds, Pressures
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

        self.show_flows_histogram()
        self.show_pct_too_low()
        self.show_avg_flow_plot()         


    def show_avg_flow_plot(self):

        keys = self.data.flows.keys()
        sorted_faucets = sorted(keys, key=lambda faucet: self.data.flows[faucet].flow_mean)
        
        sorted_avg_flow = [self.data.flows[faucet].flow_mean for faucet in sorted_faucets]
        sorted_flow_10pct = [self.data.flow_quantiles[faucet].quantile_lt_10 for faucet in sorted_faucets]
        sorted_flow_90pct = [self.data.flow_quantiles[faucet].quantile_lt_90 for faucet in sorted_faucets]

        n = range(len(sorted_faucets))

        fig = plt.figure()
        fig.canvas.manager.window.setGeometry(100, 100, 800, 600)
        fig.canvas.manager.window.setWindowTitle(f"Average flow at faucets")
        fig.suptitle('Average Flow at Faucets')
        
        axes = fig.add_axes([0.1, 0.1, 0.9, 0.9])
        axes.figure.canvas.parent = self.main_window

        axes.plot(n, sorted_avg_flow, color='blue', label='Average')
        axes.plot(n, sorted_flow_10pct, color='orange', label='10th Percentile')
        axes.plot(n, sorted_flow_90pct, color='green', label='90th Percentile')
        
        axes.set_title('Histograms/Distribution of flow at faucets')
        axes.set_xlabel('faucet #')
        axes.set_ylabel('L/sec')
        axes.legend()
        axes.grid(True)

        fig.show()


    def show_pct_too_low(self):
        
        values = self.data.flows.values()

        sorted_flow = sorted(values, key=lambda x: - x.below_low_threshold)
        
        n = range(len(sorted_flow))

        flows = [row.below_low_threshold for row in sorted_flow]

        fig = plt.figure()
        fig.canvas.manager.window.setGeometry(150, 150, 800, 600)
        fig.canvas.manager.window.setWindowTitle(f"% Occurrence of faucet with flow below threshold")
        fig.suptitle('Percentage of simulation cases with flow below threshold')

        axes = fig.add_axes([0.1, 0.1, 0.9, 0.9])
        
        axes.figure.canvas.parent = self.main_window

        threshold = self.data.default_properties['seuil']

        axes.plot(n, flows, marker='', label=f" < {threshold}")
        axes.set_title('% occurances of flow less than ' + f"{threshold}")
        axes.set_xlabel('faucet #')
        axes.axes.set_ylabel('% simulation cases')
        axes.legend()
        axes.grid(True)

        fig.show()


    def show_flows_histogram(self):

        values = self.data.flows.values()

        sorted_flow = sorted(values, key=lambda x: x.flow_mean)
        f_avg = [row.flow_mean for row in sorted_flow]
        f_10pct = [row.flow_min for row in sorted_flow]
        f_90pct = [row.flow_max for row in sorted_flow]
        
        range_max = max(max(f_10pct), max(f_avg), max(f_90pct)) + min(f_10pct)
                
        fig, (ax1, ax2, ax3) = plt.subplots(3)
       
        fig.canvas.manager.window.setGeometry(200, 200, 800, 600)
        fig.canvas.manager.window.setWindowTitle(f"Histograms of flow at faucets")
        fig.suptitle('Histogram of 10th percentile, average and 90th percentile flow at faucets')

        ax1.hist(f_10pct, bins=30, label='10th percentile', color='red', range=(0, range_max))
        ax2.hist(f_avg, bins=30, label='Avg', color='blue', range=(0, range_max))
        ax3.hist(f_90pct, bins=30, label='90% percentile', color='green', range=(0, range_max))

        ax1.set_title('10% percentile')
        ax2.set_title('Average')
        ax3.set_title('90% percentile')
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


