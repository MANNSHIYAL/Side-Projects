import time
import random
from network.router import NetworkRouter
from core.node import RaftNode
def main():
    print("Initializing 3-Node Local Raft Cluster Simulation...")

    router = NetworkRouter()

    peer_nodes = ["NodeA", "NodeB", "NodeC","NodeD","NodeE"]
    nodes: list[RaftNode] = []

    for peer_node in peer_nodes:
        peers = [p for p in peer_nodes if p != peer_node]
        node = RaftNode(peer_node,peers,router)
        nodes.append(node)

    for node in nodes:
        node.start()

    node_index = 0
    try:
        # Just to test the Node Crash Condition
        while True:
            time.sleep(3)

            old_node = nodes[node_index]
            node_id = old_node.node_id
            peers = old_node.peers
            
            print(f"\n[CRASH SIMULATION] Forcing {node_id} to crash/offline...")
            old_node.stop()
            old_node.join()

            time.sleep(2)

            print(f"[CRASH SIMULATION] Rebooting {node_id} back online...")
            
            new_node = RaftNode(node_id, peers, router)
            
            nodes[node_index] = new_node
            
            new_node.start()

            node_index = random.randint(0,len(nodes) - 1)

    except KeyboardInterrupt:
        pass
    finally:
        print("\nShutting down cluster threads cleanly...")

        for node in nodes:
            node.stop()
        for node in nodes:
            node.join()
        print("Finished.")

    
if __name__ == "__main__":
    main()
