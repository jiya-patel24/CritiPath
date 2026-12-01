#!/usr/bin/env python3
"""
CritiPath Backend Adapter & Web Server
---------------------------------------
Acts as the bridge between the browser dashboard and the 16-bit Turbo C++ engine.
Serves static dashboard files from ./dashboard/ and provides JSON API endpoints:
  - GET  /api/status   : Verifies DOSBox and ENGINE.EXE readiness
  - POST /api/analyze  : Serializes graph to GRAPH.TXT, invokes DOSBox, parses RESULT.TXT
  - GET  /api/log      : Returns contents of LOG.TXT
  - GET  /api/sample   : Returns the standard campus demo graph
"""

import sys
import os
import json
import time
import ctypes
import shutil
import subprocess
import threading
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

import analytics

# Resolve paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DASHBOARD_DIR = os.path.join(BASE_DIR, 'dashboard')
BACKEND_DIR = os.path.join(BASE_DIR, 'backend')

def get_short_path(path):
    """Obtain 8.3 short path on Windows to avoid issues in DOSBox."""
    if os.name == 'nt':
        buf = ctypes.create_unicode_buffer(500)
        res = ctypes.windll.kernel32.GetShortPathNameW(path, buf, 500)
        if res > 0:
            return buf.value
    return path

SHORT_BACKEND_DIR = get_short_path(BACKEND_DIR)

