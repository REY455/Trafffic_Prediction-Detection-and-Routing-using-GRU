import os
from flask import Flask, request, jsonify, render_template, send_from_directory
import numpy as np
from keras._tf_keras.keras.models import load_model
from datetime import datetime
import heapq
import networkx as nx
import matplotlib.pyplot as plt
import uuid

# Initialize the Flask app
app = Flask(__name__)

# Directory to store graph images
GRAPH_PATH = os.path.join(os.getcwd(), 'static/graphs')
os.makedirs(GRAPH_PATH, exist_ok=True)

# Load trained models for traffic prediction (assumed models exist at these paths)
model_j1 = load_model('junction_models/j1.keras')
model_j2 = load_model('junction_models/j2.keras')
model_j3 = load_model('junction_models/j3.keras')
model_j4 = load_model('junction_models/j4.keras')

# Example data for junction traffic normalization
means = {'j1': 120, 'j2': 130, 'j3': 150, 'j4': 140}
stds = {'j1': 40, 'j2': 45, 'j3': 50, 'j4': 48}

# Function to normalize and denormalize traffic data
def normalize(data, mean, std):
    return (data - mean) / std


def denormalize(data, mean, std):
    return (data * std) + mean

# Traffic prediction function
def predict_traffic_density(date_str, time_str):
    try:
        date_obj = datetime.strptime(date_str, '%Y-%m-%d')
        time_obj = datetime.strptime(time_str, '%H:%M')
    except ValueError:
        raise ValueError('Invalid date or time format. Use YYYY-MM-DD for date and HH:MM for time.')

    time_minutes = time_obj.hour * 60 + time_obj.minute
    day_of_week = date_obj.weekday()
    input_data = np.array([time_minutes, day_of_week])

    traffic_density = {}
    for junction in ['j1', 'j2', 'j3', 'j4']:
        normalized_data = normalize(input_data, means[junction], stds[junction]).reshape(1, 2, 1)
        model = {'j1': model_j1, 'j2': model_j2, 'j3': model_j3, 'j4': model_j4}[junction]
        prediction = model.predict(normalized_data)
        predicted_vehicle_count = denormalize(prediction[0][0], means[junction], stds[junction])
        traffic_density[junction] = int(predicted_vehicle_count)

    return traffic_density

# Graph plotting function
def plot_graph(graph, traffic_density, routes=None):
    G = nx.Graph()

    # Add locations and junctions as nodes with positions
    locations = {
        "college": [12.97646, 77.6156],
        "bus_stand": [12.9616, 77.6046],
        "home": [12.97376, 77.5748],
        "hospital": [12.99152, 77.5910]
    }
    junctions = {
        "j1": [12.9756, 77.5896],
        "j2": [12.97605, 77.6039],
        "j3": [12.99093, 77.6052],
        "j4": [12.96467, 77.5894]
    }

    # Combine both locations and junctions
    nodes = {**locations, **junctions}

    for location, coord in nodes.items():
        G.add_node(location, pos=coord)

    # Add edges between nodes based on graph
    for node, neighbors in graph.items():
        for neighbor, distance in neighbors.items():
            G.add_edge(node, neighbor, weight=distance)

    # Get positions from node attributes (coordinates)
    pos = nx.get_node_attributes(G, 'pos')

    # Check if all nodes have positions
    for node in G.nodes():
        if node not in pos:
            print(f"Warning: No position found for node {node}")

    # Create a unique filename for the graph
    graph_filename = f"graph_{uuid.uuid4().hex}.png"
    graph_file_path = os.path.join(GRAPH_PATH, graph_filename)

    # Plot the graph
    plt.figure(figsize=(10, 8))
    edges = G.edges()
    edge_weights = [G[u][v]['weight'] for u, v in edges]

    # Draw the edges and highlight the best route (if provided)
    if routes:
        # Check if routes contain tuples or dictionaries and handle accordingly
        if isinstance(routes[0], dict):
            # If it's a dictionary, access the 'path' key
            best_route = routes[0]['path']
        else:
            # If it's a tuple, assume the first element is the path
            best_route = routes[0][1]

        # Plot edges of the best route in red
        for i in range(len(best_route) - 1):
            u, v = best_route[i], best_route[i + 1]
            if u in pos and v in pos:
                plt.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color='red', linewidth=2)

    # Draw all other edges in light gray
    for u, v in edges:
        if not any(
                (u == best_route[i] and v == best_route[i + 1]) or (v == best_route[i] and u == best_route[i + 1]) for i
                in range(len(best_route) - 1)):
            plt.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color='lightgray', linewidth=1)

    # Draw nodes and labels
    nx.draw(G, pos, with_labels=True, node_size=3000, node_color="skyblue", font_size=10, font_weight="bold")

    # Save the graph to a file
    plt.title("Optimal Route with Traffic Density Consideration")
    plt.savefig(graph_file_path)
    plt.close()

    return graph_filename  # Return the filename for use in the response


