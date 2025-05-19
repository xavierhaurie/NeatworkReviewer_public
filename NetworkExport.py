from geopy import Point
import networkx as nx
import shapely
from shapely.geometry import Point, LineString
import geopandas as gpd
import logging
from Network import COORDINATES_MODE, COORDINATES_MODE_LAT_LONG

class NetworkExport:


    @staticmethod
    def export_to_string(network):

        if (COORDINATES_MODE != COORDINATES_MODE_LAT_LONG):

            logging.error(f"Only {COORDINATES_MODE_LAT_LONG} coordinates mode is supported for this operation")

            raise Exception(f"Attempted to applying export network in coordinate mode {COORDINATES_MODE}")

        str = ''
        str += '\n!Nodes'
        for key in network.nodes.keys():
            node = network.nodes[key]
            if network.file_extension == '.tpo':
                str += f"\n{node.name},{node.height:.2f},{node.longitude},{node.latitude},{node.num_faucets},{2 if node.is_faucet else 0 if node.is_source else 1}"
            else:
                str += f"\n{node.name},{node.height:.2f},{node.longitude},{node.latitude},{node.ideal_orifice},{node.commercial_orifice},{2 if node.is_faucet else 0 if node.is_source else 1}"
        
        str += '\n!Pipes'
        for pipe_key in network.pipes.keys():
            pipe = network.pipes[pipe_key]
            if network.file_extension == '.tpo':
                # pipe = network.pipes[pipe.pred]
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
        
        # Fere here on we should assume that we are exporting to a design file. 
        # We never export simulation files
        str += '\n!loadfactor'
        for key in network.load_factors.keys():
            factor = network.load_factors[key]
            str += f"\n{factor.node_name},{factor.load_factor},{factor.field_3}"
        
        str += '\n!Diameters'
        for key in network.diameters.keys():
            diameter = network.diameters[key]
            str += f"\n{diameter.id},{diameter.diam_inch},{diameter.length_maybe},{diameter.diameter},{diameter.cost},{diameter.max_pressure},{diameter.field_7},{diameter.field_8},{diameter.field_9}"
        
        str += '\n!Orifices'
        for key in network.orifices.keys():
            orifice = network.orifices[key]
            if orifice.field_1 == 'Global average':
                str += f"\n{orifice.field_1},{orifice.field_2},{orifice.field_3},{orifice.field_4},{orifice.field_5},{orifice.field_6},{orifice.field_7},{orifice.field_8},{orifice.field_9},{orifice.field_10}"
            elif '->' in orifice.field_1:
                str += f"\n{orifice.field_1},{orifice.field_2},{orifice.field_3},{orifice.field_4},{orifice.field_5}"
            elif hasattr(orifice, 'field_11'):
                str += f"\n{orifice.field_1},{orifice.field_2},{orifice.field_3},{orifice.field_4},{orifice.field_5},{orifice.field_6},{orifice.field_7},{orifice.field_8},{orifice.field_9},{orifice.field_10},{orifice.field_11}"
            elif hasattr(orifice, 'field_10'):
                str += f"\n{orifice.field_1},{orifice.field_2},{orifice.field_3},{orifice.field_4},{orifice.field_5},{orifice.field_6},{orifice.field_7},{orifice.field_8},{orifice.field_9},{orifice.field_10}"
            else:
                str += f"\n{orifice.field_1},{orifice.field_2},{orifice.field_3},{orifice.field_4},{orifice.field_5},{orifice.field_6}" 
        # is this garbage or did we miss something?
        # str += '\n!properties'
        # for prop in network.default_properties:
        #     str += f"\n{prop.name},{prop.value1},{prop.value2}"

        return str
    
    
    @staticmethod
    def to_GIS_files(network, dir_name, name_prefix = '_'):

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
            'name': [],
            'is_faucet': [],
            'is_source': [],
            'geometry': [],
            'color': [],
            'orifice_ideal': [],
            'orifice_commercial': [],
            'height': [],
        }
        for g_node, g_data in G.nodes(data=True):
            n_data['id'].append(g_node)
            n_data['label'].append(g_data['label'])
            n_data['name'].append(g_data['name'])
            n_data['color'].append(g_data['color'])
            n_data['is_faucet'].append(g_data['is_faucet'], 0)
            n_data['is_source'].append(g_data['is_source'], 0)
            n_data['orifice_ideal'].append(g_data.get('orifice_ideal', ''))  # Add orifice if it exists
            n_data['orifice_commercial'].append(g_data.get('orifice_commercial', ''))  # Add orifice if it exists
            n_data['height'].append(g_data['height'])
            n_data['geometry'].append(Point(g_data['pos'][1](), g_data['pos'][0]()))  # Note: (longitude, latitude)
            

        nodes_gdf = gpd.GeoDataFrame(n_data, crs="EPSG:4326")

        # Create a GeoDataFrame for edges
        edge_data = {
            'pred': [],
            'succ': [],
            'length': [],
            'diameter': [],
            'label': [],
            'geometry': [],
            'length_1': [],
            'length_2': [],
            'diameter_id_1': [],
            'diameter_id_2': [],
            'field_8': [],
        }
        for u, v, g_data in G.edges(data=True):
            edge_data['pred'].append(u)
            edge_data['succ'].append(v)
            edge_data['length_1'].append(g_data['length_1'])
            edge_data['length_2'].append(g_data['length_2'])
            edge_data['diameter_id_1'].append(g_data['diameter_id_1'])
            edge_data['diameter_id_2'].append(g_data['diameter_id_2'])
            edge_data['diameter'].append(g_data['diameter'])
            edge_data['label'].append(g_data['label'])
            edge_data['field_8'].append(g_data['field_8'])
            edge_data['geometry'].append(LineString([Point(G.nodes[u]['pos'][1](), G.nodes[u]['pos'][0]()),
                                                    Point(G.nodes[v]['pos'][1](), G.nodes[v]['pos'][0]())]))

        edges_gdf = gpd.GeoDataFrame(edge_data, crs="EPSG:4326")
        
        # Export nodes to a GIS file
        nodes_gdf.to_file(f"{dir_name}/{name_prefix}_nodes.shp")

        # Export edges to a GIS file
        edges_gdf.to_file(f"{dir_name}/{name_prefix}_pipes.shp")

        return f"{name_prefix}_nodes.shp and {name_prefix}_pipes.shp and friends were created in directory {dir_name}"
