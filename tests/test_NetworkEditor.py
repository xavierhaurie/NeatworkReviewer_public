# filepath: c:\Users\xavie\projects\NeatWork\NeatWorkReviewer\neat_work_reviewer\tests\test_NetworkEditor.py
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
    # NetworkEditor imports this value directly, not as a reference, so we have to modify it there too
    NetworkEditor.COORDINATES_MODE = COORDINATES_MODE_LAT_LONG

def teardown_module(module):
    """Restore the global COORDINATES_MODE after testing"""
    Network.COORDINATES_MODE = original_coordinates_mode
    NetworkEditor.COORDINATES_MODE = original_coordinates_mode

def test_insert_temp_nodes_for_faucet():
    """Test inserting temporary nodes for faucet connections"""
    # Create a mock network for testing
    network = NetworkClass("test", ".tpo")
    
    # Create test nodes
    source_node = Node()
    source_node.name = "S1"
    source_node.height = -100
    source_node.latitude = 10.0
    source_node.longitude = 10.0
    source_node.is_source = True
    
    intermediate_node = Node()
    intermediate_node.name = "N1"
    intermediate_node.height = -120
    intermediate_node.latitude = 10.1
    intermediate_node.longitude = 10.1
    
    faucet_node = Node()
    faucet_node.name = "F1"
    faucet_node.height = -140
    faucet_node.latitude = 10.2
    faucet_node.longitude = 10.2
    faucet_node.is_faucet = True
    
    # Add nodes to network
    network.nodes[source_node.name] = source_node
    network.nodes[intermediate_node.name] = intermediate_node
    network.nodes[faucet_node.name] = faucet_node
    
    # Create pipes
    intermediate_to_faucet_pipe = Pipe()
    intermediate_to_faucet_pipe.pred = intermediate_node.name
    intermediate_to_faucet_pipe.succ = faucet_node.name
    intermediate_to_faucet_pipe.length = 1.0
    
    # Add pipe to network
    network.pipes[faucet_node.name] = intermediate_to_faucet_pipe
    
    # Store the original pipe to check transformation
    original_pipe = network.pipes[faucet_node.name]
    
    # Run the function
    NetworkEditor.NetworkEditor.insert_temporary_nodes_for_pressure_constraints(network)
    
    # Check that new pipes were created
    assert f"{faucet_node.name}^" in network.pipes
    assert f"{faucet_node.name}^^" in network.pipes
    assert faucet_node.name in network.pipes  # The pipe to the faucet is still there but modified
    
    # Check that two new nodes were created
    assert f"{faucet_node.name}^" in network.nodes
    assert f"{faucet_node.name}^^" in network.nodes
    
    # Verify properties of the new pipes
    pipe1 = network.pipes[f"{faucet_node.name}^"]
    pipe2 = network.pipes[f"{faucet_node.name}^^"]
    pipe3 = network.pipes[faucet_node.name]
    
    assert pipe1.pred == intermediate_node.name
    assert pipe1.succ == f"{faucet_node.name}^"
    assert pipe1.length == 1.0
    
    assert pipe2.pred == f"{faucet_node.name}^"
    assert pipe2.succ == f"{faucet_node.name}^^"
    assert pipe2.length == 0.1  # Minimum length for NeatWork
    
    assert pipe3.pred == f"{faucet_node.name}^^"
    assert pipe3.succ == faucet_node.name
    assert pipe3.length == 0.1  # Minimum length for NeatWork
    
    # Verify the pipe transformation
    assert pipe3 != original_pipe  # The pipe object should be different
    
    # Verify heights of the new nodes
    node1 = network.nodes[f"{faucet_node.name}^"]
    node2 = network.nodes[f"{faucet_node.name}^^"]
    
    assert node1.height == min(intermediate_node.height, faucet_node.height)
    assert node2.height == min(intermediate_node.height, faucet_node.height)

