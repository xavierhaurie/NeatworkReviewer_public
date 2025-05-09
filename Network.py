#
#
# Combines the data model for a network with the parsing functionality
#
#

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
        self.improve_height = None
        self.height_safety_factor = 1
        self.ideal_orifice = None
        self.commercial_orifice = None
        self.is_faucet = False
        self.is_source = False
        self.num_faucets = 0
        
    
    def Create(parsed_elements, file_extension):

        logging.debug(f"parsing elements for Node = {parsed_elements}")

        node = Node()

        node.name = parsed_elements[0]
        node.height = float(parsed_elements[1])
        node.height_safety_factor = 1

        if COORDINATES_MODE == COORDINATES_MODE_UTM:
            node.utm_easting = float(parsed_elements[2]) - 500000
            node.utm_northing = float(parsed_elements[3])
            node.utm_latitude, node.utm_longitude = utm.to_latlon(node.utm_easting, node.utm_northing, node.utm_zone_number, node.utm_zone_letter)
        elif COORDINATES_MODE == COORDINATES_MODE_LAT_LONG:
            node.latitude = float(parsed_elements[3])
            node.longitude = float(parsed_elements[2])
        elif COORDINATES_MODE == COORDINATES_MODE_CARTESIAN:
            node.delta_x = float(parsed_elements[3])
            node.delta_y = float(parsed_elements[2])
        else:

            logging.error(f"unknown coordinates mode: {COORDINATES_MODE}")

            raise Exception(f"Invalid coordinates mode: {COORDINATES_MODE}")
        
        if file_extension == '.tpo':
            node.num_faucets = parsed_elements[4]
            node.is_source = parsed_elements[5] == '0'
            node.is_faucet = parsed_elements[5] == '2' 
            # 1 is for a standard, intermediate node
        else: 
            node.ideal_orifice = parsed_elements[4]
            node.commercial_orifice = parsed_elements[5]
            node.is_faucet = parsed_elements[6] == '2'
            node.is_source = parsed_elements[6] == '0'
            
        return node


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


    def Create(parsed_elements, file_extension):
        
        logging.debug(f"parsing elements for Pipe = {parsed_elements}")

        p = Pipe()

        # TODO: expected line length depends on file type
        # if len(parsed_elements) != 8 and len(parsed_elements) != 3:
        #     raise Exception(f"Invalid number of elements for a pipe at line: {', '.join(parsed_elements)}, should be 8 for a pipe)")
        p.pred = parsed_elements[0]
        p.succ = parsed_elements[1]
        p.length = float(parsed_elements[2])
        if file_extension != '.tpo':
            p.length_1 = float(parsed_elements[3])
            p.diameter_id_1 = parsed_elements[4]
            p.length_2 = float(parsed_elements[5])
            p.diameter_id_2 = parsed_elements[6]
            p.field_8 = parsed_elements[7]

        return p


class Property:


    def __init__(self):
        
        pass
        

    def Create(parsed_elements):   

        logging.debug(f"parsing elements for DefaultProperty = {parsed_elements}")

        p = Property()

        p.name = parsed_elements[0]
        p.value = parsed_elements[1]

        return p


class LoadFactor:


    def __init__(self):
        
        pass
    
    
    def Create(self, parsed_elements):    
        
        logging.debug(f"parsing elements for LoadFactor = {parsed_elements}")

        lf = LoadFactor()

        # if len(parsed_elements) != 3:
        #     raise Exception(f"Invalid number of elements in line: {', '.join(parsed_elements)}, should be 3 for a load factor)")
        lf.node_name = parsed_elements[0]
        lf.load_factor = float(parsed_elements[1])
        lf.field_3 = parsed_elements[2]

        return lf


class Diameter:
    

    def __init__(self):
        
        pass
    
    
    def Create( parsed_elements):  
 
        logging.debug(f"parsing elements for Diameter = {parsed_elements}")

        d = Diameter()
       
        # if len(parsed_elements) != 9:
        #     raise Exception(f"Invalid number of elements in line: {', '.join(parsed_elements)}, should be 9 for a diameter)")
        d.id = parsed_elements[0]
        d.diam_inch = parsed_elements[1]
        d.length_maybe = float(parsed_elements[2])
        d.diameter = float(parsed_elements[3])
        d.cost = Decimal(parsed_elements[4])
        d.max_pressure = float(parsed_elements[5])
        d.field_7 = parsed_elements[6]
        d.field_8 = parsed_elements[7]
        d.field_9 = parsed_elements[8]

        return d
    

