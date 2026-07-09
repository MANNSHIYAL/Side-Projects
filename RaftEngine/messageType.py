from enum import Enum

class MessageType(Enum):
    REQUEST_VOTE = 1
    APPEND_ENTRIES = 2

class MessageReplyType(Enum):
    REQUEST_VOTE_REPLY = 1
    APPEND_ENTRIES_REPLY = 2