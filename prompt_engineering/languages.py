"""
languages.py — the registry of languages a persona's sections are written in, each named with its gate.

A language is the notation a block's body is checked against; its gate takes a body and returns the violations, an
empty list when the body keeps to the language. A persona is written, as a rule, in one language, so it is fully
understood; its key, a legend of its terms, is given in a rule or in a section of the persona (DESIGN §1). A body in a
registered language grades `chain` and is gated (the rune chain only when the body parses as one); a body in a language
no one registered, or a rune body that does not parse, grades `prose`. A chain that drifts out of its language melts.

    register_language(name, gate)   gate(body) -> list[str] of violations
    grade(body, language)            "chain" or "prose"
    gate_body(body, language)        the violations; refuses an unknown language
"""

from __future__ import annotations

from typing import Callable, Dict, List

try:
    from .cognition import parse_chain, chain_notation
except ImportError:  # standalone
    from cognition import parse_chain, chain_notation

Gate = Callable[[str], List[str]]


def _rune_parses(body: str) -> bool:
    """A body parses as a rune chain when it holds at least one focus and a held focus."""
    foci, held = parse_chain(body)
    return bool(foci) and bool(held)


def rune_gate(body: str) -> List[str]:
    """The rune chain's gate: the body is its own canonical chain, `[A] ⇒ [B] ⇒ |C|`, with nothing between or around
    its foci; prose hidden between foci, a missing arrow or a misplaced held focus is a violation."""
    foci, held = parse_chain(body)
    if not foci or not held:
        return [f"not a rune chain: it needs at least one [focus] and a |held| focus"]
    canonical = chain_notation(foci, held)
    if " ".join(body.split()) != canonical:
        return [f"drifts from its rune skeleton {canonical!r}"]
    return []


LANGUAGES: Dict[str, Gate] = {"rune": rune_gate}
PARSES: Dict[str, Callable[[str], bool]] = {"rune": _rune_parses}


def register_language(name: str, gate: Gate, parses: Callable[[str], bool] = None) -> None:
    """Register a language with its gate, which makes it checkable: a body written in it grades `chain` and is gated,
    so a body that drifts out of it melts; the name is taken without surrounding space, and a name registered already is
    refused, so no caller replaces another's gate.
    `parses` says whether a body is written in the language at all, where the
    language can tell (the rune chain's own test is its parse); without it every body in the language is gated."""
    name = (name or "").strip()
    if not name:
        raise ValueError("a language needs a name")
    if name in LANGUAGES:
        raise ValueError(f"the language {name!r} is registered already")
    LANGUAGES[name] = gate
    PARSES[name] = parses or (lambda body: True)


def list_languages() -> List[str]:
    return sorted(LANGUAGES)


def grade(body: str, language: str) -> str:
    """`chain` when the body is written in a registered language, else `prose`."""
    if language not in LANGUAGES:
        return "prose"
    return "chain" if PARSES[language](body) else "prose"


def gate_body(body: str, language: str) -> List[str]:
    """The body's violations against its language; refuses a language no one registered."""
    if language not in LANGUAGES:
        raise ValueError(f"unknown language {language!r}; known: {list_languages()}")
    return LANGUAGES[language](body)


__all__ = ["Gate", "rune_gate", "LANGUAGES", "PARSES", "register_language", "list_languages", "grade", "gate_body"]
