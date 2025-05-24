import pytest
import sys
import os
import math

# Add the parent directory to sys.path to be able to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# We need to import and modify the COORDINATES_MODE before importing NetworkEditor
from Network import COORDINATES_MODE_LAT_LONG, COORDINATES_MODE_UTM, COORDINATES_MODE_CARTESIAN
import Network
# Save original value
original_coordinates_mode = Network.COORDINATES_MODE

# Import other modules after setting up the environment
from Network import Network as NetworkClass, Node, Pipe
import NetworkEditor

def setup_module(module):
    """Set up the global COORDINATES_MODE for testing"""
    Network.COORDINATES_MODE = COORDINATES_MODE_LAT_LONG
    NetworkEditor.COORDINATES_MODE = COORDINATES_MODE_LAT_LONG

def teardown_module(module):
    """Restore the global COORDINATES_MODE after testing"""
    Network.COORDINATES_MODE = original_coordinates_mode
    NetworkEditor.COORDINATES_MODE = original_coordinates_mode

def calculate_distance(lat1, long1, lat2, long2):
    """Helper function to calculate distance between two lat/long points"""
    # This is a simple approximation since we're working with small distances
    # Formula assumes points are close together in a flat area
    # For real-world distances, a more complex formula like haversine would be better
    
    # 1 degree of latitude is approximately 111,139 meters
    lat_diff_meters = (lat2 - lat1) * 111139
    
    # 1 degree of longitude varies with latitude
    # At the equator, 1 degree of longitude is approximately 111,321 meters
    # At latitude of lat1, it's approximately 111,321 * cos(lat1)
    long_diff_meters = (long2 - long1) * 111321 * math.cos(math.radians(lat1))
    
    # Use Pythagorean theorem for distance
    distance = math.sqrt(lat_diff_meters**2 + long_diff_meters**2)
    return distance

def test_spatial_separation_factor_default():
    """Test that default spatial separation factor positions nodes appropriately"""
    # Create a mock network for testing
    network = NetworkClass("test", ".tpo")
    
    # Create test nodes
    source_node = Node()
    source_node.name = "S1"
    source_node.height = 100
    source_node.latitude = 10.0
    source_node.longitude = 10.0
    source_node.is_source = True
    
    intermediate_node = Node()
    intermediate_node.name = "N1"
    intermediate_node.height = 80
    intermediate_node.latitude = 10.1
    intermediate_node.longitude = 10.1
    
    faucet_node = Node()
    faucet_node.name = "F1"
    faucet_node.height = 60
    faucet_node.latitude = 10.2
    faucet_node.longitude = 10.2
    faucet_node.is_faucet = True
    
    # Add nodes to network
    network.nodes[source_node.name] = source_node
    network.nodes[intermediate_node.name] = intermediate_node
    network.nodes[faucet_node.name] = faucet_node
    
    # Create pipe
    intermediate_to_faucet_pipe = Pipe()
    intermediate_to_faucet_pipe.pred = intermediate_node.name
    intermediate_to_faucet_pipe.succ = faucet_node.name
    intermediate_to_faucet_pipe.length = 1.0
    
    # Add pipe to network
    network.pipes[faucet_node.name] = intermediate_to_faucet_pipe
    
    # Run the function with default spatial separation factor (10)
    NetworkEditor.NetworkEditor.insert_temporary_nodes_for_pressure_constraints(network)
    
    # Check that new nodes were created
    assert f"{faucet_node.name}^" in network.nodes
    assert f"{faucet_node.name}^^" in network.nodes
    
    # Get the new nodes
    temp_node1 = network.nodes[f"{faucet_node.name}^"]
    temp_node2 = network.nodes[f"{faucet_node.name}^^"]
    
    # Calculate distances between nodes
    distance_faucet_to_temp2 = calculate_distance(
        faucet_node.latitude, faucet_node.longitude,
        temp_node2.latitude, temp_node2.longitude
    )
    
    distance_temp2_to_temp1 = calculate_distance(
        temp_node2.latitude, temp_node2.longitude,
        temp_node1.latitude, temp_node1.longitude
    )
    
    # With separation factor 10, distances should be approximately 1 meter or more
    assert distance_faucet_to_temp2 > 0.9, "Distance from faucet to first temporary node too small"
    assert distance_temp2_to_temp1 > 0.9, "Distance between temporary nodes too small"

