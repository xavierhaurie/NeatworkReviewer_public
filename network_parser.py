################################################################################
#                                                                              #
# Previewer parser                                                             #
#                                                                              # 
# Each row in a NeatWork file, i.e. a .tpo, .dsg, or .sim file, when parsed,   #
# is mappped to an instance of one of the classes below, e.g. Node, Pipe, etc. #
# via the static Parser.CreateXyz() method for each class.                     #
#                                                                              #
# The other way to create an instance of any of these classes is by calling    #
# their constructor with no parameters. In this case the object attributes     #
# must be set "manually" after object creation. This is done for instance when #
# creating fictitious nodes for guiding the NeatWork designer.                 #
# (see NetworkEditor.py)                                                       #
#                                                                              #
# The Network class represents any of these files. Attributes that are not     #
# present in a specific file type are set to None in the Network object.       #
#                                                                              #
################################################################################


import re
import logging
from decimal import Decimal
from shapely import node
import utm
from unidecode import unidecode
from network import Network, Node, Pipe, Property, LoadFactor, Diameter, Orifice, Flow, FlowQuantiles, Velocity, Pressure


Network.COORDINATES_MODE_LAT_LONG = 'LAT_LONG'
Network.COORDINATES_MODE_UTM = 'UTM'
Network.COORDINATES_MODE_CARTESIAN = 'CARTESIAN'
Network.COORDINATES_MODE = Network.COORDINATES_MODE_UTM  # LAT_LONG, UTM, CARTESIAN

