from messageType import MessageType

class RequestVoteArgs:
    @staticmethod
    def create(term: int, candidate_id: str, last_log_index: int, last_log_term: int) -> dict:
        return {
            "type": MessageType.REQUEST_VOTE,
            "term": term,
            "candidate_id": candidate_id,
            "last_log_index": last_log_index,
            "last_log_term": last_log_term
        }

class AppendEntriesArgs:
    @staticmethod
    def create(term: int, leader_id: str, prev_log_index: int, prev_log_term: int, entries: list, leader_commit: int) -> dict:
        return {
            "type": MessageType.APPEND_ENTRIES,
            "term": term,
            "leader_id": leader_id,
            "prev_log_index": prev_log_index,
            "prev_log_term": prev_log_term,
            "entries": entries,
            "leader_commit": leader_commit
        }