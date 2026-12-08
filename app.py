"""Deadlock Simulator - Resource Allocation Graph (RAG) visualizer.
Run with:  streamlit run app.py
"""
import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import pandas as pd

st.set_page_config(page_title="Deadlock Simulator", layout="wide")

# ---------------------------------------------------------------
# 1. DATA  (kept in session_state so it survives button clicks)
#    procs : ["P1", "P2"]
#    res   : {"R1": 1}            resource -> number of instances
#    alloc : {("P1", "R1"): 1}    process HOLDS resource
#    req   : {("P2", "R1"): 1}    process WAITS for resource
# ---------------------------------------------------------------
s = st.session_state
if "procs" not in s:
    s.procs, s.res, s.alloc, s.req = [], {}, {}, {}


def held(r):          # how many instances of r are in use
    return sum(n for (p, x), n in s.alloc.items() if x == r)


def free(r):          # how many instances of r are free
    return s.res[r] - held(r)


def add(d, p, r):
    d[(p, r)] = d.get((p, r), 0) + 1


def remove_one(d, p, r):
    d[(p, r)] -= 1
    if d[(p, r)] == 0:
        del d[(p, r)]


def grant_waiting():  # give free resources to processes that are waiting
    for (p, r), n in list(s.req.items()):
        for _ in range(n):
            if free(r) > 0:
                remove_one(s.req, p, r)
                add(s.alloc, p, r)


# ---------------------------------------------------------------
# 2. ALGORITHMS
# ---------------------------------------------------------------
def available(res, alloc):
    return {r: res[r] - sum(n for (p, x), n in alloc.items() if x == r) for r in res}


def detect(procs, res, alloc, req):
    """Deadlock detection. Repeat: find a process whose requests can be
    satisfied, let it finish, take back its resources. Processes that can
    never finish are deadlocked."""
    work = available(res, alloc)
    done = {p: not any(k[0] == p for k in alloc) for p in procs}  # holds nothing = safe
    steps = ["Available at start: " + str(work)]
    progress = True
    while progress:
        progress = False
        for p in procs:
            if not done[p] and all(req.get((p, r), 0) <= work[r] for r in res):
                done[p], progress = True, True
                for r in res:
                    work[r] += alloc.get((p, r), 0)
                steps.append(f"{p} can get what it needs, finishes and releases. Available: {work}")
    dead = [p for p in procs if not done[p]]
    return dead, steps


def safety(procs, res, alloc, maxc):
    """Banker's safety check. need = max - allocated.
    Find an order in which every process can finish."""
    work = available(res, alloc)
    done, order, steps = {p: False for p in procs}, [], []
    progress = True
    while progress:
        progress = False
        for p in procs:
            need = {r: max(0, maxc[(p, r)] - alloc.get((p, r), 0)) for r in res}
            if not done[p] and all(need[r] <= work[r] for r in res):
                done[p], progress = True, True
                order.append(p)
                for r in res:
                    work[r] += alloc.get((p, r), 0)
                steps.append(f"{p}: need {need} fits in work, finishes. Work is now {work}")
    return len(order) == len(procs), order, steps


def recovery_options(dead):
    """Try terminating each deadlocked process and see if deadlock disappears."""
    options = []
    for p in dead:
        procs2 = [x for x in s.procs if x != p]
        a = {k: v for k, v in s.alloc.items() if k[0] != p}
        q = {k: v for k, v in s.req.items() if k[0] != p}
        still, _ = detect(procs2, s.res, a, q)
        options.append((p, not still))
    return options


# ---------------------------------------------------------------
# 3. SCENARIOS (also used as test cases for the report)
# ---------------------------------------------------------------
SCENARIOS = {
    "Classic deadlock": (["P1", "P2"], {"R1": 1, "R2": 1},
                         [("P1", "R1"), ("P2", "R2")], [("P1", "R2"), ("P2", "R1")]),
    "Circular wait (3 processes)": (["P1", "P2", "P3"], {"R1": 1, "R2": 1, "R3": 1},
                                    [("P1", "R1"), ("P2", "R2"), ("P3", "R3")],
                                    [("P1", "R3"), ("P2", "R1"), ("P3", "R2")]),
    "Cycle but no deadlock": (["P1", "P2", "P3"], {"R1": 2, "R2": 1},
                              [("P2", "R1"), ("P3", "R1"), ("P1", "R2")],
                              [("P1", "R1"), ("P2", "R2")]),
    "Safe state": (["P1", "P2", "P3"], {"R1": 1, "R2": 2},
                   [("P1", "R1"), ("P3", "R2")], [("P2", "R1"), ("P1", "R2")]),
}


def load(name):
    procs, res, alloc, req = SCENARIOS[name]
    s.procs, s.res, s.alloc, s.req = list(procs), dict(res), {}, {}
    for p, r in alloc:
        add(s.alloc, p, r)
    for p, r in req:
        add(s.req, p, r)


def terminate(p):
    s.procs.remove(p)
    s.alloc = {k: v for k, v in s.alloc.items() if k[0] != p}
    s.req = {k: v for k, v in s.req.items() if k[0] != p}
    grant_waiting()


# ---------------------------------------------------------------
# 4. SIDEBAR (user actions)
# ---------------------------------------------------------------
st.sidebar.header("Build the graph")
if st.sidebar.button("Add process"):
    s.procs.append(f"P{len(s.procs) + 1}")
n_inst = st.sidebar.number_input("Instances for new resource", 1, 5, 1)
if st.sidebar.button("Add resource"):
    s.res[f"R{len(s.res) + 1}"] = int(n_inst)

