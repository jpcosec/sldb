"""D2: one literal chain, one isinstance chain, one handler dict; and their near misses."""
from os.path import join

MAX = 3


def literal_chain(kind):
    if kind == "a":
        return 1
    elif kind == "b":
        return 2
    elif "c" == kind:
        return 3
    return 0


def two_branches_only(kind):
    if kind == "a":
        return 1
    elif kind == "b":
        return 2
    return 0


def mixed_subjects(kind, other):
    if kind == "a":
        return 1
    elif other == "b":
        return 2
    elif kind > "c":
        return 3
    return 0


def isinstance_chain(value):
    if isinstance(value, int):
        return "int"
    elif isinstance(value, str):
        return "str"
    elif isinstance(value, list):
        return "list"
    return "?"


def match_literal(kind):
    match kind:
        case "a":
            return 1
        case "b":
            return 2
        case "c":
            return 3
    return 0


class Handler:
    pass


HANDLERS = {"read": literal_chain, "join": join, "make": Handler, "fast": lambda: 0}
NOT_HANDLERS = {"a": 1, "b": "two", "c": MAX}
SHORT = {"read": literal_chain, "make": Handler}
