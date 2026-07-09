from typing import TYPE_CHECKING
from core.states.base import RaftState

if TYPE_CHECKING:
    from core.node import RaftNode

class Follower(RaftState):
    def on_election_timeout(self,context: "RaftNode") -> None:
        from core.states.candidate import Candidate
        print(f"[Node {context.node_id}] Follower timeout. Transitioning to Candidate.")
        context.change_state(Candidate())
        context.current_term += 1
        context.voted_for = context.node_id
        context.reset_election_timer()
        context.start_election_cycle()

    def handle_append_entries(self, context: "RaftNode", message: dict) -> dict:
        term = message["term"]
        leader_id = message["leader_id"]

        if term >= context.current_term:
            context.current_term = term
            context.reset_election_timer()
            return {"source_id": context.node_id, "term": context.current_term, "success": True}
        return {"source_id": context.node_id, "term": context.current_term, "success": False}

    def handle_request_vote(self, context: "RaftNode", message: dict) -> dict:
        term = message["term"]
        candidate_id = message["candidate_id"]

        if term > context.current_term:
            context.current_term = term
            context.voted_for = None

        if term == context.current_term and (context.voted_for is None or context.voted_for == candidate_id):
            context.voted_for = candidate_id
            context.reset_election_timer()
            return {"source_id": context.node_id, "term": context.current_term, "vote_granted": True}
            
        return {"source_id": context.node_id, "term": context.current_term, "vote_granted": False}