if s.procs and s.res:
    st.sidebar.subheader("Request or allocate")
    p = st.sidebar.selectbox("Process", s.procs)
    r = st.sidebar.selectbox("Resource", list(s.res))
    c1, c2 = st.sidebar.columns(2)
    if c1.button("Request"):
        add(s.req, p, r)
        grant_waiting()          # if it is free, it is granted at once
    if c2.button("Allocate"):
        if free(r) > 0:
            add(s.alloc, p, r)
        else:
            st.sidebar.error(f"{r} has no free instance.")

if s.alloc:
    st.sidebar.subheader("Release")
    held_list = [f"{p} releases {r}" for (p, r) in s.alloc]
    choice = st.sidebar.selectbox("Pick one", held_list)
    if st.sidebar.button("Release"):
        p, r = choice.split(" releases ")
        remove_one(s.alloc, p, r)
        grant_waiting()
        st.rerun()

st.sidebar.header("Scenarios")
pick = st.sidebar.selectbox("Load a scenario", list(SCENARIOS))
if st.sidebar.button("Load scenario"):
    load(pick)
    st.rerun()
if st.sidebar.button("Clear all"):
    s.procs, s.res, s.alloc, s.req = [], {}, {}, {}
    st.rerun()

# ---------------------------------------------------------------
# 5. RUN THE ALGORITHMS
# ---------------------------------------------------------------
dead, det_steps = detect(s.procs, s.res, s.alloc, s.req)

G = nx.DiGraph()
G.add_nodes_from(s.procs)
G.add_nodes_from(s.res)
for (p, r), n in s.req.items():
    G.add_edge(p, r)             # request edge: process -> resource
for (p, r), n in s.alloc.items():
    G.add_edge(r, p)             # allocation edge: resource -> process
try:
    cycle = [a for a, b in nx.find_cycle(G)]
except nx.NetworkXNoCycle:
    cycle = []

# ---------------------------------------------------------------
# 6. SCREEN
# ---------------------------------------------------------------
st.title("Deadlock Simulator")
st.caption("Circles = processes, squares = resources (number = instances). "
           "Grey dashed = request, blue = allocated, red = deadlock.")

left, right = st.columns([3, 2])

with left:
    if not s.procs:
        st.info("Add a process and a resource in the sidebar, or load a scenario.")
    else:
        fig, ax = plt.subplots(figsize=(7, 5))
        pos = nx.spring_layout(G, seed=3)
        nx.draw_networkx_nodes(G, pos, nodelist=s.procs, node_shape="o", node_size=1300,
                               node_color=["#c62839" if p in dead else "#0f8b8d" for p in s.procs], ax=ax)
        nx.draw_networkx_nodes(G, pos, nodelist=list(s.res), node_shape="s", node_size=1300,
                               node_color="#d98e04", ax=ax)
        nx.draw_networkx_labels(G, pos, {r: f"{r}\n({held(r)}/{s.res[r]})" for r in s.res} |
                                {p: p for p in s.procs}, font_color="white", font_size=9, ax=ax)
        for (p, r), n in s.req.items():
            bad = p in dead
            nx.draw_networkx_edges(G, pos, [(p, r)], style="dashed", width=2, arrowsize=18,
                                   edge_color="#c62839" if bad else "#777", node_size=1300, ax=ax)
        for (p, r), n in s.alloc.items():
            bad = p in dead
            nx.draw_networkx_edges(G, pos, [(r, p)], width=2, arrowsize=18,
                                   edge_color="#c62839" if bad else "#2f4bd8", node_size=1300, ax=ax)
        ax.axis("off")
        st.pyplot(fig)
        st.caption("Resource label (used/total) shows how many instances are allocated.")

with right:
    st.subheader("Deadlock detection")
    if not s.procs:
        st.write("Nothing to check yet.")
    elif dead:
        st.error("DEADLOCK: " + ", ".join(dead))
    else:
        st.success("No deadlock")
    if cycle:
        st.write("Cycle in graph: " + " → ".join(cycle + [cycle[0]]))
        if not dead:
            st.write("A cycle exists but some resource has spare instances, so it is not a deadlock.")
    with st.expander("Algorithm steps"):
        for line in det_steps:
            st.write("- " + line)

    st.subheader("Recovery")
    if dead:
        for p, fixes in recovery_options(dead):
            st.button(f"Terminate {p} " + ("(fixes deadlock)" if fixes else "(not enough alone)"),
                      key=f"kill{p}", on_click=terminate, args=(p,))
    else:
        st.write("No recovery needed.")

    st.subheader("Safety check")
    if s.procs and s.res:
        st.caption("Max claim table. Default = allocated + requested. You can edit it.")
        default = {r: [s.alloc.get((p, r), 0) + s.req.get((p, r), 0) for p in s.procs] for r in s.res}
        table = pd.DataFrame(default, index=s.procs)
        key = "max" + str(sorted(s.alloc.items())) + str(sorted(s.req.items())) + str(s.procs)
        table = st.data_editor(table, key=key)
        maxc = {(p, r): int(table.loc[p, r]) for p in s.procs for r in s.res}
        safe, order, steps = safety(s.procs, s.res, s.alloc, maxc)
        if safe:
            st.success("SAFE. Order: " + " → ".join(order))
        else:
            st.error("UNSAFE. Only these can finish: " + (" → ".join(order) or "none"))
        with st.expander("Safety steps"):
            for line in steps:
                st.write("- " + line)