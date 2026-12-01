"""
CritiPath Resilience & Infrastructure Analytics (Python)
------------------------------------------------------
Pure-stdlib analytical engine for:
  1. Multi-Incident Impact Analysis (simultaneous node + edge failures)
  2. Infrastructure Resilience & Stress Testing (N-1, N-2, degradation curves)
  3. Proactive Prevention & Redundant-Link Recommendations

Respects the CritiPath 20-node ceiling (MAX_NODES = 20), contiguous node IDs
(0..N-1), directed/undirected edge semantics, and permanently blocked edges.
"""

from collections import deque
import heapq
import itertools
import math
import random

MAX_NODES = 20
INF_COST = 9999.0


def _is_strict_int(val):
    return isinstance(val, int) and not isinstance(val, bool)


def _is_strict_number(val):
    return (
        isinstance(val, (int, float))
        and not isinstance(val, bool)
        and not math.isnan(val)
        and not math.isinf(val)
    )


def validate_graph_payload(graph):
    """
    Validates incoming graph dict { nodes, edges } against CritiPath rules.
    Returns (ok, error_message).
    """
    if not isinstance(graph, dict):
        return False, "Graph payload must be an object."

    nodes = graph.get("nodes")
    if not isinstance(nodes, list):
        return False, "Graph 'nodes' must be an array."
    if "edges" in graph and not isinstance(graph.get("edges"), list):
        return False, "Graph 'edges' must be an array."
    edges = graph.get("edges", [])

    if not nodes:
        return False, "Graph is empty. Please add nodes."
    if len(nodes) > MAX_NODES:
        return False, f"Graph has {len(nodes)} nodes; engine limit is {MAX_NODES} nodes."

    node_ids = []
    for idx, n in enumerate(nodes):
        if not isinstance(n, dict):
            return False, f"Node entry at index {idx} must be an object."
        nid = n.get("id")
        if not _is_strict_int(nid):
            return False, f"Node ID at index {idx} must be an integer."
        node_ids.append(nid)

    if node_ids != list(range(len(nodes))):
        return False, f"Node IDs must be contiguous from 0 to {len(nodes) - 1} with no gaps or duplicates."

    n_count = len(nodes)
    for idx, e in enumerate(edges):
        if not isinstance(e, dict):
            return False, f"Edge entry at index {idx} must be an object."
        u = e.get("from")
        v = e.get("to")
        if not _is_strict_int(u) or not _is_strict_int(v):
            return False, f"Edge at index {idx} must have integer endpoints 'from' and 'to'."
        if u < 0 or u >= n_count or v < 0 or v >= n_count:
            return False, f"Edge endpoints ({u}, {v}) out of node range 0..{n_count - 1}."
        if u == v:
            return False, f"Self-loops are not allowed (node {u})."

        cost = e.get("cost")
        if not _is_strict_number(cost) or float(cost) <= 0.0 or float(cost) >= INF_COST:
            return False, f"Edge ({u}, {v}) cost must be a positive number below {int(INF_COST)}."

    return True, ""


def validate_multi_incident_inputs(
    graph,
    failed_nodes=None,
    failed_edges=None,
    route_from=None,
    route_to=None,
    reference_node=None,
):
    """
    Validates Multi-Incident Analysis inputs against the validated graph.
    Returns (ok, error_message).
    """
    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])
    n = len(nodes)

    if failed_nodes is not None:
        if not isinstance(failed_nodes, list):
            return False, "'failedNodes' must be an array of node IDs."
        seen_nodes = set()
        for item in failed_nodes:
            if not _is_strict_int(item):
                return False, f"Invalid failed node ID {item!r}: must be an integer."
            if item < 0 or item >= n:
                return False, f"Failed node ID {item} is out of range 0..{n - 1}."
            if item in seen_nodes:
                return False, f"Duplicate failed node ID {item}."
            seen_nodes.add(item)

    if failed_edges is not None:
        if not isinstance(failed_edges, list):
            return False, "'failedEdges' must be an array of [from, to] pairs."

        active_undirected = set()
        active_directed = set()
        for e in edges:
            if e.get("blocked", False):
                continue
            eu, ev = int(e["from"]), int(e["to"])
            if bool(e.get("directed", 0)):
                active_directed.add((eu, ev))
            else:
                active_undirected.add(_edge_key(eu, ev))

        seen_edges = set()
        for idx, pair in enumerate(failed_edges):
            if not isinstance(pair, (list, tuple)) or len(pair) != 2:
                return False, f"Failed edge at index {idx} must be a 2-element [from, to] pair."
            u, v = pair[0], pair[1]
            if not _is_strict_int(u) or not _is_strict_int(v):
                return False, f"Failed edge endpoints {pair!r} must be integers."
            if u < 0 or u >= n or v < 0 or v >= n:
                return False, f"Failed edge ({u}, {v}) endpoints out of range 0..{n - 1}."
            if u == v:
                return False, f"Failed edge ({u}, {v}) cannot be a self-loop."

            ek = _edge_key(u, v)
            if (u, v) in active_directed:
                canon = ("D", u, v)
            elif ek in active_undirected:
                canon = ("U", ek[0], ek[1])
            else:
                return False, f"Failed edge ({u}, {v}) does not exist as an active edge in the graph."

            if canon in seen_edges:
                return False, f"Duplicate failed edge reference ({u}, {v})."
            seen_edges.add(canon)

    if (route_from is None) != (route_to is None):
        return False, "Both 'routeFrom' and 'routeTo' must be provided when checking a route."
    if route_from is not None and route_to is not None:
        if not _is_strict_int(route_from) or not _is_strict_int(route_to):
            return False, "'routeFrom' and 'routeTo' must be integer node IDs."
        if route_from < 0 or route_from >= n or route_to < 0 or route_to >= n:
            return False, f"Route endpoints ({route_from}, {route_to}) out of range 0..{n - 1}."
        if route_from == route_to:
            return False, "'routeFrom' and 'routeTo' must be different nodes."

    if reference_node is not None:
        if not _is_strict_int(reference_node):
            return False, "'referenceNode' must be an integer node ID."
        if reference_node < 0 or reference_node >= n:
            return False, f"Reference node {reference_node} is out of range 0..{n - 1}."

    return True, ""


