# backend/simulator/ipc.py
# Uses multiprocessing.Queue for simple inter-process communication.
from multiprocessing import Queue

def create_queues(node_names: list) -> dict:
    """
    Creates a communication queue for each node in the network.
    
    Args:
        node_names (list): A list of hostnames.
    
    Returns:
        dict: A dictionary where keys are hostnames and values are Queue objects.
    """
    queues = {name: Queue() for name in node_names}
    return queues
