from typing import TYPE_CHECKING
from core.states.base import RaftState

if TYPE_CHECKING:
    from core.node import RaftNode

class Leader(RaftState):
    def on_election_timeout(self,context: "RaftNode") -> None:
        pass

    def handle_append_entries(self, context: "RaftNode", message: dict) -> dict:
        term = message["term"]

        if term > context.current_term:
            from core.states.follower import Follower

            context.current_term = term
            context.voted_for = None
            context.change_state(Follower())
            context.reset_election_timer()

        return {"source_id": context.node_id, "term": context.current_term, "success": False}

    def handle_request_vote(self, context: "RaftNode", message: dict) -> dict:
        term = message["term"]

        if term > context.current_term:
            from core.states.follower import Follower

            context.current_term = term
            context.voted_for = None
            context.change_state(Follower())
            context.reset_election_timer()
        return {"source_id": context.node_id, "term": context.current_term, "vote_granted": False}