def test_insert_temp_nodes_for_uphill_node():
    """Test inserting temporary nodes for connections to uphill nodes"""
    # Create a mock network for testing
    network = NetworkClass("test", ".tpo")
    
    # Create test nodes
    source_node = Node()
    source_node.name = "S1"
    source_node.height = -100 # 100
    source_node.latitude = 10.0
    source_node.longitude = 10.0
    source_node.is_source = True
    
    intermediate_node = Node()
    intermediate_node.name = "N1"
    intermediate_node.height = -140 # 80
    intermediate_node.latitude = 10.1
    intermediate_node.longitude = 10.1
    
    uphill_node = Node()
    uphill_node.name = "U1"
    uphill_node.height = -120  # 85  # Higher than intermediate node
    uphill_node.latitude = 10.15
    uphill_node.longitude = 10.15
    
    # Add nodes to network
    network.nodes[source_node.name] = source_node
    network.nodes[intermediate_node.name] = intermediate_node
    network.nodes[uphill_node.name] = uphill_node
    
    # Create pipes
    intermediate_to_uphill_pipe = Pipe()
    intermediate_to_uphill_pipe.pred = intermediate_node.name
    intermediate_to_uphill_pipe.succ = uphill_node.name
    intermediate_to_uphill_pipe.length = 1.0
    
    # Add pipe to network
    network.pipes[uphill_node.name] = intermediate_to_uphill_pipe
    
    # Store the original pipe to check transformation
    original_pipe = network.pipes[uphill_node.name]
    
    # Run the function
    NetworkEditor.NetworkEditor.insert_temporary_nodes_for_pressure_constraints(network)
    
    # Check that new pipe was created for uphill node
    assert f"{uphill_node.name}^^" in network.pipes
    assert uphill_node.name in network.pipes
    
    # Check that one new node was created
    assert f"{uphill_node.name}^^" in network.nodes
    
    # Verify properties of the new pipes
    pipe1 = network.pipes[f"{uphill_node.name}^^"]
    pipe2 = network.pipes[uphill_node.name]
    
    assert pipe1.pred == intermediate_node.name
    assert pipe1.succ == f"{uphill_node.name}^^"
    assert pipe1.length == 1.0
    
    assert pipe2.pred == f"{uphill_node.name}^^"
    assert pipe2.succ == uphill_node.name
    assert pipe2.length == 0.1  # Minimum length for NeatWork
    
    # Verify the pipe transformation
    assert pipe2 != original_pipe  # The pipe object should be different
    
    # Verify height of the new node
    node = network.nodes[f"{uphill_node.name}^^"]
    
    assert node.height == min(intermediate_node.height, uphill_node.height)

def test_insert_temp_nodes_name_collision():
    """Test that an exception is raised when a temporary node name collides with an existing node name"""
    # Create a mock network for testing
    network = NetworkClass("test", ".tpo")
    
    # Create test nodes
    intermediate_node = Node()
    intermediate_node.name = "N1"
    intermediate_node.height = -80
    intermediate_node.latitude = 10.1
    intermediate_node.longitude = 10.1
    
    faucet_node = Node()
    faucet_node.name = "F1"
    faucet_node.height = -120
    faucet_node.latitude = 10.2
    faucet_node.longitude = 10.2
    faucet_node.is_faucet = True
    
    # Create a node with a name that would collide with a temporary node
    colliding_node = Node()
    colliding_node.name = f"{faucet_node.name}^"
    colliding_node.height = -110
    colliding_node.latitude = 10.3
    colliding_node.longitude = 10.3
    
    # Add nodes to network
    network.nodes[intermediate_node.name] = intermediate_node
    network.nodes[faucet_node.name] = faucet_node
    network.nodes[colliding_node.name] = colliding_node
    
    # Create pipe
    intermediate_to_faucet_pipe = Pipe()
    intermediate_to_faucet_pipe.pred = intermediate_node.name
    intermediate_to_faucet_pipe.succ = faucet_node.name
    intermediate_to_faucet_pipe.length = 1.0
    
    # Add pipe to network
    network.pipes[faucet_node.name] = intermediate_to_faucet_pipe
    
    # Run the function and expect an exception
    expected_error = f"Temporary node name {colliding_node.name} already exists in the network - while trying to add ficticious nodes for pipe {faucet_node.name}"
    # Using a substring match to avoid regex pattern issues
    with pytest.raises(Exception) as excinfo:
        NetworkEditor.NetworkEditor.insert_temporary_nodes_for_pressure_constraints(network)
    
    # Check that the exception message contains our expected text
    assert expected_error in str(excinfo.value)

