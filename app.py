from flask import Flask, render_template, request, jsonify
import heapq
import math
import json
import database

app = Flask(__name__)

# Initialize DB on start
database.init_db()

# Preset Graphs
PRESET_GRAPHS = {
    "standard": {
        "name": "Standard Metro Map",
        "nodes": {
            "Home": {"id": "Home", "label": "Home", "x": 120, "y": 250},
            "School": {"id": "School", "label": "School", "x": 280, "y": 120},
            "Mall": {"id": "Mall", "label": "Mall", "x": 280, "y": 380},
            "Hospital": {"id": "Hospital", "label": "Hospital", "x": 480, "y": 250},
            "Office": {"id": "Office", "label": "Office", "x": 680, "y": 120},
            "Station": {"id": "Station", "label": "Station", "x": 580, "y": 380},
            "Airport": {"id": "Airport", "label": "Airport", "x": 780, "y": 280}
        },
        "edges": [
            {"id": "e1", "from": "Home", "to": "School", "weight": 4, "directed": False},
            {"id": "e2", "from": "Home", "to": "Mall", "weight": 6, "directed": False},
            {"id": "e3", "from": "School", "to": "Hospital", "weight": 5, "directed": False},
            {"id": "e4", "from": "School", "to": "Office", "weight": 10, "directed": False},
            {"id": "e5", "from": "Mall", "to": "Hospital", "weight": 2, "directed": False},
            {"id": "e6", "from": "Mall", "to": "Airport", "weight": 12, "directed": False},
            {"id": "e7", "from": "Hospital", "to": "Office", "weight": 7, "directed": False},
            {"id": "e8", "from": "Hospital", "to": "Station", "weight": 3, "directed": False},
            {"id": "e9", "from": "Office", "to": "Airport", "weight": 6, "directed": False},
            {"id": "e10", "from": "Station", "to": "Airport", "weight": 8, "directed": False}
        ]
    },
    "grid_astar": {
        "name": "Spatial A* Demo Grid",
        "nodes": {
            "A": {"id": "A", "label": "A (Start)", "x": 100, "y": 100},
            "B": {"id": "B", "label": "B", "x": 300, "y": 100},
            "C": {"id": "C", "label": "C", "x": 500, "y": 100},
            "D": {"id": "D", "label": "D", "x": 100, "y": 280},
            "E": {"id": "E", "label": "Blocker Node", "x": 300, "y": 280},
            "F": {"id": "F", "label": "F", "x": 500, "y": 280},
            "G": {"id": "G", "label": "G", "x": 100, "y": 450},
            "H": {"id": "H", "label": "H", "x": 300, "y": 450},
            "I": {"id": "I", "label": "I (End)", "x": 500, "y": 450}
        },
        "edges": [
            {"id": "e1", "from": "A", "to": "B", "weight": 6, "directed": False},
            {"id": "e2", "from": "B", "to": "C", "weight": 6, "directed": False},
            {"id": "e3", "from": "A", "to": "D", "weight": 5, "directed": False},
            {"id": "e4", "from": "C", "to": "F", "weight": 5, "directed": False},
            {"id": "e5", "from": "D", "to": "G", "weight": 5, "directed": False},
            {"id": "e6", "from": "F", "to": "I", "weight": 5, "directed": False},
            {"id": "e7", "from": "G", "to": "H", "weight": 6, "directed": False},
            {"id": "e8", "from": "H", "to": "I", "weight": 6, "directed": False},
            # Obstacles block the center node E:
            {"id": "e9", "from": "D", "to": "E", "weight": 12, "directed": False},
            {"id": "e10", "from": "E", "to": "F", "weight": 12, "directed": False},
            {"id": "e11", "from": "B", "to": "E", "weight": 12, "directed": False},
            {"id": "e12", "from": "E", "to": "H", "weight": 12, "directed": False}
        ]
    },
    "bellman_negative": {
        "name": "Bellman-Ford Negative Weight Demo",
        "nodes": {
            "S": {"id": "S", "label": "S (Source)", "x": 100, "y": 250},
            "A": {"id": "A", "label": "A", "x": 300, "y": 120},
            "B": {"id": "B", "label": "B", "x": 300, "y": 380},
            "C": {"id": "C", "label": "C", "x": 500, "y": 250},
            "D": {"id": "D", "label": "D (Target)", "x": 700, "y": 250}
        },
        "edges": [
            {"id": "e1", "from": "S", "to": "A", "weight": 6, "directed": True},
            {"id": "e2", "from": "S", "to": "B", "weight": 7, "directed": True},
            {"id": "e3", "from": "A", "to": "C", "weight": 5, "directed": True},
            {"id": "e4", "from": "B", "to": "C", "weight": -3, "directed": True},  # Negative weight!
            {"id": "e5", "from": "C", "to": "D", "weight": 3, "directed": True},
            {"id": "e6", "from": "A", "to": "B", "weight": 8, "directed": True}
        ]
    },
    "bellman_cycle": {
        "name": "Bellman-Ford Negative Cycle Demo",
        "nodes": {
            "X": {"id": "X", "label": "X", "x": 150, "y": 250},
            "Y": {"id": "Y", "label": "Y", "x": 380, "y": 130},
            "Z": {"id": "Z", "label": "Z", "x": 380, "y": 370},
            "W": {"id": "W", "label": "W", "x": 600, "y": 250}
        },
        "edges": [
            {"id": "e1", "from": "X", "to": "Y", "weight": 3, "directed": True},
            {"id": "e2", "from": "Y", "to": "Z", "weight": -6, "directed": True},  # Creates -1 net cycle
            {"id": "e3", "from": "Z", "to": "Y", "weight": 4, "directed": True},   # Y -> Z -> Y loop = -2
            {"id": "e4", "from": "Z", "to": "W", "weight": 2, "directed": True},
            {"id": "e5", "from": "X", "to": "Z", "weight": 5, "directed": True}
        ]
    }
}

