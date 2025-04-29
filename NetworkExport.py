from geopy import Point
import networkx as nx
import shapely
from shapely.geometry import Point, LineString
import geopandas as gpd
import logging
from Network import make_key

class NetworkExport:


    @staticmethod
    def to_string_improved(network):
        return NetworkExport.to_string(network, improved=True)


    @staticmethod
    def to_string(network, improved=False):

        str = ''
        str += '\n!Nodes'
        for key in network.nodes.keys():
            node = network.nodes[key]
            if (improved): node_height = node.improve_height
            else: node_height = node.height
            if network.file_extension == '.tpo':
                str += f"\n{node.name},{node_height:.2f},{node.delta_x},{node.delta_y},{node.num_faucets},{2 if node.is_faucet else 0 if node.is_source else 1}"
            else:
                str += f"\n{node.name},{node_height:.2f},{node.delta_x},{node.delta_y},{node.ideal_orifice},{node.commercial_orifice},{2 if node.is_faucet else 0 if node.is_source else 1}"
        
        str += '\n!Pipes'
        for pipe_key in network.pipes.keys():
            pipe = network.pipes[pipe_key]
            if network.file_extension == '.tpo':
                # pipe = network.pipes[make_key(pipe.pred, pipe.succ)]
                str += f"\n{pipe.pred},{pipe.succ},{pipe.length}"
            else:
                str += f"\n{pipe.pred},{pipe.succ},{pipe.length},{pipe.length_1},{pipe.diameter_id_1},{pipe.length_2},{pipe.diameter_id_2},{pipe.field_8}"
        
        str += '\n!Default properties'
        for prop_key in network.default_properties.keys():
            prop_value = network.default_properties[prop_key]
            str += f"\n{prop_key},{prop_value}"
        
        # If outputing a network topology file (.tpo), we've done everything that needed
        # to be done here. So return from the function.
        if network.file_extension == '.tpo':
            return str
        
        str += '\n!loadfactor'
        for factor in network.load_factor:
            str += f"\n{factor.name},{factor.value},{factor.field_3}"
        
        str += '\n!Diameters'
        for key in network.diameters.keys():
            diameter = network.diameters[key]
            str += f"\n{diameter.name1},{diameter.name2},{diameter.value1},{diameter.value1},{diameter.field_5},{diameter.field_6},{diameter.field_7},{diameter.field_8},{diameter.field_9}"
        
        str += '\n!Orifices'
        for key in network.orifices.keys():
            orifice = network.orifices[key]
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
        for prop in network.properties:
            str += f"\n{prop.name},{prop.value1},{prop.value2}"

        return str
    
    
    @staticmethod
    def to_GIS_files_improved(network, dir_name, name_prefix = '_'):
        return NetworkExport.to_GIS_files(network, dir_name, name_prefix, improved=True)


    @staticmethod
    def to_GIS_files(network, dir_name, name_prefix = '_', improved=False):

        # Create a directed graph
        G = nx.DiGraph()

        # Add nodes with coordinates (latitude, longitude)
        for n in network.nodes.values():
            coord = n.coordinates
            latitude = coord.latitude
            longitude = coord.longitude
            color = 'blue' if n.is_source else 'green' if n.is_faucet else 'gray'
            G.add_node(n.name, pos=(latitude, longitude), label=f"{n.name} {n.height:.1f}", color=color)

        # Add edges with attributes
        for key in network.pipes.keys():
            p = network.pipes[key]
            edge_attrs = {}
            if hasattr(p, 'length'):
                edge_attrs['length'] = p.length
            if hasattr(p, 'diameter'):
                edge_attrs['diameter'] = p.diameter
            edge_attrs['label'] = f"{p.pred}-{p.succ}"
            G.add_edge(p.pred, p.succ, **edge_attrs)
            
        # Create a GeoDataFrame for nodes
        n_data = {
            'id': [],
            'label': [],
            'geometry': [],
            'color': []
        }
        for g_node, g_data in G.nodes(data=True):
            n_data['id'].append(g_node)
            n_data['label'].append(g_data['label'])
            n_data['geometry'].append(Point(g_data['pos'][1](), g_data['pos'][0]()))  # Note: (longitude, latitude)
            n_data['color'].append(g_data['color'])

        nodes_gdf = gpd.GeoDataFrame(n_data, crs="EPSG:4326")

        # Create a GeoDataFrame for edges
        edge_data = {
            'pred': [],
            'succ': [],
            'length': [],
            # 'diameter': [],
            'label': [],
            'geometry': []
        }
        for u, v, g_data in G.edges(data=True):
            edge_data['pred'].append(u)
            edge_data['succ'].append(v)
            edge_data['length'].append(g_data['length'])
            edge_data['label'].append(g_data['label'])
            edge_data['geometry'].append(LineString([Point(G.nodes[u]['pos'][1](), G.nodes[u]['pos'][0]()),
                                                    Point(G.nodes[v]['pos'][1](), G.nodes[v]['pos'][0]())]))

        edges_gdf = gpd.GeoDataFrame(edge_data, crs="EPSG:4326")
        
        # Export nodes to a GIS file
        nodes_gdf.to_file(f"{dir_name}/{name_prefix}_nodes.shp")

        # Export edges to a GIS file
        edges_gdf.to_file(f"{dir_name}/{name_prefix}_pipes.shp")

        return f"{name_prefix}_nodes.shp and {name_prefix}_pipes.shp and friends were created in directory {dir_name}"
