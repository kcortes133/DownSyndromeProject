import json

import setuptools.wheel
from neo4j import GraphDatabase

class MonarchConnection:

    def __init__(self, uri, user, password):
        self.uri = uri
        self.user = user
        self.password = password
        try:
            self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
        except Exception as e:
            print("Failed to create the driver:", e)

    def close(self):
        self.driver.close()

    def query(self, query, db=None):
        assert self.driver is not None, "Driver not initialized!"
        session = None
        response = None
        try:
            session = self.driver.session(database=db) if db is not None else self.driver.session()
            response = list(session.run(query))
        except Exception as e:
            print("Query failed:", e)
        finally:
            if session is not None:
                session.close()
        return response

conn = MonarchConnection("bolt://localhost:7687", "neo4j", "monarch133")
downSyndrome = 'MONDO:0008608'
ciliopathy = 'MONDO:0005308'
shh = 'HGNC:10848'

def getNodesHops(mondoID, nodeType):
    query_string_1hop = '''
    MATCH (n:`biolink:''' + nodeType + '''` {id:"''' + mondoID +'''"})-[p]-(o) 
    RETURN o.id
    '''
    query_string_2hop = '''
    MATCH (n:`biolink:Disease` {id:"''' + mondoID +'''"})-[*1..2]-(o) 
    RETURN o.id
    '''
    db = 'monarch11162023'
    response = conn.query(query_string_1hop, db=db)
    nodes1 = [item for sublist in json.loads(json.dumps(response)) for item in sublist]

    response = conn.query(query_string_2hop, db=db)
    nodes2 = [item for sublist in json.loads(json.dumps(response)) for item in sublist]

    allNodes = set(nodes1 + nodes2)
    print(len(allNodes))
    return allNodes

def intersectionHops(nodesOfInterest):
    allNeighbors = []
    for node in nodesOfInterest:
        neighbors = getNodesHops(node, nodesOfInterest[node])
        allNeighbors.append(neighbors)

    intersection = set.intersection(*allNeighbors)
    union = set.union(*allNeighbors)

    return intersection, union, allNeighbors


downSyndrome = 'MONDO:0008608'
ciliopathy = 'MONDO:0005308'
shh = 'HGNC:10848'
genes = ['HGNC:16068', 'HGNC:10848', 'HGNC:29021', 'HGNC:3809', 'HGNC:11604', 'HGNC:9004']
interestNodesDict = {downSyndrome:'Disease', ciliopathy:'Disease', shh:'Gene'}
interestNodesDict = {downSyndrome:'Disease', ciliopathy:'Disease'}
#for g in genes:
#    interestNodesDict[g] = 'Gene'
nodeIntersection, nodeUnion, allNeighbors = intersectionHops(interestNodesDict)

with open('expirements\OneHop_IntersectingNodesDSC.csv', 'w') as of:
    of.write('\t'.join(interestNodesDict) + '\n')
    for node in nodeIntersection:
        of.write(node + '\n')


prefixDict = {}
for node in nodeIntersection:
    prefix = node.split(':')[0]
    if prefix in prefixDict:
        prefixDict[prefix].append(node)
    else:
        prefixDict[prefix] = [node]

#for prefix in prefixDict:
#    with open('expirements/' + prefix + '.csv', 'w') as of:
#        for node in prefixDict[prefix]:
#            of.write(node + '\n')
