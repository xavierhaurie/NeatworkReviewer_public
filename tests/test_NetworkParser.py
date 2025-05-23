import pytest
import sys
import os 
from unittest.mock import patch, MagicMock
from decimal import Decimal

# weird but imports of our local files don't work without it
# Add the parent directory to sys.path to be able to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from NetworkParser import NetworkParser, COORDINATES_MODE, COORDINATES_MODE_LAT_LONG, COORDINATES_MODE_UTM, COORDINATES_MODE_CARTESIAN
import Network

class TestNetworkParser:
    def test_create_node_lat_long(self):
        """Test creating a node with lat/long coordinates"""
        # Input data for a node with lat/long coordinates (.sim file)
        node_data = ['P13', '-31.3', '-85.79084478', '13.6626751', '0.00370137', '0.0037', '2']
        
        # Create a node
        node = NetworkParser.CreateNode(node_data, '.sim')
        
        # Verify node attributes
        assert node.name == 'P13'
        assert node.height == -31.3
        assert node.latitude == 13.6626751
        assert node.longitude == -85.79084478
        assert node.ideal_orifice == '0.00370137'
        assert node.commercial_orifice == '0.0037'
        assert node.is_faucet is True
        assert node.is_source is False

    @patch('NetworkParser.COORDINATES_MODE', COORDINATES_MODE_CARTESIAN)
    def test_create_node_cartesian(self):
        """Test creating a node with cartesian coordinates"""
        # Input data for a node with cartesian coordinates (.tpo file)
        node_data = ['216', '0.00', '1510679.5', '630797.53', '0', '0']
        
        # Create a node
        node = NetworkParser.CreateNode(node_data, '.tpo')
        
        # Verify node attributes
        assert node.name == '216'
        assert node.height == 0.00
        assert node.delta_x == 630797.53
        assert node.delta_y == 1510679.5
        assert node.num_faucets == '0'
        assert node.is_source is True
        assert node.is_faucet is False

    def test_create_pipe_tpo(self):
        """Test creating a pipe from .tpo file data"""
        # Input data for a pipe from .tpo file
        pipe_data = ['216', '217', '82.69549007']
        
        # Create a pipe
        pipe = NetworkParser.CreatePipe(pipe_data, '.tpo')
        
        # Verify pipe attributes
        assert pipe.pred == '216'
        assert pipe.succ == '217'
        assert pipe.length == 82.69549007
        assert not hasattr(pipe, 'diameter_id_1') or pipe.diameter_id_1 is None
        assert not hasattr(pipe, 'length_1') or pipe.length_1 is None

    def test_create_pipe_sim(self):
        """Test creating a pipe from .sim file data"""
        # Input data for a pipe from .sim file
        pipe_data = ['216', '217', '82.69549007', '82.695', 'D001', '0.0', '0', 'N']
        
        # Create a pipe
        pipe = NetworkParser.CreatePipe(pipe_data, '.sim')
        
        # Verify pipe attributes
        assert pipe.pred == '216'
        assert pipe.succ == '217'
        assert pipe.length == 82.69549007
        assert pipe.length_1 == 82.695
        assert pipe.diameter_id_1 == 'D001'
        assert pipe.length_2 == 0.0
        assert pipe.diameter_id_2 == '0'
        assert pipe.field_8 == 'N'

    def test_create_property(self):
        """Test creating a property"""
        # Input data for a property
        property_data = ['servicequal', '0.65']
        
        # Create a property
        prop = NetworkParser.CreateProperty(property_data)
        
        # Verify property attributes
        assert prop.name == 'servicequal'
        assert prop.value == '0.65'

    def test_create_load_factor(self):
        """Test creating a load factor"""
        # Input data for a load factor
        load_factor_data = ['P15^', '1.0', '0']
        
        # Create a load factor
        lf = NetworkParser.CreateLoadFactor(load_factor_data)
        
        # Verify load factor attributes
        assert lf.node_name == 'P15^'
        assert lf.load_factor == 1.0
        assert lf.field_3 == '0'

    def test_create_diameter(self):
        """Test creating a diameter"""
        # Input data for a diameter
        diameter_data = ['D001', '1/2"', '13.5', '0.0182', '0.2799', '200.0', '1', '0.0015', 'N']
        
        # Create a diameter
        d = NetworkParser.CreateDiameter(diameter_data)
        
        # Verify diameter attributes
        assert d.id == 'D001'
        assert d.diam_inch == '1/2"'
        assert d.length_maybe == 13.5
        assert d.diameter == 0.0182
        assert d.cost == Decimal('0.2799')
        assert d.max_pressure == 200.0
        assert d.field_7 == '1'
        assert d.field_8 == '0.0015'
        assert d.field_9 == 'N'

    def test_create_orifice(self):
        """Test creating an orifice"""
        # Input data for an orifice
        orifice_data = ['0.0037', 'N', 'N', 'N', 'N', 'N']
        
        # Create an orifice
        o = NetworkParser.CreateOrifice(orifice_data)
        
        # Verify orifice attributes
        assert o.diameter == 0.0037
        assert o.field_1 == '0.0037'
        assert o.field_2 == 'N'
        assert o.field_3 == 'N'
        assert o.field_4 == 'N'
        assert o.field_5 == 'N'
        assert o.field_6 == 'N'

    def test_create_flow(self):
        """Test creating a flow"""
        # Input data for a flow
        flow_data = ['P13', '407', '0.1999', '0.1999', '0.1999', '0', '100', '0', '0']
        
        # Create a flow
        f = NetworkParser.CreateFlow(flow_data)
        
        # Verify flow attributes
        assert f.faucet == 'P13'
        assert f.occurences == 407
        assert f.flow_min == 0.1999
        assert f.flow_mean == 0.1999
        assert f.flow_max == 0.1999
        assert f.flow_variability == 0
        assert f.below_low_threshold == 100
        assert f.above_high_threshold == 0
        assert f.num_failures == 0

    def test_create_flow_with_missing_variability(self):
        """Test creating a flow with '?' for variability"""
        # Input data for a flow with missing variability
        flow_data = ['Global average', '-', '-', '0.2074', '-', '?', '52.41', '10', '18']
        
        # Create a flow
        f = NetworkParser.CreateFlow(flow_data)
        
        # Verify flow attributes with special handling for '?'
        assert f.faucet == 'Global average'
        assert f.flow_mean == 0.2074
        assert f.flow_variability == 0  # Should be 0 when '?' is provided

    def test_create_flow_quantiles(self):
        """Test creating flow quantiles"""
        # Input data for flow quantiles
        quantiles_data = ['P13', '407', '0.1999', '0.1999', '0.1999', '0.1999', '0.1999', '0.1999', '0.1999', 'N']
        
        # Create flow quantiles
        fq = NetworkParser.CreateFlowQuantiles(quantiles_data)
        
        # Verify flow quantiles attributes
        assert fq.faucet == 'P13'
        assert fq.occurences == 407
        assert fq.flow_min == 0.1999
        assert fq.quantile_lt_10 == 0.1999
        assert fq.quantile_lt_25 == 0.1999
        assert fq.quantile_lt_50 == 0.1999
        assert fq.quantile_lt_75 == 0.1999
        assert fq.quantile_lt_90 == 0.1999
        assert fq.flow_max == 0.1999
        assert fq.field_10 == 'N'

    def test_create_velocity(self):
        """Test creating a velocity"""
        # Input data for a velocity
        velocity_data = ['216 -> 217', '1000', '2.27', '2.78']
        
        # Create a velocity
        v = NetworkParser.CreateVelocity(velocity_data)
        
        # Verify velocity attributes
        assert v.pred == '216'
        assert v.succ == '217'
        assert v.occurences == '1000'
        assert v.velocity_mean == '2.27'
        assert v.velocity_max == '2.78'

    def test_create_pressure(self):
        """Test creating a pressure"""
        # Input data for a pressure
        pressure_data = ['216', '0', '0', '0']
        
        # Create a pressure
        p = NetworkParser.CreatePressure(pressure_data)
        
        # Verify pressure attributes
        assert p.node_id == '216'
        assert p.pressure_min == '0'
        assert p.pressure_mean == '0'
        assert p.pressure_max == '0'

    def test_parse_network(self):
        """Test parsing a complete network file"""
        # Create a simple network file content
        content = \
