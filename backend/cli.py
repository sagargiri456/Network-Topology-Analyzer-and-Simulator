# backend/cli.py
# Command-line interface for the network simulator.
import click
import os
import zipfile
import shutil
from config_parser import parse_config_file
from topology import build_topology_graph
from validation import validate_topology
from visualize import generate_html_visual
from traffic import calculate_utilization, get_load_balancing_recommendations
import json

@click.group()
def cli():
    """A command-line tool for network topology analysis and simulation."""
    pass

@cli.command()
@click.argument('zip_file_path', type=click.Path(exists=True))
@click.option('--output-html', default='../frontend/topology.html', help='Path to save the visualization HTML file.')
def build(zip_file_path, output_html):
    """
    Builds a network topology from a ZIP file of config dumps.
    """
    click.echo(f"Building topology from {zip_file_path}...")
    
    UPLOAD_FOLDER = 'uploads'
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    
    extract_folder = os.path.join(UPLOAD_FOLDER, 'extracted')
    if os.path.exists(extract_folder):
        shutil.rmtree(extract_folder)
    os.makedirs(extract_folder)
    
    with zipfile.ZipFile(zip_file_path, 'r') as zip_ref:
        zip_ref.extractall(extract_folder)
    
    config_files = []
    for root, dirs, files in os.walk(extract_folder):
        for f in files:
            if f.endswith('.dump'):
                config_files.append(os.path.join(root, f))
    
    devices = [parse_config_file(f) for f in config_files]
    graph = build_topology_graph(devices)
    
    # Generate and save the PyVis visualization
    generate_html_visual(graph, output_html)
    
    click.echo(f"Topology built successfully! Visualization saved to {output_html}.")

@cli.command()
@click.argument('zip_file_path', type=click.Path(exists=True))
def validate(zip_file_path):
    """
    Validates a network topology from a ZIP file.
    """
    click.echo("Validating topology...")
    
    UPLOAD_FOLDER = 'uploads'
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    
    extract_folder = os.path.join(UPLOAD_FOLDER, 'extracted')
    if os.path.exists(extract_folder):
        shutil.rmtree(extract_folder)
    os.makedirs(extract_folder)
    
    with zipfile.ZipFile(zip_file_path, 'r') as zip_ref:
        zip_ref.extractall(extract_folder)
    
    config_files = []
    for root, dirs, files in os.walk(extract_folder):
        for f in files:
            if f.endswith('.dump'):
                config_files.append(os.path.join(root, f))
    
    devices = [parse_config_file(f) for f in config_files]
    graph = build_topology_graph(devices)
    
    report = validate_topology(graph, devices)
    click.echo(json.dumps(report, indent=2))
    
@cli.command()
@click.argument('zip_file_path', type=click.Path(exists=True))
def recommend(zip_file_path):
    """
    Provides load balancing recommendations for a network topology.
    """
    click.echo("Generating load balancing recommendations...")
    
    UPLOAD_FOLDER = 'uploads'
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    
    extract_folder = os.path.join(UPLOAD_FOLDER, 'extracted')
    if os.path.exists(extract_folder):
        shutil.rmtree(extract_folder)
    os.makedirs(extract_folder)
    
    with zipfile.ZipFile(zip_file_path, 'r') as zip_ref:
        zip_ref.extractall(extract_folder)
    
    config_files = []
    for root, dirs, files in os.walk(extract_folder):
        for f in files:
            if f.endswith('.dump'):
                config_files.append(os.path.join(root, f))
    
    devices = [parse_config_file(f) for f in config_files]
    graph = build_topology_graph(devices)

    # Simplified traffic model for demonstration
    traffic_load = {}
    
    from traffic import calculate_utilization, get_load_balancing_recommendations
    
    util_report = calculate_utilization(graph, traffic_load)
    recommendations = get_load_balancing_recommendations(util_report)

    click.echo(json.dumps({"utilization_report": util_report, "recommendations": recommendations}, indent=2))

if __name__ == '__main__':
    cli()
