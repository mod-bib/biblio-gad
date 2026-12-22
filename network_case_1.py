from collections import defaultdict
import bokeh
from bokeh.models import HoverTool, Scatter, CustomJS, RadioButtonGroup, ColumnDataSource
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

graph = from_networkx(G, nx.spring_layout, seed=42, scale=1.0, center=(0, 0))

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
min_size, max_size = 7, 28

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

# Directed arrowheads aligned with edge_ds order
layout = graph.layout_provider.graph_layout
arrow_x, arrow_y, arrow_angle = [], [], []
t = 0.82
for s, e in zip(starts, ends):
    if s not in layout or e not in layout:
        arrow_x.append(float("nan"))
        arrow_y.append(float("nan"))
        arrow_angle.append(0.0)
        continue
    x0, y0 = layout[s]
    x1, y1 = layout[e]
    dx, dy = x1 - x0, y1 - y0
    if dx == 0 and dy == 0:
        arrow_x.append(float("nan"))
        arrow_y.append(float("nan"))
        arrow_angle.append(0.0)
        continue
    arrow_x.append(x0 + t * dx)
    arrow_y.append(y0 + t * dy)
    arrow_angle.append(math.atan2(dy, dx) - math.pi / 2)

arrow_source = ColumnDataSource(data={"x": arrow_x, "y": arrow_y, "angle": arrow_angle})
plot.add_glyph(
    arrow_source,
    Scatter(
        x="x",
        y="y",
        marker="triangle",
        size=7,
        angle="angle",
        fill_color="#555555",
        fill_alpha=0.65,
        line_color=None,
    ),
)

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
    "L'Adalgisa (raccolta)",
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
full_arrows = {
    "x": list(arrow_source.data["x"]),
    "y": list(arrow_source.data["y"]),
    "angle": list(arrow_source.data["angle"]),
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
arrow_source.data = {
    "x": [full_arrows["x"][i] for i in default_edge_idx],
    "y": [full_arrows["y"][i] for i in default_edge_idx],
    "angle": [full_arrows["angle"][i] for i in default_edge_idx],
}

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
)

radio_button_group.js_on_change(
    "active",
    CustomJS(
        args=dict(
            radio=radio_button_group,
            work_uris=WORK_URIS,
            node_ds=ds,
            edge_ds=edge_ds,
            arrow_ds=arrow_source,
            full_nodes=full_nodes,
            full_edges=full_edges,
            full_arrows=full_arrows,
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
                    newAX.push(full_arrows["x"][i]);
                    newAY.push(full_arrows["y"][i]);
                    newAA.push(full_arrows["angle"][i]);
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
            arrow_ds.data = { x: newAX, y: newAY, angle: newAA };

            node_ds.change.emit();
            edge_ds.change.emit();
            arrow_ds.change.emit();
        """,
    ),
)

sidebar = column(radio_button_group, sizing_mode="fixed", width=220, height=600)
layout = row(sidebar, plot, sizing_mode="stretch_both")

output_file("network_case_1.html")
save(layout)