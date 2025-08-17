# backend/app.py
# Flask backend with API endpoints for the network simulator.
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import zipfile
import shutil
import networkx as nx

from config_parser import parse_config_file
from topology import build_topology_graph
from validation import validate_topology
from visualize import generate_html_visual
from simulator.node_thread import NodeThread
from simulator.ipc import create_queues
from simulator.events import create_event, EventType
from typing import List

app = Flask(__name__)
CORS(app)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Global state for the running simulation
simulator_threads = []
node_queues = {}
event_queue = {}
global_graph = None
global_devices = []

@app.route('/upload-configs', methods=['POST'])
def upload_configs():
    """
    API to upload a zip file of config dumps, parse them, and build the topology.
    """
    global global_graph, global_devices
    
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    if file and file.filename.endswith('.zip'):
        zip_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(zip_path)
        
        # Unzip the file
        extract_folder = os.path.join(UPLOAD_FOLDER, 'extracted')
        if os.path.exists(extract_folder):
            shutil.rmtree(extract_folder)
        os.makedirs(extract_folder)
        
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_folder)
        
        # Parse config files
        config_files = []
        for root, dirs, files in os.walk(extract_folder):
            for f in files:
                if f.endswith('.dump'):
                    config_files.append(os.path.join(root, f))
        
        global_devices = [parse_config_file(f) for f in config_files]
        global_graph = build_topology_graph(global_devices)
        
        # Generate and save the PyVis visualization
        viz_dir = os.path.join(os.path.dirname(__file__), '..', 'frontend')
        viz_dir = os.path.abspath(viz_dir)
        os.makedirs(viz_dir, exist_ok=True)
        viz_path = os.path.join(viz_dir, 'topology.html')
        generate_html_visual(global_graph, viz_path)

        return jsonify({"message": "Topology built successfully!", "topology_html": "topology.html"})
    
    return jsonify({"error": "Invalid file type"}), 400

@app.route('/validate', methods=['GET'])
def validate():
    """API to run validation checks on the current topology."""
    if not global_graph or not global_devices:
        return jsonify({"error": "Topology not built. Please upload configs first."}), 400
    
    validation_report = validate_topology(global_graph, global_devices)
    return jsonify(validation_report)

@app.route('/simulate', methods=['POST'])
def simulate():
    """API to control the network simulation (start, pause, resume, inject failure)."""
    global simulator_threads, node_queues, event_queue, global_graph
    
    if not global_graph:
        return jsonify({"error": "Topology not built. Please upload configs first."}), 400
        
    action = request.json.get('action')
    
    if action == 'start':
        if simulator_threads:
            return jsonify({"message": "Simulation is already running."}), 200
        
        node_queues = create_queues(global_graph.nodes())
        event_queue = create_queues(global_graph.nodes())
        
        # Start a thread for each node
        for node in global_graph.nodes():
            neighbors = list(global_graph.neighbors(node))
            output_queues = {neighbor: node_queues[neighbor] for neighbor in neighbors}
            thread = NodeThread(node, node_queues[node], output_queues, event_queue[node])
            simulator_threads.append(thread)
            thread.start()
            
        return jsonify({"message": "Simulation started."})
    
    elif action == 'pause':
        for node in global_graph.nodes():
            event_queue[node].put(create_event(EventType.PAUSE))
        return jsonify({"message": "Simulation paused."})
        
    elif action == 'resume':
        for node in global_graph.nodes():
            event_queue[node].put(create_event(EventType.RESUME))
        return jsonify({"message": "Simulation resumed."})
        
    elif action == 'inject_failure':
        targets = request.json.get('targets', [])
        for node in targets:
            if node in global_graph.nodes():
                event_queue[node].put(create_event(EventType.LINK_FAILURE, {'targets': targets}))
        return jsonify({"message": f"Injected link failure on {', '.join(targets)}."})
    
    return jsonify({"error": "Invalid simulation action."}), 400

@app.route('/recommend', methods=['GET'])
def recommend():
    """API to get load balancing recommendations."""
    if not global_graph:
        return jsonify({"error": "Topology not built. Please upload configs first."}), 400
    
    # Simple traffic model for demonstration
    traffic_load = {}
    if nx.has_path(global_graph, 'R1', 'R3'):
        path = nx.shortest_path(global_graph, 'R1', 'R3')
        for i in range(len(path) - 1):
            link = f"{path[i]}-{path[i+1]}"
            traffic_load[link] = 800  # 800 Mbps traffic on the path
            
    from traffic import calculate_utilization, get_load_balancing_recommendations
    
    util_report = calculate_utilization(global_graph, traffic_load)
    recommendations = get_load_balancing_recommendations(util_report)
    
    return jsonify({
        "utilization_report": util_report,
        "recommendations": recommendations
    })

@app.route('/logs', methods=['GET'])
def get_logs():
    """API to retrieve logs from all running simulator threads."""
    logs = {}
    for thread in simulator_threads:
        logs[thread.hostname] = thread.log
    return jsonify(logs)

@app.route('/<path:path>')
def serve_frontend(path):
    """Serves static files for the frontend."""
    return send_from_directory('frontend', path)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')