def test_insert_temp_nodes_invalid_coordinates_mode():
    """Test that an exception is raised for unsupported coordinates mode"""
    # Create a mock network for testing
    network = NetworkClass("test", ".tpo")
    
    # Set up coordinates mode to an unsupported value temporarily
    NetworkEditor.COORDINATES_MODE = COORDINATES_MODE_UTM
    
    try:
        # Create test nodes
        intermediate_node = Node()
        intermediate_node.name = "N1"
        intermediate_node.height = -80
        intermediate_node.latitude = 10.1
        intermediate_node.longitude = 10.1
        
        faucet_node = Node()
        faucet_node.name = "F1"
        faucet_node.height = -100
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
        
        # Run the function and expect an exception
        expected_error = f"Attempted to add temporary pipes and nodes in coordinate mode {COORDINATES_MODE_UTM}"
        with pytest.raises(Exception) as excinfo:
            NetworkEditor.NetworkEditor.insert_temporary_nodes_for_pressure_constraints(network)
        
        # Check that the exception message contains our expected text
        assert expected_error in str(excinfo.value)
    finally:
        # Restore coordinates mode for other tests
        NetworkEditor.COORDINATES_MODE = COORDINATES_MODE_LAT_LONG

def test_remove_temporary_nodes_for_pressure_constraints_faucet():
    """Test removing temporary nodes for faucet connections"""
    # Create a mock network for testing
    network = NetworkClass("test", ".tpo")
    
    # Create test nodes
    intermediate_node = Node()
    intermediate_node.name = "N1"
    intermediate_node.height = -80
    intermediate_node.latitude = 10.1
    intermediate_node.longitude = 10.1
    
    faucet_node = Node()
    faucet_node.name = "F1"
    faucet_node.height = -100
    faucet_node.latitude = 10.2
    faucet_node.longitude = 10.2
    faucet_node.is_faucet = True
    
    # Add nodes to network
    network.nodes[intermediate_node.name] = intermediate_node
    network.nodes[faucet_node.name] = faucet_node
    
    # Create original pipe
    original_pipe = Pipe()
    original_pipe.pred = intermediate_node.name
    original_pipe.succ = faucet_node.name
    original_pipe.length = 1.0
    
    # Add original pipe to network
    network.pipes[faucet_node.name] = original_pipe
    
    # Store original pipe properties
    original_pred = original_pipe.pred
    original_succ = original_pipe.succ
    original_length = original_pipe.length
    
    # First, insert temporary nodes
    NetworkEditor.NetworkEditor.insert_temporary_nodes_for_pressure_constraints(network)
    
    # Verify temp nodes were added
    assert f"{faucet_node.name}^" in network.nodes
    assert f"{faucet_node.name}^^" in network.nodes
    
    # Now remove them
    NetworkEditor.NetworkEditor.remove_temporary_nodes_for_pressure_constraints(network)
    
    # Verify temporary nodes were removed
    assert f"{faucet_node.name}^" not in network.nodes
    assert f"{faucet_node.name}^^" not in network.nodes
    
    # Verify original pipe structure was restored
    assert faucet_node.name in network.pipes
    
    # Verify pipe properties were preserved
    restored_pipe = network.pipes[faucet_node.name]
    assert restored_pipe.pred == original_pred
    assert restored_pipe.succ == original_succ
    assert restored_pipe.length == original_length

def test_remove_load_factors_for_temporary_nodes():
    """Test removing load factors for temporary nodes"""
    # Create a mock network for testing
    network = NetworkClass("test", ".tpo")
    
    # Create test nodes
    intermediate_node = Node()
    intermediate_node.name = "N1"
    intermediate_node.height = -80
    intermediate_node.latitude = 10.1
    intermediate_node.longitude = 10.1
    
    faucet_node = Node()
    faucet_node.name = "F1"
    faucet_node.height = -100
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
    
    # First insert temporary nodes
    NetworkEditor.NetworkEditor.insert_temporary_nodes_for_pressure_constraints(network)
    
    # Add load factors for temporary and regular nodes
    network.load_factors[f"{faucet_node.name}^"] = 0.5
    network.load_factors[f"{faucet_node.name}^^"] = 0.3
    network.load_factors[faucet_node.name] = 1.0
    network.load_factors[intermediate_node.name] = 0.8
    
    # Remove load factors for temporary nodes
    NetworkEditor.NetworkEditor.remove_load_factors_for_temporary_nodes(network)
    
    # Verify load factors for temporary nodes were removed
    assert f"{faucet_node.name}^" not in network.load_factors
    assert f"{faucet_node.name}^^" not in network.load_factors
    
    # Verify load factors for regular nodes were preserved
    assert faucet_node.name in network.load_factors
    assert intermediate_node.name in network.load_factors
    assert network.load_factors[faucet_node.name] == 1.0
    assert network.load_factors[intermediate_node.name] == 0.8
