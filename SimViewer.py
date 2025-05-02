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


    def show_all_plots(self):

        # in reverse order. The last one will be on top of the pile
        self.show_pressures_plot()
        self.show_load_factor_plot()
        self.show_flow_stats_plot()
        self.show_flows_histogram()
        self.show_flows_plot() 
        self.show_flows_plot2()   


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
        axes.plot(n, min, color='red', label='Min faucet flow at same faucet')
        axes.plot(n, max, color='green', label='Max faucet flow at same faucet')
        axes.set_title('Flow at faucet')
        axes.set_xlabel('faucet id')
        axes.set_ylabel('L/sec')
        axes.legend()
        axes.grid(True)

        fig.show()


    def show_flows_plot2(self):

        values = self.data.flows.values()

        sorted_flow_by_avg = sorted(values, key=lambda x: x.flow_mean)
        sorted_flow_by_min = sorted(values, key=lambda x: x.flow_min)
        sorted_flow_by_max = sorted(values, key=lambda x: x.flow_max)
        n = [row.faucet for row in sorted_flow_by_avg]
        avg = [row.flow_mean for row in sorted_flow_by_avg]
        min = [row.flow_min for row in sorted_flow_by_min]
        max = [row.flow_max for row in sorted_flow_by_max]

        fig = plt.figure()
        fig.canvas.manager.window.setGeometry(100, 100, 800, 600)

        axes = fig.add_axes([0.1, 0.1, 0.9, 0.9])
        axes.figure.canvas.parent = self.main_window

        axes.plot(n, avg, color='blue', label='Avg faucet flow overall')
        axes.plot(n, min, color='red', label='Min faucet flow overall')
        axes.plot(n, max, color='green', label='Max faucet flow overall')
        axes.set_title('Flow at faucet')
        axes.set_xlabel('faucet id')
        axes.set_ylabel('L/sec')
        axes.legend()
        axes.grid(True)

        fig.show()


    def show_flows_histogram(self):

        values = self.data.flows.values()

        sorted_flow = sorted(values, key=lambda x: x.flow_mean)
        n = [row.faucet for row in sorted_flow]
        favg = [row.flow_mean for row in sorted_flow]
        fmin = [row.flow_min for row in sorted_flow]
        fmax = [row.flow_max for row in sorted_flow]
        
        fig = plt.figure()
        fig.canvas.manager.window.setGeometry(100, 100, 800, 600)


        fig, (ax1, ax2, ax3) = plt.subplots(3)
       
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


    def show_load_factor_plot(self):

        values = self.data.load_factors.values()
        
        sorted_load_factor = sorted(values, key=lambda x: x.load_factor)
        n = [row.node_name for row in sorted_load_factor]
        load_factors = [row.load_factor for row in sorted_load_factor]

        fig = plt.figure()
        fig.canvas.manager.window.setGeometry(150, 150, 800, 600)

        axes = fig.add_axes([0.1, 0.1, 0.9, 0.9])
        
        axes.figure.canvas.parent = self.main_window

        axes.plot(n, load_factors, marker='', label='Load Factor')
        axes.set_title('Faucet Load Factor')
        axes.set_xlabel('Faucet id')
        axes.set_ylabel('Load Factor')
        axes.legend()
        axes.grid(True)

        fig.show()

    def show_percentiles_plot(self):
        pass

    def show_speeds_plot(self):
        pass

    def show_pressures_plot(self):

        values = self.data.pressures.values()

        sorted_pressure_by_avg = sorted(values, key=lambda x: x.pressure_mean)
        sorted_pressure_by_min = sorted(values, key=lambda x: x.pressure_min)
        sorted_pressure_by_max = sorted(values, key=lambda x: x.pressure_max)
        n = [row.node_id for row in sorted_pressure_by_avg]
        avg = [row.pressure_mean for row in sorted_pressure_by_avg]
        min = [row.pressure_min for row in sorted_pressure_by_min]
        max = [row.pressure_max for row in sorted_pressure_by_max]

        fig = plt.figure()
        fig.canvas.manager.window.setGeometry(100, 100, 800, 600)

        axes = fig.add_axes([0.1, 0.1, 0.9, 0.9])
        axes.figure.canvas.parent = self.main_window

        axes.plot(n, avg, color='blue', label='Avg node pressure at node')
        axes.plot(n, min, color='red', label='Min pressure at same node')
        axes.plot(n, max, color='green', label='Max pressure at same node')
        axes.set_title('pressure at node')
        axes.set_xlabel('node id')
        axes.set_ylabel('Pressure (units)')
        axes.legend()
        axes.grid(True)

        fig.show()

        pass

