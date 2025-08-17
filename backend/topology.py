# backend/topology.py
# Builds a networkx graph from a list of devices and their configurations.
import networkx as nx
from models import Topology, Device, Link
from typing import List, Dict

def build_topology_graph(devices: List[Device]) -> nx.Graph:
    """
    Builds a networkx graph representing the network topology.
    
    Args:
        devices (List[Device]): A list of Device objects.
    
    Returns:
        nx.Graph: A networkx graph.
    """
    G = nx.Graph()
    device_map = {d.hostname: d for d in devices}

    for device in devices:
        G.add_node(device.hostname, device_type=device.device_type, interfaces=device.interfaces)
    
    # Simple link discovery: Check for same subnet on different devices
    # This is a basic heuristic; a real-world tool would use discovery protocols.
    for i in range(len(devices)):
        for j in range(i + 1, len(devices)):
            dev1 = devices[i]
            dev2 = devices[j]
            
            for iface1 in dev1.interfaces:
                for iface2 in dev2.interfaces:
                    # Check if IP addresses are in the same subnet
                    if is_same_subnet(iface1.ip_address, iface1.subnet_mask, iface2.ip_address):
                        G.add_edge(dev1.hostname, dev2.hostname, link=Link(source=iface1.name, target=iface2.name))
    
    return G

def is_same_subnet(ip1: str, mask: str, ip2: str) -> bool:
    """Checks if two IP addresses are in the same subnet."""
    ip1_parts = [int(x) for x in ip1.split('.')]
    ip2_parts = [int(x) for x in ip2.split('.')]
    mask_parts = [int(x) for x in mask.split('.')]
    
    for i in range(4):
        if (ip1_parts[i] & mask_parts[i]) != (ip2_parts[i] & mask_parts[i]):
            return False
    return True

def is_hierarchical(graph: nx.Graph) -> bool:
    """
    Checks if the network topology is hierarchical.
    This is a simplified check. A more robust check would involve
    analyzing device roles and layers.
    """
    # A simple way to check for hierarchy is to ensure there are no cycles.
    # A directed acyclic graph (DAG) is hierarchical.
    # However, a network graph is undirected. We can check for bridges.
    if len(list(nx.bridges(graph))) == nx.number_of_edges(graph):
        return True # A simple tree structure is hierarchical
    return False