# Dijkstra's Algorithm for finding the best routes
def dijkstra(graph, start, end, traffic_density):
    queue = []
    heapq.heappush(queue, (0, start, []))
    visited = set()
    best_routes = []

    while queue and len(best_routes) < 2:
        (cost, node, path) = heapq.heappop(queue)
        if node in visited:
            continue
        visited.add(node)
        path = path + [node]
        if node == end:
            best_routes.append((cost, path))
        for neighbor, distance in graph[node].items():
            if neighbor not in visited:
                # Traffic cost influence (scaled by a factor)
                traffic_cost = traffic_density.get(neighbor, 0) * 0.1
                heapq.heappush(queue, (cost + distance + traffic_cost, neighbor, path))

    return best_routes

# Graph definition for routing
graph = {
    'home': {'j1': 1},
    'j1': {'hospital': 2, 'j3': 1, 'j2': 2, 'bus_stand': 3},
    'j2': {'college': 3, 'bus_stand': 1},
    'j3': {'hospital': 1},
    'j4': {'bus_stand': 2},
    'hospital': {'j1': 2, 'j3': 1},
    'college': {'j2': 3},
    'bus_stand': {'j4': 2, 'j1': 3, 'j2': 1}
}
@app.route('/')
def index():
    return render_template('index.html')
# Routing API
@app.route('/route', methods=['POST'])
def get_route():
    data = request.json
    source = data.get('source')
    destination = data.get('destination')
    date_str = data.get('date')
    time_str = data.get('time')

    if not source or not destination:
        return jsonify({'error': 'Missing source or destination'}), 400

    # Predict traffic density for the given date and time
    traffic_density = predict_traffic_density(date_str, time_str)

    # Calculate the best routes using Dijkstra's algorithm
    routes = dijkstra(graph, source, destination, traffic_density)

    # Generate the graph file with updated route info
    graph_filename = plot_graph(graph, traffic_density, routes)

    result = []
    for route in routes:
        path = route[1]
        route_info = {
            'route_name': f'Route {routes.index(route) + 1}',
            'path': " -> ".join(path),
            'total_distance': 0,
            'traffic_details': []
        }

        # Summing distances and collecting traffic details
        for i in range(len(path) - 1):
            from_junction = path[i]
            to_junction = path[i + 1]
            distance = graph[from_junction].get(to_junction, 0)
            route_info['total_distance'] += distance

            route_info['traffic_details'].append({
                'from': from_junction,
                'to': to_junction,
                'traffic_density': traffic_density.get(to_junction, 0),
                'distance': distance
            })

        result.append(route_info)

    # Return the response with the graph file path
    return jsonify({
        'routes': result,
        'graph_file': f'/static/graphs/{graph_filename}'  # Send the path for frontend to use
    })

# Serve graph images dynamically
@app.route('/static/graphs/<filename>')
def serve_graph(filename):
    return send_from_directory(GRAPH_PATH, filename)

if __name__ == '__main__':
    app.run(debug=True)
