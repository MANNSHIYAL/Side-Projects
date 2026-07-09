from dataclasses import dataclass

@dataclass
class Command:
    key: str
    value: str


@dataclass
class LogEntry:
    term: int
    index: int
    command: Command