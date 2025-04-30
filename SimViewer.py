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
        
        self.show_flows_histogram()
        self.show_flow_stats_plot()


    # not used
    def show_flows_plot(self):

        values = self.data.flows.values()

        sorted_flow = sorted(values, key=lambda x: x.flow_mean)
        n = [row.faucet for row in sorted_flow]
        avg = [row.flow_mean for row in sorted_flow]
        min = [row.flow_min for row in sorted_flow]
        max = [row.flow_max for row in sorted_flow]

        fig = plt.figure()
        fig.canvas.manager.window.setGeometry(100, 100, 800, 600)

        axes = fig.add_axes([0.1, 0.1, 0.9, 0.9])
        axes.figure.canvas.parent = self.main_window

        axes.plot(n, avg, color='blue', label='Avg faucet flow')
        axes.set_title('Flow at faucet')
        axes.set_xlabel('faucet id')
        axes.set_ylabel('Flow')
        axes.legend()
        axes.grid(True)

        fig.show()


    def show_flows_histogram(self):

        values = self.data.flows.values()

        sorted_flow = sorted(values, key=lambda x: x.flow_mean)
        fmin = [row.flow_min for row in sorted_flow]
        favg = [row.flow_mean for row in sorted_flow]
        fmax = [row.flow_max for row in sorted_flow]
        
        # data = {
        #     "Average": [row.flow_mean for row in sorted_flow],
        #     "Minimum": [row.flow_min for row in sorted_flow],
        #     "Maximum": [row.flow_max for row in sorted_flow],
        # }
        
        # x = np.arange(len(n))  # the label locations
        # width = 0.25  # the width of the bars
        # multiplier = 0

        # fig, ax = plt.subplots(layout='constrained')

        # for type, datum in data.items():
        #     offset = width * multiplier
        #     rects = ax.bar(x + offset, datum, width, label=None)
        #     ax.bar_label(rects, padding=3)
        #     multiplier += 1


        # fig = plt.figure()
        # fig.canvas.manager.window.setGeometry(100, 100, 800, 600)


        fig, (ax1, ax2, ax3) = plt.subplots(3)
        # fig.title('Histogram of min, average and max flow at faucets')
        # ax1.hist(fmin, bins=100, label='Min', color='red', title='Min faucet flow histogram')
        # ax2.hist(favg, bins=100, label='Avg', color='blue', title='Mean faucet flow histogram')
        # ax3.hist(fmax, bins=100, label='Max', color='green', title='Max faucet flow histogram')

        # fig.title('Histogram of min, average and max flow at faucets')
        ax1.hist(fmin, bins=100, label='Min', color='red')
        ax2.hist(favg, bins=100, label='Avg', color='blue')
        ax3.hist(fmax, bins=100, label='Max', color='green')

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
        
        # axes = fig.add_axes([0.1, 0.1, 0.9, 0.9])
        # axes.figure.canvas.parent = self.main_window

        # axes.hist(avg, bins=100, label='Avg')
        
        # axes.set_title('Faucet flow histogram')
        # axes.set_xlabel('Flow range')
        # axes.axes.set_ylabel('# Instances')
        # axes.legend()
        # axes.grid(True)

        ax1.figure.canvas.parent = self.main_window
        ax2.figure.canvas.parent = self.main_window
        ax3.figure.canvas.parent = self.main_window

        fig.canvas.manager.window.setGeometry(180, 180, 800, 800)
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

        fig.show()


# self.canvas.draw()
    def show_percentiles_fig(self):
        pass

    def show_speeds_fig(self):
        pass

    def show_pressures_fig(self):
        pass


    def plot_sorted_columns(flow, axes):
        pass
       