def validate_top_k(top_k):
    """Validates topK parameter for redundant-link recommendations."""
    if not _is_strict_int(top_k) or top_k < 1 or top_k > 20:
        return False, "'topK' must be an integer between 1 and 20."
    return True, ""


def _edge_key(u, v):
    return (min(u, v), max(u, v))


def _build_adj(n, edges, failed_nodes=None, failed_edges=None, ignore_blocked=True, undirected_override=False):
    """
    Builds adjacency lists:
      adj[u] = list of (v, cost)
    failed_nodes: set of node IDs removed from the network.
    failed_edges: set of normalized (min, max) or directed (u, v) pairs removed.
    """
    failed_nodes = failed_nodes or set()
    failed_edges = failed_edges or set()
    adj = [[] for _ in range(n)]

    for e in edges:
        if ignore_blocked and e.get("blocked", False):
            continue
        u = int(e["from"])
        v = int(e["to"])
        if u in failed_nodes or v in failed_nodes:
            continue

        directed = bool(e.get("directed", 0)) and not undirected_override
        if directed:
            if (u, v) in failed_edges or _edge_key(u, v) in failed_edges:
                continue
        else:
            if _edge_key(u, v) in failed_edges or (u, v) in failed_edges or (v, u) in failed_edges:
                continue

        cost = float(e.get("cost", 1.0))
        adj[u].append((v, cost))
        if not directed:
            adj[v].append((u, cost))

    return adj


def _dijkstra(n, adj, source, dest=None):
    """
    Runs Dijkstra from source.
    If dest is provided, returns (dist_to_dest, path_list) or (None, []).
    If dest is None, returns dist list of length n (float('inf') if unreachable).
    """
    dist = [float("inf")] * n
    parent = [-1] * n
    dist[source] = 0.0
    pq = [(0.0, source)]

    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        if dest is not None and u == dest:
            break
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                parent[v] = u
                heapq.heappush(pq, (nd, v))

    if dest is None:
        return dist

    if math.isinf(dist[dest]):
        return None, []

    path = []
    cur = dest
    while cur != -1:
        path.append(cur)
        cur = parent[cur]
    path.reverse()
    return round(dist[dest], 3), path


def _bfs_reachable(n, adj, start, failed_nodes=None):
    """Returns set of nodes reachable from start via directed/undirected adj."""
    failed_nodes = failed_nodes or set()
    if start in failed_nodes or start < 0 or start >= n:
        return set()
    visited = {start}
    q = deque([start])
    while q:
        u = q.popleft()
        for v, _ in adj[u]:
            if v not in visited and v not in failed_nodes:
                visited.add(v)
                q.append(v)
    return visited


def _undirected_components(n, edges, failed_nodes=None, failed_edges=None):
    """Returns list of connected components (each a sorted list of node IDs) among active nodes."""
    failed_nodes = failed_nodes or set()
    adj = _build_adj(n, edges, failed_nodes=failed_nodes, failed_edges=failed_edges, undirected_override=True)
    visited = set()
    comps = []
    for i in range(n):
        if i in failed_nodes or i in visited:
            continue
        comp = []
        q = deque([i])
        visited.add(i)
        while q:
            u = q.popleft()
            comp.append(u)
            for v, _ in adj[u]:
                if v not in visited:
                    visited.add(v)
                    q.append(v)
        comps.append(sorted(comp))
    return comps


def _tarjan_critical(n, edges, failed_nodes=None, failed_edges=None):
    """
    Tarjan's algorithm on the undirected projection (matching C++ ANALYSIS.H semantics).
    Returns (articulation_points_list, bridges_list_of_tuples).
    """
    failed_nodes = failed_nodes or set()
    adj = _build_adj(n, edges, failed_nodes=failed_nodes, failed_edges=failed_edges, undirected_override=True)

    # Deduplicate neighbor lists for Tarjan so parallel undirected views don't skew low-link
    simple_adj = [sorted({v for v, _ in adj[u]}) for u in range(n)]

    disc = [0] * n
    low = [0] * n
    visited = [False] * n
    is_cut = [False] * n
    bridges = []
    timer = [0]

    def dfs(u, parent):
        visited[u] = True
        timer[0] += 1
        disc[u] = low[u] = timer[0]
        children = 0

        for v in simple_adj[u]:
            if v == parent:
                continue
            if not visited[v]:
                children += 1
                dfs(v, u)
                if low[v] < low[u]:
                    low[u] = low[v]
                if parent != -1 and low[v] >= disc[u]:
                    is_cut[u] = True
                if low[v] > disc[u]:
                    bridges.append((min(u, v), max(u, v)))
            else:
                if disc[v] < low[u]:
                    low[u] = disc[v]

        if parent == -1 and children >= 2:
            is_cut[u] = True

    for i in range(n):
        if i not in failed_nodes and not visited[i]:
            dfs(i, -1)

    art_points = [i for i in range(n) if is_cut[i]]
    bridges = sorted(set(bridges))
    return art_points, bridges


def _resolve_entrances(nodes):
    """
    Returns (entrance_ids, fallback_used).
    Uses nodes explicitly marked with isEntrance=True; if none are marked
    (e.g. legacy custom graphs), falls back to Node 0 when present.
    """
    explicit = [i for i, nd in enumerate(nodes) if nd.get("isEntrance", False)]
    if explicit:
        return explicit, False
    if len(nodes) > 0:
        return [0], True
    return [], False


