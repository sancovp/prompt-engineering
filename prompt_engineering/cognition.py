"""
cognition.py — the cognition-chain stack (ACCC / CORCC / SCCC) rebuilt the RIGHT way, on the prompt engine.

The old *CC packages buried prompt-making under a grammar-induction-and-gating tower (rulecatcher `learn`
→ a SQLite DB → `gate`). The clean version:

  - an attention chain (AC), a chain-of-reasoning (CoR), and a skill chain (SC) are PROMPT TEMPLATES —
    authored blocks composed deterministically on prompt_engine (a CoR NESTS an AC = block-nesting).
  - the validator (the "tells you when an instance is broken" part) is DERIVED FROM THE TEMPLATE: you
    author the shape (+ optional vocabulary) once, and validate_chain() checks conformance directly.
    No induction, no DB. That is the rule-learner's real intent — "make your DSL out of templates, and it
    tells you when it's broken" — without the machinery.

  attention chain   [A] ⇒ [B] ⇒ |Held|              inner "how to think" scaffold
  chain of reasoning  a CoR nests an AC + a spoken paragraph that ends in a DECISION
  skill chain       [ac:x] ⇒ [cor:y] ⇒ [skill:z] ⇒ |Goal|   resolved steps, rolled up
"""

import re
from typing import List, Optional, Tuple

try:
    from .prompt_engine import render
except ImportError:
    from prompt_engine import render

ARROW = "⇒"
_FOCUS = re.compile(r"\[([^\]]+)\]")
_HELD = re.compile(r"\|([^|]+)\|")


# ── notation ───────────────────────────────────────────────────────────────
def chain_notation(foci: List[str], held: Optional[str] = None) -> str:
    s = f" {ARROW} ".join(f"[{f}]" for f in foci)
    if held:
        s += f" {ARROW} |{held}|"
    return s


def parse_chain(text: str) -> Tuple[List[str], Optional[str]]:
    foci = [m.group(1).strip() for m in _FOCUS.finditer(text)]
    held = _HELD.search(text)
    return foci, (held.group(1).strip() if held else None)


# ── the validator: DERIVED FROM THE TEMPLATE (no induction, no DB) ──────────
def validate_chain(text: str, *, vocab: Optional[List[str]] = None,
                   require_held: bool = True, min_foci: int = 1) -> Tuple[bool, List[str]]:
    """The broken-detector. The template's shape (+ optional authored vocabulary) IS the grammar; this
    checks conformance deterministically. Returns (ok, errors)."""
    errors: List[str] = []
    foci, held = parse_chain(text)
    if len(foci) < min_foci:
        errors.append(f"need >= {min_foci} focus block(s) [X]; found {len(foci)}")
    if require_held and not held:
        errors.append("missing terminal |Held| focus")
    if vocab is not None:
        allowed = set(vocab)
        for f in foci:
            if f not in allowed:
                errors.append(f"focus '{f}' not in authored vocabulary {sorted(allowed)}")
        if held and held not in allowed:
            errors.append(f"held '{held}' not in authored vocabulary {sorted(allowed)}")
    expected_arrows = max(0, len(foci) - 1) + (1 if held else 0)
    if (foci or held) and text.count(ARROW) != expected_arrows:
        errors.append(f"arrow count {text.count(ARROW)} != expected {expected_arrows} (malformed chain)")
    return (not errors), errors


# ── builders: AC / CoR / SC as prompt_engine payloads (composed on the primitive) ──────────────────
def attention_block_payload(foci: List[str], held: Optional[str] = None) -> dict:
    """An attention chain as a block payload (the inner 'how to think' scaffold)."""
    return {
        "values": {"chain": chain_notation(foci, held), "foci_csv": ", ".join(foci), "held": held or ""},
        "methods": [
            {"name": "format_head", "func": "return 'This is an ATTENTION CHAIN — an inner template for how to think (a scaffold for a section or your reasoning). Not necessarily spoken.'", "add_to_sequence": True},
            {"name": "format_chain", "func": "return '## Chain\\n```rune\\n' + self.chain + '\\n```'", "add_to_sequence": True},
            {"name": "format_how", "func": "return 'Attend, in order, to: ' + self.foci_csv + ('  —  then hold |' + self.held + '|.' if self.held else '.')", "add_to_sequence": True},
        ],
    }


