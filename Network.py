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


class Node:
    def __init__(self, parsed_elements, ref_point):
        # TODO: 6 is expected in a tpo file, and 7 in a dsg or sim file
        if len(parsed_elements) != 7 and len(parsed_elements) != 6:
            raise Exception(f"Invalid number of elements for a node at line: {', '.join(parsed_elements)}, should be 6 or 7 for a node)")
        self.name = parsed_elements[0]
        self.height = float(parsed_elements[1])
        self.improve_height = self.height
        self.height_safety_factor = 1
        self.delta_x = float(parsed_elements[2])
        self.delta_y = float(parsed_elements[3])
        self.field_5 = float(parsed_elements[4])
        self.field_6 = float(parsed_elements[5])
        if len(parsed_elements) == 7:
            self.field_7 = int(parsed_elements[6])

        # calculate the geographic coordinates right away, as we will need them in multiple places
        delta_x = self.delta_x
        delta_y = self.delta_y

        # This calculation ignores the fact that the earth is round (elipsoid, really)
        d = sqrt(delta_x**2 + delta_y**2)
        bearing = degrees(atan2(delta_y, delta_x))

        # TODO: the 'dest_' prefix is misleading. These variables are not about the destinatio of a pipe
        dest_point = distance.distance(meters=d).destination(ref_point, bearing)
        dest_latitude = dest_point.latitude
        dest_longitude = dest_point.longitude
        self.coord = QtPositioning.QGeoCoordinate(dest_latitude, dest_longitude)

        # now keep track of which connections this node is a source for
        # if there is at least one such segment, then the node is not a faucet.
        # otherwise, it is.
        # IMPORTANT: this assumes that the nodes are loaded before the pipies
        # TODO: enforce the above
        # it's a faucet, until proven otherwise
        self.is_faucet = True

      
class Faucet(Node):
    pass


class Pipe:
    def __init__(self, parsed_elements, network):    
        # TODO: expected line length depends on file type
        if len(parsed_elements) != 8 and len(parsed_elements) != 3:
            raise Exception(f"Invalid number of elements for a pipe at line: {', '.join(parsed_elements)}, should be 8 for a pipe)")
        self.source = parsed_elements[0]
        self.dest = parsed_elements[1]
        self.length = float(parsed_elements[2])
        if len(parsed_elements) > 3:
            self.diameter = float(parsed_elements[3])
            self.field_5 = (parsed_elements[4])
            self.field_6 = float(parsed_elements[5])
            self.field_7 = int(parsed_elements[6])
            self.field_8 = parsed_elements[7]
        network.nodes[self.source].is_faucet = False
        pass

class DefaultProperty:
    def __init__(self, parsed_elements):    
        if len(parsed_elements) != 2:
            raise Exception(f"Invalid number of elements in line: {', '.join(parsed_elements)}, should be 2 for a default property)")
        self.name = parsed_elements[0]
        self.value = float(parsed_elements[1])


class LoadFactor:
    def __init__(self, parsed_elements):    
        if len(parsed_elements) != 3:
            raise Exception(f"Invalid number of elements in line: {', '.join(parsed_elements)}, should be 3 for a load factor)")
        self.name = parsed_elements[0]
        self.value = float(parsed_elements[1])
        self.field_3 = int(parsed_elements[2])

class Diameter:
    def __init__(self, parsed_elements):    
        if len(parsed_elements) != 9:
            raise Exception(f"Invalid number of elements in line: {', '.join(parsed_elements)}, should be 9 for a diameter)")
        self.name1 = parsed_elements[0]
        self.name2 = parsed_elements[1]
        self.value1 = float(parsed_elements[2])
        self.value2 = float(parsed_elements[3])
        self.field_5 = float(parsed_elements[4])
        self.field_6 = float(parsed_elements[5])
        self.field_7 = int(parsed_elements[6])
        self.field_8 = float(parsed_elements[7])
        self.field_9 = parsed_elements[8]

