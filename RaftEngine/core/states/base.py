from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.node import RaftNode


class RaftState(ABC):

    @abstractmethod
    def on_election_timeout(self, context: "RaftNode") -> None:
        pass
    
    @abstractmethod
    def handle_append_entries(self, context: "RaftNode", message: dict) -> dict:
        pass
    
    @abstractmethod
    def handle_request_vote(self, context: "RaftNode", message: dict) -> dict:
        pass