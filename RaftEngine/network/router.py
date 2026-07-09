from queue import Queue

class NetworkRouter:
    def __init__(self):
        self.routing_table: dict[str,Queue] = {}

    def register(self,node_id:str,inbox:Queue):
        self.routing_table[node_id] = inbox

    def route(self,target_id:str,message:dict):
        if target_id in  self.routing_table:
            self.routing_table[target_id].put(message)