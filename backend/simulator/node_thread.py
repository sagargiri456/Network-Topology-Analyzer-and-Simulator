# backend/simulator/node_thread.py
# Represents a network device as a thread in the simulation.
import threading
import time

class NodeThread(threading.Thread):
    """
    A thread representing a network device (router or switch).
    It processes events from an input queue and sends data to other nodes.
    """
    def __init__(self, hostname, input_queue, output_queues, event_queue):
        super().__init__()
        self.hostname = hostname
        self.input_queue = input_queue
        self.output_queues = output_queues  # A dict mapping neighbor hostname to its queue
        self.event_queue = event_queue
        self.is_running = True
        self.is_paused = False
        self.log = []

    def run(self):
        """The main simulation loop for the node."""
        self.log.append(f"{self.hostname}: Simulation started.")
        while self.is_running:
            if self.is_paused:
                time.sleep(1)
                continue
            
            # Process events from the event queue
            try:
                event = self.event_queue.get_nowait()
                self.handle_event(event)
            except:
                pass # No events to process
                
            # Simulate processing of packets
            try:
                packet = self.input_queue.get_nowait()
                self.log.append(f"{self.hostname} received packet: {packet}")
                # Simple forwarding simulation: forward to all neighbors
                for neighbor, queue in self.output_queues.items():
                    self.log.append(f"{self.hostname} forwarding packet to {neighbor}")
                    queue.put(packet)
            except:
                pass # No packets in the queue
            
            time.sleep(0.1) # Simulate network latency

    def handle_event(self, event):
        """Handles simulation events like pause, resume, link failure."""
        if event['type'] == 'pause':
            self.is_paused = True
            self.log.append(f"{self.hostname} is PAUSED.")
        elif event['type'] == 'resume':
            self.is_paused = False
            self.log.append(f"{self.hostname} is RESUMED.")
        elif event['type'] == 'link_failure':
            if self.hostname in event['targets']:
                self.is_running = False
                self.log.append(f"{self.hostname} link failure detected. Shutting down.")
        
    def stop(self):
        """Stops the simulation thread gracefully."""
        self.is_running = False
