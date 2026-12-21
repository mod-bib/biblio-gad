from collections import defaultdict
import bokeh
from bokeh.models import HoverTool, Scatter, CustomJS, RadioButtonGroup
from bokeh.plotting import figure, from_networkx, output_file, save
from bokeh.layouts import row, column
import networkx as nx
from rdflib import BNode, Graph, Literal, RDF, URIRef
import math

g = Graph()
g.parse("data/case_study_la.ttl", format="turtle")

type_colors = {
    "http://schema.org/Person": "#33087e",
    "http://schema.org/Place": "#a12d16",
    "http://iflastandards.info/ns/lrm/lrmoo/F1_Work": "#07aec8",
    "http://iflastandards.info/ns/lrm/lrmoo/F2_Expression": "#046877",
    "pribibo:VolumePublication": "#023C45",
    "https://github.com/mod-bib/biblio-gad/ontology/PeriodicalIssue": "#084048",
    "https://github.com/mod-bib/biblio-gad/ontology/Periodical": "#324548",
    "https://github.com/mod-bib/biblio-gad/ontology/PublicationComponent": "#1D636D",
    "pribibo:VolumeItem": "#013239",
    "https://github.com/mod-bib/biblio-gad/ontology/IssueItem": "#01262C",
    "http://www.w3.org/2004/02/skos/core#Concept": "#A42DA2",
    "http://www.cidoc-crm.org/cidoc-crm/E39_Actor": "#3a0551"
}
default_color = "#9e9ac8"

# Optional: map local names or QNames to canonical keys if your TTL varies
def qname_or_str(term):
    if isinstance(term, URIRef):
        try:
            return g.namespace_manager.qname(term)
        except Exception:
            return str(term)
    return str(term)

def short_label(uri_str):
    return uri_str.rsplit("#", 1)[-1].rsplit("/", 1)[-1]

G = nx.DiGraph()
node_types = {}          # node_id -> matched type URI (or first/best rdf:type)
node_props = defaultdict(dict)  # node_id -> {local_or_qname_pred: value}

deg = dict(G.degree())

for s, p, o in g:
    s_id = str(s)
    G.add_node(s_id, label=short_label(s_id))

    if p == RDF.type and isinstance(o, URIRef):
        o_str = str(o)
        # Prefer a type that is actually in type_colors; otherwise keep the first seen
        if s_id not in node_types or (node_types[s_id] not in type_colors and o_str in type_colors):
            node_types[s_id] = o_str
        continue  # skip adding rdf:type as a graph edge if coloring by type

    if isinstance(o, (URIRef, BNode)):
        o_id = str(o)
        G.add_node(o_id, label=short_label(o_id))
        G.add_edge(s_id, o_id, predicate=qname_or_str(p))
    elif isinstance(o, Literal):
        pred_qname = qname_or_str(p)
        local_name = pred_qname.split(":", 1)[-1]
        val = str(o)
        # Store both so lookups work whether you check local name or prefixed name
        node_props[s_id].setdefault(local_name, val)
        node_props[s_id].setdefault(pred_qname, val)

plot = figure(
    title="L'Adalgisa",
    x_range=(-1.5, 1.5),
    y_range=(-1.5, 1.5),
    sizing_mode="stretch_both",
)

# style title
plot.title.text_font_size = "25px"
plot.title.text_color = "darkslategray"

graph = from_networkx(G, nx.spring_layout, seed=42, scale=1.0, center=(0, 0))

ds = graph.node_renderer.data_source
print(ds.data["index"][:5])
print({k: len(v) for k, v in ds.data.items()}) # matching (204)
#print("Sample index:", ds.data["index"][:5])
#print("Sample node_types keys:", list(node_types.keys())[:5])
#print("Sample node_types vals:", list(set(node_types.values()))[:10])
#print("Matches in type_colors:", sum(1 for n in ds.data["index"] if node_types.get(n) in type_colors))
#print("Glyph fill_color:", graph.node_renderer.glyph.fill_color)

types_seen = [(str(s), str(o), type(o).__name__) for s, p, o in g if p == RDF.type]
#print("rdf:type count:", len(types_seen))
#print("sample:", types_seen[:5])