# --- ALGORITHM IMPLEMENTATIONS WITH STEP TRACES ---

def dijkstra_trace(nodes, adj, start, end):
    steps = []
    dist = {n: float('inf') for n in nodes}
    dist[start] = 0
    prev = {n: None for n in nodes}
    visited = []
    pq = [(0, start)]
    
    def serialize_dist(d_dict):
        return {k: (v if v != float('inf') else "Infinity") for k, v in d_dict.items()}
        
    def serialize_pq(q_list):
        return [f"{node} (d={d})" for d, node in sorted(q_list, key=lambda x: x[0])]

    steps.append({
        "line": 1,
        "desc": f"Initialize distances: set dist[{start}] = 0 and all other nodes to Infinity.",
        "currentNode": None,
        "neighborNode": None,
        "distances": serialize_dist(dist),
        "parent": prev.copy(),
        "visited": list(visited),
        "queue": serialize_pq(pq)
    })
    
    steps.append({
        "line": 2,
        "desc": f"Initialize Priority Queue and insert source node '{start}' with distance 0.",
        "currentNode": None,
        "neighborNode": None,
        "distances": serialize_dist(dist),
        "parent": prev.copy(),
        "visited": list(visited),
        "queue": serialize_pq(pq)
    })
    
    while pq:
        steps.append({
            "line": 3,
            "desc": "Check Priority Queue. It is not empty, so continue loop.",
            "currentNode": None,
            "neighborNode": None,
            "distances": serialize_dist(dist),
            "parent": prev.copy(),
            "visited": list(visited),
            "queue": serialize_pq(pq)
        })
        
        d, u = heapq.heappop(pq)
        
        steps.append({
            "line": 4,
            "desc": f"Pop node '{u}' with minimum distance {d} from Priority Queue.",
            "currentNode": u,
            "neighborNode": None,
            "distances": serialize_dist(dist),
            "parent": prev.copy(),
            "visited": list(visited),
            "queue": serialize_pq(pq)
        })
        
        if u in visited:
            steps.append({
                "line": 5,
                "desc": f"Node '{u}' is already visited. Skip it.",
                "currentNode": u,
                "neighborNode": None,
                "distances": serialize_dist(dist),
                "parent": prev.copy(),
                "visited": list(visited),
                "queue": serialize_pq(pq)
            })
            continue
            
        visited.append(u)
        steps.append({
            "line": 5,
            "desc": f"Mark node '{u}' as visited.",
            "currentNode": u,
            "neighborNode": None,
            "distances": serialize_dist(dist),
            "parent": prev.copy(),
            "visited": list(visited),
            "queue": serialize_pq(pq)
        })
        
        if u == end:
            steps.append({
                "line": 6,
                "desc": f"Node '{u}' is the destination! Terminating search.",
                "currentNode": u,
                "neighborNode": None,
                "distances": serialize_dist(dist),
                "parent": prev.copy(),
                "visited": list(visited),
                "queue": serialize_pq(pq)
            })
            break
            
        for v, w, edge_id in adj[u]:
            steps.append({
                "line": 7,
                "desc": f"Examine outgoing edge '{u}' -> '{v}' with weight {w}.",
                "currentNode": u,
                "neighborNode": v,
                "distances": serialize_dist(dist),
                "parent": prev.copy(),
                "visited": list(visited),
                "queue": serialize_pq(pq)
            })
            
            alt = dist[u] + w
            steps.append({
                "line": 8,
                "desc": f"Calculate alternative route distance: dist[{u}] ({dist[u]}) + weight ({w}) = {alt}.",
                "currentNode": u,
                "neighborNode": v,
                "distances": serialize_dist(dist),
                "parent": prev.copy(),
                "visited": list(visited),
                "queue": serialize_pq(pq)
            })
            
            steps.append({
                "line": 9,
                "desc": f"Compare alternative {alt} with current dist[{v}] ({dist[v] if dist[v] != float('inf') else 'Infinity'}).",
                "currentNode": u,
                "neighborNode": v,
                "distances": serialize_dist(dist),
                "parent": prev.copy(),
                "visited": list(visited),
                "queue": serialize_pq(pq)
            })
            
            if alt < dist[v]:
                old_d = dist[v]
                dist[v] = alt
                prev[v] = u
                heapq.heappush(pq, (alt, v))
                
                steps.append({
                    "line": 10,
                    "desc": f"Alternative distance {alt} is less than current {old_d if old_d != float('inf') else 'Infinity'}. Update dist[{v}] = {alt} and set parent of '{v}' to '{u}'.",
                    "currentNode": u,
                    "neighborNode": v,
                    "distances": serialize_dist(dist),
                    "parent": prev.copy(),
                    "visited": list(visited),
                    "queue": serialize_pq(pq)
                })
                
                steps.append({
                    "line": 11,
                    "desc": f"Push '{v}' with distance {alt} into the Priority Queue.",
                    "currentNode": u,
                    "neighborNode": v,
                    "distances": serialize_dist(dist),
                    "parent": prev.copy(),
                    "visited": list(visited),
                    "queue": serialize_pq(pq)
                })
                
    path = []
    if dist[end] != float('inf'):
        cur = end
        while cur:
            path.append(cur)
            cur = prev[cur]
        path.reverse()
        
    return path, dist[end], steps


