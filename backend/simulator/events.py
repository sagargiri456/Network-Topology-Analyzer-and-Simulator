# backend/simulator/events.py
# Defines event types for the network simulator.
from enum import Enum

class EventType(Enum):
    """
    Enum for simulation event types.
    """
    PAUSE = 'pause'
    RESUME = 'resume'
    LINK_FAILURE = 'link_failure'
    TRAFFIC_INJECTION = 'traffic_injection'

def create_event(event_type: EventType, data: dict = {}) -> dict:
    """
    Creates an event dictionary for the simulator.
    
    Args:
        event_type (EventType): The type of event.
        data (dict): A dictionary of event-specific data.
    
    Returns:
        dict: The formatted event dictionary.
    """
    return {
        'type': event_type.value,
        'data': data
    }
