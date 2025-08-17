# backend/models.py
# Pydantic models for data validation and structured representation.
from pydantic import BaseModel
from typing import List, Dict, Optional

class Interface(BaseModel):
    """Represents a network interface on a device."""
    name: str
    ip_address: str
    subnet_mask: str
    mtu: Optional[int] = 1500  # Default MTU for most Ethernet networks
    connected_to: Optional[str] = None # Name of the connected interface

class Device(BaseModel):
    """Represents a network device (router, switch, endpoint)."""
    hostname: str
    device_type: str  # e.g., 'router', 'switch', 'endpoint'
    interfaces: List[Interface] = []

class Link(BaseModel):
    """Represents a network link between two devices."""
    source: str
    target: str
    bandwidth: Optional[int] = 1000  # Default bandwidth in Mbps
    utilization: Optional[float] = 0.0

class Topology(BaseModel):
    """Represents the complete network topology."""
    devices: List[Device] = []
    links: List[Link] = []
    is_hierarchical: bool = False