def astar_trace(nodes, adj, start, end):
    steps = []
    
    def h(node_id):
        n1 = nodes.get(node_id, {})
        n2 = nodes.get(end, {})
        x1, y1 = n1.get('x', 0), n1.get('y', 0)
        x2, y2 = n2.get('x', 0), n2.get('y', 0)
        # Euclidean distance divided by 40 to balance weight values
        dist_raw = math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)
        return round(dist_raw / 40.0, 1)

    dist = {n: float('inf') for n in nodes}
    dist[start] = 0
    f_score = {n: float('inf') for n in nodes}
    f_score[start] = h(start)
    prev = {n: None for n in nodes}
    visited = []
    pq = [(f_score[start], start)]
    
    def serialize_dist(d_dict):
        return {k: (v if v != float('inf') else "Infinity") for k, v in d_dict.items()}
        
    def serialize_pq(q_list):
        return [f"{node} (f={round(f, 1)}, g={dist[node]})" for f, node in sorted(q_list, key=lambda x: x[0])]

    steps.append({
        "line": 1,
        "desc": f"Initialize distances (g_score): set dist[{start}] = 0 and all other nodes to Infinity.",
        "currentNode": None,
        "neighborNode": None,
        "distances": serialize_dist(dist),
        "parent": prev.copy(),
        "visited": list(visited),
        "queue": serialize_pq(pq)
    })
    
    steps.append({
        "line": 2,
        "desc": f"Initialize f_score: f_score[{start}] = dist[{start}] (0) + h({start}) ({f_score[start]}) = {f_score[start]}.",
        "currentNode": None,
        "neighborNode": None,
        "distances": serialize_dist(dist),
        "parent": prev.copy(),
        "visited": list(visited),
        "queue": serialize_pq(pq)
    })
    
    steps.append({
        "line": 3,
        "desc": f"Initialize Priority Queue and insert source node '{start}' with f_score {f_score[start]}.",
        "currentNode": None,
        "neighborNode": None,
        "distances": serialize_dist(dist),
        "parent": prev.copy(),
        "visited": list(visited),
        "queue": serialize_pq(pq)
    })
    
    while pq:
        steps.append({
            "line": 4,
            "desc": "Check Priority Queue. It is not empty, so continue loop.",
            "currentNode": None,
            "neighborNode": None,
            "distances": serialize_dist(dist),
            "parent": prev.copy(),
            "visited": list(visited),
            "queue": serialize_pq(pq)
        })
        
        f, u = heapq.heappop(pq)
        
        steps.append({
            "line": 5,
            "desc": f"Pop node '{u}' with minimum f_score {round(f, 1)} from Priority Queue.",
            "currentNode": u,
            "neighborNode": None,
            "distances": serialize_dist(dist),
            "parent": prev.copy(),
            "visited": list(visited),
            "queue": serialize_pq(pq)
        })
        
        if u in visited:
            steps.append({
                "line": 6,
                "desc": f"Node '{u}' is already visited. Skip it.",
                "currentNode": u,
                "neighborNode": None,
                "distances": serialize_dist(dist),
                "parent": prev.copy(),
                "visited": list(visited),
                "queue": serialize_pq(pq)
            })
            continue
            
        visited.append(u)
        steps.append({
            "line": 6,
            "desc": f"Mark node '{u}' as visited.",
            "currentNode": u,
            "neighborNode": None,
            "distances": serialize_dist(dist),
            "parent": prev.copy(),
            "visited": list(visited),
            "queue": serialize_pq(pq)
        })
        
        if u == end:
            steps.append({
                "line": 7,
                "desc": f"Node '{u}' is the destination node! A* search completes.",
                "currentNode": u,
                "neighborNode": None,
                "distances": serialize_dist(dist),
                "parent": prev.copy(),
                "visited": list(visited),
                "queue": serialize_pq(pq)
            })
            break
            
        for v, w, edge_id in adj[u]:
            steps.append({
                "line": 8,
                "desc": f"Examine neighbor '{v}' of node '{u}' with edge weight {w}.",
                "currentNode": u,
                "neighborNode": v,
                "distances": serialize_dist(dist),
                "parent": prev.copy(),
                "visited": list(visited),
                "queue": serialize_pq(pq)
            })
            
            g_score = dist[u] + w
            steps.append({
                "line": 9,
                "desc": f"Calculate g_score (path cost): dist[{u}] ({dist[u]}) + edge weight ({w}) = {g_score}.",
                "currentNode": u,
                "neighborNode": v,
                "distances": serialize_dist(dist),
                "parent": prev.copy(),
                "visited": list(visited),
                "queue": serialize_pq(pq)
            })
            
            steps.append({
                "line": 10,
                "desc": f"Compare calculated g_score {g_score} with current dist[{v}] ({dist[v] if dist[v] != float('inf') else 'Infinity'}).",
                "currentNode": u,
                "neighborNode": v,
                "distances": serialize_dist(dist),
                "parent": prev.copy(),
                "visited": list(visited),
                "queue": serialize_pq(pq)
            })
            
            if g_score < dist[v]:
                old_g = dist[v]
                dist[v] = g_score
                prev[v] = u
                h_val = h(v)
                f_score[v] = g_score + h_val
                heapq.heappush(pq, (f_score[v], v))
                
                steps.append({
                    "line": 11,
                    "desc": f"g_score {g_score} is lower than current dist[{v}] ({old_g if old_g != float('inf') else 'Infinity'}). Update dist[{v}] = {g_score} and set parent of '{v}' to '{u}'.",
                    "currentNode": u,
                    "neighborNode": v,
                    "distances": serialize_dist(dist),
                    "parent": prev.copy(),
                    "visited": list(visited),
                    "queue": serialize_pq(pq)
                })
                
                steps.append({
                    "line": 12,
                    "desc": f"Calculate f_score[{v}] = dist[{v}] ({g_score}) + h({v}) ({h_val}) = {f_score[v]}.",
                    "currentNode": u,
                    "neighborNode": v,
                    "distances": serialize_dist(dist),
                    "parent": prev.copy(),
                    "visited": list(visited),
                    "queue": serialize_pq(pq)
                })
                
                steps.append({
                    "line": 13,
                    "desc": f"Push neighbor '{v}' with f_score {round(f_score[v], 1)} into Priority Queue.",
                    "currentNode": u,
                    "neighborNode": v,
                    "distances": serialize_dist(dist),
                    "parent": prev.copy(),
                    "visited": list(visited),
                    "queue": serialize_pq(pq)
                })
            else:
                steps.append({
                    "line": 10,
                    "desc": f"g_score {g_score} is not lower than current dist[{v}] ({dist[v]}). Skip update.",
                    "currentNode": u,
                    "neighborNode": v,
                    "distances": serialize_dist(dist),
                    "parent": prev.copy(),
                    "visited": list(visited),
                    "queue": serialize_pq(pq)
                })
                
    path = []
    if dist[end] != float('inf'):
        cur = end
        while cur:
            path.append(cur)
            cur = prev[cur]
        path.reverse()
        
    return path, dist[end], steps


