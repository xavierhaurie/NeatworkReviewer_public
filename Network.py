################################################################################
#                                                                              #
# Network.py - Previewer's data model                                                       #
#                                                                              # 
# The simplest way to create an instance of any of these classes is by calling #
# their constructor with no parameters. In this case the object attributes     #
# must be set "manually" after object creation. This is done for instance when #
# creating fictitious nodes for guiding the NeatWork designer.                 #
# (see NetworkEditor.py)                                                       #
#                                                                              #
# The Network class represents any of these files. Attributes that are not     #
# present in a specific file type are set to None in the Network object. It's  #
# akin to polymorphism, allowing for different behaviors based on the file     #
# type.                                                                        #
#                                                                              #
# Although not required, we could populate the default values of the various   #
# classes' attributes like for the Node and Pipe classes below.                #                                                         #
#                                                                              #
# The NetworkParser class is in charge of populating a network from the        #
# contents of NeatWork file (.tpo, .dsg. .sim) and is not discussed here.      #
#                                                                              #
################################################################################


import re
from geopy import distance
from math import sqrt, atan2, degrees
from PyQt5 import QtPositioning
import geopandas as gpd
import logging
from decimal import Decimal
import utm
from unidecode import unidecode


COORDINATES_MODE_LAT_LONG = 'LAT_LONG'
COORDINATES_MODE_UTM = 'UTM'
COORDINATES_MODE_CARTESIAN = 'CARTESIAN'
COORDINATES_MODE = COORDINATES_MODE_LAT_LONG  # LAT_LONG, UTM, CARTESIAN
# COORDINATES_MODE = COORDINATES_MODE_CARTESIAN

class Node:
    
    
    def __init__(self):
        self.name = None
        self.height = None
        self.height_safety_factor = 1
        self.ideal_orifice = None
        self.commercial_orifice = None
        self.is_faucet = False
        self.is_source = False
        self.num_faucets = 0
        

class Pipe:
    

    def __init__(self):
        self.pred = None
        self.succ = None
        self.length = None
        self.diameter_id_1 = None
        self.diameter_id_2 = None
        self.length_1 = None
        self.length_2 = None
        self.field_8 = None


# Although not required, we could populate the default values of the Propety class attributes
class Property:


    def __init__(self):
        
        pass
        

class LoadFactor:


    def __init__(self):
        
        pass
    
    
class Diameter:
    

    def __init__(self):
        
        pass
    
    
class Orifice:


    def __init__(self):
        
        pass


class Flow:


    def __init__(self):
        
        pass
    

class FlowQuantiles:


    def __init__(self):
        
        pass
    
    
class Velocity:


    def __init__(self):
        
        pass
    
    
class Pressure:


    def __init__(self):
        
        pass
    

class Network:


    def __init__(self, file_name_root, file_name_extension, ref_point=None):

        logging.info(f"Creating network with file name root {file_name_root} and extension {file_name_extension}")
        # logging.info(f"Creating nertwork")
        self.file_name_root = file_name_root
        self.file_name_extension = file_name_extension
        self.clear()
        
    
    def clear(self):
        
        self.source = None
        self.nodes = dict()
        self.pipes = dict()
        self.default_properties = dict()
        self.load_factors = dict()
        self.diameters = dict()
        self.orifices = dict()
        self.global_average = None
        self.global_flow_average = None
        self.flows = dict()
        self.flow_quantiles = dict()
        self.velocities = dict()
        self.pressures = dict()
        self.final_properties = dict() 
    

    