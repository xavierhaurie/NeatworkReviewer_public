#
#
# Combines the data model for a network with the parsing and output functionalities
#
#

import re
from geopy import distance, Point
from math import sqrt, atan2, degrees
from PyQt5 import QtCore, QtPositioning
import networkx as nx
import geopandas as gpd
from shapely.geometry import Point, LineString


class Node:
    def __init__(self, parsed_elements, ref_point):
        # TODO: 6 is expected in a tpo file, and 7 in a dsg os sim file
        if len(parsed_elements) != 7 and len(parsed_elements) != 6:
            raise Exception(f"Invalid number of elements for a node at line: {', '.join(parsed_elements)}, should be 6 or 7 for a node)")
        self.name = parsed_elements[0]
        self.height = float(parsed_elements[1])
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

        dest_point = distance.distance(meters=d).destination(ref_point, bearing)
        dest_latitude = dest_point.latitude
        dest_longitude = dest_point.longitude
        self.coord = QtPositioning.QGeoCoordinate(dest_latitude, dest_longitude)
      
        

class Pipe:
    def __init__(self, parsed_elements):    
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
    def __init__(self, content, file_extension):
        self.file_extension = file_extension
        self.content = content
        self.nodes = []
        self.pipes = []
        self.default_properties = []
        self.load_factor = []
        self.diameters = []
        self.orifices = []
        self.properties = []

    def parse(self, content, ref_point):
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
                    raise Exception(f"Invalid line: {line}; previously completed phase is '{phase}'")                
            
            else:    
                if phase == 'nodes':
                    self.nodes.append(Node(line_elements, ref_point))
                elif phase == 'pipes':
                    self.pipes.append(Pipe(line_elements))
                elif phase == 'default_properties':
                    self.default_properties.append(DefaultProperty(line_elements))
                elif phase == 'load_factor':
                    self.load_factor.append(LoadFactor(line_elements))
                elif phase == 'diameters':
                    self.diameters.append(Diameter(line_elements))
                elif phase == 'orifices':
                    self.orifices.append(Orifice(line_elements))
                elif phase == 'properties':
                    self.properties.append(Property(line_elements))
                else:
                    raise Exception(f"Invalid line: {line} in {phase} section")

            i += 1


    #######################
    # A great test would be to compare the input content with the output
    # of the to_string method. For that we still need to understand a bunch of inputs.
    #######################


    def to_string(self):

        str = ''
        str += '\n!Nodes'
        for node in self.nodes:
            if self.file_extension == 'tpo':
                str += f"\n{node.name},{node.height},{node.delta_x},{node.delta_y},{node.field_5},{node.field_6}"
            else:
                str += f"\n{node.name},{node.height},{node.delta_x},{node.delta_y},{node.field_5},{node.field_6},{node.field_7}"
        
        str += '\n!Pipes'
        for pipe in self.pipes:
            if self.file_extension == 'tpo':
                str += f"\n{pipe.source},{pipe.dest},{pipe.length}"
            else:
                str += f"\n{pipe.source},{pipe.dest},{pipe.length},{pipe.diameter},{pipe.field_5},{pipe.field_6},{pipe.field_7},{pipe.field_8}"
        
        str += '\n!Default Properties'
        for prop in self.default_properties:
            str += f"\n{prop.name},{prop.value}"
        
        str += '\n!loadfactor'
        for factor in self.load_factor:
            str += f"\n{factor.name},{factor.value},{factor.field_3}"
        
        str += '\n!Diameters'
        for diameter in self.diameters:
            str += f"\n{diameter.name1},{diameter.name2},{diameter.value1},{diameter.value1},{diameter.field_5},{diameter.field_6},{diameter.field_7},{diameter.field_8},{diameter.field_9}"
        
        str += '\n!Orifices'
        for orifice in self.orifices:
            if (orifice.field_1 == 'Global average'):
                str += f"\n{orifice.field_1},{orifice.field_2},{orifice.field_3},{orifice.field_4},{orifice.field_5},{orifice.field_6},{orifice.field_7},{orifice.field_8},{orifice.field_9},{orifice.field_10}"
            elif ('->' in orifice.field_1):
                str += f"\n{orifice.field_1},{orifice.field_2},{orifice.field_3},{orifice.field_4},{orifice.field_5}"
            elif hasattr(orifice, 'field_11'):
                str += f"\n{orifice.field_1},{orifice.field_2},{orifice.field_3},{orifice.field_4},{orifice.field_5},{orifice.field_6},{orifice.field_7},{orifice.field_8},{orifice.field_9},{orifice.field_10},{orifice.field_11}"
            elif hasattr(orifice, 'field_10'):
                str += f"\n{orifice.field_1},{orifice.field_2},{orifice.field_3},{orifice.field_4},{orifice.field_5},{orifice.field_6},{orifice.field_7},{orifice.field_8},{orifice.field_9},{orifice.field_10}"
            else:
                str += f"\n{orifice.field_1},{orifice.field_2},{orifice.field_3},{orifice.field_4}"    
        
        str += '\n!properties'
        for prop in self.properties:
            str += f"\n{prop.name},{prop.value1},{prop.value2}"

        return str
    

    def to_shape_files(self, root_name): 
        # Create a directed graph
        G = nx.DiGraph()

        # Add nodes with coordinates (latitude, longitude)
        for n in self.nodes:
            coord = n.coord
            latitude = coord.latitude
            longitude = coord.longitude
            G.add_node(n.name, pos=(latitude, longitude))

        # Add edges with attributes
        for p in self.pipes:
            if p.length and p.diameter:
                G.add_edge(p.source, p.dest, length=p.length, diameter=p.diameter)
            elif p.length:
                G.add_edge(p.source, p.dest, length=p.length)
            elif p.diameter:
                G.add_edge(p.source, p.dest, diameter=p.diameter)
            else:
                G.add_edge(p.source, p.dest)
            
        # Create a GeoDataFrame for nodes
        n_data = {
            'id': [],
            'geometry': []
        }
        for g_node, g_data in G.nodes(data=True):
            n_data['id'].append(g_node)
            n_data['geometry'].append(Point(g_data['pos'][1](), g_data['pos'][0]()))  # Note: (longitude, latitude)

        nodes_gdf = gpd.GeoDataFrame(n_data, crs="EPSG:4326")

        # Create a GeoDataFrame for edges
        edge_data = {
            'source': [],
            'target': [],
            'length': [],
            'diameter': [],
            'geometry': []
        }
        for u, v, g_data in G.edges(data=True):
            edge_data['source'].append(u)
            edge_data['target'].append(v)
            edge_data['length'].append(g_data['length'])
            edge_data['diameter'].append(g_data['diameter'])
            edge_data['geometry'].append(LineString([Point(G.nodes[u]['pos'][1](), G.nodes[u]['pos'][0]()),
                                                    Point(G.nodes[v]['pos'][1](), G.nodes[v]['pos'][0]())]))

        edges_gdf = gpd.GeoDataFrame(edge_data, crs="EPSG:4326")

        # Export nodes to a shapefile
        nodes_gdf.to_file(f"data_export/{root_name}_nodes.shp")

        # Export edges to a shapefile
        edges_gdf.to_file(f"data_export/{root_name}_pipes.shp")

            

