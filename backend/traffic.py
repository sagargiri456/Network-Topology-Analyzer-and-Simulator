# backend/traffic.py
# Handles traffic simulation and load balancing recommendations.
from models import Topology
import networkx as nx
from typing import Dict, List

def calculate_utilization(graph: nx.Graph, traffic_load: Dict[str, float]) -> List[Dict]:
    """
    Calculates link utilization based on a given traffic load.
    
    Args:
        graph (nx.Graph): The networkx graph of the topology.
        traffic_load (Dict[str, float]): A dict of {'link_id': load_in_mbps}.
    
    Returns:
        List[Dict]: A list of reports for each link.
    """
    reports = []
    for u, v, data in graph.edges(data=True):
        link_id = f"{u}-{v}"
        bandwidth = data['link'].bandwidth
        load = traffic_load.get(link_id, 0)
        utilization = (load / bandwidth) * 100
        
        reports.append({
            "link": link_id,
            "bandwidth_mbps": bandwidth,
            "load_mbps": load,
            "utilization_pct": f"{utilization:.2f}"
        })
    return reports

def get_load_balancing_recommendations(utilization_report: List[Dict]) -> List[str]:
    """
    Generates load balancing recommendations based on high link utilization.
    
    Args:
        utilization_report (List[Dict]): The report from calculate_utilization.
    
    Returns:
        List[str]: A list of recommendations.
    """
    recommendations = []
    for report in utilization_report:
        if float(report["utilization_pct"]) > 80.00:
            recommendations.append(
                f"Link {report['link']} is at {report['utilization_pct']}% utilization. "
                "Consider activating a secondary path or implementing load balancing protocols."
            )
    return recommendations
