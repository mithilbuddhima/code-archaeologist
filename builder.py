import networkx as nx
import re
import os
from ingest import load_code_files, clone_repository

def build_dependency_graph(repo_url):
    # 1. Get the code
    clone_repository(repo_url)
    documents = load_code_files()
    
    # 2. Initialize the Graph
    G = nx.DiGraph()
    
    print("\n🕸️  Building Knowledge Graph...")
    
    # 3. Create Nodes (Files)
    # We map "short names" (e.g., 'run.py') to full paths
    file_map = {}
    for doc in documents:
        # Simplify path: '/flask_website/app.py' -> 'app.py' for cleaner graph
        short_name = os.path.basename(doc.metadata['source'])
        full_path = doc.metadata['source']
        
        G.add_node(short_name, code=doc.page_content, path=full_path)
        file_map[short_name] = full_path

    # 4. Create Edges (Relationships)
    # This is a simplified regex parser for Python imports
    import_pattern = re.compile(r'^(?:from|import)\s+([\w\.]+)')
    
    for doc in documents:
        current_file = os.path.basename(doc.metadata['source'])
        content = doc.page_content
        
        for line in content.split('\n'):
            match = import_pattern.match(line.strip())
            if match:
                # Found an import! (e.g., 'from flask_website')
                imported_module = match.group(1).split('.')[0] # Get base name
                
                # Check if this module exists in our repo
                # (We ignore external libs like 'os' or 'networkx')
                for node in G.nodes():
                    # Heuristic: If import name matches a file name (minus .py)
                    if node.startswith(imported_module) and node != current_file:
                        G.add_edge(current_file, node)
                        print(f"🔗 Link Found: {current_file} -> {node}")
                        
    print(f"✅ Graph Built: {G.number_of_nodes()} files, {G.number_of_edges()} connections.")
    return G

# --- TEST IT ---
if __name__ == "__main__":
    # Same repo as before
    test_url = "https://github.com/pallets/flask-website" 
    graph = build_dependency_graph(test_url)
    
    # Prove it works by printing the "Most Critical File" (Most connections)
    print("\n📊 Analysis:")
    most_connected = max(dict(graph.degree()).items(), key=lambda x: x[1])
    print(f"🏆 The 'God File' (Most Connected) is: {most_connected[0]} with {most_connected[1]} links.")