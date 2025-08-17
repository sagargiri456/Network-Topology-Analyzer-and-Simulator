# backend/validation.py
# Performs various network configuration validation checks.
import networkx as nx
from models import Topology, Device
from typing import List, Dict

def validate_topology(graph: nx.Graph, devices: List[Device]) -> Dict[str, List[str]]:
    """
    Validates the network topology for various configuration issues.
    
    Args:
        graph (nx.Graph): The networkx graph of the topology.
        devices (List[Device]): The list of device objects.
    
    Returns:
        Dict[str, List[str]]: A dictionary of validation issues.
    """
    reports = {
        "duplicate_ips": [],
        "mtu_mismatches": [],
        "network_loops": [],
        "missing_components": [],
        "protocol_recommendations": []
    }
    
    # 1. Duplicate IP addresses
    all_ips = {}
    for device in devices:
        for iface in device.interfaces:
            if iface.ip_address in all_ips:
                reports["duplicate_ips"].append(
                    f"Duplicate IP: {iface.ip_address} on {device.hostname} and {all_ips[iface.ip_address]}"
                )
            else:
                all_ips[iface.ip_address] = device.hostname
    
    # 2. Network loops (cycles)
    try:
        if nx.find_cycle(graph):
            reports["network_loops"].append("A network loop (cycle) was detected.")
    except nx.NetworkXNoCycle:
        pass  # No cycle found, which is good.

    # 3. Protocol recommendations (BGP vs. OSPF)
    if len(devices) > 2 and not nx.is_connected(graph):
        reports["protocol_recommendations"].append(
            "The network is not fully connected. Consider using BGP for inter-AS routing if this is intentional, or OSPF for single-AS internal routing."
        )

    # 4. Missing components (simplified check)
    all_hosts = [d.hostname for d in devices]
    for device in devices:
        for iface in device.interfaces:
            # Assuming connected_to field from problem statement
            if iface.connected_to and iface.connected_to not in all_hosts:
                 reports["missing_components"].append(
                     f"Missing component: {iface.connected_to} referenced by {iface.name} on {device.hostname} was not found."
                 )
    
    # 5. MTU Mismatches (simplified check)
    for u, v, data in graph.edges(data=True):
        u_ifaces = next(d.interfaces for d in devices if d.hostname == u)
        v_ifaces = next(d.interfaces for d in devices if d.hostname == v)
        
        # This part requires a more complex model to know which specific interfaces are linked.
        # A simple approximation: if any interfaces on the two connected devices have different MTUs, report it.
        if u_ifaces and v_ifaces and u_ifaces[0].mtu != v_ifaces[0].mtu:
            reports["mtu_mismatches"].append(
                f"MTU mismatch detected between {u} and {v}."
            )

    return reports
