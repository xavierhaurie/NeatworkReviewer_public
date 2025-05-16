import csv
import logging


class Flows:
    def __init__(self, csv_file_path):
        self.flows = []
        with open(csv_file_path, newline='') as csvfile:
            reader = csv.reader(csvfile, delimiter=',', quotechar='"')
            read_first_row = False
            for row in reader:
                # split_row = row.split(',')
                if not read_first_row:
                    read_first_row = True
                    global_average_label = row[0]
                    if (global_average_label != 'Global average'):
                        raise Exception('Should start with "Global average", not {global_average_label}')
                    self.global_average = row[3]
                else:
                    self.flows.append(Flow(row))
                    

class Flow:   
    def __init__(self, row):
        # cast all values to their correct type. Otherwise they are all treated as Strings,
        # and they don't plot correctly - see https://stackoverflow.com/questions/48062499/matplotlib-y-axis-values-are-not-ordered
        self.faucet_id = row[0]
        self.num_occurrences_open = int(row[1])
        self.min = float(row[2])
        self.avg = float(row[3])
        self.max = float(row[4])
        self.variability = float(row[5])
        self.below_low_threshold = float(row[6])
        self.above_high_threshold = float(row[7])
        self.failures = int(row[8])
    
    
class Percentiles:
    def __init__(self, csv_file_path):
        self.percentiles = []
        with open(csv_file_path, newline='') as csvfile:
            reader = csv.reader(csvfile, delimiter=',', quotechar='"')
            for row in reader:
                logging.info(', '.join(row))
                self.percentiles.append(Percentile(row))


class Percentile:
    def __init__(self, row):
        self.faucet_id = row[0]
        self.occurences = row[1]
        self.min = row[2]
        self.lt_10pct = row[3]
        self.lt_25pct = row[4]
        self.lt_50pct = row[5]
        self.lt_75pct = row[6]
        self.lt_90pct = row[7]
        self.max = row[8]


class Speeds:
    def __init__(self, csv_file_path):
        self.speeds = []
        with open(csv_file_path, newline='') as csvfile:
            reader = csv.reader(csvfile, delimiter=',', quotechar='"')
            for row in reader:
                logging.info(', '.join(row))
                self.speeds.append(Speed(row))


class Speed:
    def __init__(self, row):
        self.pipe_id = row[0]
        self.num_simulations = row[1]
        self.avg = row[2]
        self.max = row[3]


class Pressures:
    def __init__(self, csv_file_path):
        self.pressures = []
        with open(csv_file_path, newline='') as csvfile:
            reader = csv.reader(csvfile, delimiter=',', quotechar='"')
            for row in reader:
                logging.info(', '.join(row))
                self.pressures.append(Pressure(row))


class Pressure:
    def __init__(self, row):
        self.node_id = row[0]
        self.min = row[1]
        self.avg = row[2]
        self.max = row[3]




