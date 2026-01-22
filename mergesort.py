
import streamlit as st
import matplotlib.pyplot as plt
import networkx as nx
import time

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(
    page_title="Merge Sort Visualizer",
    page_icon="🌳",
    layout="wide"
)

st.title("🚗 Car Rental Price Merge Sort Visualizer")
st.write("Visualization of Merge Sort using Divide and Conquer Technique")

# =========================
# SESSION STATE
# =========================
if "prices" not in st.session_state:
    st.session_state.prices = []

# =========================
# CALLBACK: ADD PRICE
# =========================
def add_price():
    value = st.session_state.price_input
    if value.isdigit():
        st.session_state.prices.append(int(value))
        st.session_state.price_input = ""
    else:
        st.session_state.error = "Please enter a valid number"

# =========================
# INPUT SECTION
# =========================
st.subheader("➕ Add Car Rental Price")

st.text_input(
    "Enter rental price (RM)",
    placeholder="e.g. 120",
    key="price_input"
)

st.button("Add Price", on_click=add_price)

if "error" in st.session_state:
    st.error(st.session_state.error)
    del st.session_state.error

# =========================
# CURRENT DATA
# =========================
st.subheader("📋 Current Rental Prices (Before Sorting)")
if st.session_state.prices:
    st.write(st.session_state.prices)
else:
    st.write("No prices added yet")

# =========================
# MERGE SORT TREE (STATIC)
# =========================
tree = nx.DiGraph()

def merge_sort_tree(arr, parent=None):
    node_id = len(tree.nodes)
    tree.add_node(node_id, label=str(arr))
    if parent is not None:
        tree.add_edge(parent, node_id)

    if len(arr) > 1:
        mid = len(arr) // 2
        merge_sort_tree(arr[:mid], node_id)
        merge_sort_tree(arr[mid:], node_id)

def get_leaf_nodes(G):
    return [n for n in G.nodes if G.out_degree(n) == 0]

def hierarchy_pos(G, root=0, width=1.2, vert_gap=0.25, vert_loc=0):
    pos = {}

    def _hierarchy_pos(root, left, right, vert_loc):
        pos[root] = ((left + right) / 2, vert_loc)
        children = list(G.successors(root))
        if len(children) == 2:
            mid = (left + right) / 2
            _hierarchy_pos(children[0], left, mid, vert_loc - vert_gap)
            _hierarchy_pos(children[1], mid, right, vert_loc - vert_gap)

    _hierarchy_pos(root, 0, width, vert_loc)

    min_y = min(y for x, y in pos.values())
    for node in G.nodes:
        if node not in pos:
            pos[node] = (width / 2, min_y - vert_gap * 1.3)

    return pos

# =========================
# MERGE SORT STEPS (LOG STYLE)
# =========================
def merge_sort_steps(arr, steps):
    if len(arr) <= 1:
        return arr

    mid = len(arr) // 2
    left = merge_sort_steps(arr[:mid], steps)
    right = merge_sort_steps(arr[mid:], steps)

    merged = []
    i = j = 0

    while i < len(left) and j < len(right):
        if left[i] < right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    merged.extend(left[i:])
    merged.extend(right[j:])

    steps.append(f"🔀 Merge {left} + {right} → {merged}")
    return merged

# =========================
# GENERATE TREE & OUTPUT
# =========================
st.subheader("🌳 Merge Sort Divide & Conquer Tree")

if st.button("Generate Merge Sort Tree"):
    if len(st.session_state.prices) < 2:
        st.warning("Please add at least 2 prices")
    else:
        # ---------- TREE ----------
        tree.clear()
        merge_sort_tree(st.session_state.prices)

        sorted_result = sorted(st.session_state.prices)
        final_node = len(tree.nodes)
        tree.add_node(final_node, label=str(sorted_result))

        for leaf in get_leaf_nodes(tree):
            tree.add_edge(leaf, final_node)

        pos = hierarchy_pos(tree, root=0)
        labels = nx.get_node_attributes(tree, "label")

        fig, ax = plt.subplots(figsize=(16, 10))
        nx.draw_networkx_nodes(
            tree, pos,
            node_size=2400,
            node_color="#bfdbfe",
            edgecolors="#1f2937",
            linewidths=1.5
        )
        nx.draw_networkx_edges(
            tree, pos,
            edge_color="#374151",
            width=1.3,
            arrows=False
        )
        nx.draw_networkx_labels(
            tree, pos,
            labels,
            font_size=9,
            font_weight="bold"
        )

        plt.title("Merge Sort Divide and Conquer Tree (Static)", fontsize=16)
        plt.axis("off")
        st.pyplot(fig)

        # ---------- BEFORE / AFTER ----------
        st.subheader("🔢 Sorting Result")
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Before Sorting")
            st.write(st.session_state.prices)

        with col2:
            st.markdown("### After Sorting")
            st.write(sorted_result)

        # ---------- ANIMATION LOG ----------
        st.divider()
        st.subheader("🎞️ Merge Sort Process (Step-by-Step)")

        log_container = st.container()

        steps = []
        steps.append(f"📌 Original list: {st.session_state.prices}")
        merge_sort_steps(st.session_state.prices, steps)
        steps.append(f"✅ Final sorted list: {sorted_result}")

        for step in steps:
            with log_container:
                st.markdown(f"- {step}")
            time.sleep(0.8)

# =========================
# RESET
# =========================
if st.button("🔄 Reset All Data"):
    st.session_state.prices = []
    if "price_input" in st.session_state:
        st.session_state.price_input = ""
    st.success("All data has been cleared")
