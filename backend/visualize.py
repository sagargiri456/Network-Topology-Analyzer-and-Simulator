# backend/visualize.py
# Uses PyVis to generate an interactive HTML visualization of the network graph.
import networkx as nx
from pyvis.network import Network

def generate_html_visual(graph: nx.Graph, file_path: str):
    """
    Generates an interactive HTML visualization of the network graph.
    
    Args:
        graph (nx.Graph): The networkx graph to visualize.
        file_path (str): The path to save the HTML file.
    """
    net = Network(height="750px", width="100%", bgcolor="#222222", font_color="white", notebook=True, cdn_resources='local')
    
    for node in graph.nodes():
        device_type = graph.nodes[node].get('device_type', 'unknown')
        color = ""
        if device_type == 'router':
            color = "#ff6f69"
        elif device_type == 'switch':
            color = "#88d8b0"
        else:
            color = "#ffcc5c"
            
        net.add_node(node, title=node, label=node, color=color)
    
    for u, v, d in graph.edges(data=True):
        net.add_edge(u, v, title=d['link'].source + " - " + d['link'].target, value=d['link'].bandwidth)

    net.show(file_path, notebook=False)
