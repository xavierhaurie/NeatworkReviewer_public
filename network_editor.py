################################################################################

################################################################################


from network import Pipe, Node, Network
import logging


class NetworkEditor:
                       
           
    # From this:    pred_node -> trickey_pipe -> succ_node
    # To this:      pred_node -> p1 -> succ_node* -> p2 -> succ_node** -> succ_node
    # 
    # TODO handle the case where new node names collide with existing node
    # Or, just throw an exceptions
    @staticmethod
    def insert_temporary_nodes_for_pressure_constraints(network, spatial_separation_factor=10):

        if Network.COORDINATES_MODE != Network.COORDINATES_MODE_LAT_LONG and Network.COORDINATES_MODE != Network.COORDINATES_MODE_UTM:

            logging.error(f"Only {Network.COORDINATES_MODE_LAT_LONG} and {Network.COORDINATES_MODE_UTM} coordinates modes are supported for this operation")

            raise Exception(f"Attempted to add temporary pipes and nodes in coordinate mode {Network.COORDINATES_MODE}")
        
        pipes_to_delete = []
        nodes_to_add = []
        pipes_to_add = dict()

        for p_key in network.pipes.keys():
            
            p = network.pipes[p_key]
            pred_node = network.nodes[p.pred]
            succ_node = network.nodes[p.succ]
        
            one_meter_delta_lat = 0.00000899

            # for faucets, always add two ficticious nodes close to the faucet
            # both at the smaller height of the faucet
            # and the node feeding the faucet
            # Note that the pipes must be of length 0.1 or more for the NW
            # optimizer to work properly
            if succ_node.is_faucet:
                n1 = Node()
                n1.name = p.succ + "^"
                n1.height = min(pred_node.height, succ_node.height)
                n1.latitude = succ_node.latitude + 0.2 * one_meter_delta_lat * spatial_separation_factor
                n1.longitude = succ_node.longitude + 0.1 * one_meter_delta_lat * spatial_separation_factor

                n2 = Node()
                n2.name = p.succ + "^^"
                n2.height = min(pred_node.height, succ_node.height)
                n2.latitude = succ_node.latitude + 0.1 * one_meter_delta_lat * spatial_separation_factor
                n2.longitude = succ_node.longitude + 0.1 * one_meter_delta_lat * spatial_separation_factor

                if n1.name in network.nodes.keys() :

                    logging.error(f"Temporary node name {n1.name} already exists in the network - while trying to add ficticious nodes for pipe {p_key}")

                    raise Exception(f"Temporary node name {n1.name} already exists in the network - while trying to add ficticious nodes for pipe {p_key}")

                if n2.name in network.nodes.keys():

                    logging.error(f"Temporary node name {n2.name} already exists in the network - while trying to add ficticious nodes for pipe {p_key}")

                    raise Exception(f"Temporary node name {n2.name} already exists in the network - while trying to add ficticious nodes for pipe {p_key}")

                nodes_to_add += [n1, n2]

                p1 = Pipe()
                p2 = Pipe()
                p3 = Pipe()
                p1.pred = p.pred
                p1.succ = n1.name
                p1.length = p.length
                p2.pred = n1.name
                p2.succ = n2.name
                p2.length = 0.1 # the minimum for NeatWork to function properly
                p3.pred = n2.name
                p3.succ = p.succ
                p3.length = 0.1 # the minimum for NeatWork to function properly

                p1_key = p1.succ
                p2_key = p2.succ
                p3_key = p3.succ

                pipes_to_add[p1_key] = p1
                pipes_to_add[p2_key] = p2
                pipes_to_add[p3_key] = p3
                
                pipes_to_delete += [p_key]

            # For intermediate/branching nodes, add one fictitious node at the
            # height of the predecessor node IF and only if the successor node
            # is at a height greater than the predecessor node's height
            elif not pred_node.is_source and succ_node.height > pred_node.height:
                n1 = Node()
                n1.name = p.succ + "^^"
                n1.height = min(pred_node.height, succ_node.height)
                n1.latitude = succ_node.latitude + 0.1 * one_meter_delta_lat * spatial_separation_factor
                n1.longitude = succ_node.longitude + 0.1 * one_meter_delta_lat * spatial_separation_factor

                nodes_to_add += [n1]

                p1 = Pipe()
                p2 = Pipe()
                
                p1.pred = p.pred
                p1.succ = n1.name
                p1.length = p.length
                
                p2.pred = n1.name
                p2.succ = p.succ
                p2.length = 0.1 # the minimum for NeatWork to function properly

                p1_key = p1.succ
                p2_key = p2.succ
                
                pipes_to_add[p1_key] = p1
                pipes_to_add[p2_key] = p2
                
                pipes_to_delete += [p_key]

        for key in pipes_to_delete:
            del network.pipes[key]

        for key in pipes_to_add.keys():
            network.pipes[key] = pipes_to_add[key]

        for n in nodes_to_add:
            network.nodes[n.name] = n

    @staticmethod
    def remove_temporary_nodes_for_pressure_constraints(network):

        pipes_to_delete = set()
        pipes_to_add = set()
        nodes_to_delete = set()

        for key in network.pipes.keys():
            # note that key == p.succ by design
            p = network.pipes[key]
            if p.pred.endswith('^^'):
                succ = network.nodes[p.succ]
                if succ.is_faucet:
                    # 3 fictitious pipes
                    final_succ = p.succ
                    p2 = network.pipes[p.pred]
                    p1 = network.pipes[p2.pred]
                    final_pred = p1.pred
                    
                    newPipe = Pipe()
                    newPipe.pred = final_pred
                    newPipe.succ = final_succ
                    newPipe.length = p1.length
                    newPipe.length_1 = p1.length_1
                    newPipe.length_2 = p1.length_2
                    newPipe.diameter_id_1 = p1.diameter_id_1
                    newPipe.diameter_id_2 = p1.diameter_id_2
                    newPipe.field_8 = p1.field_8

                    pipes_to_add.add(newPipe)
                    nodes_to_delete.update({p.pred, p2.pred})
                    pipes_to_delete.update({p, p1, p2})
                
                else:
                    # 2 fictitious pipes
                    final_succ = p.succ
                    p1 = network.pipes[p.pred]
                    final_pred = p1.pred
                    
                    newPipe = Pipe()
                    newPipe.pred = final_pred
                    newPipe.succ = final_succ
                    newPipe.length = p1.length
                    newPipe.length_1 = p1.length_1
                    newPipe.length_2 = p1.length_2
                    newPipe.diameter_id_1 = p1.diameter_id_1
                    newPipe.diameter_id_2 = p1.diameter_id_2
                    newPipe.field_8 = p1.field_8


                    pipes_to_add.add(newPipe)
                    nodes_to_delete.add(p.pred)
                    pipes_to_delete.update({p, p1})
                
            else:
                # just a normal pipe    
                pass

        
        for key in nodes_to_delete:
            
            logging.info(f"Deleting node {key} from the network...")
            
            del network.nodes[key]
            
            logging.info(f"Node {key} deleted from the network")

        for p in pipes_to_delete:
            
            logging.info(f"Deleting pipe {p.succ} from the network...")
            
            del network.pipes[p.succ]
            
            logging.info(f"Pipe {p.succ} deleted from the network")

        for p in pipes_to_add:
            
            logging.info(f"Adding pipe {p.succ} to the network...")
            
            network.pipes[p.succ] = p
            
            logging.info(f"Pipe {p.succ} added to the network")

        logging.info(f"Removed {len(pipes_to_delete)} pipes and {len(nodes_to_delete)} nodes from the network")
        logging.info(f"Added {len(pipes_to_add)} pipes to the network")


    @staticmethod
    def remove_load_factors_for_temporary_nodes(network):

        load_factors_to_delete = set()

        for node_name in network.load_factors.keys():
            if '^' in node_name:
                load_factors_to_delete.add(node_name)
            else:
                logging.info(f"Load factor for {node_name} not deleted from the network")

        for node_name in load_factors_to_delete:
            del network.load_factors[node_name]
            logging.info(f"Deleted load factor for {node_name} from the network")


    # This function is used to improve the design of the network by adjusting the heights of nodes
    @staticmethod
    def improve_design(net, sf=1.0):

        # sf is the safety factor

        # find all the nodes which are not the predecessor of any pipe. These are the faucets.
        # find all the pipes whose successors are faucets.
        # find the predecessors of these pipes. These predecessors are the nodes we want to edit.

        # we will end up with three sets which cover all the nodes in the network,
        # where each node appears in only one of the three sets:
        #   faucets (a set)
        #   second_tier_pipes, a map/dict whose keys are the second tier nodes, which map into 
        #     the set of pipes for which they is a predecessor
        #   and other_nodes (a set)


        #### TODO: how to handle nodes that feed a faucet but also a sub-tree?
        
        all_faucets = set(net.nodes.keys())
        for p_key in net.pipes.keys():
            predecessor = net.pipes[p_key].pred
            all_faucets.discard(predecessor)

        faucets_grouped_by_pred = dict()
        other_nodes = set()

        for p_key in net.pipes.keys():
            p = net.pipes[p_key]
            if p.succ in all_faucets: 
                if p.pred not in faucets_grouped_by_pred: 
                    faucets_grouped_by_pred[p.pred] = set()
                faucets_grouped_by_pred[p.pred].add(p.succ)
            else: other_nodes.add(p.pred)

        for pred_key in faucets_grouped_by_pred.keys():
            faucets = faucets_grouped_by_pred[pred_key]
            pred_node = net.nodes[pred_key]
            h_init = pred_node.height
            new_heights = map(lambda f: max(h_init, net.nodes[f].height/sf), faucets)
            h_final = -1000000
            for nh in new_heights:
                if nh > h_final: h_final = nh
            pred_node.height = h_final

