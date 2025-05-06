class NetworkEditor:
    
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
            pred_node.improve_height = h_final

        

