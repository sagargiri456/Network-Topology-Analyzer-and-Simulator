# backend/config_parser.py
# Parses Cisco-like configuration files to extract device and interface information.
import re
from models import Device, Interface
from typing import List

def parse_config_file(file_path: str) -> Device:
    """
    Parses a single Cisco-like configuration file and returns a Device object.
    
    Args:
        file_path (str): The path to the configuration file.
    
    Returns:
        Device: A Device object representing the parsed device.
    """
    try:
        with open(file_path, 'r') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: Configuration file not found at {file_path}")
        return None

    hostname_match = re.search(r'hostname\s+(\S+)', content)
    hostname = hostname_match.group(1) if hostname_match else 'unknown'
    device_type = 'router'  # Assuming router for now, can be expanded

    interface_sections = re.findall(r'interface\s+(\S+)\s*\n(.*?)(?=\ninterface|\nrouter|\n!)', content, re.DOTALL)

    interfaces = []
    for section_name, section_content in interface_sections:
        ip_match = re.search(r'ip address\s+([\d.]+)\s+([\d.]+)', section_content)
        if ip_match:
            interfaces.append(Interface(
                name=section_name,
                ip_address=ip_match.group(1),
                subnet_mask=ip_match.group(2)
            ))
    
    return Device(hostname=hostname, device_type=device_type, interfaces=interfaces)
