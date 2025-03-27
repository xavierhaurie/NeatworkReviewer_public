class NetworkEditor:
    
    def improve_design(net, sf=1.0):
    
        # sf is the safety factor
        
        # find all the nodes which are not the source of any pipe. These are the leaves.
        # find all the pipes whose dest are leaves. 
        # find the sources of these pipes. These sources are the nodes we want to edit.

        # we will end up with three sets which cover all the nodes in the network,
        # where each node appears in only one of the three sets:
        #   faucets (a set)
        #   second_tier_pipes, a map/dict whose keys are the second tier nodes, which map into 
        #     the set of pipes for which they are a source
        #   and other_nodes (a set)


        #### TODO: how to handle nodes that feed a faucet but also a sub-tree?
        
        all_faucets = set(net.nodes.keys())
        for p in net.pipes:
            source = p.source
            all_faucets.discard(source)

        faucets_grouped_by_source = dict()
        other_nodes = set()

        for p in net.pipes:
            if p.dest in all_faucets: 
                if p.source not in faucets_grouped_by_source: 
                    faucets_grouped_by_source[p.source] = set()
                faucets_grouped_by_source[p.source].add(p.dest)
            else: other_nodes.add(p.source)

        for s in faucets_grouped_by_source.keys():
            faucets = faucets_grouped_by_source[s]
            src_node = net.nodes[s]
            h_init = src_node.height
            new_heights = map(lambda f: max(h_init, net.nodes[f].height/sf), faucets)
            h_final = -1000000
            for nh in new_heights:
                if nh > h_final: h_final = nh
            src_node.improve_height = h_final

        

