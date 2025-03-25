from Sim import Flows, Percentiles, Speeds, Pressures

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
    
        window.show()