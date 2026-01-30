import neo4j
import grape
import matplotlib.pyplot as plt
from ensmallen import Graph


# for disease nodes get neareset neighbors
# see if any interact

nodeRealNameDict = {}
with open('monarch11162023/monarch-kg_nodes.tsv', 'r', encoding='utf8') as inF:
    lines = inF.readlines()
    for line in lines:
        key = line.split('\t')[0].strip()
        value = line.split('\t')[2].strip()
        nodeRealNameDict[key] = value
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

nearestNodes = []
with open('expirements/OneHop_AllNodes.csv', 'r') as inF:
    for line in inF.readlines()[1:]:
        nearestNodes.append(line.strip())

phenotypes = ['HP:0001629', 'HP:0006695', 'HP:0030680', 'HP:0100763', 'HP:0001636', 'HP:0001684']
diseaseConnections = {}
geneConnections = {}
genePConnections = {}
phenotypeCount = {}
for node in nearestNodes:
    if node.split(':')[0] == 'MONDO':
        neighbors = set(g.get_neighbour_node_names_from_node_name(node))
        connectedNodes = neighbors & set(nearestNodes)
        diseaseConnections[node] = connectedNodes
    if node.split(':')[0] == 'HGNC':
        neighbors = set(g.get_neighbour_node_names_from_node_name(node))
        connectedNodes = neighbors
        connectedPhenotypes = []
        #connectedNodes = neighbors & set(nearestNodes)
        if any(x in phenotypes for x in neighbors):
            geneConnections[node] = connectedNodes
            for connect in connectedNodes:
                if connect.split(':')[0] == 'HP':
                    connectedPhenotypes.append(connect)
                    if connect in phenotypeCount:
                        phenotypeCount[connect] +=1
                    else:
                        phenotypeCount[connect] = 1
            genePConnections[node] = connectedPhenotypes

phenoCountSorted = dict(sorted(phenotypeCount.items(), key=lambda x:x[1], reverse=True))
with open('expirements/phenotypesSorted.txt', 'w') as of:
    for pheno in phenoCountSorted:
        of.write(nodeRealNameDict[pheno] + '\t' + str(phenoCountSorted[pheno]) +'\n')
#plt.bar(phenoCountSorted.keys(), phenoCountSorted.values())
#plt.show()



with open('expirements/diseaseConnections_genes.txt', 'w') as of:
    for disease in diseaseConnections:
        if len(diseaseConnections[disease]) != 0:
            of.write('Disease Node: ' + nodeRealNameDict[disease] + '\n'+'Num Connections: '+str(len(diseaseConnections[disease])) +'\n')
            for connection in diseaseConnections[disease]:
                of.write(nodeRealNameDict[connection] + '\t')
            of.write('\n')

with open('expirements/geneConnections_genes_PhenConnections.txt', 'w') as of:
    for gene in geneConnections:
        if len(geneConnections[gene]) != 0:
            of.write('Gene Node: ' + nodeRealNameDict[gene] + '\n'+'Num Connections: '+str(len(genePConnections[gene])) +'\n')
            for connection in genePConnections[gene]:
                of.write(nodeRealNameDict[connection] + '\t')

            of.write('\n')