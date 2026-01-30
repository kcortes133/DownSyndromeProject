import grape
from ensmallen import Graph

def shortestPaths(g, dSID, cID):
    paths = g.get_breadth_first_search_from_node_ids(dSID, cID, maximal_depth=4)
    print(dir(paths))

    shortPath = g.get_shortest_path_node_ids_from_node_ids(dSID,cID, maximal_depth=4)
    for nodeID in shortPath:
        print(g.get_node_name_from_node_id(nodeID))

    kShortestPaths = g.get_k_shortest_path_node_ids_from_node_ids(dSID, cID, k=30)
    shortestPathNodes = set([item for row in kShortestPaths for item in row])
    for nodeID in shortestPathNodes:
        print(g.get_node_name_from_node_id(nodeID))
