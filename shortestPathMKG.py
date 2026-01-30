import grape
from ensmallen import Graph


folder = 'monarch11162023/'
g = Graph.from_csv(
    directed=False,
    node_path=folder+'monarch-kg_nodes.tsv',
    edge_path=folder+'monarch-kg_edges.tsv',
    node_list_separator='\t',
    edge_list_separator='\t',
    verbose=True,
    nodes_column='id',
    node_list_node_types_column='category',
    default_node_type='biolink:NamedThing',
    sources_column='subject',
    destinations_column='object',
    edge_list_edge_types_column='predicate',
    name='Monarch KG'
)

srcN = 'MONDO:0005308'
desN = 'HGNC:4173'
#desN = 'HGNC:9588'
sPath = g.get_k_shortest_path_node_names_from_node_names(srcN, desN, 15)
print(sPath)