def _compute_target_accessibility(nodes, edges, adj=None, failed_nodes=None, failed_edges=None, comps=None):
    """
    Evaluates destination accessibility from designated entrance nodes.
    Respects edge directionality when computing reachability from surviving
    entrances, and keeps the denominator fixed to the original critical
    destination set (so failed or unreachable destinations lower coverage).
    """
    n = len(nodes)
    failed_nodes = failed_nodes or set()
    original_targets = [i for i in range(n) if nodes[i].get("isTarget", False)]
    entrances, fallback_used = _resolve_entrances(nodes)
    active_entrances = [e for e in entrances if e not in failed_nodes]

    if not original_targets:
        return {
            "hasTargets": False,
            "originalTargets": [],
            "accessibleTargets": [],
            "unreachableTargets": [],
            "failedTargets": [],
            "targetCoverageRatio": 0.0,
            "entrances": entrances,
            "activeEntrances": active_entrances,
            "entranceFallbackUsed": fallback_used,
        }

    if comps is not None:
        active_ent_set = set(active_entrances)
        reachable_from_entrances = set()
        for comp in comps:
            if any(u in active_ent_set for u in comp):
                reachable_from_entrances.update(comp)
    else:
        if adj is None:
            adj = _build_adj(n, edges, failed_nodes=failed_nodes, failed_edges=failed_edges)
        reachable_from_entrances = set()
        for ent in active_entrances:
            reachable_from_entrances |= _bfs_reachable(n, adj, ent, failed_nodes=failed_nodes)

    accessible = [t for t in original_targets if t not in failed_nodes and t in reachable_from_entrances]
    failed_targets = [t for t in original_targets if t in failed_nodes]
    unreachable = [t for t in original_targets if t in failed_nodes or t not in reachable_from_entrances]

    ratio = round(len(accessible) / len(original_targets), 4)
    return {
        "hasTargets": True,
        "originalTargets": original_targets,
        "accessibleTargets": accessible,
        "unreachableTargets": unreachable,
        "failedTargets": failed_targets,
        "targetCoverageRatio": ratio,
        "entrances": entrances,
        "activeEntrances": active_entrances,
        "entranceFallbackUsed": fallback_used,
    }


def _network_metrics(nodes, edges, failed_nodes=None, failed_edges=None, need_costs=True):
    """
    Computes core connectivity, global efficiency, and entrance-to-destination
    target accessibility for a graph state (optionally with failed nodes/edges).
    """
    n = len(nodes)
    failed_nodes = failed_nodes or set()
    failed_edges = failed_edges or set()

    active_nodes = [i for i in range(n) if i not in failed_nodes]
    k = len(active_nodes)
    if k <= 1:
        comps = _undirected_components(n, edges, failed_nodes, failed_edges)
        t_acc = _compute_target_accessibility(
            nodes, edges, failed_nodes=failed_nodes, failed_edges=failed_edges, comps=comps
        )
        return {
            "activeNodeCount": k,
            "connectedPairs": 0,
            "totalPairs": 0,
            "connectivityRatio": 1.0 if k == 1 else 0.0,
            "efficiency": 0.0,
            "avgCost": None,
            "targetReachableCount": len(t_acc["accessibleTargets"]),
            "targetTotalCount": len(t_acc["originalTargets"]),
            "targetCoverageRatio": t_acc["targetCoverageRatio"],
            "targetAccessibility": t_acc,
            "components": comps,
        }

    total_pairs = k * (k - 1)
    has_directed = any((not e.get("blocked", False)) and bool(e.get("directed", 0)) for e in edges)

    if not need_costs and not has_directed:
        comps = _undirected_components(n, edges, failed_nodes, failed_edges)
        connected_pairs = sum(len(c) * (len(c) - 1) for c in comps)
        t_acc = _compute_target_accessibility(
            nodes, edges, failed_nodes=failed_nodes, failed_edges=failed_edges, comps=comps
        )
        return {
            "activeNodeCount": k,
            "connectedPairs": connected_pairs,
            "totalPairs": total_pairs,
            "connectivityRatio": round(connected_pairs / total_pairs, 4) if total_pairs else 0.0,
            "efficiency": 0.0,
            "avgCost": None,
            "targetReachableCount": len(t_acc["accessibleTargets"]),
            "targetTotalCount": len(t_acc["originalTargets"]),
            "targetCoverageRatio": t_acc["targetCoverageRatio"],
            "targetAccessibility": t_acc,
            "components": comps,
        }

    adj = _build_adj(n, edges, failed_nodes=failed_nodes, failed_edges=failed_edges)
    t_acc = _compute_target_accessibility(
        nodes, edges, adj=adj, failed_nodes=failed_nodes, failed_edges=failed_edges
    )
    connected_pairs = 0
    inv_dist_sum = 0.0
    dist_sum = 0.0

    if not need_costs:
        for u in active_nodes:
            reach = _bfs_reachable(n, adj, u, failed_nodes=failed_nodes)
            connected_pairs += max(0, len(reach) - 1)
        return {
            "activeNodeCount": k,
            "connectedPairs": connected_pairs,
            "totalPairs": total_pairs,
            "connectivityRatio": round(connected_pairs / total_pairs, 4) if total_pairs else 0.0,
            "efficiency": 0.0,
            "avgCost": None,
            "targetReachableCount": len(t_acc["accessibleTargets"]),
            "targetTotalCount": len(t_acc["originalTargets"]),
            "targetCoverageRatio": t_acc["targetCoverageRatio"],
            "targetAccessibility": t_acc,
            "components": _undirected_components(n, edges, failed_nodes, failed_edges),
        }

    for u in active_nodes:
        dists = _dijkstra(n, adj, u)
        for v in active_nodes:
            if u == v:
                continue
            d = dists[v]
            if not math.isinf(d):
                connected_pairs += 1
                dist_sum += d
                inv_dist_sum += 1.0 / max(d, 1.0)

    # Normalize efficiency against average edge weight so scores are scale-invariant
    active_costs = [
        float(e.get("cost", 1.0))
        for e in edges
        if not e.get("blocked", False)
    ]
    mean_edge = (sum(active_costs) / len(active_costs)) if active_costs else 1.0
    normalized_eff = min(1.0, (inv_dist_sum / total_pairs) * mean_edge) if total_pairs > 0 else 0.0

    return {
        "activeNodeCount": k,
        "connectedPairs": connected_pairs,
        "totalPairs": total_pairs,
        "connectivityRatio": round(connected_pairs / total_pairs, 4) if total_pairs else 0.0,
        "efficiency": round(normalized_eff, 4),
        "avgCost": round(dist_sum / connected_pairs, 2) if connected_pairs else None,
        "targetReachableCount": len(t_acc["accessibleTargets"]),
        "targetTotalCount": len(t_acc["originalTargets"]),
        "targetCoverageRatio": t_acc["targetCoverageRatio"],
        "targetAccessibility": t_acc,
        "components": _undirected_components(n, edges, failed_nodes, failed_edges),
    }


