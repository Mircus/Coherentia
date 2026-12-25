from enum import Enum

class Status(str, Enum):
    VALID = 'valid'
    INVALID = 'invalid'
    UNKNOWN = 'unknown'
    STALE = 'stale'