def find_dosbox():
    """Locate DOSBox executable."""
    candidates = [
        r"C:\TURBOC3\Turbo C++\DOSBox-0.74\DOSBox.exe",
        r"C:\Program Files (x86)\DOSBox-0.74\DOSBox.exe",
        r"C:\Program Files\DOSBox-0.74\DOSBox.exe",
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c
    which = shutil.which("dosbox")
    if which:
        return which
    return None

DOSBOX_EXE = find_dosbox()
ENGINE_EXE_PATH = os.path.join(BACKEND_DIR, "ENGINE.EXE")

# Execution lock: Turbo C++ ENGINE.EXE relies on local GRAPH.TXT and writes RESULT.TXT.
# Serializing requests guarantees zero file collisions between concurrent requests.
ENGINE_LOCK = threading.Lock()

def parse_result_txt(text):
    """
    Parses RESULT.TXT produced by ENGINE.CPP.
    Format is plain text with space-separated KEY value... pairs.
    """
    data = {
        "status": "UNKNOWN",
        "command": "",
        "path": None,
        "cost": None,
        "steps": None,
        "nearest": None,
        "before": None,
        "after": None,
        "impact": None,
        "criticalNodes": [],
        "bridges": [],
        "message": ""
    }

    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    for line in lines:
        parts = line.split()
        if not parts:
            continue
        key = parts[0].upper()
        vals = parts[1:]

        if key == "STATUS":
            data["status"] = vals[0].upper() if vals else "UNKNOWN"
        elif key == "COMMAND":
            data["command"] = vals[0].upper() if vals else ""
        elif key == "MESSAGE":
            data["message"] = " ".join(vals)
        elif key == "PATH":
            if vals and vals[0].upper() == "NONE":
                data["path"] = []
            else:
                data["path"] = [int(v) for v in vals if v.lstrip("-").isdigit()]
        elif key == "COST":
            try:
                data["cost"] = float(vals[0]) if vals else None
            except ValueError:
                data["cost"] = None
        elif key == "STEPS":
            try:
                data["steps"] = int(float(vals[0])) if vals else None
            except ValueError:
                data["steps"] = None
        elif key == "NEAREST":
            if vals and vals[0].upper() == "NONE":
                data["nearest"] = None
            else:
                try:
                    data["nearest"] = int(vals[0])
                except ValueError:
                    data["nearest"] = None
        elif key == "BEFORE":
            if vals and vals[0].upper() == "NONE":
                data["before"] = []
            else:
                data["before"] = [int(v) for v in vals if v.lstrip("-").isdigit()]
        elif key == "AFTER":
            if vals and vals[0].upper() == "NONE":
                data["after"] = []
            else:
                data["after"] = [int(v) for v in vals if v.lstrip("-").isdigit()]
        elif key == "IMPACT":
            try:
                data["impact"] = int(vals[0]) if vals else None
            except ValueError:
                data["impact"] = None
        elif key == "CRITICAL_NODES":
            if vals and vals[0].upper() == "NONE":
                data["criticalNodes"] = []
            else:
                data["criticalNodes"] = [int(v) for v in vals if v.lstrip("-").isdigit()]
        elif key == "BRIDGES":
            if vals and vals[0].upper() == "NONE":
                data["bridges"] = []
            else:
                data["bridges"] = vals

    return data

def run_engine_command(command, args):
    """
    Executes 'ENGINE <command> <args>' through DOSBox headless.
    Returns (success, parsed_data, raw_text, execution_ms, log_entry).
    """
    if not DOSBOX_EXE or not os.path.isfile(DOSBOX_EXE):
        return False, {"status": "ERROR", "message": "DOSBox executable not found"}, "", 0, ""

    if not os.path.isfile(ENGINE_EXE_PATH):
        return False, {"status": "ERROR", "message": "ENGINE.EXE not found in backend folder"}, "", 0, ""

    # Sanitize command and args
    cmd_upper = command.upper()
    valid_commands = ["ROUTE", "STEPS", "NEAREST", "BLOCK", "ISOLATE", "CRITICAL"]
    if cmd_upper not in valid_commands:
        return False, {"status": "ERROR", "message": f"Unsupported command: {command}"}, "", 0, ""

    clean_args = []
    for a in args:
        val_str = str(a).strip()
        if not val_str.lstrip("-").isdigit():
            return False, {"status": "ERROR", "message": f"Invalid integer argument: {a}"}, "", 0, ""
        clean_args.append(val_str)

    full_engine_cmd = f"ENGINE {cmd_upper} " + " ".join(clean_args)

    conf_content = f"""[sdl]
fullscreen=false
fulldouble=false
output=surface
autolock=false
waitonerror=false

[cpu]
core=dynamic
cputype=auto
cycles=max

[autoexec]
mount c {SHORT_BACKEND_DIR}
c:
{full_engine_cmd}
exit
"""
    conf_path = os.path.join(BACKEND_DIR, "_run.conf")
    with open(conf_path, "w") as f:
        f.write(conf_content)

    result_txt_path = os.path.join(BACKEND_DIR, "RESULT.TXT")
    log_txt_path = os.path.join(BACKEND_DIR, "LOG.TXT")

    # Remove previous RESULT.TXT to ensure we read fresh output
    if os.path.isfile(result_txt_path):
        try:
            os.remove(result_txt_path)
        except Exception:
            pass

    t0 = time.time()
    try:
        proc = subprocess.run(
            [DOSBOX_EXE, "-noconsole", "-conf", conf_path],
            capture_output=True,
            timeout=12
        )
    except subprocess.TimeoutExpired:
        return False, {"status": "ERROR", "message": "Engine execution timed out after 12 seconds in DOSBox"}, "", 12000, ""
    except Exception as e:
        return False, {"status": "ERROR", "message": f"Failed to execute DOSBox: {str(e)}"}, "", 0, ""
    finally:
        if os.path.isfile(conf_path):
            try:
                os.remove(conf_path)
            except Exception:
                pass

    exec_ms = int((time.time() - t0) * 1000)

    # Allow a brief moment for file handle flush on Windows
    for _ in range(30):
        if os.path.isfile(result_txt_path) and os.path.getsize(result_txt_path) > 0:
            break
        time.sleep(0.05)

    if not os.path.isfile(result_txt_path):
        return False, {"status": "ERROR", "message": "Engine completed but RESULT.TXT was not produced"}, "", exec_ms, ""

    try:
        with open(result_txt_path, "r", encoding="utf-8", errors="replace") as f:
            raw_result = f.read()
    except Exception as e:
        return False, {"status": "ERROR", "message": f"Could not read RESULT.TXT: {str(e)}"}, "", exec_ms, ""

    parsed = parse_result_txt(raw_result)

    # Get latest log entry
    last_log = ""
    if os.path.isfile(log_txt_path):
        try:
            with open(log_txt_path, "r", encoding="utf-8", errors="replace") as f:
                lines = f.readlines()
                if lines:
                    last_log = lines[-1].strip()
        except Exception:
            pass

    return (parsed["status"] == "OK"), parsed, raw_result, exec_ms, last_log

ENVIRONMENTS_DATA = {
    "campus": {
        "id": "campus",
        "name": "Campus Demo",
        "nodes": [
            {"id": 0, "label": "Main_Gate", "x": 100, "y": 200, "isTarget": False, "isEntrance": True},
            {"id": 1, "label": "Admin", "x": 280, "y": 210, "isTarget": False, "isEntrance": False},
            {"id": 2, "label": "Library", "x": 480, "y": 210, "isTarget": False, "isEntrance": False},
            {"id": 3, "label": "Canteen", "x": 520, "y": 80, "isTarget": True, "isEntrance": False},
            {"id": 4, "label": "Auditorium", "x": 350, "y": 320, "isTarget": False, "isEntrance": False},
            {"id": 5, "label": "Lab_A", "x": 700, "y": 200, "isTarget": True, "isEntrance": False},
            {"id": 6, "label": "Lab_B", "x": 600, "y": 320, "isTarget": False, "isEntrance": False},
            {"id": 7, "label": "Parking", "x": 300, "y": 80, "isTarget": False, "isEntrance": False}
        ],
        "edges": [
            {"from": 0, "to": 7, "cost": 50, "directed": 0, "blocked": False},
            {"from": 0, "to": 1, "cost": 70, "directed": 0, "blocked": False},
            {"from": 1, "to": 7, "cost": 40, "directed": 0, "blocked": False},
            {"from": 1, "to": 2, "cost": 75, "directed": 0, "blocked": False},
            {"from": 1, "to": 4, "cost": 90, "directed": 0, "blocked": False},
            {"from": 7, "to": 3, "cost": 60, "directed": 0, "blocked": False},
            {"from": 3, "to": 2, "cost": 50, "directed": 0, "blocked": False},
            {"from": 3, "to": 5, "cost": 80, "directed": 0, "blocked": False},
            {"from": 2, "to": 5, "cost": 120, "directed": 0, "blocked": True},
            {"from": 2, "to": 6, "cost": 100, "directed": 0, "blocked": False},
            {"from": 4, "to": 6, "cost": 60, "directed": 0, "blocked": False}
        ]
    },
    "hospital": {
        "id": "hospital",
        "name": "Hospital Demo",
        "nodes": [
            {"id": 0, "label": "Main_Entrance", "x": 80, "y": 190, "isTarget": False, "isEntrance": True},
            {"id": 1, "label": "Reception", "x": 220, "y": 190, "isTarget": False, "isEntrance": False},
            {"id": 2, "label": "Waiting_Area", "x": 220, "y": 80, "isTarget": False, "isEntrance": False},
            {"id": 3, "label": "OPD", "x": 390, "y": 80, "isTarget": False, "isEntrance": False},
            {"id": 4, "label": "Emergency_Dept", "x": 390, "y": 190, "isTarget": True, "isEntrance": False},
            {"id": 5, "label": "Pharmacy", "x": 220, "y": 310, "isTarget": True, "isEntrance": False},
            {"id": 6, "label": "Diagnostics", "x": 550, "y": 80, "isTarget": False, "isEntrance": False},
            {"id": 7, "label": "Ward", "x": 700, "y": 130, "isTarget": False, "isEntrance": False},
            {"id": 8, "label": "Lift_Lobby", "x": 550, "y": 260, "isTarget": False, "isEntrance": False},
            {"id": 9, "label": "Cafeteria", "x": 390, "y": 310, "isTarget": False, "isEntrance": False}
        ],
        "edges": [
            {"from": 0, "to": 1, "cost": 15, "directed": 0, "blocked": False},
            {"from": 1, "to": 2, "cost": 10, "directed": 0, "blocked": False},
            {"from": 2, "to": 3, "cost": 15, "directed": 0, "blocked": False},
            {"from": 1, "to": 4, "cost": 25, "directed": 0, "blocked": False},
            {"from": 1, "to": 5, "cost": 20, "directed": 0, "blocked": False},
            {"from": 3, "to": 6, "cost": 20, "directed": 0, "blocked": False},
            {"from": 6, "to": 7, "cost": 25, "directed": 0, "blocked": False},
            {"from": 7, "to": 8, "cost": 10, "directed": 0, "blocked": False},
            {"from": 1, "to": 8, "cost": 30, "directed": 0, "blocked": False},
            {"from": 8, "to": 9, "cost": 20, "directed": 0, "blocked": False},
            {"from": 5, "to": 9, "cost": 25, "directed": 0, "blocked": False},
            {"from": 4, "to": 6, "cost": 15, "directed": 0, "blocked": False}
        ]
    },
    "mall": {
        "id": "mall",
        "name": "Mall Demo",
        "nodes": [
            {"id": 0, "label": "Main_Entrance", "x": 90, "y": 120, "isTarget": False, "isEntrance": True},
            {"id": 1, "label": "Info_Desk", "x": 220, "y": 120, "isTarget": False, "isEntrance": False},
            {"id": 2, "label": "Central_Atrium", "x": 350, "y": 180, "isTarget": False, "isEntrance": False},
            {"id": 3, "label": "Fashion_Store", "x": 480, "y": 80, "isTarget": False, "isEntrance": False},
            {"id": 4, "label": "Electronics", "x": 480, "y": 290, "isTarget": False, "isEntrance": False},
            {"id": 5, "label": "Supermarket", "x": 220, "y": 270, "isTarget": False, "isEntrance": False},
            {"id": 6, "label": "Food_Court", "x": 605, "y": 130, "isTarget": True, "isEntrance": False},
            {"id": 7, "label": "Cinema", "x": 715, "y": 200, "isTarget": False, "isEntrance": False},
            {"id": 8, "label": "Lift_Lobby", "x": 480, "y": 185, "isTarget": False, "isEntrance": False},
            {"id": 9, "label": "Parking_Entrance", "x": 90, "y": 270, "isTarget": True, "isEntrance": False}
        ],
        "edges": [
            {"from": 0, "to": 1, "cost": 15, "directed": 0, "blocked": False},
            {"from": 1, "to": 2, "cost": 15, "directed": 0, "blocked": False},
            {"from": 2, "to": 3, "cost": 20, "directed": 0, "blocked": False},
            {"from": 2, "to": 4, "cost": 25, "directed": 0, "blocked": False},
            {"from": 2, "to": 5, "cost": 30, "directed": 0, "blocked": False},
            {"from": 2, "to": 8, "cost": 15, "directed": 0, "blocked": False},
            {"from": 8, "to": 6, "cost": 25, "directed": 0, "blocked": False},
            {"from": 6, "to": 7, "cost": 20, "directed": 0, "blocked": False},
            {"from": 4, "to": 7, "cost": 35, "directed": 0, "blocked": False},
            {"from": 5, "to": 9, "cost": 25, "directed": 0, "blocked": False},
            {"from": 9, "to": 0, "cost": 40, "directed": 0, "blocked": False},
            {"from": 3, "to": 6, "cost": 30, "directed": 0, "blocked": False}
        ]
    }
}

class CritiPathRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DASHBOARD_DIR, **kwargs)

    def do_GET(self):
        parsed_url = urlparse(self.path)
        path = parsed_url.path

        if path == "/api/status":
            self.handle_api_status()
        elif path == "/api/log":
            self.handle_api_log()
        elif path == "/api/sample":
            self.handle_api_sample()
        elif path == "/api/environments":
            self.send_json(200, ENVIRONMENTS_DATA)
        else:
            # Fall back to static file server
            super().do_GET()

    def do_POST(self):
        parsed_url = urlparse(self.path)
        path = parsed_url.path

        if path == "/api/analyze":
            self.handle_api_analyze()
        elif path == "/api/multi-incident":
            self.handle_api_multi_incident()
        elif path == "/api/stress-test":
            self.handle_api_stress_test()
        elif path == "/api/recommend-links":
            self.handle_api_recommend_links()
        else:
            self.send_error(404, "Endpoint not found")

    def handle_api_status(self):
        engine_ready = bool(DOSBOX_EXE and os.path.isfile(DOSBOX_EXE) and os.path.isfile(ENGINE_EXE_PATH))
        
        last_log = ""
        log_path = os.path.join(BACKEND_DIR, "LOG.TXT")
        if os.path.isfile(log_path):
            try:
                with open(log_path, "r", encoding="utf-8", errors="replace") as f:
                    lines = f.readlines()
                    if lines:
                        last_log = lines[-1].strip()
            except Exception:
                pass

        resp = {
            "connected": True,
            "engineReady": engine_ready,
            "dosboxPath": DOSBOX_EXE,
            "enginePath": ENGINE_EXE_PATH,
            "backendDir": BACKEND_DIR,
            "lastLog": last_log
        }
        self.send_json(200, resp)

    def handle_api_log(self):
        log_path = os.path.join(BACKEND_DIR, "LOG.TXT")
        entries = []
        if os.path.isfile(log_path):
            try:
                with open(log_path, "r", encoding="utf-8", errors="replace") as f:
                    entries = [line.strip() for line in f if line.strip()]
            except Exception as e:
                self.send_json(500, {"error": f"Failed to read log: {str(e)}"})
                return
        self.send_json(200, {"entries": entries})

    def handle_api_sample(self):
        parsed_url = urlparse(self.path)
        qs = parse_qs(parsed_url.query)
        env_param = qs.get("env", ["campus"])[0].lower()
        
        if env_param == "all":
            self.send_json(200, ENVIRONMENTS_DATA)
            return

        sample_data = ENVIRONMENTS_DATA.get(env_param, ENVIRONMENTS_DATA["campus"])
        self.send_json(200, sample_data)

    def handle_api_analyze(self):
        content_length = int(self.headers.get("Content-Length", 0))
        if content_length == 0:
            self.send_json(400, {"status": "ERROR", "message": "Missing request body"})
            return

        try:
            body = json.loads(self.rfile.read(content_length).decode("utf-8"))
        except Exception as e:
            self.send_json(400, {"status": "ERROR", "message": f"Malformed JSON: {str(e)}"})
            return

        graph = body.get("graph", {})
        nodes = graph.get("nodes", [])
        edges = graph.get("edges", [])
        command = body.get("command", "")
        args = body.get("args", [])
        req_env = body.get("env", "campus")
        graph_version = body.get("graphVersion", 0)

        # Validate nodes count
        if not nodes:
            self.send_json(400, {"status": "ERROR", "message": "Graph is empty. Please add nodes."})
            return
        if len(nodes) > 20:
            self.send_json(400, {"status": "ERROR", "message": f"Graph has {len(nodes)} nodes; C++ engine supports at most 20 nodes."})
            return

        # Validate node ordering: 0, 1, 2, ... with NO gaps
        node_ids = [n.get("id") for n in nodes]
        if node_ids != list(range(len(nodes))):
            self.send_json(400, {"status": "ERROR", "message": f"Node IDs must be contiguous from 0 to {len(nodes)-1} with no gaps."})
            return

        # Filter edges for GRAPH.TXT
        # Note: If an edge is marked 'blocked' by the user permanently, it is excluded from GRAPH.TXT
        # If the operation is BLOCK simulation, the simulated blocked edge must exist in GRAPH.TXT!
        is_block_sim = (command.upper() == "BLOCK")

        graph_lines = []
        for n in nodes:
            lbl = str(n.get("label", f"Node_{n['id']}")).strip().replace(" ", "_")
            if not lbl:
                lbl = f"Node_{n['id']}"
            graph_lines.append(f"NODE {n['id']} {lbl}")

        for e in edges:
            # If edge is blocked permanently, skip it unless it's the edge being simulated in BLOCK
            if e.get("blocked", False):
                if is_block_sim and len(args) == 4 and ((e["from"] == int(args[2]) and e["to"] == int(args[3])) or (e["from"] == int(args[3]) and e["to"] == int(args[2]))):
                    # Include it so the engine can simulate removing it
                    pass
                else:
                    continue
            cost = float(e.get("cost", 1))
            directed = 1 if e.get("directed", 0) else 0
            graph_lines.append(f"EDGE {e['from']} {e['to']} {cost:g} {directed}")

        graph_text = "\n".join(graph_lines) + "\n"

        with ENGINE_LOCK:
            graph_path = os.path.join(BACKEND_DIR, "GRAPH.TXT")
            with open(graph_path, "w", encoding="utf-8") as f:
                f.write(graph_text)

            ok, parsed, raw_result, exec_ms, last_log = run_engine_command(command, args)

        resp = {
            "status": "OK" if ok else "ERROR",
            "command": command.upper(),
            "env": req_env,
            "graphVersion": graph_version,
            "parsed": parsed,
            "rawResult": raw_result,
            "executionMs": exec_ms,
            "lastLog": last_log,
            "message": parsed.get("message", "") if not ok else ""
        }
        self.send_json(200 if ok else 422, resp)

    def read_json_body(self):
        content_length = int(self.headers.get("Content-Length", 0))
        if content_length == 0:
            self.send_json(400, {"status": "ERROR", "message": "Missing request body"})
            return None
        try:
            data = json.loads(self.rfile.read(content_length).decode("utf-8"))
        except Exception as e:
            self.send_json(400, {"status": "ERROR", "message": f"Malformed JSON: {str(e)}"})
            return None
        if not isinstance(data, dict):
            self.send_json(400, {"status": "ERROR", "message": "Request body must be a JSON object."})
            return None
        return data

    def handle_api_multi_incident(self):
        body = self.read_json_body()
        if body is None:
            return
        graph = body.get("graph")
        ok, err = analytics.validate_graph_payload(graph)
        if not ok:
            self.send_json(400, {"status": "ERROR", "message": err})
            return

        failed_nodes = body.get("failedNodes", [])
        failed_edges = body.get("failedEdges", [])
        route_from = body.get("routeFrom")
        route_to = body.get("routeTo")
        reference_node = body.get("referenceNode")

        ok_mi, err_mi = analytics.validate_multi_incident_inputs(
            graph,
            failed_nodes=failed_nodes,
            failed_edges=failed_edges,
            route_from=route_from,
            route_to=route_to,
            reference_node=reference_node,
        )
        if not ok_mi:
            self.send_json(400, {"status": "ERROR", "message": err_mi})
            return

        t0 = time.time()
        try:
            result = analytics.analyze_multi_incident(
                graph,
                failed_nodes=failed_nodes or [],
                failed_edges=failed_edges or [],
                route_from=route_from,
                route_to=route_to,
                reference_node=reference_node
            )
        except Exception as e:
            self.send_json(500, {"status": "ERROR", "message": f"Analysis failed: {str(e)}"})
            return

        exec_ms = max(1, int((time.time() - t0) * 1000))
        self.send_json(200, {
            "status": "OK",
            "command": "MULTI_INCIDENT",
            "env": body.get("env", "campus"),
            "graphVersion": body.get("graphVersion", 0),
            "executionMs": exec_ms,
            "result": result
        })

    def handle_api_stress_test(self):
        body = self.read_json_body()
        if body is None:
            return
        graph = body.get("graph")
        ok, err = analytics.validate_graph_payload(graph)
        if not ok:
            self.send_json(400, {"status": "ERROR", "message": err})
            return

        t0 = time.time()
        try:
            result = analytics.run_stress_test(graph)
        except Exception as e:
            self.send_json(500, {"status": "ERROR", "message": f"Stress test failed: {str(e)}"})
            return

        exec_ms = max(1, int((time.time() - t0) * 1000))
        self.send_json(200, {
            "status": "OK",
            "command": "STRESS_TEST",
            "env": body.get("env", "campus"),
            "graphVersion": body.get("graphVersion", 0),
            "executionMs": exec_ms,
            "result": result
        })

    def handle_api_recommend_links(self):
        body = self.read_json_body()
        if body is None:
            return
        graph = body.get("graph")
        ok, err = analytics.validate_graph_payload(graph)
        if not ok:
            self.send_json(400, {"status": "ERROR", "message": err})
            return

        raw_top_k = body.get("topK")
        top_k = 5 if raw_top_k is None else raw_top_k
        ok_k, err_k = analytics.validate_top_k(top_k)
        if not ok_k:
            self.send_json(400, {"status": "ERROR", "message": err_k})
            return

        t0 = time.time()
        try:
            result = analytics.recommend_redundant_links(graph, top_k=top_k)
        except Exception as e:
            self.send_json(500, {"status": "ERROR", "message": f"Recommendation failed: {str(e)}"})
            return

        exec_ms = max(1, int((time.time() - t0) * 1000))
        self.send_json(200, {
            "status": "OK",
            "command": "RECOMMEND_LINKS",
            "env": body.get("env", "campus"),
            "graphVersion": body.get("graphVersion", 0),
            "executionMs": exec_ms,
            "result": result
        })

    def send_json(self, code, payload):
        data = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(data)

def run_server(port=8000):
    server_address = ("", port)
    httpd = HTTPServer(server_address, CritiPathRequestHandler)
    print(f"CritiPath Server running on http://localhost:{port}/")
    print(f"Static directory: {DASHBOARD_DIR}")
    print(f"Backend directory: {BACKEND_DIR}")
    print(f"DOSBox executable: {DOSBOX_EXE}")
    print(f"ENGINE.EXE exists: {os.path.isfile(ENGINE_EXE_PATH)}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server.")
        httpd.server_close()

if __name__ == "__main__":
    port = 8000
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        port = int(sys.argv[1])
    run_server(port)