# =====================================================================
# 1. MULTI-INCIDENT IMPACT ANALYSIS
# =====================================================================

def analyze_multi_incident(graph, failed_nodes=None, failed_edges=None, route_from=None, route_to=None, reference_node=None):
    """
    Evaluates simultaneous failure of multiple nodes and/or edges.
    Returns comprehensive before/after impact metrics, component fragmentation,
    target loss, isolation impact relative to reference_node, and route rerouting.
    """
    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])
    n = len(nodes)

    f_nodes = {int(x) for x in (failed_nodes or []) if 0 <= int(x) < n}
    f_edges_raw = failed_edges or []
    directed_pairs = {
        (int(e["from"]), int(e["to"]))
        for e in edges
        if not e.get("blocked", False) and bool(e.get("directed", 0))
    }
    f_edges = set()
    f_edges_formatted = []
    for pair in f_edges_raw:
        if isinstance(pair, (list, tuple)) and len(pair) == 2:
            u, v = int(pair[0]), int(pair[1])
            if 0 <= u < n and 0 <= v < n and u != v:
                if (u, v) in directed_pairs:
                    f_edges.add((u, v))
                else:
                    f_edges.add(_edge_key(u, v))
                f_edges_formatted.append([u, v])

    baseline = _network_metrics(nodes, edges)
    post = _network_metrics(nodes, edges, failed_nodes=f_nodes, failed_edges=f_edges)

    base_adj = _build_adj(n, edges)
    post_adj = _build_adj(n, edges, failed_nodes=f_nodes, failed_edges=f_edges)

    # Connectivity loss across surviving node pairs
    surviving_nodes = [i for i in range(n) if i not in f_nodes]
    surviving_pairs_before = 0
    for u in surviving_nodes:
        dists = _dijkstra(n, base_adj, u)
        for v in surviving_nodes:
            if u != v and not math.isinf(dists[v]):
                surviving_pairs_before += 1

    surviving_pairs_after = post["connectedPairs"]
    pair_loss = max(0, surviving_pairs_before - surviving_pairs_after)
    pair_loss_pct = round((pair_loss / surviving_pairs_before) * 100.0, 1) if surviving_pairs_before > 0 else 0.0

    # Entrance-to-destination target accessibility (denominator = original targets)
    base_t = baseline["targetAccessibility"]
    post_t = post["targetAccessibility"]
    original_targets = base_t["originalTargets"]
    targets_failed = post_t["failedTargets"]
    unreachable_targets = post_t["unreachableTargets"]
    accessible_targets = post_t["accessibleTargets"]
    newly_unreachable_targets = sorted(set(unreachable_targets) - set(base_t["unreachableTargets"]))
    surviving_unreachable_targets = [t for t in unreachable_targets if t not in f_nodes]

    # Isolation relative to reference_node (multi-incident generalization of C++ ISOLATE)
    isolation = None
    affected_nodes = []
    if reference_node is not None and 0 <= int(reference_node) < n:
        ref = int(reference_node)
        if ref in f_nodes:
            isolation = {
                "referenceNode": ref,
                "referenceFailed": True,
                "lostCount": max(0, len(surviving_nodes)),
                "lostNodes": surviving_nodes
            }
            affected_nodes = sorted(set(surviving_nodes) | set(surviving_unreachable_targets))
        else:
            reach_before = _bfs_reachable(n, base_adj, ref)
            reach_after = _bfs_reachable(n, post_adj, ref, failed_nodes=f_nodes)
            lost = sorted([u for u in reach_before if u not in f_nodes and u not in reach_after])
            isolation = {
                "referenceNode": ref,
                "referenceFailed": False,
                "beforeReachable": len(reach_before) - 1,
                "afterReachable": len(reach_after) - 1,
                "lostCount": len(lost),
                "lostNodes": lost
            }
            affected_nodes = sorted(set(lost) | set(surviving_unreachable_targets))
    else:
        # Highlight surviving nodes outside largest component or unreachable targets
        outside_largest = set()
        if post["components"]:
            largest_comp = max(post["components"], key=len)
            largest_set = set(largest_comp)
            outside_largest = {u for u in surviving_nodes if u not in largest_set}
        affected_nodes = sorted(outside_largest | set(surviving_unreachable_targets))

    # Optional point-to-point route impact
    route_impact = None
    if route_from is not None and route_to is not None and int(route_from) != int(route_to):
        rf, rt = int(route_from), int(route_to)
        if 0 <= rf < n and 0 <= rt < n:
            b_cost, b_path = _dijkstra(n, base_adj, rf, rt)
            if rf in f_nodes or rt in f_nodes:
                a_cost, a_path = None, []
                endpoint_failed = True
            else:
                a_cost, a_path = _dijkstra(n, post_adj, rf, rt)
                endpoint_failed = False

            delta_cost = None
            delta_pct = None
            if b_cost is not None and a_cost is not None:
                delta_cost = round(a_cost - b_cost, 2)
                delta_pct = round((delta_cost / b_cost) * 100.0, 1) if b_cost > 0 else 0.0

            route_impact = {
                "from": rf,
                "to": rt,
                "endpointFailed": endpoint_failed,
                "beforePath": b_path,
                "beforeCost": b_cost,
                "afterPath": a_path,
                "afterCost": a_cost,
                "costDelta": delta_cost,
                "costDeltaPct": delta_pct,
                "status": "ENDPOINT_FAILED" if endpoint_failed else ("DISCONNECTED" if not a_path else ("DETOUR" if a_path != b_path else "UNAFFECTED"))
            }

    # Severity rating
    comp_increase = max(0, len(post["components"]) - len(baseline["components"]))
    target_loss_majority = bool(original_targets) and (len(newly_unreachable_targets) * 2 >= len(original_targets))
    if len(f_nodes) == 0 and len(f_edges) == 0:
        severity = "NONE"
    elif pair_loss_pct >= 50 or target_loss_majority or (route_impact and route_impact["status"] in ("DISCONNECTED", "ENDPOINT_FAILED")):
        severity = "CRITICAL"
    elif pair_loss_pct >= 20 or comp_increase >= 1 or len(newly_unreachable_targets) > 0:
        severity = "HIGH"
    elif pair_loss_pct > 0 or (route_impact and route_impact["status"] == "DETOUR"):
        severity = "MODERATE"
    else:
        severity = "LOW"

    return {
        "failedNodes": sorted(f_nodes),
        "failedEdges": f_edges_formatted,
        "severity": severity,
        "entrances": base_t["entrances"],
        "entranceFallbackUsed": base_t["entranceFallbackUsed"],
        "originalTargets": original_targets,
        "baseline": {
            "components": len(baseline["components"]),
            "connectivityPct": round(baseline["connectivityRatio"] * 100.0, 1),
            "targetCoveragePct": round(baseline["targetCoverageRatio"] * 100.0, 1),
            "accessibleTargets": base_t["accessibleTargets"],
            "unreachableTargets": base_t["unreachableTargets"],
            "avgCost": baseline["avgCost"]
        },
        "postIncident": {
            "survivingNodes": len(surviving_nodes),
            "components": len(post["components"]),
            "componentGroups": post["components"],
            "connectivityPct": round(post["connectivityRatio"] * 100.0, 1),
            "targetCoveragePct": round(post["targetCoverageRatio"] * 100.0, 1),
            "accessibleTargets": accessible_targets,
            "unreachableTargets": unreachable_targets,
            "activeEntrances": post_t["activeEntrances"],
            "avgCost": post["avgCost"]
        },
        "impact": {
            "pairLossCount": pair_loss,
            "pairLossPct": pair_loss_pct,
            "componentIncrease": comp_increase,
            "targetsFailed": targets_failed,
            "unreachableTargets": unreachable_targets,
            "newlyUnreachableTargets": newly_unreachable_targets,
            "accessibleTargets": accessible_targets,
            "nodesLosingTarget": newly_unreachable_targets,
            "affectedNodes": affected_nodes
        },
        "isolation": isolation,
        "routeImpact": route_impact
    }