def bellman_ford_trace(nodes, edges, start, end):
    steps = []
    dist = {n: float('inf') for n in nodes}
    dist[start] = 0
    prev = {n: None for n in nodes}
    
    def serialize_dist(d_dict):
        return {k: (v if v != float('inf') else "Infinity") for k, v in d_dict.items()}
        
    edge_list = []
    for edge in edges:
        u = edge["from"]
        v = edge["to"]
        w = float(edge["weight"])
        directed = edge.get("directed", False)
        edge_list.append((u, v, w, edge.get("id")))
        if not directed:
            edge_list.append((v, u, w, edge.get("id")))
            
    num_nodes = len(nodes)
    
    steps.append({
        "line": 1,
        "desc": f"Initialize distances: set dist[{start}] = 0 and all other nodes to Infinity.",
        "currentNode": None,
        "neighborNode": None,
        "distances": serialize_dist(dist),
        "parent": prev.copy(),
        "visited": [],
        "queue": [f"Outer iteration: 0 / {num_nodes - 1}"]
    })
    
    # Outer Loop 2 to 6
    for i in range(1, num_nodes):
        steps.append({
            "line": 2,
            "desc": f"Start outer iteration loop {i} of {num_nodes - 1}. Relaxing all edges.",
            "currentNode": None,
            "neighborNode": None,
            "distances": serialize_dist(dist),
            "parent": prev.copy(),
            "visited": [],
            "queue": [f"Outer iteration: {i} / {num_nodes - 1}"]
        })
        
        any_update = False
        
        for u, v, w, edge_id in edge_list:
            steps.append({
                "line": 3,
                "desc": f"Select edge '{u}' -> '{v}' with weight {w} for potential relaxation.",
                "currentNode": u,
                "neighborNode": v,
                "distances": serialize_dist(dist),
                "parent": prev.copy(),
                "visited": [],
                "queue": [f"Outer iteration: {i} / {num_nodes - 1}", f"Checking: {u}->{v}"]
            })
            
            if dist[u] == float('inf'):
                steps.append({
                    "line": 4,
                    "desc": f"dist[{u}] is Infinity. Skip edge relaxation since source node is unreachable.",
                    "currentNode": u,
                    "neighborNode": v,
                    "distances": serialize_dist(dist),
                    "parent": prev.copy(),
                    "visited": [],
                    "queue": [f"Outer iteration: {i} / {num_nodes - 1}"]
                })
                continue
                
            alt = dist[u] + w
            steps.append({
                "line": 4,
                "desc": f"Calculate alternative path distance: dist[{u}] ({dist[u]}) + edge weight ({w}) = {alt}.",
                "currentNode": u,
                "neighborNode": v,
                "distances": serialize_dist(dist),
                "parent": prev.copy(),
                "visited": [],
                "queue": [f"Outer iteration: {i} / {num_nodes - 1}"]
            })
            
            steps.append({
                "line": 5,
                "desc": f"Check if alternative path distance {alt} is less than current dist[{v}] ({dist[v] if dist[v] != float('inf') else 'Infinity'}).",
                "currentNode": u,
                "neighborNode": v,
                "distances": serialize_dist(dist),
                "parent": prev.copy(),
                "visited": [],
                "queue": [f"Outer iteration: {i} / {num_nodes - 1}"]
            })
            
            if alt < dist[v]:
                old_d = dist[v]
                dist[v] = alt
                prev[v] = u
                any_update = True
                
                steps.append({
                    "line": 6,
                    "desc": f"Yes! Update dist[{v}] from {old_d if old_d != float('inf') else 'Infinity'} to {alt} and parent of '{v}' to '{u}'.",
                    "currentNode": u,
                    "neighborNode": v,
                    "distances": serialize_dist(dist),
                    "parent": prev.copy(),
                    "visited": [v],
                    "queue": [f"Outer iteration: {i} / {num_nodes - 1}", f"Updated: {v} ({alt})"]
                })
            else:
                steps.append({
                    "line": 5,
                    "desc": f"No update needed. Alternative path cost {alt} is not less than current dist[{v}] ({dist[v]}).",
                    "currentNode": u,
                    "neighborNode": v,
                    "distances": serialize_dist(dist),
                    "parent": prev.copy(),
                    "visited": [],
                    "queue": [f"Outer iteration: {i} / {num_nodes - 1}"]
                })
                
        if not any_update:
            steps.append({
                "line": 2,
                "desc": f"No edge weights were updated during iteration {i}. Optimization triggers: exit outer loops early.",
                "currentNode": None,
                "neighborNode": None,
                "distances": serialize_dist(dist),
                "parent": prev.copy(),
                "visited": [],
                "queue": [f"Outer iteration: {i} / {num_nodes - 1} (Stopped Early)"]
            })
            break
            
    # Cycle verification
    steps.append({
        "line": 7,
        "desc": "Check for negative weight cycles. Checking all edges one final time.",
        "currentNode": None,
        "neighborNode": None,
        "distances": serialize_dist(dist),
        "parent": prev.copy(),
        "visited": [],
        "queue": ["Cycle Detection Phase"]
    })
    
    for u, v, w, edge_id in edge_list:
        if dist[u] != float('inf') and dist[u] + w < dist[v]:
            steps.append({
                "line": 8,
                "desc": f"Check condition: dist[{u}] ({dist[u]}) + weight ({w}) = {dist[u] + w} < dist[{v}] ({dist[v]}). Edge can still be relaxed!",
                "currentNode": u,
                "neighborNode": v,
                "distances": serialize_dist(dist),
                "parent": prev.copy(),
                "visited": [v],
                "queue": ["CYCLE DETECTED!"]
            })
            steps.append({
                "line": 9,
                "desc": f"Error: Graph contains a negative-weight cycle reachable from source. Shortest path is undefined.",
                "currentNode": None,
                "neighborNode": None,
                "distances": serialize_dist(dist),
                "parent": prev.copy(),
                "visited": [],
                "queue": ["ERROR: Negative Cycle"]
            })
            return [], float('-inf'), steps
            
    path = []
    if dist[end] != float('inf'):
        cur = end
        while cur:
            path.append(cur)
            cur = prev[cur]
        path.reverse()
        
    return path, dist[end], steps


