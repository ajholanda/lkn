import sys
import subprocess
import re
import networkx as nx

KERNEL_DIR = 'data/linux-git'

def generate_pajek_net(output_name="kernel_graph.net"):
    # 1. Initialize a NetworkX Directed Graph
    G = nx.DiGraph()
    
    # 2. Run cflow to get the call tree
    # --level "0...5": Limits depth to keep the graph readable
    # --omit-arguments: We only want function names, not parameters
    cmd = ["find", KERNEL_DIR, "-name", "*.c", "-exec", "cflow", "--depth", "2", "--omit-arguments", "{}", ";"]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    except subprocess.CalledProcessError as e:
        print("Error running cflow:", e)
        return

    # Stack to track hierarchy: (indent_level, function_name)
    stack = []
    
    # 3. Parse cflow output
    for line in result.stdout.splitlines():
        # Cflow indentation is 4 spaces per level
        indent = (len(line) - len(line.lstrip())) // 4
        
        # Clean the line to get just the function name
        # Example line: "    tcp_v4_rcv() at net/ipv4/tcp_ipv4.c:1936"
        # We want: "tcp_v4_rcv"
        match = re.search(r'(\w+)\(\)', line)
        if not match:
            continue
            
        func_name = match.group(1)
        
        # Adjust stack to find the parent of the current function
        while len(stack) > indent:
            stack.pop()
            
        if stack:
            parent = stack[-1]
            # Add edge: Parent calls Child
            G.add_edge(parent, func_name)
            
        stack.append(func_name)

    # 4. Save in .net (Pajek) format
    try:
        nx.write_pajek(G, output_name)
        print(f"Success! Graph saved to {output_name}")
        print(f"Stats: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges.")
    except Exception as e:
        print(f"Error saving file: {e}")

if __name__ == "__main__":
    generate_pajek_net()