# =====================================================================
# 2. INFRASTRUCTURE RESILIENCE & STRESS TESTING
# =====================================================================

def compute_resilience_score(graph):
    """
    Computes the CritiPath Resilience Index (CRI), a project-specific weighted
    analytical index bounded in [0.0, 100.0], not an industry-standard metric.

    Formula (each component normalized to [0.0, 1.0], scaled by 100):
      CRI = 100 * (
          0.25 * base_health
        + 0.15 * avg_n1_node_survival
        + 0.15 * worst_n1_node_survival
        + 0.15 * avg_n1_edge_survival
        + 0.15 * worst_n1_edge_survival
        + 0.15 * structural_redundancy
      )
    Where:
      - base_health: 0.65 * connectivityRatio + 0.35 * entrance-to-target accessibility
        (or connectivityRatio alone if the graph has no marked targets).
      - avg_n1_node / avg_n1_edge: mean surviving pair connectivity across all
        single-node / single-edge removals (measures typical N-1 resilience).
      - worst_n1_node / worst_n1_edge: minimum surviving pair connectivity under
        the single worst node / edge removal (penalizes single-point bottlenecks).
      - structural_redundancy: 0.5 * (1 - bridges/active_edges) + 0.5 * (1 - cut_nodes/N).
    """
    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])
    n = len(nodes)
    active_edges = [e for e in edges if not e.get("blocked", False)]

    base = _network_metrics(nodes, edges)
    art_points, bridges = _tarjan_critical(n, edges)

    # N-1 single-node failure sweep
    node_survivals = []
    node_target_survivals = []
    worst_node = None
    min_node_ratio = float("inf")
    for u in range(n):
        m = _network_metrics(nodes, edges, failed_nodes={u}, need_costs=False)
        node_survivals.append(m["connectivityRatio"])
        node_target_survivals.append(m["targetCoverageRatio"])
        if m["connectivityRatio"] < min_node_ratio:
            min_node_ratio = m["connectivityRatio"]
            worst_node = {
                "node": u,
                "connectivityPct": round(m["connectivityRatio"] * 100.0, 1),
                "components": len(m["components"]),
                "targetCoveragePct": round(m["targetCoverageRatio"] * 100.0, 1),
                "unreachableTargets": m["targetAccessibility"]["unreachableTargets"]
            }

    avg_n1_node = (sum(node_survivals) / len(node_survivals)) if node_survivals else 0.0
    avg_n1_node_target = (sum(node_target_survivals) / len(node_target_survivals)) if node_target_survivals else 0.0

    # N-1 single-edge failure sweep
    edge_survivals = []
    edge_target_survivals = []
    worst_edge = None
    min_edge_ratio = float("inf")
    for e in active_edges:
        ek = (int(e["from"]), int(e["to"])) if bool(e.get("directed", 0)) else _edge_key(int(e["from"]), int(e["to"]))
        m = _network_metrics(nodes, edges, failed_edges={ek}, need_costs=False)
        edge_survivals.append(m["connectivityRatio"])
        edge_target_survivals.append(m["targetCoverageRatio"])
        if m["connectivityRatio"] < min_edge_ratio:
            min_edge_ratio = m["connectivityRatio"]
            worst_edge = {
                "edge": [int(e["from"]), int(e["to"])],
                "connectivityPct": round(m["connectivityRatio"] * 100.0, 1),
                "components": len(m["components"]),
                "targetCoveragePct": round(m["targetCoverageRatio"] * 100.0, 1),
                "unreachableTargets": m["targetAccessibility"]["unreachableTargets"]
            }

    avg_n1_edge = (sum(edge_survivals) / len(edge_survivals)) if edge_survivals else 0.0
    avg_n1_edge_target = (sum(edge_target_survivals) / len(edge_target_survivals)) if edge_target_survivals else 0.0
    worst_n1_node = min_node_ratio if node_survivals else 0.0
    worst_n1_edge = min_edge_ratio if edge_survivals else 0.0

    # Structural redundancy: ratio of non-bridge edges and non-articulation nodes
    bridge_free_ratio = 1.0 - (len(bridges) / len(active_edges)) if active_edges else 0.0
    cut_free_ratio = 1.0 - (len(art_points) / n) if n > 0 else 0.0
    structural_redundancy = 0.5 * bridge_free_ratio + 0.5 * cut_free_ratio

    has_targets = base["targetAccessibility"]["hasTargets"]
    base_health = (0.65 * base["connectivityRatio"] + 0.35 * base["targetCoverageRatio"]) if has_targets else base["connectivityRatio"]

    score = 100.0 * (
        0.25 * base_health +
        0.15 * avg_n1_node +
        0.15 * worst_n1_node +
        0.15 * avg_n1_edge +
        0.15 * worst_n1_edge +
        0.15 * structural_redundancy
    )
    score = round(max(0.0, min(100.0, score)), 1)

    return {
        "score": score,
        "base": base,
        "articulationPoints": art_points,
        "bridges": [[u, v] for u, v in bridges],
        "avgN1NodePct": round(avg_n1_node * 100.0, 1),
        "worstN1NodePct": round(worst_n1_node * 100.0, 1),
        "avgN1EdgePct": round(avg_n1_edge * 100.0, 1),
        "worstN1EdgePct": round(worst_n1_edge * 100.0, 1),
        "avgN1NodeTargetPct": round(avg_n1_node_target * 100.0, 1),
        "avgN1EdgeTargetPct": round(avg_n1_edge_target * 100.0, 1),
        "structuralRedundancyPct": round(structural_redundancy * 100.0, 1),
        "worstNode": worst_node,
        "worstEdge": worst_edge
    }


