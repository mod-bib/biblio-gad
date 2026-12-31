from collections import defaultdict
import bokeh
from bokeh.models import HoverTool, Scatter, CustomJS, RadioButtonGroup, Div, InlineStyleSheet, Legend, LegendItem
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

legend_colors = {
    "schema:Person": "#33087e",
    "schema:Place": "#a12d16",
    "lrmoo:F1_Work": "#07aec8",
    "lrmoo:F2_Expression": "#046877",
    "pribibo:VolumePublication": "#023C45",
    "pribibo:PeriodicalIssue": "#084048",
    "pribibo:Periodical": "#324548",
    "pribibo:PublicationComponent": "#1D636D",
    "pribibo:VolumeItem": "#013239",
    "pribibo:IssueItem": "#01262C",
    "skos:Concept": "#A42DA2",
    "crm:E39_Actor": "#3a0551"
}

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
node_types = {}                  # node_id -> matched type URI
node_props = defaultdict(dict)   # node_id -> {local_or_qname_pred: value}

for s, p, o in g:
    s_id = str(s)
    G.add_node(s_id, label=short_label(s_id))

    if p == RDF.type and isinstance(o, URIRef):
        o_str = str(o)
        if s_id not in node_types or (node_types[s_id] not in type_colors and o_str in type_colors):
            node_types[s_id] = o_str
        continue

    if isinstance(o, (URIRef, BNode)):
        o_id = str(o)
        G.add_node(o_id, label=short_label(o_id))
        G.add_edge(s_id, o_id, predicate=qname_or_str(p))
    elif isinstance(o, Literal):
        pred_qname = qname_or_str(p)
        local_name = pred_qname.split(":", 1)[-1]
        val = str(o)
        node_props[s_id].setdefault(local_name, val)
        node_props[s_id].setdefault(pred_qname, val)

plot = figure(
    title="L'Adalgisa",
    x_range=(-1.5, 1.5),
    y_range=(-1.5, 1.5),
    sizing_mode="stretch_both",
)
plot.title.text_font_size = "25px"
plot.title.text_color = "darkslategray"

graph = from_networkx(G, nx.spring_layout, k=1, seed=42, scale=1.0, center=(0, 0))

ds = graph.node_renderer.data_source
seen_types = {str(o) for _, p, o in g if p == RDF.type}
missing = sorted(seen_types - set(type_colors.keys()))
fallback_palette = ["#7570b3", "#e7298a", "#51032b"]
for i, uri in enumerate(missing[: len(fallback_palette)]):
    type_colors.setdefault(uri, fallback_palette[i])

node_ids = [str(n) for n in ds.data["index"]]
deg = {str(node): d for node, d in G.degree()}

raw_deg = [deg.get(n, 0) for n in node_ids]
max_d = max(raw_deg) if raw_deg else 1
min_size, max_size = 5, 25

ds.data["index"] = node_ids
ds.data["degree"] = raw_deg
ds.data["node_size"] = [
    min_size + (max_size - min_size) * (math.sqrt(d) / math.sqrt(max_d or 1))
    for d in raw_deg
]
ds.data["label"] = [G.nodes[n].get("label", short_label(n)) for n in node_ids]
ds.data["entity_type"] = [node_types.get(n, "Other") for n in node_ids]
ds.data["position"] = [node_props[n].get("hasPosition", "") for n in node_ids]
ds.data["fill_color"] = [
    type_colors.get(node_types.get(n), default_color) for n in node_ids
]
ds.data["composition_date"] = [
    " - ".join(
        part
        for part in (
            node_props[n].get("compositionDateFrom", ""),
            node_props[n].get("compositionDateTo", ""),
        )
        if part
    )
    for n in node_ids
]

graph.node_renderer.glyph = Scatter(
    size="node_size",
    fill_color="fill_color",
    line_color="white",
    line_width=0.5,
)

# Edge data + predicates
edge_ds = graph.edge_renderer.data_source
starts = [str(s) for s in edge_ds.data["start"]]
ends = [str(e) for e in edge_ds.data["end"]]
edge_ds.data["start"] = starts
edge_ds.data["end"] = ends
edge_ds.data["predicate"] = [
    G.edges[s, e].get("predicate", "") if G.has_edge(s, e) else ""
    for s, e in zip(starts, ends)
]

graph.edge_renderer.glyph.line_alpha = 0.35
plot.renderers.append(graph)

#html_tooltip_node = """
#<div style="padding: 8px 10px; background: #00000; color: #FFFFF; border-radius: 10px; font-family: sans-serif;">
 #   <div style="font-weight: 700;">@label</div>
  #  <div>Type: <b>@entity_type</b>, URI: <b>@index{0.0}</b></div>
#</div>"""


# Hover tools
node_hover = HoverTool(
    renderers=[graph.node_renderer],
    tooltips=[
        ("Label", "@label"),
        ("Type", "@entity_type"),
        ("Composition date", "@composition_date"),
        ("Position", "@position"),
        ("URI", "@index"),
    ],
)
edge_hover = HoverTool(
    renderers=[graph.edge_renderer],
    tooltips=[
        ("Predicate", "@predicate"),
        ("From", "@start"),
        ("To", "@end"),
    ],
)
plot.add_tools(node_hover, edge_hover)