class Orifice:
    def __init__(self, parsed_elements): 

        self.field_1 = parsed_elements[0]

        if (self.field_1 == 'Global average'):
            
            if len(parsed_elements) != 10:
                raise Exception(f"Invalid number of elements in line: {', '.join(parsed_elements)}, should be 10 for a global average orifice)")
            
            self.field_2 = parsed_elements[1]
            if self.field_2 != '-':
                raise Exception(f"Expected '-' in field 2 of global average orifice, got {self.field_2}")
            
            self.field_3 = parsed_elements[2]
            if parsed_elements[2] != '-':
                raise Exception(f"Expected '-' in field 3 of global average orifice, got {self.field_3}")
            
            self.field_4 = float(parsed_elements[3])

            self.field_5 = parsed_elements[4]
            if parsed_elements[2] != '-':
                raise Exception(f"Expected '-' in field 3 of global average orifice, got {self.field_5}")

            self.field_6 = parsed_elements[5]
            if parsed_elements[2] != '-':
                raise Exception(f"Expected '?' in field 6 of global average orifice, got {self.field_6}")

            self.field_7 = float(parsed_elements[6])

            self.field_8 = float(parsed_elements[7])

            self.field_9 = int(parsed_elements[8])

            self.field_10 = int(parsed_elements[9])
            
        elif '->' in self.field_1:

            if len(parsed_elements) != 5:
                raise Exception(f"Invalid number of elements in line: {', '.join(parsed_elements)}, should be 5 for an orifice starting with 'x -> y')")
            
            self.field_1 = parsed_elements[0]
            self.field_2 = int(parsed_elements[1])
            self.field_3 = float(parsed_elements[2])
            self.field_4 = float(parsed_elements[3])
            self.field_5 = int(parsed_elements[4])      

        else:

            if len(parsed_elements) != 11 and len(parsed_elements) != 10 and len(parsed_elements) != 4:
                raise Exception(f"Invalid number of elements in line: {', '.join(parsed_elements)}, should be 4 or 10 for an orifice)")

            if (len(parsed_elements) == 11):
                self.field_1 = parsed_elements[0]
                self.field_2 = int(parsed_elements[1])
                self.field_3 = float(parsed_elements[2])
                self.field_4 = float(parsed_elements[3])
                self.field_5 = float(parsed_elements[4])
                self.field_6 = float(parsed_elements[5])
                self.field_7 = float(parsed_elements[6])
                self.field_8 = float(parsed_elements[7])
                self.field_9 = float(parsed_elements[8])
                self.field_10 = parsed_elements[9]
                self.field_11 = parsed_elements[10]

            elif (len(parsed_elements) == 10):
                self.field_1 = parsed_elements[0]
                self.field_2 = int(parsed_elements[1])
                self.field_3 = float(parsed_elements[2])
                self.field_4 = float(parsed_elements[3])
                self.field_5 = float(parsed_elements[4])
                self.field_6 = float(parsed_elements[5])
                self.field_7 = float(parsed_elements[6])
                self.field_8 = float(parsed_elements[7])
                self.field_9 = float(parsed_elements[8])
                self.field_10 = int(parsed_elements[9])
                
            else:
                self.field_1 = parsed_elements[0]
                self.field_2 = float(parsed_elements[1])
                self.field_3 = float(parsed_elements[2])
                self.field_4 = int(parsed_elements[3])
            
class Property:
    def __init__(self, parsed_elements):    
        if len(parsed_elements) != 3:
            raise Exception(f"Invalid number of elements in line: {', '.join(parsed_elements)}, should be 3 for a property)")
        self.name = parsed_elements[0]
        self.value1 = parsed_elements[1]
        self.value2 = parsed_elements[2]


class Network:
    def __init__(self, file_name_root, file_extension):
        self.file_name_root = file_name_root
        self.file_extension = file_extension
        self.source = None
        self.nodes = dict()
        self.pipes = set()
        self.default_properties = set()
        self.load_factor = set()
        self.diameters = dict()
        self.orifices = dict()
        self.properties = set()


    def parse(self, content, ref_point):
        self.content = content
        lines = content.split('\n')
        phase = 'start'
        i = 0
        space_around_comma_pattern = r'^\s+,\s+'
        while i < len(lines):   # rewrite using a iterators or streams (pyxtension) or whatever is the convention in python
            line = lines[i]
            line = re.sub(space_around_comma_pattern, ',', line)
            line_elements = line.split(',') # use regex here b/c element can contain whitespace
            ## process the start of a new section if we've reached one
            if len(line_elements) == 1:  ## change to a new section
                element = line_elements[0] 
                if element == "!Nodes" and phase == 'start':
                    phase = 'nodes'
                elif element == "!Pipes" and phase == 'nodes':
                    phase = 'pipes'
                elif element == '!Default properties' and phase == 'pipes': # KLUDGE: removed the space in 'Default properties' to make it work
                    phase = 'default_properties'
                elif element == '!loadfactor' and phase == 'default_properties':
                    phase = 'load_factor'
                elif element == '!Diameters' and phase == 'load_factor':
                    phase = 'diameters'
                elif element == '!Orifices' and phase == 'diameters':
                    phase = 'orifices'
                elif element == '!properties' and phase == 'orifices':
                    phase = 'properties'
                elif not element:
                    # no phase change here, just a blank line
                    # hence do nothing
                    # need a dummt statemenet -- where is NOOP when I need it?
                    pass
                else:
                    logging.info(line)
                    logging.info(phase)
                    raise Exception(f"Invalid line: >>{line}<<; previously completed phase is '{phase}'")                
            
            else:    
                if phase == 'nodes':
                    self.nodes[line_elements[0]] = Node(line_elements, ref_point)
                elif phase == 'pipes':
                    self.pipes.add(Pipe(line_elements, self))
                elif phase == 'default_properties':
                    self.default_properties.add(DefaultProperty(line_elements))
                elif phase == 'load_factor':
                    self.load_factor.add(LoadFactor(line_elements))
                elif phase == 'diameters':
                    self.diameters[line_elements[0]] = Diameter(line_elements)
                elif phase == 'orifices':
                    self.orifices[line_elements[0]] = Orifice(line_elements)
                elif phase == 'properties':
                    self.properties.add(Property(line_elements))
                else:
                    raise Exception(f"Invalid line: {line} in {phase} section")

            i += 1

