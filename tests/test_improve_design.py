import pytest
import sys
import os
import re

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

def test_improve_design_faucet_heights():
    """Test that improve_design properly adjusts the heights of nodes feeding faucets"""
    # Create a mock network for testing
    network = NetworkClass("test", ".tpo")
    
    # Create source node
    source_node = Node()
    source_node.name = "S1"
    source_node.height = 0
    source_node.is_source = True
    network.nodes[source_node.name] = source_node
    
    # Create intermediate nodes
    intermediate_node1 = Node()
    intermediate_node1.name = "N1"
    intermediate_node1.height = -10
    network.nodes[intermediate_node1.name] = intermediate_node1
    
    intermediate_node2 = Node()
    intermediate_node2.name = "N2"
    intermediate_node2.height = -80
    network.nodes[intermediate_node2.name] = intermediate_node2
    
    # Create faucet nodes
    faucet_node1 = Node()
    faucet_node1.name = "F1"
    faucet_node1.height = -30
    faucet_node1.is_faucet = True
    network.nodes[faucet_node1.name] = faucet_node1
    
    faucet_node2 = Node()
    faucet_node2.name = "F2"
    faucet_node2.height = -100
    faucet_node2.is_faucet = True
    network.nodes[faucet_node2.name] = faucet_node2
    
    # Create pipes
    # Source to intermediate node 1
    pipe1 = Pipe()
    pipe1.pred = source_node.name
    pipe1.succ = intermediate_node1.name
    pipe1.length = 10.0
    network.pipes[intermediate_node1.name] = pipe1
    
    # Intermediate node 1 to intermediate node 2
    pipe2 = Pipe()
    pipe2.pred = intermediate_node1.name
    pipe2.succ = intermediate_node2.name
    pipe2.length = 10.0
    network.pipes[intermediate_node2.name] = pipe2
    
    # Intermediate node 1 to faucet node 1
    pipe3 = Pipe()
    pipe3.pred = intermediate_node1.name
    pipe3.succ = faucet_node1.name
    pipe3.length = 5.0
    network.pipes[faucet_node1.name] = pipe3
    
    # Intermediate node 2 to faucet node 2
    pipe4 = Pipe()
    pipe4.pred = intermediate_node2.name
    pipe4.succ = faucet_node2.name
    pipe4.length = 5.0
    network.pipes[faucet_node2.name] = pipe4
    
    # Store original heights
    original_heights = {
        source_node.name: source_node.height,
        intermediate_node1.name: intermediate_node1.height,
        intermediate_node2.name: intermediate_node2.height,
        faucet_node1.name: faucet_node1.height,
        faucet_node2.name: faucet_node2.height
    }
    
    # Run the improve_design function with a safety factor of 2.0
    NetworkEditor.NetworkEditor.improve_design(network, sf=2.0)
    
    # Check that source node height was not changed (not feeding any faucets directly)
    assert network.nodes[source_node.name].height == original_heights[source_node.name]
    
    # Intermediate node 1 should be adjusted to match faucet_node1's height
    assert network.nodes[intermediate_node1.name].height == original_heights[intermediate_node1.name]
    
    # Intermediate node 2 should be adjusted to match faucet_node2's height
    assert network.nodes[intermediate_node2.name].height == original_heights[faucet_node2.name] / 2.0
    
    # Faucet heights should remain unchanged
    assert network.nodes[faucet_node1.name].height == original_heights[faucet_node1.name]
    assert network.nodes[faucet_node2.name].height == original_heights[faucet_node2.name]