class NetworkParser:
    
    
    @staticmethod
    def CreateNode(parsed_elements, file_name_extension):

        logging.debug(f"parsing elements for Node = {parsed_elements}")

        node = Node()

        node.name = parsed_elements[0]
        node.height = float(parsed_elements[1])
        node.height_safety_factor = 1

        if Network.COORDINATES_MODE == Network.COORDINATES_MODE_UTM:
            node.utm_easting = float(parsed_elements[2]) - 500000
            node.utm_northing = float(parsed_elements[3])
            node.utm_zone_number = 16
            node.utm_zone_letter = "N"          
            node.utm_latitude, node.utm_longitude = utm.to_latlon(node.utm_easting, node.utm_northing, node.utm_zone_number, node.utm_zone_letter)
            node.latitude, node.longitude = utm.to_latlon(node.utm_easting, node.utm_northing, node.utm_zone_number, node.utm_zone_letter)
        elif Network.COORDINATES_MODE == Network.COORDINATES_MODE_LAT_LONG:
            node.latitude = float(parsed_elements[3])
            node.longitude = float(parsed_elements[2])
        elif Network.COORDINATES_MODE == Network.COORDINATES_MODE_CARTESIAN:
            node.delta_x = float(parsed_elements[3])
            node.delta_y = float(parsed_elements[2])
        else:

            logging.error(f"unknown coordinates mode: {Network.COORDINATES_MODE}")

            raise Exception(f"Invalid coordinates mode: {Network.COORDINATES_MODE}")
        
        if file_name_extension == '.tpo':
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
    

    @staticmethod
    def CreatePipe(parsed_elements, file_name_extension):
        
        logging.debug(f"parsing elements for Pipe = {parsed_elements}")

        p = Pipe()

        # TODO: expected line length depends on file type
        # if len(parsed_elements) != 8 and len(parsed_elements) != 3:
        #     raise Exception(f"Invalid number of elements for a pipe at line: {', '.join(parsed_elements)}, should be 8 for a pipe)")
        p.pred = parsed_elements[0]
        p.succ = parsed_elements[1]
        p.length = float(parsed_elements[2])
        if file_name_extension != '.tpo':
            p.length_1 = float(parsed_elements[3])
            p.diameter_id_1 = parsed_elements[4]
            p.length_2 = float(parsed_elements[5])
            p.diameter_id_2 = parsed_elements[6]
            p.field_8 = parsed_elements[7]

        return p


    @staticmethod
    def CreateProperty(parsed_elements):   

        logging.debug(f"parsing elements for DefaultProperty = {parsed_elements}")

        p = Property()

        p.name = parsed_elements[0]
        p.value = parsed_elements[1]

        return p


    @staticmethod
    def CreateLoadFactor(parsed_elements):    
        
        logging.debug(f"parsing elements for LoadFactor = {parsed_elements}")

        lf = LoadFactor()

        # if len(parsed_elements) != 3:
        #     raise Exception(f"Invalid number of elements in line: {', '.join(parsed_elements)}, should be 3 for a load factor)")
        lf.node_name = parsed_elements[0]
        lf.load_factor = float(parsed_elements[1])
        lf.field_3 = parsed_elements[2]

        return lf
    

    @staticmethod
    def CreateDiameter(parsed_elements):  
 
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
    

    @staticmethod
    def CreateOrifice(parsed_elements): 

        logging.debug(f"parsing elements for Orifice = {parsed_elements}") 
        
        o = Orifice()

        o.diameter = float(parsed_elements[0])
        o.field_2 = parsed_elements[1]
        o.field_3 = parsed_elements[2]
        o.field_4 = parsed_elements[3]
        o.field_5 = parsed_elements[4]
        o.field_6 = parsed_elements[5]
       
        return o


    @staticmethod
    def CreateFlow(parsed_elements): 

        logging.debug(f"parsing elements for a Flow object = {parsed_elements}") 
        
        f = Flow()

        f.faucet = parsed_elements[0]
        f.occurences = 0 if parsed_elements[1] == '-' else int(parsed_elements[1])
        f.flow_min = 0 if parsed_elements[2] == '-' else float(parsed_elements[2])
        f.flow_mean = float(parsed_elements[3]) # should always have a value
        f.flow_max = 0 if parsed_elements[4] == '-' else float(parsed_elements[4])
        f.flow_variability = 0 if parsed_elements[5] == '?' else float(parsed_elements[5])
        f.below_low_threshold = float(parsed_elements[6])
        f.above_high_threshold = float(parsed_elements[7])
        f.num_failures = int(parsed_elements[8])

        return f


    @staticmethod
    def CreateFlowQuantiles(parsed_elements):  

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
    

    @staticmethod
    def CreateVelocity(parsed_elements): 

        logging.debug(f"parsing elements for Velocity = {parsed_elements}") 
        
        v = Velocity()

        ##### need to handle   A -> A*B
        v.pred, v.succ = parsed_elements[0].split(' -> ')
        v.occurences = parsed_elements[1]
        v.velocity_mean = parsed_elements[2]
        v.velocity_max = parsed_elements[3]

        return v


    @staticmethod
    def CreatePressure(parsed_elements):  

        logging.debug(f"parsing elements for Pressure = {parsed_elements}") 
        
        p = Pressure()

        # if len(parsed_elements) != 4:
        #     raise Exception(f"Invalid number of elements in line: {', '.join(parsed_elements)}, should be 4 for a pressure)")
        p.node_id = parsed_elements[0]
        p.pressure_min = parsed_elements[1]
        p.pressure_mean = parsed_elements[2]
        p.pressure_max = parsed_elements[3]

        return p
    

    @staticmethod
    def ParseNetwork(network, content):

        logging.info("parsing network data")

        content = content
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
                    network.nodes[line_elements[0]] = NetworkParser.CreateNode(line_elements, network.file_name_extension)
                
                elif phase == 'pipes':
                    key = line_elements[1]
                    network.pipes[key] = NetworkParser.CreatePipe(line_elements, network.file_name_extension)

                elif phase == 'default_properties':
                    network.default_properties[line_elements[0]] = line_elements[1]
                
                elif phase == 'load_factors':
                    network.load_factors[line_elements[0]] = NetworkParser.CreateLoadFactor(line_elements)

                elif phase == 'diameters':
                    network.diameters[line_elements[0]] = NetworkParser.CreateDiameter(line_elements)

                elif phase == 'orifices':
                    network.orifices[line_elements[0]] = NetworkParser.CreateOrifice(line_elements)

                elif phase == 'global_average':
                    network.global_flow_average = NetworkParser.CreateFlow(line_elements)
                
                elif phase == 'flows':
                    network.flows[line_elements[0]] = NetworkParser.CreateFlow(line_elements)
                
                elif phase == 'flow_quantiles':
                    network.flow_quantiles[line_elements[0]] = NetworkParser.CreateFlowQuantiles(line_elements)

                elif phase == 'velocity':
                    network.velocities[line_elements[0]] = NetworkParser.CreateVelocity(line_elements)

                elif phase == 'pressure':
                    network.pressures[line_elements[0]] = NetworkParser.CreatePressure(line_elements)

                elif phase == 'final_properties':
                    network.final_properties[line_elements[0]] = line_elements[1]    
                
                else:
                    raise Exception(f" Invalid line: {line} in phase {phase}")

            i += 1

        logging.info("Finished parsing network data")
  
        return network
    
    