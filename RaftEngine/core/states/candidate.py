from typing import TYPE_CHECKING
from core.states.base import RaftState

if TYPE_CHECKING:
    from core.node import RaftNode

class Candidate(RaftState):
    def on_election_timeout(self,context: "RaftNode") -> None:
        print(f"[Node {context.node_id}] Candidate timeout without majority. Splitting vote, retrying election.")

        context.current_term += 1
        context.voted_for = context.node_id
        context.reset_election_timer()
        context.start_election_cycle()

    def handle_append_entries(self, context: "RaftNode", message: dict) -> dict:
        from core.states.follower import Follower
        term = message["term"]

        if term >= context.current_term:
            print(f"[Node {context.node_id}] Candidate found valid Leader {message['leader_id']}. Stepping down.")
            context.voted_for = None
            context.change_state(Follower())
            context.reset_election_timer()
            return {"source_id": context.node_id, "term": context.current_term, "success": True}
        return {"source_id": context.node_id, "term": context.current_term, "success": False}

    def handle_request_vote(self, context: "RaftNode", message: dict) -> dict:
        from core.states.follower import Follower
        term = message["term"]

        if term > context.current_term:
            context.current_term = term
            context.voted_for = None
            context.change_state(Follower())
            context.reset_election_timer()
        return {"source_id": context.node_id, "term": context.current_term, "vote_granted": False}   