print("Sample rdf:type objects:", sorted({str(o) for _, p, o in g if p == RDF.type})[:10])
print("type_colors keys:", list(type_colors.keys()))
print("Sample ds index:", list(ds.data["index"])[:5])
print("Matches in type_colors:", sum(1 for s, p, o in g if p == RDF.type and str(o) in type_colors))

seen_types = {str(o) for _, p, o in g if p == RDF.type}
missing = sorted(seen_types - set(type_colors.keys()))
print("Missing from type_colors:", missing)

type_colors.update({
    missing[0]: "#7570b3",
    missing[1]: "#e7298a",
    missing[2]: "#51032b"
})

node_ids = [str(n) for n in ds.data["index"]]
deg = {str(node): d for node, d in G.degree()} # node sizing

raw_deg = [deg.get(n, 0) for n in node_ids]
max_d = max(raw_deg) if raw_deg else 1
min_size, max_size = 7, 28

ds.data["degree"] = raw_deg
ds.data["node_size"] = [
    min_size + (max_size - min_size) * (math.sqrt(d) / math.sqrt(max_d or 1))
    for d in raw_deg
]
ds.data["index"] = node_ids  # keep IDs strictly strings matching s_id/o_id

ds.data["label"] = [G.nodes[n].get("label", short_label(n)) for n in node_ids]
ds.data["entity_type"] = [node_types.get(n, "Other") for n in node_ids]
ds.data["position"] = [node_types.get(n, "hasPosition") for n in node_ids]
ds.data["fill_color"] = [
    type_colors.get(node_types.get(str(n)), default_color)
    for n in ds.data["index"]
]
ds.data["composition_date"] = [
    " - ".join(
        part for part in (
            node_props[n].get("compositionDateFrom", ""),
            node_props[n].get("compositionDateTo", ""),
        ) if part
    )
    for n in node_ids
]

graph.node_renderer.glyph = Scatter(
    size="node_size",
    fill_color="fill_color",
    line_color="white",
    line_width=0.5,
)

# display tooltipc on edges
edge_ds = graph.edge_renderer.data_source
starts = edge_ds.data["start"]
ends = edge_ds.data["end"]

edge_ds.data["predicate"] = [
    G.edges[s, e].get("predicate", "") if G.has_edge(s, e) else ""
    for s, e in zip(starts, ends)
]

graph.edge_renderer.glyph.line_alpha = 0.35
plot.renderers.append(graph)

# hover on nodes
node_hover =  HoverTool(
    renderers=[graph.node_renderer],
    tooltips=[
            ("Label", "@label"),
            ("Type", "@entity_type"),
            ("Composition date", "@composition_date"),
            ("Position", "@position"),
            ("URI", "@index"),
    ],
)

# hover on edges
edge_hover = HoverTool(
    renderers=[graph.edge_renderer],
    tooltips=[
        ("Predicate", "@predicate"),
        ("From", "@start"),
        ("To", "@end"),
    ],
)

# add radio buttons
LABELS = ["L'Adalgisa", "Notte di luna", "Quando il Girolamo ha smesso....", "Strane dicerie contristano i Bertoloni", "Claudio disimpara a vivere", "Navi approdano al Parapagàl", "I ritagli di tempo", "Al Parco, in una sera di maggio", "Un concerto di centoventi professori", "Quattro figlie ebbe e ciascuna regina", "L'Adalgisa"]

radio_button_group = RadioButtonGroup(labels=LABELS,
    active=0,
    orientation="vertical",
    sizing_mode="fixed",
    width=200,
    height=36 * len(LABELS),
    styles={
        "gap": "5px",
        "font-size": "13px",
        "border-radius": "5px",
        "width": "fit-content"
    })
radio_button_group.js_on_event("button_click", CustomJS(args=dict(btn=radio_button_group), code="""
    console.log('radio_button_group: active=' + btn.active, this.toString())
"""))


#Wrap in a fixed-width sidebar column
sidebar = column(radio_button_group, sizing_mode="fixed", width=220, height=600)

# Let the plot take all remaining space
plot.sizing_mode = "stretch_both"

layout = row(sidebar, plot, sizing_mode="stretch_both")

plot.add_tools(node_hover, edge_hover)

output_file("network_case_1.html")
save(layout) # save layout (not just plot) with widgets

# spostare buttons sotto titolo e scrivere funzione