import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt

st.set_page_config(page_title="Greedy Warehouse Picker", layout="wide")

st.title("Greedy Picking Route – Warehouse Example (ISE 422)")

st.write(
    "اختر قيم العقد v₀–v₁₂ (0 يعني ما نمر على العقدة)، "
    "وعدّل المسافات بين العقد، ثم اضغط **Run Greedy Route**."
)

# ---------- Default edge distances (من كودك الأصلي) ----------
edges_default = {
    # Top aisle
    ("a1", "a2"): 2,
    ("a2", "a3"): 2,
    ("a3", "a4"): 2,
    ("a4", "a5"): 2,
    ("a5", "a6"): 2,

    # Bottom aisle
    ("b1", "b2"): 2,
    ("b2", "b3"): 2,
    ("b3", "b4"): 2,
    ("b4", "b5"): 2,
    ("b5", "b6"): 2,

    # Left column
    ("a1", "v3"): 4,
    ("v3", "v2"): 3,
    ("v2", "v1"): 6,
    ("v1", "b1"): 3,

    # Second column
    ("a2", "v5"): 4,
    ("v5", "v4"): 6,
    ("v4", "b2"): 5,

    # Third column
    ("a3", "v8"): 3,
    ("v8", "v7"): 3,
    ("v7", "v6"): 6,
    ("v6", "b3"): 3,

    # Middle column
    ("a4", "v0"): 15,
    ("v0", "b4"): 0,

    # Fifth column
    ("a5", "v9"): 8,
    ("v9", "b5"): 7,

    # Right column
    ("a6", "v12"): 3,
    ("v12", "v11"): 3,
    ("v11", "v10"): 7,
    ("v10", "b6"): 2,
}

v_nodes = [f"v{i}" for i in [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]]

# ---------- INPUTS ----------
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Node values (vᵢ) – من 0 إلى 12")
    v_values = {}
    for v in v_nodes:
        v_values[v] = st.selectbox(
            f"{v} value", options=list(range(13)), index=0, key=f"v_{v}"
        )

with col_right:
    st.subheader("Edge distances")
    edge_weights = {}
    for (u, v), default_w in edges_default.items():
        label = f"{u} – {v}"
        edge_weights[(u, v)] = st.number_input(
            label, min_value=0.0, value=float(default_w), step=1.0,
            key=f"w_{u}_{v}"
        )

run = st.button("Run Greedy Route")

# ---------- Helper: build graph ----------
def build_graph(edge_w):
    G = nx.Graph()
    nodes = [
        "a1","a2","a3","a4","a5","a6",
        "b1","b2","b3","b4","b5","b6",
        "v1","v2","v3","v4","v5","v6","v7","v8","v9","v10","v11","v12","v0"
    ]
    G.add_nodes_from(nodes)
    for (u, v), w in edge_w.items():
        G.add_edge(u, v, weight=w)
    return G

# ---------- Helper: greedy route ----------
def greedy_route(G, picks):
    # all-pairs shortest paths between picks
    dist = {}
    for u in picks:
        for v in picks:
            if u == v:
                dist[(u, v)] = 0
            else:
                dist[(u, v)] = nx.shortest_path_length(G, u, v, weight="weight")

    def d(u, v):
        return dist[(u, v)]

    def route_fn(start, points):
        unvisited = set(points)
        unvisited.remove(start)
        route = [start]
        current = start
        total = 0

        while unvisited:
            nxt = min(unvisited, key=lambda x: d(current, x))
            total += d(current, nxt)
            route.append(nxt)
            unvisited.remove(nxt)
            current = nxt

        total += d(current, start)
        route.append(start)
        return route, total

    return route_fn("v0", picks)

# ---------- Layout for plotting (مثل كودك) ----------
def get_pos():
    pos = {}
    def set_col(x, col_nodes):
        m = len(col_nodes) - 1
        for i, n in enumerate(col_nodes):
            y = 4 * i / m if m > 0 else 0
            pos[n] = (x, y)

    set_col(0, ["b1","v1","v2","v3","a1"])
    set_col(1, ["b2","v4","v5","a2"])
    set_col(2, ["b3","v6","v7","v8","a3"])
    set_col(3, ["b4","v0","a4"])
    set_col(4, ["b5","v9","a5"])
    set_col(5, ["b6","v10","v11","v12","a6"])
    return pos

# ---------- RUN ----------
if run:
    # build graph
    G = build_graph(edge_weights)

    # picks: كل v_i قيمته != 0
    picks = [v for v in v_nodes if v_values[v] != 0]
    if "v0" not in picks:
        picks.insert(0, "v0")
    else:
        picks.remove("v0")
        picks.insert(0, "v0")

    if len(picks) == 1:
        st.error("كل القيم = 0، اختر على الأقل عقدة واحدة غير v0.")
    else:
        # greedy
        route, total_distance = greedy_route(G, picks)

        # expand full path
        full_path = []
        for u, v in zip(route, route[1:]):
            part = nx.shortest_path(G, u, v, weight="weight")
            if full_path:
                part = part[1:]
            full_path.extend(part)

        pos = get_pos()
        picks_set = set(picks)

        # ---------- Plot ----------
        fig, ax = plt.subplots(figsize=(9, 4.5))

        # all edges
        for u, v in G.edges():
            ax.plot(
                [pos[u][0], pos[v][0]],
                [pos[u][1], pos[v][1]],
                color="#DDDDDD", linewidth=1
            )

        # greedy path
        for u, v in zip(full_path, full_path[1:]):
            ax.plot(
                [pos[u][0], pos[v][0]],
                [pos[u][1], pos[v][1]],
                color="#0077CC", linewidth=4
            )

        # nodes
        non_picks = [n for n in G.nodes() if n not in picks_set]
        ax.scatter(
            [pos[n][0] for n in non_picks],
            [pos[n][1] for n in non_picks],
            s=150, edgecolors="#555555", facecolors="#FFFFFF"
        )

        ax.scatter(
            [pos[n][0] for n in picks_set if n != "v0"],
            [pos[n][1] for n in picks_set if n != "v0"],
            s=260, edgecolors="#000000", facecolors="#33AA55"
        )

        ax.scatter(
            [pos["v0"][0]],
            [pos["v0"][1]],
            s=320, edgecolors="#000000", facecolors="#FFD700"
        )

        for n, (x, y) in pos.items():
            ax.text(x, y, n, ha="center", va="center",
                    fontsize=9, fontweight="bold")

        ax.set_title(
            f"Greedy Picking Route (Total Distance = {total_distance:.2f})",
            fontsize=12, fontweight="bold"
        )
        ax.axis("off")
        plt.tight_layout()

        st.pyplot(fig)

        st.markdown(
            f"**Route:** {' → '.join(route)}  \n"
            f"**TOTAL DISTANCE = {total_distance:.2f}**"
        )