def test_improve_design_safety_factor():
    """Test that improve_design properly applies the safety factor to node heights"""
    # Create a mock network for testing 
    network = NetworkClass("test", ".tpo")
    
    # Create source node
    source_node = Node()
    source_node.name = "S1"
    source_node.height = 0
    source_node.is_source = True
    network.nodes[source_node.name] = source_node
    
    # Create intermediate node
    intermediate_node = Node()
    intermediate_node.name = "N1"
    intermediate_node.height = -90
    network.nodes[intermediate_node.name] = intermediate_node
    
    # Create faucet node
    faucet_node = Node()
    faucet_node.name = "F1"
    faucet_node.height = -100
    faucet_node.is_faucet = True
    network.nodes[faucet_node.name] = faucet_node
    
    # Connect nodes
    pipe1 = Pipe()
    pipe1.pred = source_node.name
    pipe1.succ = intermediate_node.name
    pipe1.length = 10.0
    network.pipes[intermediate_node.name] = pipe1
    
    pipe2 = Pipe()
    pipe2.pred = intermediate_node.name
    pipe2.succ = faucet_node.name
    pipe2.length = 5.0
    network.pipes[faucet_node.name] = pipe2
    
    # Run the improve_design function with a safety factor of 1.2
    # This means the height will be adjusted to faucet_height/sf = 60/1.2 = 50
    safety_factor = 1.2
    expected_height = faucet_node.height / safety_factor
    
    NetworkEditor.NetworkEditor.improve_design(network, sf=safety_factor)
    
    # Check that intermediate node height was adjusted according to safety factor
    assert network.nodes[intermediate_node.name].height == pytest.approx(expected_height)

def test_improve_design_multiple_faucets_per_node():
    """Test improve_design when a node feeds multiple faucets with different heights"""
    # Create a mock network for testing
    network = NetworkClass("test", ".tpo")
    
    # Create intermediate node
    intermediate_node = Node()
    intermediate_node.name = "N1"
    intermediate_node.height = -70
    network.nodes[intermediate_node.name] = intermediate_node
    
    # Create multiple faucet nodes with different heights
    faucet_node1 = Node()
    faucet_node1.name = "F1"
    faucet_node1.height = -80
    faucet_node1.is_faucet = True
    network.nodes[faucet_node1.name] = faucet_node1
    
    faucet_node2 = Node()
    faucet_node2.name = "F2"
    faucet_node2.height = -100
    faucet_node2.is_faucet = True
    network.nodes[faucet_node2.name] = faucet_node2
    
    faucet_node3 = Node()
    faucet_node3.name = "F3"
    faucet_node3.height = -70  # Highest faucet
    faucet_node3.is_faucet = True
    network.nodes[faucet_node3.name] = faucet_node3
    
    # Connect intermediate node to all faucets
    pipe1 = Pipe()
    pipe1.pred = intermediate_node.name
    pipe1.succ = faucet_node1.name
    pipe1.length = 5.0
    network.pipes[faucet_node1.name] = pipe1
    
    pipe2 = Pipe()
    pipe2.pred = intermediate_node.name
    pipe2.succ = faucet_node2.name
    pipe2.length = 6.0
    network.pipes[faucet_node2.name] = pipe2
    
    pipe3 = Pipe()
    pipe3.pred = intermediate_node.name
    pipe3.succ = faucet_node3.name
    pipe3.length = 7.0
    network.pipes[faucet_node3.name] = pipe3
    
    # Run the improve_design function
    NetworkEditor.NetworkEditor.improve_design(network)
    
    # Intermediate node height should be adjusted to the highest faucet height
    assert network.nodes[intermediate_node.name].height == faucet_node3.height

def test_improve_design_with_higher_initial_height():
    """Test improve_design when the intermediate node is already higher than its faucets"""
    # Create a mock network for testing
    network = NetworkClass("test", ".tpo")
    
    # Create intermediate node with height higher than faucets
    intermediate_node = Node()
    intermediate_node.name = "N1"
    intermediate_node.height = 80  # Higher than faucet
    network.nodes[intermediate_node.name] = intermediate_node
    
    # Create faucet node
    faucet_node = Node()
    faucet_node.name = "F1"
    faucet_node.height = 60  # Lower than intermediate node
    faucet_node.is_faucet = True
    network.nodes[faucet_node.name] = faucet_node
    
    # Connect nodes
    pipe = Pipe()
    pipe.pred = intermediate_node.name
    pipe.succ = faucet_node.name
    pipe.length = 5.0
    network.pipes[faucet_node.name] = pipe
    
    # Store original height
    original_height = intermediate_node.height
    
    # Run the improve_design function
    NetworkEditor.NetworkEditor.improve_design(network)
    
    # Intermediate node height should remain unchanged because it's already higher
    assert network.nodes[intermediate_node.name].height == original_height
