import rdflib
from rdflib.namespace import XSD, RDF, RDFS, OWL, SKOS
from rdflib import URIRef, Literal, Namespace

# initialize graph
g = rdflib.Graph()

# parse ttl file
g.parse("data/dataset.ttl", format="turtle")

# check count
print("Triples count: ", len(g)) # 35121