def _node_degrees(n, edges):
    deg = [0] * n
    for e in edges:
        if e.get("blocked", False):
            continue
        u, v = int(e["from"]), int(e["to"])
        deg[u] += 1
        deg[v] += 1
    return deg


def run_stress_test(graph, seed=42):
    """
    Runs comprehensive Infrastructure Resilience & Stress Testing:
      - Composite resilience score & component breakdown
      - N-1 vulnerability ranking (nodes & edges ranked by connectivity + target loss)
      - N-2 dual-edge stress test: discovers hidden pairs that are NOT individually
        bridges yet jointly fragment the network
      - Progressive degradation curves (0% to 50% edge failure):
        Random Monte Carlo average vs Targeted degree-ordered attack
    """
    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])
    n = len(nodes)
    active_edges = [e for e in edges if not e.get("blocked", False)]

    summary = compute_resilience_score(graph)
    base_conn = summary["base"]["connectivityRatio"]
    base_cost = summary["base"]["avgCost"] or 0.0
    art_set = set(summary["articulationPoints"])
    bridge_set = {_edge_key(u, v) for u, v in summary["bridges"]}

    # Detailed N-1 Node Ranking
    node_rankings = []
    for u in range(n):
        m = _network_metrics(nodes, edges, failed_nodes={u})
        conn_drop = round(max(0.0, (base_conn - m["connectivityRatio"]) * 100.0), 1)
        detour_delta = round((m["avgCost"] - base_cost), 1) if (m["avgCost"] is not None and base_cost > 0) else 0.0
        target_drop = round(max(0.0, (summary["base"]["targetCoverageRatio"] - m["targetCoverageRatio"]) * 100.0), 1)
        risk = round(conn_drop * 1.2 + target_drop * 0.8 + max(0.0, detour_delta) * 0.15 + (15.0 if u in art_set else 0.0), 1)
        node_rankings.append({
            "id": u,
            "label": nodes[u].get("label", f"Node_{u}"),
            "isArticulation": u in art_set,
            "connectivityPct": round(m["connectivityRatio"] * 100.0, 1),
            "connectivityDropPct": conn_drop,
            "targetDropPct": target_drop,
            "components": len(m["components"]),
            "riskScore": risk
        })
    node_rankings.sort(key=lambda x: (-x["riskScore"], -x["connectivityDropPct"], x["id"]))

    # Detailed N-1 Edge Ranking
    edge_rankings = []
    for e in active_edges:
        u, v = int(e["from"]), int(e["to"])
        is_dir = bool(e.get("directed", 0))
        ek = (u, v) if is_dir else _edge_key(u, v)
        m = _network_metrics(nodes, edges, failed_edges={ek})
        conn_drop = round(max(0.0, (base_conn - m["connectivityRatio"]) * 100.0), 1)
        target_drop = round(max(0.0, (summary["base"]["targetCoverageRatio"] - m["targetCoverageRatio"]) * 100.0), 1)
        detour_delta = round((m["avgCost"] - base_cost), 1) if (m["avgCost"] is not None and base_cost > 0) else 0.0
        is_br = _edge_key(u, v) in bridge_set
        risk = round(conn_drop * 1.2 + target_drop * 0.8 + max(0.0, detour_delta) * 0.2 + (20.0 if is_br else 0.0), 1)
        edge_rankings.append({
            "from": u,
            "to": v,
            "cost": float(e.get("cost", 1)),
            "isBridge": is_br,
            "connectivityPct": round(m["connectivityRatio"] * 100.0, 1),
            "connectivityDropPct": conn_drop,
            "targetDropPct": target_drop,
            "detourDelta": detour_delta,
            "components": len(m["components"]),
            "riskScore": risk
        })
    edge_rankings.sort(key=lambda x: (-x["riskScore"], -x["connectivityDropPct"], x["from"], x["to"]))

    # N-2 Dual-Edge Stress Test (find hidden joint bottlenecks where neither edge is a bridge)
    base_comp_count = len(summary["base"]["components"])
    unique_edge_keys = sorted({_edge_key(int(e["from"]), int(e["to"])) for e in active_edges})
    hidden_n2_pairs = []
    worst_n2_pair = None

    for e1, e2 in itertools.combinations(unique_edge_keys, 2):
        m = _network_metrics(nodes, edges, failed_edges={e1, e2}, need_costs=False)
        comp_inc = len(m["components"]) - base_comp_count
        conn_pct = round(m["connectivityRatio"] * 100.0, 1)
        drop_pct = round(max(0.0, (base_conn - m["connectivityRatio"]) * 100.0), 1)

        pair_entry = {
            "edgeA": [e1[0], e1[1]],
            "edgeB": [e2[0], e2[1]],
            "connectivityPct": conn_pct,
            "connectivityDropPct": drop_pct,
            "components": len(m["components"]),
            "neitherIsBridge": (e1 not in bridge_set and e2 not in bridge_set)
        }

        if worst_n2_pair is None or conn_pct < worst_n2_pair["connectivityPct"]:
            worst_n2_pair = pair_entry

        if e1 not in bridge_set and e2 not in bridge_set and comp_inc > 0:
            hidden_n2_pairs.append(pair_entry)

    hidden_n2_pairs.sort(key=lambda x: (-x["connectivityDropPct"], -x["components"]))

    # Progressive Degradation Curve (0%, 10%, 20%, 30%, 40%, 50% edge loss)
    rng = random.Random(seed)
    deg = _node_degrees(n, edges)
    # Targeted order: bridges first, then highest combined endpoint degree
    targeted_order = sorted(
        unique_edge_keys,
        key=lambda ek: (1 if ek in bridge_set else 0, deg[ek[0]] + deg[ek[1]]),
        reverse=True
    )

    total_e = len(unique_edge_keys)
    steps_pct = [0, 10, 20, 30, 40, 50]
    degradation_curve = []
    trials = 25 if total_e > 0 else 1

    for pct in steps_pct:
        k_remove = int(round((pct / 100.0) * total_e))
        if pct > 0 and k_remove == 0 and total_e >= 2:
            k_remove = 1
        k_remove = min(k_remove, total_e)

        if k_remove == 0:
            rand_conn = round(base_conn * 100.0, 1)
            targ_conn = round(base_conn * 100.0, 1)
        else:
            # Random Monte Carlo average
            rand_vals = []
            for _ in range(trials):
                sample_edges = set(rng.sample(unique_edge_keys, k_remove))
                m_r = _network_metrics(nodes, edges, failed_edges=sample_edges, need_costs=False)
                rand_vals.append(m_r["connectivityRatio"] * 100.0)
            rand_conn = round(sum(rand_vals) / len(rand_vals), 1)

            # Targeted attack
            targ_edges = set(targeted_order[:k_remove])
            m_t = _network_metrics(nodes, edges, failed_edges=targ_edges, need_costs=False)
            targ_conn = round(m_t["connectivityRatio"] * 100.0, 1)

        degradation_curve.append({
            "lossPct": pct,
            "edgesRemoved": k_remove,
            "randomConnectivityPct": rand_conn,
            "targetedConnectivityPct": targ_conn
        })

    # Rating grade
    s = summary["score"]
    if s >= 80:
        grade = "RESILIENT"
    elif s >= 60:
        grade = "MODERATE"
    elif s >= 40:
        grade = "VULNERABLE"
    else:
        grade = "CRITICAL"

    return {
        "indexName": "CritiPath Resilience Index (CRI)",
        "resilienceScore": s,
        "grade": grade,
        "entrances": summary["base"]["targetAccessibility"]["entrances"],
        "entranceFallbackUsed": summary["base"]["targetAccessibility"]["entranceFallbackUsed"],
        "metrics": {
            "baselineConnectivityPct": round(base_conn * 100.0, 1),
            "targetCoveragePct": round(summary["base"]["targetCoverageRatio"] * 100.0, 1),
            "avgN1NodeSurvivalPct": summary["avgN1NodePct"],
            "worstN1NodeSurvivalPct": summary["worstN1NodePct"],
            "avgN1EdgeSurvivalPct": summary["avgN1EdgePct"],
            "worstN1EdgeSurvivalPct": summary["worstN1EdgePct"],
            "avgN1NodeTargetPct": summary["avgN1NodeTargetPct"],
            "avgN1EdgeTargetPct": summary["avgN1EdgeTargetPct"],
            "structuralRedundancyPct": summary["structuralRedundancyPct"],
            "articulationCount": len(summary["articulationPoints"]),
            "bridgeCount": len(summary["bridges"]),
            "hiddenN2Vulnerabilities": len(hidden_n2_pairs)
        },
        "criBreakdown": {
            "weights": {
                "baseHealth": 0.25,
                "avgN1Node": 0.15,
                "worstN1Node": 0.15,
                "avgN1Edge": 0.15,
                "worstN1Edge": 0.15,
                "structuralRedundancy": 0.15
            },
            "note": "Project-specific weighted analytical index (0-100), not an industry-standard metric."
        },
        "articulationPoints": summary["articulationPoints"],
        "bridges": summary["bridges"],
        "worstN1Node": summary["worstNode"],
        "worstN1Edge": summary["worstEdge"],
        "worstN2Pair": worst_n2_pair,
        "topVulnerableNodes": node_rankings[:5],
        "topVulnerableEdges": edge_rankings[:5],
        "hiddenN2Pairs": hidden_n2_pairs[:5],
        "degradationCurve": degradation_curve
    }