class Orifice:


    def __init__(self):
        
        pass


    def Create(parsed_elements): 

        logging.debug(f"parsing elements for Orifice = {parsed_elements}") 
        
        o = Orifice()

        o.diameter = float(parsed_elements[0])
        o.field_7 = parsed_elements[1]
        o.field_8 = parsed_elements[2]
        o.field_9 = parsed_elements[3]
        o.field_10 = parsed_elements[4]
       
        return o


class Flow:


    def __init__(self):
        
        pass
    
    
    def Create(parsed_elements): 

        logging.debug(f"parsing elements for a Flow object = {parsed_elements}") 
        
        f = Flow()

        f.faucet = parsed_elements[0]
        f.occurences = int(parsed_elements[1])
        f.flow_min = float(parsed_elements[2])  
        f.flow_mean = float(parsed_elements[3])
        f.flow_max = float(parsed_elements[4])
        # TODO: check if setting the variability to 0 when a '?' is in the data is the  correct
        # way to handle it
        f.variability = 0 if parsed_elements[5] == '?' else float(parsed_elements[5])
        f.ltpt1 = float(parsed_elements[6])
        f.gtpt3 = float(parsed_elements[7])
        f.num_failures = int(parsed_elements[8])

        return f


class FlowQuantiles:


    def __init__(self):
        
        pass
    
    
    def Create(parsed_elements):  

        logging.debug(f"parsing elements for FlowQuantiles = {parsed_elements}") 

        fq = FlowQuantiles()

        fq.faucet = parsed_elements[0]
        fq.occurences = int(parsed_elements[1])
        fq.flow_min = float(parsed_elements[2])  
        fq.quantile_lt_10 = float(parsed_elements[3]) 
        fq.quantile_lt_25 = float(parsed_elements[4])
        fq.quantile_lt_50 = float(parsed_elements[5])
        fq.quantile_lt_75 = float(parsed_elements[6])
        fq.quantile_lt_90 = float(parsed_elements[7])
        fq.flow_max = float(parsed_elements[7])
        fq.field_10 = parsed_elements[9]

        return fq
    

class Velocity:


    def __init__(self):
        
        pass
    
    
    def Create(parsed_elements): 
          
        logging.debug(f"parsing elements for Velocity = {parsed_elements}") 
        
        v = Velocity()

        ##### need to handle   A -> A*B
        v.pred, v.succ = parsed_elements[0].split(' -> ')
        v.occurences = parsed_elements[1]
        v.velocity_mean = parsed_elements[2]
        v.velocity_max = parsed_elements[3]

        return v


class Pressure:


    def __init__(self):
        
        pass
    
    
    def Create(parsed_elements):  

        logging.debug(f"parsing elements for Pressure = {parsed_elements}") 
        
        p = Pressure()

        # if len(parsed_elements) != 4:
        #     raise Exception(f"Invalid number of elements in line: {', '.join(parsed_elements)}, should be 4 for a pressure)")
        p.node_id = parsed_elements[0]
        p.pressure_min = parsed_elements[1]
        p.pressure_mean = parsed_elements[2]
        p.pressure_max = parsed_elements[3]

        return p
    

def make_key(a, b):

    l = [a, b]
    l.sort()
    return ' -> '.join(l)