# Radio buttons + work URI mapping (replace URIs with your actual graph IRIs)
LABELS = [
    "Reset",
    "Notte di luna",
    "Quando il Girolamo ha smesso....",
    "Strane dicerie contristano i Bertoloni",
    "Claudio disimpara a vivere",
    "Navi approdano al Parapagàl",
    "I ritagli di tempo",
    "Al Parco, in una sera di maggio",
    "Un concerto di centoventi professori",
    "Quattro figlie ebbe e ciascuna regina",
    "L'Adalgisa",
]
WORK_URIS = [
    "https://github.com/mod-bib/biblio-gad/ontology/work/work_la",
    "https://github.com/mod-bib/biblio-gad/ontology/work/work_notte_di_luna_1",
    "https://github.com/mod-bib/biblio-gad/ontology/work/work_quando_il_girolamo_ha_smesso",
    "https://github.com/mod-bib/biblio-gad/ontology/work/work_strane_dicerie_contristano_i_bertoloni",
    "https://github.com/mod-bib/biblio-gad/ontology/work/work_claudio_disimpara_a_vivere",
    "https://github.com/mod-bib/biblio-gad/ontology/work/work_navi_approdano_al_parapagal",
    "https://github.com/mod-bib/biblio-gad/ontology/work/work_i_ritagli_di_tempo",
    "https://github.com/mod-bib/biblio-gad/ontology/work/work_al_parco_in_una_sera_di_maggio",
    "https://github.com/mod-bib/biblio-gad/ontology/work/work_un_concerto_di_centoventi_professori",
    "https://github.com/mod-bib/biblio-gad/ontology/work/work_quattro_figlie_ebbe_e_ciascuna_regina",
    "https://github.com/mod-bib/biblio-gad/ontology/work/work_ladalgisa",
]

# Full snapshots before applying initial subset
full_nodes = {k: list(v) for k, v in ds.data.items()}
full_edges = {
    "start": list(edge_ds.data["start"]),
    "end": list(edge_ds.data["end"]),
    "predicate": list(edge_ds.data["predicate"]),
}

# Default subset: centered on the first work (index 0) and its direct triples
default_work_uri = WORK_URIS[0]
default_edge_idx = [
    i
    for i, (s, e) in enumerate(zip(full_edges["start"], full_edges["end"]))
    if s == default_work_uri or e == default_work_uri
]
default_keep = {default_work_uri}
for i in default_edge_idx:
    default_keep.add(full_edges["start"][i])
    default_keep.add(full_edges["end"][i])

# Apply initial subset to live data sources
keep_node_idx = [i for i, nid in enumerate(full_nodes["index"]) if nid in default_keep]
ds.data = {col: [vals[i] for i in keep_node_idx] for col, vals in full_nodes.items()}
edge_ds.data = {
    "start": [full_edges["start"][i] for i in default_edge_idx],
    "end": [full_edges["end"][i] for i in default_edge_idx],
    "predicate": [full_edges["predicate"][i] for i in default_edge_idx],
}

div = Div(text="""Select a Work to see its relations or click on "Reset" to go back to the graph of the collection <i>L'Adalgisa</i>""",
width=200, height=100)

stylesheet = InlineStyleSheet(css=".bk-btn:first-child { background-color: rgba(47, 79, 79, 0.6); margin-bottom: 50px; }")

radio_button_group = RadioButtonGroup(
    labels=LABELS,
    active=0,
    orientation="vertical",
    sizing_mode="fixed",
    width=200,
    height=36 * len(LABELS),
    styles={
        "gap": "5px",
        "font-size": "13px",
        "border-radius": "5px",
        "width": "fit-content",
    },
    stylesheets=[stylesheet]
)

radio_button_group.js_on_change(
    "active",
    CustomJS(
        args=dict(
            radio=radio_button_group,
            work_uris=WORK_URIS,
            node_ds=ds,
            edge_ds=edge_ds,
            full_nodes=full_nodes,
            full_edges=full_edges,
        ),
        code="""
            const target = work_uris[radio.active];
            const keepNodes = new Set([target]);

            const newStart = [];
            const newEnd = [];
            const newPred = [];
            const newAX = [];
            const newAY = [];
            const newAA = [];

            const fStart = full_edges["start"];
            const fEnd = full_edges["end"];
            const fPred = full_edges["predicate"];

            for (let i = 0; i < fStart.length; i++) {
                if (fStart[i] === target || fEnd[i] === target) {
                    keepNodes.add(fStart[i]);
                    keepNodes.add(fEnd[i]);
                    newStart.push(fStart[i]);
                    newEnd.push(fEnd[i]);
                    newPred.push(fPred[i]);
                }
            }

            const cols = Object.keys(full_nodes);
            const updatedNodes = {};
            for (const c of cols) updatedNodes[c] = [];

            const fIndex = full_nodes["index"];
            for (let i = 0; i < fIndex.length; i++) {
                if (keepNodes.has(fIndex[i])) {
                    for (const c of cols) updatedNodes[c].push(full_nodes[c][i]);
                }
            }

            node_ds.data = updatedNodes;
            edge_ds.data = { start: newStart, end: newEnd, predicate: newPred };

            node_ds.change.emit();
            edge_ds.change.emit();
        """,
    ),
)

sidebar = column(div, radio_button_group, sizing_mode="fixed", width=220, height=600)
layout = row(sidebar, plot, sizing_mode="stretch_both")

legend_items = []
for node_class, color in legend_colors.items():
    legend_info = plot.scatter(
        x=[None],
        y=[None],
        size=10,
        fill_color=color,
        line_color="white",
    )
    legend_items.append(LegendItem(label=node_class, renderers=[legend_info]))

plot.add_layout(Legend(items=legend_items, title="Legend", location="top_right"), "right")

output_file("network_case_1.html")
save(layout)