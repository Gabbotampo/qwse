from typing import Dict

def correct_bracketing(brackets: str):
    """ brackets is a string of "(" and ")".
    return True if every opening bracket has a corresponding closing bracket.

    >>> correct_bracketing("(")
    False
    >>> correct_bracketing("()")
    True
    >>> correct_bracketing("(()())")
    True
    >>> correct_bracketing(")(()")
    False
    """
    bracket_counts: Dict[str, int] = {"(": 0, ")": 0}
    for bracket in brackets:
        bracket_counts[bracket] += 1
        if bracket_counts["("] < bracket_counts[")"]:
            return False
    return bracket_counts["("] == bracket_counts[")"]
