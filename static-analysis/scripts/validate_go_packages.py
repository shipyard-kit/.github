#!/usr/bin/env python3
"""Validate relative Go package patterns before passing them as argv."""
import re
import sys


def packages(value: str) -> list[str]:
    values = value.split()
    if not values or len(values) > 50 or '\n' in value or '\r' in value:
        raise ValueError('expected 1 to 50 relative Go package patterns')
    for item in values:
        if item != '.' and not re.fullmatch(r'\./[A-Za-z0-9_./-]+', item):
            raise ValueError(f'invalid relative Go package pattern: {item!r}')
        if '..' in item.split('/'):
            raise ValueError(f'parent path is not allowed: {item!r}')
    return values


if __name__ == '__main__':
    try:
        print('\n'.join(packages(sys.argv[1])))
    except (ValueError, IndexError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