def bfs_trace(nodes, adj, start, end):
    steps = []
    dist = {n: float('inf') for n in nodes}
    dist[start] = 0
    prev = {n: None for n in nodes}
    visited = [start]
    queue = [start]
    
    def serialize_dist(d_dict):
        return {k: (v if v != float('inf') else "Infinity") for k, v in d_dict.items()}

    steps.append({
        "line": 1,
        "desc": f"Initialize distances: set dist[{start}] = 0 and all other nodes to Infinity.",
        "currentNode": None,
        "neighborNode": None,
        "distances": serialize_dist(dist),
        "parent": prev.copy(),
        "visited": list(visited),
        "queue": list(queue)
    })
    
    steps.append({
        "line": 2,
        "desc": f"Enqueue source node '{start}' and mark it as visited.",
        "currentNode": None,
        "neighborNode": None,
        "distances": serialize_dist(dist),
        "parent": prev.copy(),
        "visited": list(visited),
        "queue": list(queue)
    })
    
    while queue:
        steps.append({
            "line": 3,
            "desc": "Check queue. It is not empty, so continue loop.",
            "currentNode": None,
            "neighborNode": None,
            "distances": serialize_dist(dist),
            "parent": prev.copy(),
            "visited": list(visited),
            "queue": list(queue)
        })
        
        u = queue.pop(0)
        
        steps.append({
            "line": 4,
            "desc": f"Dequeue node '{u}' from front of queue.",
            "currentNode": u,
            "neighborNode": None,
            "distances": serialize_dist(dist),
            "parent": prev.copy(),
            "visited": list(visited),
            "queue": list(queue)
        })
        
        if u == end:
            steps.append({
                "line": 5,
                "desc": f"Node '{u}' is the destination! Shortest path found.",
                "currentNode": u,
                "neighborNode": None,
                "distances": serialize_dist(dist),
                "parent": prev.copy(),
                "visited": list(visited),
                "queue": list(queue)
            })
            break
            
        for v, w, edge_id in adj[u]:
            steps.append({
                "line": 6,
                "desc": f"Examine adjacent neighbor '{v}' of node '{u}'.",
                "currentNode": u,
                "neighborNode": v,
                "distances": serialize_dist(dist),
                "parent": prev.copy(),
                "visited": list(visited),
                "queue": list(queue)
            })
            
            steps.append({
                "line": 7,
                "desc": f"Check if neighbor '{v}' has been visited.",
                "currentNode": u,
                "neighborNode": v,
                "distances": serialize_dist(dist),
                "parent": prev.copy(),
                "visited": list(visited),
                "queue": list(queue)
            })
            
            if v not in visited:
                visited.append(v)
                prev[v] = u
                dist[v] = dist[u] + 1
                queue.append(v)
                
                steps.append({
                    "line": 8,
                    "desc": f"Node '{v}' is unvisited. Mark '{v}' as visited and set its parent to '{u}'.",
                    "currentNode": u,
                    "neighborNode": v,
                    "distances": serialize_dist(dist),
                    "parent": prev.copy(),
                    "visited": list(visited),
                    "queue": list(queue)
                })
                
                steps.append({
                    "line": 9,
                    "desc": f"Set dist[{v}] = dist[{u}] ({dist[u]}) + 1 = {dist[v]} (hops).",
                    "currentNode": u,
                    "neighborNode": v,
                    "distances": serialize_dist(dist),
                    "parent": prev.copy(),
                    "visited": list(visited),
                    "queue": list(queue)
                })
                
                steps.append({
                    "line": 10,
                    "desc": f"Enqueue neighbor '{v}' into queue.",
                    "currentNode": u,
                    "neighborNode": v,
                    "distances": serialize_dist(dist),
                    "parent": prev.copy(),
                    "visited": list(visited),
                    "queue": list(queue)
                })
            else:
                steps.append({
                    "line": 7,
                    "desc": f"Node '{v}' is already visited. Skip enqueuing.",
                    "currentNode": u,
                    "neighborNode": v,
                    "distances": serialize_dist(dist),
                    "parent": prev.copy(),
                    "visited": list(visited),
                    "queue": list(queue)
                })
                
    path = []
    if dist[end] != float('inf'):
        cur = end
        while cur:
            path.append(cur)
            cur = prev[cur]
        path.reverse()
        
    return path, dist[end], steps