"""!Nodes
216,0.0,-85.79063505,13.66206981,0.0,0.0,0
P13,-31.3,-85.79084478,13.6626751,0.00370137,0.0037,2
!Pipes
216,P13,51.50559555,51.506,D001,0.0,0,N
!Default properties
servicequal,0.65
!loadfactor
P15^,1.0,0
!Diameters
D001,1/2",13.5,0.0182,0.2799,200.0,1,0.0015,N
!Orifices
0.0037,N,N,N,N,N
Global average,-,-,0.2074,-,?,52.41,10,18,-1
P13,407,0.1999,0.1999,0.1999,0,100,0,0,-1
P13,407,0.1999,0.1999,0.1999,0.1999,0.1999,0.1999,0.1999,N,N
216 -> P13,1000,0.77,0.77,-1
216,0,0,0
!Default properties
servicequal,0.65
"""
        # Create a mock network object
        network = MagicMock(spec=Network.Network)
        network.file_name_extension = '.sim'
        network.nodes = {}
        network.pipes = {}
        network.default_properties = {}
        network.load_factors = {}
        network.diameters = {}
        network.orifices = {}
        network.flows = {}
        network.flow_quantiles = {}
        network.velocities = {}
        network.pressures = {}
        network.final_properties = {}
        
        # Parse the network
        result = NetworkParser.ParseNetwork(network, content)
        
        # Verify network was populated correctly
        assert len(result.nodes) == 2
        assert '216' in result.nodes
        assert 'P13' in result.nodes
        
        assert len(result.pipes) == 1
        assert 'P13' in result.pipes
        
        assert len(result.default_properties) == 1
        assert 'servicequal' in result.default_properties
        
        assert len(result.load_factors) == 1
        assert 'P15^' in result.load_factors
        
        assert len(result.diameters) == 1
        assert 'D001' in result.diameters
        
        assert len(result.orifices) == 1
        assert '0.0037' in result.orifices
        
        assert len(result.flows) == 1
        assert 'P13' in result.flows
        
        assert len(result.flow_quantiles) == 1
        assert 'P13' in result.flow_quantiles
        
        assert len(result.velocities) == 1
        assert '216 -> P13' in result.velocities
        
        assert len(result.pressures) == 1
        assert '216' in result.pressures

    @patch('NetworkParser.COORDINATES_MODE', 'INVALID_MODE')
    def test_invalid_coordinates_mode(self):
        """Test handling of invalid coordinates mode"""
        node_data = ['216', '0.0', '-85.79063505', '13.66206981', '0.0', '0']
        
        # Should raise an exception for invalid coordinate mode
        with pytest.raises(Exception):
            NetworkParser.CreateNode(node_data, '.tpo')

    def test_parse_network_with_empty_content(self):
        """Test parsing an empty network content"""
        content = ""
        
        network = MagicMock(spec=Network.Network)
        network.file_name_extension = '.tpo'
        network.nodes = {}
        network.pipes = {}
        
        # Parse the network
        result = NetworkParser.ParseNetwork(network, content)
        
        # Verify no nodes or pipes were added
        assert len(result.nodes) == 0
        assert len(result.pipes) == 0