def cor_skeleton(moves: List[str], cues: Optional[dict] = None) -> str:
    """The CORCC fill-in paragraph skeleton: `[move: …cue…] → …` (one clause per move). `cues` maps a
    move name to its cue phrase (defaults to the move name). The SINGLE source of the skeleton format —
    corcc renders through this (§5 convergence)."""
    cue_for = cues or {}
    return " → ".join(f"[{m}: …{cue_for.get(m, m)}…]" for m in moves)


def cor_payload(name: str, foci: List[str], held: str, decision: str,
                cues: Optional[dict] = None) -> dict:
    """A chain-of-reasoning persona. NESTS the attention chain (renders it on the primitive, embeds it)
    = the CORCC-embeds-ACCC composition, done as block-nesting.

    §5 feature parity (ported from corcc.paragraph): if `cues` is given — a phrase per move, either a
    list aligned to `foci + [held]` or a `{move: cue}` dict — the payload ALSO renders the CORCC fill-in
    SKELETON (`[move: …cue…] → …`) and a must-say directive, so a move only 'counts' when its cue phrase
    surfaces. `cues=None` keeps the original behavior exactly (the skeleton/directive blocks render empty
    and the engine drops them)."""
    inner = render(attention_block_payload(foci, held))   # nest: render the AC, embed as a value
    moves = list(foci) + [held]
    skeleton = directive = ""
    if cues:
        cue_for = cues if isinstance(cues, dict) else dict(zip(moves, cues))
        skeleton = cor_skeleton(moves, cue_for)
        directive = (f"Say ONE paragraph that, in order, works {len(foci)} moves "
                     f"({', '.join(foci)}) and converges on {held}; surface each move's cue.")
    return {
        "values": {"name": name, "chain": chain_notation(foci, held), "decision": decision,
                   "inner": inner, "skeleton": skeleton, "directive": directive},
        "methods": [
            {"name": "format_head", "func": "return f'# Persona: {self.name}'", "add_to_sequence": True},
            {"name": "format_outer", "func": "return '## Chain of reasoning (SAY this — a paragraph that ends in a decision)\\n```rune\\n' + self.chain + '\\n```\\nWork the moves in order; converge on: ' + self.decision + '.'", "add_to_sequence": True},
            {"name": "format_skeleton", "func": "return ('## Say it like this (fill in each cue)\\n' + self.skeleton) if self.skeleton else ''", "add_to_sequence": True},
            {"name": "format_directive", "func": "return self.directive if self.directive else ''", "add_to_sequence": True},
            {"name": "format_inner", "func": "return '## Inner attention chain (use silently to generate the above)\\n' + self.inner", "add_to_sequence": True},
        ],
    }


def skillchain_payload(steps: List[Tuple[str, str]], goal: str) -> dict:
    """A skill chain: ordered [kind:ref] steps (ac|cor|skill) converging on a goal."""
    steps_md = "\n".join(f"{i}. [{kind}:{ref}]" for i, (kind, ref) in enumerate(steps, 1))
    return {
        "values": {"goal": goal, "steps_md": steps_md},
        "methods": [
            {"name": "format_head", "func": "return 'This is a SKILL CHAIN — resolve each step in order, then converge on the goal.'", "add_to_sequence": True},
            {"name": "format_steps", "func": "return '## Steps\\n' + self.steps_md", "add_to_sequence": True},
            {"name": "format_goal", "func": "return '## Goal\\n|' + self.goal + '|'", "add_to_sequence": True},
        ],
    }


def render_attention_chain(foci, held=None):
    return render(attention_block_payload(foci, held))


def render_cor(name, foci, held, decision, cues=None):
    return render(cor_payload(name, foci, held, decision, cues=cues))


def render_skillchain(steps, goal):
    return render(skillchain_payload(steps, goal))


__all__ = ["chain_notation", "parse_chain", "validate_chain",
           "attention_block_payload", "cor_payload", "skillchain_payload",
           "render_attention_chain", "render_cor", "render_skillchain", "ARROW"]