class Network:


    def __init__(self, file_name_root, file_extension, ref_point=None):

        logging.info(f"Creating network with file name root {file_name_root} and extension {file_extension}")
        # logging.info(f"Creating nertwork")
        self.file_name_root = file_name_root
        self.file_extension = file_extension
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
    
    
    def parse(self, content):

        logging.info("parsing network data")
        self.content = content
        lines = content.split('\n')
        phase = 'start'

        logging.info(f"Parser in phase {phase}")
            
        i = 0
        space_around_comma_pattern = r'^\s+,\s+'
        while i < len(lines):   # rewrite using a iterators or streams (pyxtension) or whatever is the convention in python
            skip_line = False
            line = lines[i]

            logging.info(f"Parsing line {i}: {line}")

            line = re.sub(space_around_comma_pattern, ',', line)
            line_elements = line.split(',') # use regex here b/c element can contain whitespace
            ## process the start of a new section if we've reached one
            element = line_elements[0] 
            if element.lower().replace('!', '') == "nodes" and phase == 'start':
                skip_line = True
                phase = 'nodes'

                logging.info(f"Parser in phase {phase}")
            
            elif element.lower().replace('!', '') == "pipes" and phase == 'nodes':
                skip_line = True
                phase = 'pipes'

                logging.info(f"Parser in phase {phase}")
            
            elif unidecode(element.strip()).lower().replace('!', '') in ['default properties', 'proprietes par defaut'] and phase == 'pipes':
                skip_line = True
                phase = 'default_properties'

                logging.info(f"Parser in phase {phase}")
            
            elif element.lower().replace('!', '') == 'loadfactor' and phase == 'default_properties':
                skip_line = True
                phase = 'load_factors'

                logging.info(f"Parser in phase {phase}")
            
            elif element.lower().replace('!', '') == 'diameters' and phase == 'load_factors':
                skip_line = True
                phase = 'diameters'

                logging.info(f"Parser in phase {phase}")
            
            elif element.lower().replace('!', '') == 'orifices' and phase == 'diameters':
                skip_line = True
                phase = 'orifices'

                logging.info(f"Parser in phase {phase}")
            
            elif (element.split(',')[0].lower().replace('!', '') in ['global average', 'globla average', 'moyenne totale', 'media global']) and phase == 'orifices':
                skip_line = True
                phase = 'global_average'

                logging.info(f"Parser in phase {phase}")
            
            elif len(line_elements) == 10 and phase == 'global_average':
                skip_line = False
                phase = 'flows'

                logging.info(f"Parser in phase {phase}")
            
            elif len(line_elements) == 11 and phase == 'flows':
                skip_line = False
                phase = 'flow_quantiles'
            
                logging.info(f"Parser in phase {phase}")
            
            elif len(line_elements) == 5 and phase == 'flow_quantiles':
                skip_line = False
                phase = 'velocity'

                logging.info(f"Parser in phase {phase}")
            
            elif len(line_elements) == 4 and phase == 'velocity':
                skip_line = False
                phase = 'pressure'

                logging.info(f"Parser in phase {phase}")
            
            elif unidecode(element.strip()).lower().replace('!', '') in ['default properties', 'proprietes par defaut', 'propiedades del sistema no registradas'] and phase == 'pressure':
                skip_line = True
                phase = 'final_properties'

                logging.info(f"Parser in phase {phase}")
            
            elif not element or line.strip() == '':
                skip_line = True
            
            if not skip_line:     

                if phase == 'nodes':
                    self.nodes[line_elements[0]] = Node.Create(line_elements, self.file_extension)
                
                elif phase == 'pipes':
                    key = make_key(line_elements[0], line_elements[1])
                    self.pipes[key] = Pipe.Create(line_elements, self.file_extension)
                
                elif phase == 'default_properties':
                    self.default_properties[line_elements[0]] = line_elements[1]
                
                elif phase == 'load_factors':
                    self.load_factors[line_elements[0]] = LoadFactor.Create(line_elements)
                
                elif phase == 'diameters':
                    self.diameters[line_elements[0]] = Diameter.Create(line_elements)
                
                elif phase == 'orifices':
                    self.orifices[line_elements[0]] = Orifice.Create(line_elements)
                
                elif phase == 'global_average':
                    self.global_flow_average = Flow.Create(line_elements)
                
                elif phase == 'flows':
                    self.flows[line_elements[0]] = Flow.Create(line_elements)
                
                elif phase == 'flow_quantiles':
                    self.flow_quantiles[line_elements[0]] = FlowQuantiles.Create(line_elements)
                
                elif phase == 'velocity':
                    self.velocities[line_elements[0]] = Velocity.Create(line_elements)
                
                elif phase == 'pressure':
                    self.pressures[line_elements[0]] = Pressure.Create(line_elements)
                
                elif phase == 'final_properties':
                    self.final_properties[line_elements[0]] = line_elements[1]    
                
                else:
                    raise Exception(f" Invalid line: {line} in phase {phase}")

            i += 1

        logging.info("Finished parsing network data")
  

    