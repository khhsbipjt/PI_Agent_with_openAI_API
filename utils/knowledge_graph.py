"""
Knowledge Graph Utilities - Visualization and export functions
"""
from typing import Dict, Any, List, Optional
import json
import os


def generate_knowledge_graph_html(knowledge_graph: Dict[str, Any], 
                                  output_path: Optional[str] = None) -> str:
    """
    Generate an interactive HTML visualization of the knowledge graph using vis.js
    
    Args:
        knowledge_graph: Knowledge graph data with nodes and edges
        output_path: Optional path to save the HTML file
        
    Returns:
        HTML content as string
    """
    nodes = knowledge_graph.get("nodes", [])
    edges = knowledge_graph.get("edges", [])
    
    # Define colors for different entity types
    type_colors = {
        "GENE": "#e74c3c",
        "PROTEIN": "#3498db",
        "DISEASE": "#9b59b6",
        "PATHWAY": "#2ecc71",
        "DRUG": "#f39c12",
        "CELL_TYPE": "#1abc9c",
        "TISSUE": "#e67e22",
        "ORGANISM": "#34495e",
        "PROCESS": "#16a085",
        "PHENOTYPE": "#d35400",
        "MOLECULE": "#8e44ad",
        "METHOD": "#27ae60",
        "CONCEPT": "#7f8c8d"
    }
    
    # Format nodes for vis.js
    vis_nodes = []
    for node in nodes:
        entity_type = node.get("type", "CONCEPT")
        color = type_colors.get(entity_type, "#95a5a6")
        
        vis_nodes.append({
            "id": node.get("id"),
            "label": node.get("label", node.get("id")),
            "title": f"<b>{node.get('label')}</b><br>Type: {entity_type}<br>{node.get('description', '')}",
            "color": {
                "background": color,
                "border": color,
                "highlight": {"background": color, "border": "#2c3e50"}
            },
            "font": {"color": "#ffffff"},
            "shape": "dot",
            "size": 20 + (5 if node.get("importance") == "high" else 0)
        })
    
    # Format edges for vis.js
    vis_edges = []
    for edge in edges:
        vis_edges.append({
            "from": edge.get("source"),
            "to": edge.get("target"),
            "label": edge.get("relationship", ""),
            "title": edge.get("description", ""),
            "arrows": "to",
            "color": {"color": "#7f8c8d", "highlight": "#2c3e50"},
            "font": {"size": 10, "align": "middle"}
        })
    
    # Generate legend items
    legend_items = []
    used_types = set(n.get("type", "CONCEPT") for n in nodes)
    for entity_type in sorted(used_types):
        color = type_colors.get(entity_type, "#95a5a6")
        legend_items.append(f'<span style="color:{color};">●</span> {entity_type}')
    
    html_content = f"""<!DOCTYPE html>
<html>
<head>
    <title>Knowledge Graph Visualization</title>
    <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
    <style type="text/css">
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            background: #f5f6fa;
        }}
        .header {{
            background: linear-gradient(135deg, #2c3e50 0%, #3498db 100%);
            color: white;
            padding: 20px;
            text-align: center;
        }}
        .header h1 {{
            font-size: 24px;
            margin-bottom: 10px;
        }}
        .stats {{
            display: flex;
            justify-content: center;
            gap: 30px;
            margin-top: 10px;
        }}
        .stat {{
            text-align: center;
        }}
        .stat-value {{
            font-size: 24px;
            font-weight: bold;
        }}
        .stat-label {{
            font-size: 12px;
            opacity: 0.8;
        }}
        .container {{
            display: flex;
            height: calc(100vh - 120px);
        }}
        #network {{
            flex: 1;
            background: white;
            border-right: 1px solid #ddd;
        }}
        .sidebar {{
            width: 300px;
            background: white;
            padding: 20px;
            overflow-y: auto;
        }}
        .legend {{
            margin-bottom: 20px;
        }}
        .legend h3 {{
            font-size: 14px;
            color: #2c3e50;
            margin-bottom: 10px;
            border-bottom: 1px solid #eee;
            padding-bottom: 5px;
        }}
        .legend-items {{
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
        }}
        .legend-items span {{
            font-size: 12px;
        }}
        .node-info {{
            background: #f8f9fa;
            border-radius: 8px;
            padding: 15px;
            margin-top: 20px;
        }}
        .node-info h3 {{
            font-size: 14px;
            color: #2c3e50;
            margin-bottom: 10px;
        }}
        #selected-node {{
            font-size: 13px;
            color: #666;
        }}
        .controls {{
            margin-bottom: 20px;
        }}
        .controls button {{
            background: #3498db;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            cursor: pointer;
            margin-right: 5px;
            font-size: 12px;
        }}
        .controls button:hover {{
            background: #2980b9;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🧬 Knowledge Graph</h1>
        <div class="stats">
            <div class="stat">
                <div class="stat-value">{len(nodes)}</div>
                <div class="stat-label">Entities</div>
            </div>
            <div class="stat">
                <div class="stat-value">{len(edges)}</div>
                <div class="stat-label">Relationships</div>
            </div>
            <div class="stat">
                <div class="stat-value">{len(used_types)}</div>
                <div class="stat-label">Entity Types</div>
            </div>
        </div>
    </div>
    
    <div class="container">
        <div id="network"></div>
        <div class="sidebar">
            <div class="controls">
                <button onclick="network.fit()">Fit to Screen</button>
                <button onclick="togglePhysics()">Toggle Physics</button>
            </div>
            
            <div class="legend">
                <h3>Entity Types</h3>
                <div class="legend-items">
                    {' '.join(legend_items)}
                </div>
            </div>
            
            <div class="node-info">
                <h3>Selected Node</h3>
                <div id="selected-node">Click on a node to see details</div>
            </div>
        </div>
    </div>

    <script type="text/javascript">
        var nodes = new vis.DataSet({json.dumps(vis_nodes)});
        var edges = new vis.DataSet({json.dumps(vis_edges)});
        
        var container = document.getElementById('network');
        var data = {{ nodes: nodes, edges: edges }};
        
        var options = {{
            physics: {{
                enabled: true,
                solver: 'forceAtlas2Based',
                forceAtlas2Based: {{
                    gravitationalConstant: -50,
                    centralGravity: 0.01,
                    springLength: 100,
                    springConstant: 0.08
                }},
                stabilization: {{
                    iterations: 100
                }}
            }},
            interaction: {{
                hover: true,
                tooltipDelay: 200,
                zoomView: true,
                dragView: true
            }},
            nodes: {{
                borderWidth: 2,
                shadow: true
            }},
            edges: {{
                smooth: {{
                    type: 'continuous'
                }},
                shadow: true
            }}
        }};
        
        var network = new vis.Network(container, data, options);
        var physicsEnabled = true;
        
        function togglePhysics() {{
            physicsEnabled = !physicsEnabled;
            network.setOptions({{ physics: {{ enabled: physicsEnabled }} }});
        }}
        
        network.on("click", function(params) {{
            if (params.nodes.length > 0) {{
                var nodeId = params.nodes[0];
                var node = nodes.get(nodeId);
                var connections = network.getConnectedNodes(nodeId);
                
                var html = '<strong>' + node.label + '</strong><br>';
                html += '<small style="color:#888;">ID: ' + node.id + '</small><br><br>';
                html += '<strong>Connections:</strong> ' + connections.length + '<br><br>';
                
                if (connections.length > 0) {{
                    html += '<strong>Connected to:</strong><br>';
                    connections.slice(0, 10).forEach(function(connId) {{
                        var connNode = nodes.get(connId);
                        if (connNode) {{
                            html += '• ' + connNode.label + '<br>';
                        }}
                    }});
                    if (connections.length > 10) {{
                        html += '... and ' + (connections.length - 10) + ' more';
                    }}
                }}
                
                document.getElementById('selected-node').innerHTML = html;
            }}
        }});
        
        // Fit network after stabilization
        network.once('stabilized', function() {{
            network.fit();
        }});
    </script>
</body>
</html>"""
    
    if output_path:
        os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
    
    return html_content


def export_graph_to_json(knowledge_graph: Dict[str, Any], output_path: str) -> str:
    """Export knowledge graph to JSON file"""
    os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(knowledge_graph, f, indent=2)
    return output_path


def export_graph_to_cytoscape(knowledge_graph: Dict[str, Any], output_path: str) -> str:
    """Export knowledge graph to Cytoscape-compatible JSON format"""
    nodes = knowledge_graph.get("nodes", [])
    edges = knowledge_graph.get("edges", [])
    
    cytoscape_data = {
        "elements": {
            "nodes": [
                {
                    "data": {
                        "id": n.get("id"),
                        "label": n.get("label", n.get("id")),
                        "type": n.get("type", "CONCEPT"),
                        "description": n.get("description", "")
                    }
                }
                for n in nodes
            ],
            "edges": [
                {
                    "data": {
                        "source": e.get("source"),
                        "target": e.get("target"),
                        "relationship": e.get("relationship", ""),
                        "description": e.get("description", "")
                    }
                }
                for e in edges
            ]
        }
    }
    
    os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(cytoscape_data, f, indent=2)
    
    return output_path