# =====================================================================
# 3. PROACTIVE PREVENTION & REDUNDANT-LINK RECOMMENDATIONS
# =====================================================================

def _estimate_link_cost(nodes, edges, u, v):
    """
    Estimates realistic traversal cost for a candidate link (u, v) using
    the graph's existing cost-to-pixel ratio, or clean rounded Euclidean distance.
    """
    nu, nv = nodes[u], nodes[v]
    dist_px = math.hypot(float(nu.get("x", 0)) - float(nv.get("x", 0)),
                         float(nu.get("y", 0)) - float(nv.get("y", 0)))

    ratios = []
    for e in edges:
        if e.get("blocked", False):
            continue
        eu, ev = nodes[int(e["from"])], nodes[int(e["to"])]
        d = math.hypot(float(eu.get("x", 0)) - float(ev.get("x", 0)),
                       float(eu.get("y", 0)) - float(ev.get("y", 0)))
        if d > 5.0:
            ratios.append(float(e.get("cost", 1.0)) / d)

    scale = (sum(ratios) / len(ratios)) if ratios else 0.25
    est = max(5, int(round((dist_px * scale) / 5.0) * 5))
    return min(9998, est)


def recommend_redundant_links(graph, top_k=5):
    """
    Evaluates all feasible missing links (and blocked existing links) to find
    the highest-impact proactive infrastructure upgrades.
    Ranks candidates by:
      - Eliminating Tarjan bridges and articulation points
      - Increasing Composite Resilience Score
      - Improving N-1 worst-case connectivity and target access
      - Value efficiency (resilience gain relative to estimated link cost)
    """
    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])
    n = len(nodes)

    if n < 2:
        return {
            "baseline": compute_resilience_score(graph),
            "recommendations": [],
            "message": "At least 2 nodes are required to evaluate redundant links."
        }

    baseline = compute_resilience_score(graph)
    base_score = baseline["score"]
    base_bridges = len(baseline["bridges"])
    base_arts = len(baseline["articulationPoints"])
    base_avg_cost = baseline["base"]["avgCost"] or 0.0
    base_comp_count = len(baseline["base"]["components"])

    # Map existing active edges and blocked edges
    active_pairs = set()
    blocked_edge_map = {}
    for e in edges:
        u, v = int(e["from"]), int(e["to"])
        ek = _edge_key(u, v)
        if e.get("blocked", False):
            blocked_edge_map[ek] = e
        else:
            active_pairs.add(ek)

    # Candidate pairs: all (u, v) with u < v not already active as undirected corridor
    # Prioritize candidates that bridge separate components, connect bridge endpoints,
    # or bypass articulation points so evaluation stays fast and relevant.
    art_set = set(baseline["articulationPoints"])
    candidates = []
    for u in range(n):
        for v in range(u + 1, n):
            ek = (u, v)
            if ek in active_pairs:
                continue
            candidates.append(ek)

    evaluated = []
    for u, v in candidates:
        is_blocked_existing = (u, v) in blocked_edge_map
        if is_blocked_existing:
            orig_e = blocked_edge_map[(u, v)]
            est_cost = float(orig_e.get("cost", 50))
            sim_edges = []
            for e in edges:
                if _edge_key(int(e["from"]), int(e["to"])) == (u, v) and e.get("blocked", False):
                    sim_edges.append({**e, "blocked": False})
                else:
                    sim_edges.append(e)
            action_type = "UNBLOCK_EXISTING"
        else:
            est_cost = _estimate_link_cost(nodes, edges, u, v)
            sim_edges = list(edges) + [{
                "from": u,
                "to": v,
                "cost": est_cost,
                "directed": 0,
                "blocked": False
            }]
            action_type = "NEW_CORRIDOR"

        sim_graph = {"nodes": nodes, "edges": sim_edges}
        after = compute_resilience_score(sim_graph)

        score_gain = round(after["score"] - base_score, 1)
        bridges_eliminated = max(0, base_bridges - len(after["bridges"]))
        arts_eliminated = max(0, base_arts - len(after["articulationPoints"]))
        comp_merged = max(0, base_comp_count - len(after["base"]["components"]))
        n1_node_gain = round(after["avgN1NodePct"] - baseline["avgN1NodePct"], 1)
        n1_edge_gain = round(after["avgN1EdgePct"] - baseline["avgN1EdgePct"], 1)

        after_avg_cost = after["base"]["avgCost"] or base_avg_cost
        cost_reduction = round(max(0.0, base_avg_cost - after_avg_cost), 1)

        # Skip candidates that offer zero structural or cost improvement
        if score_gain <= 0 and bridges_eliminated == 0 and arts_eliminated == 0 and comp_merged == 0 and cost_reduction <= 0:
            continue

        # Composite engineering utility favoring SPOF elimination & resilience gain per unit cost
        utility = (
            score_gain * 2.0 +
            bridges_eliminated * 6.0 +
            arts_eliminated * 5.0 +
            comp_merged * 15.0 +
            cost_reduction * 0.12 -
            est_cost * 0.03
        )

        # Human-readable rationale
        reasons = []
        if comp_merged > 0:
            reasons.append(f"Reconnects {comp_merged + 1} isolated component(s)")
        if bridges_eliminated > 0:
            reasons.append(f"Eliminates {bridges_eliminated} bridge(s)")
        if arts_eliminated > 0:
            reasons.append(f"Resolves {arts_eliminated} articulation point(s)")
        if u in art_set or v in art_set:
            if arts_eliminated == 0 and score_gain > 0:
                reasons.append("Reduces dependency on critical junction")
        if cost_reduction >= 2.0:
            reasons.append(f"Lowers avg path cost by {cost_reduction}")
        if not reasons:
            reasons.append("Adds redundant routing path")

        evaluated.append({
            "from": u,
            "to": v,
            "fromLabel": nodes[u].get("label", f"Node_{u}"),
            "toLabel": nodes[v].get("label", f"Node_{v}"),
            "actionType": action_type,
            "estimatedCost": est_cost,
            "scoreBefore": base_score,
            "scoreAfter": after["score"],
            "scoreGain": score_gain,
            "bridgesBefore": base_bridges,
            "bridgesAfter": len(after["bridges"]),
            "bridgesEliminated": bridges_eliminated,
            "articulationsBefore": base_arts,
            "articulationsAfter": len(after["articulationPoints"]),
            "articulationsEliminated": arts_eliminated,
            "n1NodeGainPct": n1_node_gain,
            "n1EdgeGainPct": n1_edge_gain,
            "avgCostReduction": cost_reduction,
            "utilityScore": round(utility, 2),
            "rationale": "; ".join(reasons)
        })

    evaluated.sort(key=lambda x: (-x["utilityScore"], -x["scoreGain"], x["estimatedCost"]))
    top_recs = evaluated[:top_k]

    return {
        "baseline": {
            "score": base_score,
            "bridges": base_bridges,
            "articulationPoints": base_arts,
            "components": base_comp_count,
            "avgCost": base_avg_cost
        },
        "candidatesEvaluated": len(candidates),
        "recommendations": top_recs,
        "costHeuristicNote": "Analytical topology suggestions only. Estimated link costs are heuristic approximations from existing graph costs and canvas coordinates; physical construction feasibility is not verified.",
        "message": "" if top_recs else "No candidate link provides meaningful CRI or path-cost improvement for this topology."
    }
