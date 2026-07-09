import threading
import time
import random
from config import MIN_ELECTION_TIMEOUT, MAX_ELECTION_TIMEOUT, HEARTBEAT_INTERVAL
from typing import Any
from queue import Queue, Empty
from core.log import LogEntry
from core.states.base import RaftState
from core.states.follower import Follower
from core.states.candidate import Candidate
from core.states.leader import Leader
from network.messages import RequestVoteArgs, AppendEntriesArgs
from messageType import MessageType, MessageReplyType

class RaftNode(threading.Thread):
    def __init__(self,node_id:str,peers: list[str], router):

        super().__init__()

        self.node_id:str = node_id
        self.peers = peers
        self.router = router
        self.inbox = Queue()
        self.running = True

        self.current_term: int = 0
        self.voted_for: str | None = None
        self.log: list[LogEntry] = []
        self.commit_index: int = 0
        self.last_applied: int = 0

        self.state: RaftState = Follower()
        self.lock: threading.Lock = threading.Lock()

        self.vote_received = set()
        self.reset_election_timer()

    def reset_election_timer(self):
        self.election_timeout = random.uniform(MIN_ELECTION_TIMEOUT,MAX_ELECTION_TIMEOUT)
        self.last_heartbeat_timestamp = time.time()

    def change_state(self, new_state:RaftState):
        old_name = type(self.state).__name__
        new_name = type(new_state).__name__

        self.state = new_state

        print(f"[Node {self.node_id}] State Shift: {old_name} => {new_name} (Term {self.current_term})")


    def run(self):
        self.router.register(self.node_id,self.inbox)

        while self.running:

            now = time.time()

            # If not a leader but still didn't receive a heart beat => assume that the leader is down and transits from follower to canditate and asks other nodes to vote
            if not isinstance(self.state,Leader):
                if now - self.last_heartbeat_timestamp > self.election_timeout:
                    with self.lock:
                        self.state.on_election_timeout(self)

            # is leader and finds out that it's the time to send a heart beat          
            elif isinstance(self.state,Leader):
                if now - self.last_heartbeat_timestamp > HEARTBEAT_INTERVAL:
                    with self.lock:
                        self.send_heartbeats()
                    self.last_heartbeat_timestamp = now

            # Consume the message in queue

            try:
                message = self.inbox.get(timeout=0.01)
                self.process_message(message)
            except Empty:
                continue

    def process_message(self,message:dict):

        with self.lock:
            message_type = message.get("type")

            if message_type == MessageType.REQUEST_VOTE:
                reply = self.state.handle_request_vote(self,message)
                reply["type"] = MessageReplyType.REQUEST_VOTE_REPLY
                self.send_rpc(message["candidate_id"],reply)
            
            elif message_type == MessageType.APPEND_ENTRIES:
                reply = self.state.handle_append_entries(self,message)
                reply["type"] = MessageReplyType.APPEND_ENTRIES_REPLY
                self.send_rpc(message["leader_id"],reply)

            elif message_type == MessageReplyType.REQUEST_VOTE_REPLY and isinstance(self.state,Candidate):
                if message["term"] == self.current_term and message["vote_granted"]:
                    self.vote_received.add(message["source_id"])

                    if len(self.vote_received) >= (((len(self.peers) + 1) // 2) + 1):
                        self.change_state(Leader())
                        self.send_heartbeats()

            elif message_type == MessageReplyType.APPEND_ENTRIES_REPLY:
                if message["term"] > self.current_term:
                    self.current_term = message["term"]
                    self.voted_for = None
                    self.change_state(Follower())
                    self.reset_election_timer()

    def start_election_cycle(self):
        self.vote_received = {self.node_id}

        payload = RequestVoteArgs.create(self.current_term,self.node_id,0,0)
        for peer in self.peers:
            self.send_rpc(peer,payload)

    def send_heartbeats(self):
        payload = AppendEntriesArgs.create(self.current_term,self.node_id,0,0,[],self.commit_index)

        for peer in self.peers:
            self.send_rpc(peer,payload)
        
    def send_rpc(self, target:str, message: dict):
        self.router.route(target,message)

    def stop(self):
        self.running = False