"""
generator.py — the capstone BIG GENERATOR (META-APE spec §4.1).

Rolls the per-chain-type generators (AC / CoR / SC) into ONE generator: give it a **template-sequence of
chains** (an ordered list of `(kind, spec)` entries, `kind ∈ {ac, cor, sc}`) and it returns ONE callable
that renders the whole sequence into a single prompt — a `MetaStack` of the chain blocks. This is the
roll-up the PersonaGenerator (§4.2) subclasses and that meta-APE (§4.4) turns into a skill.

    gen = big_generator([("ac", {...}), ("cor", {...}), ("sc", {...})])
    prompt_text = gen()          # ONE callable that renders → the composed prompt
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Sequence, Tuple, Union

try:
    from .blocks import MetaStack, RenderablePiece, prompt as _prompt
    from .cognition import AttentionChain, ChainOfReasoning, SkillChain
except ImportError:  # standalone
    from blocks import MetaStack, RenderablePiece, prompt as _prompt
    from cognition import AttentionChain, ChainOfReasoning, SkillChain


# the per-chain-type generators, keyed by chain kind (accc↔AC, corcc↔CoR, sccc↔SC)
CHAIN_TYPES: Dict[str, type] = {
    "ac": AttentionChain,
    "cor": ChainOfReasoning,
    "sc": SkillChain,
}

# a template-sequence entry: a chain kind + the spec for that chain's block (its constructor fields),
# OR an already-built RenderablePiece (passed through verbatim).
ChainEntry = Union[Tuple[str, Dict[str, Any]], RenderablePiece]


def chain_block(entry: ChainEntry) -> RenderablePiece:
    """Build the RenderablePiece for one template-sequence entry."""
    if isinstance(entry, RenderablePiece):
        return entry
    kind, spec = entry
    cls = CHAIN_TYPES.get(kind)
    if cls is None:
        raise ValueError(f"unknown chain kind {kind!r}; known: {sorted(CHAIN_TYPES)}")
    return cls(**spec)


class BigGenerator:
    """Rolls all per-chain-type generators into ONE. Build from a template-sequence of chains; the
    instance is itself the callable that renders (`gen()` → the composed prompt). Subclass to specialize
    (e.g. the PersonaGenerator, §4.2)."""

    def __init__(self, sequence: Sequence[ChainEntry] = (), *, separator: str = "\n\n"):
        self.sequence: List[ChainEntry] = list(sequence)
        self.separator = separator

    def blocks(self) -> List[RenderablePiece]:
        """The chain blocks for the whole sequence (subclasses may prepend/append, e.g. a ROLE block)."""
        return [chain_block(e) for e in self.sequence]

    def metastack(self) -> MetaStack:
        """The whole prompt as a MetaStack of RenderablePieces (the foundation invariant)."""
        return _prompt(*self.blocks(), separator=self.separator)

    def render(self) -> str:
        return self.metastack().render()

    def __call__(self) -> str:
        """ONE callable that renders (§4.1)."""
        return self.render()


def big_generator(sequence: Sequence[ChainEntry] = (), *, separator: str = "\n\n") -> BigGenerator:
    """Return ONE callable that renders a template-sequence of chains into a prompt (§4.1)."""
    return BigGenerator(sequence, separator=separator)


__all__ = ["BigGenerator", "big_generator", "chain_block", "CHAIN_TYPES", "ChainEntry"]
