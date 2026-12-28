"""Strict JSON parsing for security-sensitive Merkle batch inputs.

Rejects duplicate object keys and non-standard NaN/Infinity constants so
independent implementations cannot interpret the same input differently.
"""

import json


def _reject_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON object key")
        result[key] = value
    return result


def _reject_nonstandard_constant(value):
    raise ValueError("non-standard JSON numeric constant")


def strict_json_loads(value):
    """Decode RFC-compliant JSON with recursive duplicate-key rejection."""
    try:
        return json.loads(
            value,
            object_pairs_hook=_reject_duplicate_keys,
            parse_constant=_reject_nonstandard_constant,
        )
    except RecursionError:
        raise ValueError("JSON nesting exceeds safe parser limit") from None
