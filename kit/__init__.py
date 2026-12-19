"""Trusted recipe registry. Never load executable code from lesson data."""

import inspect
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Recipe:
    draw: object
    tags: str
    example: dict
    check: str
    inputs: tuple


registry = {}


def recipe(name, tags, example, check, inputs=()):
    """Register a parameterised shot with searchable intent, smoke fixture and invariant."""

    def add(fn):
        if name in registry or not all([name, tags, example, check, fn.__doc__]):
            raise ValueError(f"Incomplete or duplicate recipe {name}")
        inspect.signature(fn).bind(None, 0, "junior", **example)
        source = Path(inspect.getfile(fn)).resolve()
        registry[name] = Recipe(fn, tags, example, check, (source, *inputs))
        return fn

    return add


def find(words):
    terms = set(words.lower().split())

    def score(item):
        name, r = item
        return len(
            terms & set((name + " " + r.tags + " " + r.draw.__doc__).lower().split())
        )

    return [
        (name, r)
        for name, r in sorted(registry.items(), key=score, reverse=True)
        if not words or score((name, r))
    ][:5]


from . import artifact as artifact
from . import coast as coast
from . import diagrams as diagrams
from . import heritage as heritage
from . import lens as lens
from . import timeview as timeview
from . import ireland as ireland
from . import scriptorium as scriptorium