def dfs_trace(nodes, adj, start, end):
    steps = []
    stack = [(start, [start], 0)]
    visited = []
    prev = {n: None for n in nodes}
    dist = {n: float('inf') for n in nodes}
    dist[start] = 0
    
    def serialize_dist(d_dict):
        return {k: (v if v != float('inf') else "Infinity") for k, v in d_dict.items()}
        
    def serialize_stack(s_list):
        return [f"{node} (path: {','.join(p)})" for node, p, d in reversed(s_list)]
        
    steps.append({
        "line": 1,
        "desc": f"Initialize stack with starting node '{start}', path ['{start}'] and distance 0.",
        "currentNode": None,
        "neighborNode": None,
        "distances": serialize_dist(dist),
        "parent": prev.copy(),
        "visited": list(visited),
        "queue": serialize_stack(stack)
    })
    
    u = None
    path_to_u = []
    d_u = 0
    
    while stack:
        steps.append({
            "line": 2,
            "desc": "Check stack. It is not empty, so continue loop.",
            "currentNode": None,
            "neighborNode": None,
            "distances": serialize_dist(dist),
            "parent": prev.copy(),
            "visited": list(visited),
            "queue": serialize_stack(stack)
        })
        
        u, path_to_u, d_u = stack.pop()
        
        steps.append({
            "line": 3,
            "desc": f"Pop node '{u}' from top of stack.",
            "currentNode": u,
            "neighborNode": None,
            "distances": serialize_dist(dist),
            "parent": prev.copy(),
            "visited": list(visited),
            "queue": serialize_stack(stack)
        })
        
        if u in visited:
            steps.append({
                "line": 4,
                "desc": f"Node '{u}' has already been visited. Skip it to avoid cycles.",
                "currentNode": u,
                "neighborNode": None,
                "distances": serialize_dist(dist),
                "parent": prev.copy(),
                "visited": list(visited),
                "queue": serialize_stack(stack)
            })
            continue
            
        visited.append(u)
        steps.append({
            "line": 5,
            "desc": f"Mark node '{u}' as visited.",
            "currentNode": u,
            "neighborNode": None,
            "distances": serialize_dist(dist),
            "parent": prev.copy(),
            "visited": list(visited),
            "queue": serialize_stack(stack)
        })
        
        if u == end:
            steps.append({
                "line": 6,
                "desc": f"Node '{u}' is the destination! DFS path exploration completes.",
                "currentNode": u,
                "neighborNode": None,
                "distances": serialize_dist(dist),
                "parent": prev.copy(),
                "visited": list(visited),
                "queue": serialize_stack(stack)
            })
            break
            
        # Reverse neighbor order to process in regular ordering when popping
        neighbors = sorted(adj[u], key=lambda x: x[0], reverse=True)
        for v, w, edge_id in neighbors:
            steps.append({
                "line": 7,
                "desc": f"Examine adjacent edge '{u}' -> '{v}'.",
                "currentNode": u,
                "neighborNode": v,
                "distances": serialize_dist(dist),
                "parent": prev.copy(),
                "visited": list(visited),
                "queue": serialize_stack(stack)
            })
            
            steps.append({
                "line": 8,
                "desc": f"Check if neighbor '{v}' is already visited.",
                "currentNode": u,
                "neighborNode": v,
                "distances": serialize_dist(dist),
                "parent": prev.copy(),
                "visited": list(visited),
                "queue": serialize_stack(stack)
            })
            
            if v not in visited:
                prev[v] = u
                dist[v] = d_u + w
                stack.append((v, path_to_u + [v], d_u + w))
                
                steps.append({
                    "line": 9,
                    "desc": f"Update temporary parent of '{v}' to '{u}' and path cost to {dist[v]}.",
                    "currentNode": u,
                    "neighborNode": v,
                    "distances": serialize_dist(dist),
                    "parent": prev.copy(),
                    "visited": list(visited),
                    "queue": serialize_stack(stack)
                })
                
                steps.append({
                    "line": 10,
                    "desc": f"Push '{v}' onto stack along with current cumulative path: {path_to_u + [v]}.",
                    "currentNode": u,
                    "neighborNode": v,
                    "distances": serialize_dist(dist),
                    "parent": prev.copy(),
                    "visited": list(visited),
                    "queue": serialize_stack(stack)
                })
            else:
                steps.append({
                    "line": 8,
                    "desc": f"Node '{v}' is already visited. Do not push to stack.",
                    "currentNode": u,
                    "neighborNode": v,
                    "distances": serialize_dist(dist),
                    "parent": prev.copy(),
                    "visited": list(visited),
                    "queue": serialize_stack(stack)
                })
                
    path = []
    if u == end:
        path = path_to_u
        total_dist = d_u
    else:
        total_dist = float('inf')
        
    return path, total_dist, steps