def test_spatial_separation_factor_large():
    """Test that a larger spatial separation factor positions nodes further apart"""
    # Create a mock network for testing
    network = NetworkClass("test", ".tpo")
    
    # Create test nodes
    intermediate_node = Node()
    intermediate_node.name = "N1"
    intermediate_node.height = 80
    intermediate_node.latitude = 10.1
    intermediate_node.longitude = 10.1
    
    faucet_node = Node()
    faucet_node.name = "F1"
    faucet_node.height = 60
    faucet_node.latitude = 10.2
    faucet_node.longitude = 10.2
    faucet_node.is_faucet = True
    
    # Add nodes to network
    network.nodes[intermediate_node.name] = intermediate_node
    network.nodes[faucet_node.name] = faucet_node
    
    # Create pipe
    intermediate_to_faucet_pipe = Pipe()
    intermediate_to_faucet_pipe.pred = intermediate_node.name
    intermediate_to_faucet_pipe.succ = faucet_node.name
    intermediate_to_faucet_pipe.length = 1.0
    
    # Add pipe to network
    network.pipes[faucet_node.name] = intermediate_to_faucet_pipe
    
    # Run the function with a large spatial separation factor (100)
    large_factor = 100
    NetworkEditor.NetworkEditor.insert_temporary_nodes_for_pressure_constraints(network, spatial_separation_factor=large_factor)
    
    # Get the new nodes
    temp_node1 = network.nodes[f"{faucet_node.name}^"]
    temp_node2 = network.nodes[f"{faucet_node.name}^^"]
    
    # Calculate distances
    distance_faucet_to_temp2 = calculate_distance(
        faucet_node.latitude, faucet_node.longitude,
        temp_node2.latitude, temp_node2.longitude
    )
    
    distance_temp2_to_temp1 = calculate_distance(
        temp_node2.latitude, temp_node2.longitude,
        temp_node1.latitude, temp_node1.longitude
    )
    
    # With separation factor 100, distances should be approximately 10x larger than with factor 10
    # Since spatial_separation_factor is applied to the delta_lat factor (0.00000899)
    assert distance_faucet_to_temp2 > 9.0, "Distance from faucet to temporary node not large enough with high separation factor"
    assert distance_temp2_to_temp1 > 9.0, "Distance between temporary nodes not large enough with high separation factor"

def test_spatial_separation_factor_small():
    """Test that a smaller spatial separation factor positions nodes closer together"""
    # Create a mock network for testing
    network = NetworkClass("test", ".tpo")
    
    # Create test nodes
    intermediate_node = Node()
    intermediate_node.name = "N1"
    intermediate_node.height = 80
    intermediate_node.latitude = 10.1
    intermediate_node.longitude = 10.1
    
    faucet_node = Node()
    faucet_node.name = "F1"
    faucet_node.height = 60
    faucet_node.latitude = 10.2
    faucet_node.longitude = 10.2
    faucet_node.is_faucet = True
    
    # Add nodes to network
    network.nodes[intermediate_node.name] = intermediate_node
    network.nodes[faucet_node.name] = faucet_node
    
    # Create pipe
    intermediate_to_faucet_pipe = Pipe()
    intermediate_to_faucet_pipe.pred = intermediate_node.name
    intermediate_to_faucet_pipe.succ = faucet_node.name
    intermediate_to_faucet_pipe.length = 1.0
    
    # Add pipe to network
    network.pipes[faucet_node.name] = intermediate_to_faucet_pipe
    
    # Run the function with a small spatial separation factor (1)
    small_factor = 1
    NetworkEditor.NetworkEditor.insert_temporary_nodes_for_pressure_constraints(network, spatial_separation_factor=small_factor)
    
    # Get the new nodes
    temp_node1 = network.nodes[f"{faucet_node.name}^"]
    temp_node2 = network.nodes[f"{faucet_node.name}^^"]
    
    # Calculate distances
    distance_faucet_to_temp2 = calculate_distance(
        faucet_node.latitude, faucet_node.longitude,
        temp_node2.latitude, temp_node2.longitude
    )
    
    distance_temp2_to_temp1 = calculate_distance(
        temp_node2.latitude, temp_node2.longitude,
        temp_node1.latitude, temp_node1.longitude
    )
    
    # With separation factor 1, distances should be approximately 10x smaller than with factor 10
    assert distance_faucet_to_temp2 < 0.2, "Distance from faucet to temporary node not small enough with low separation factor"
    assert distance_temp2_to_temp1 < 0.2, "Distance between temporary nodes not small enough with low separation factor"