# --- FLASK ENDPOINTS ---

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/presets", methods=["GET"])
def get_presets():
    return jsonify(PRESET_GRAPHS)

@app.route("/api/graphs", methods=["GET"])
def get_custom_graphs():
    graphs = database.get_graphs()
    return jsonify(graphs)

@app.route("/api/graphs", methods=["POST"])
def save_custom_graph():
    data = request.json
    name = data.get("name", "Unnamed Graph")
    graph_data = data.get("graph", {})
    
    inserted_id = database.save_graph(name, graph_data)
    return jsonify({"success": True, "id": inserted_id, "message": "Graph saved successfully!"})

@app.route("/api/graphs/<int:graph_id>", methods=["DELETE"])
def delete_custom_graph(graph_id):
    database.delete_graph(graph_id)
    return jsonify({"success": True, "message": "Graph deleted successfully!"})

@app.route("/api/solve", methods=["POST"])
def solve():
    data = request.json
    graph_data = data.get("graph", {})
    start = data.get("source")
    end = data.get("destination")
    algo = data.get("algorithm", "dijkstra")
    
    nodes = graph_data.get("nodes", {})
    edges = graph_data.get("edges", [])
    
    if start not in nodes or end not in nodes:
        return jsonify({"error": "Invalid source or destination node ID"}), 400
        
    # Build adjacency list
    adj = {node_id: [] for node_id in nodes}
    for edge in edges:
        u = edge["from"]
        v = edge["to"]
        w = float(edge["weight"])
        directed = edge.get("directed", False)
        
        if u in adj and v in adj:
            adj[u].append((v, w, edge.get("id")))
            if not directed:
                adj[v].append((u, w, edge.get("id")))
                
    # Solve based on selected algorithm
    if algo == "dijkstra":
        path, total_dist, steps = dijkstra_trace(nodes, adj, start, end)
    elif algo == "astar":
        path, total_dist, steps = astar_trace(nodes, adj, start, end)
    elif algo == "bellman_ford":
        path, total_dist, steps = bellman_ford_trace(nodes, edges, start, end)
    elif algo == "bfs":
        path, total_dist, steps = bfs_trace(nodes, adj, start, end)
    elif algo == "dfs":
        path, total_dist, steps = dfs_trace(nodes, adj, start, end)
    else:
        return jsonify({"error": "Unknown pathfinding algorithm"}), 400
        
    return jsonify({
        "path": path,
        "distance": "Infinity" if total_dist == float('inf') else ("Negative Cycle" if total_dist == float('-inf') else total_dist),
        "steps": steps
    })

if __name__ == "__main__":
    app.run(debug=True)
