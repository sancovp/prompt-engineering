"""
persona.py — example persona prompt-engineering systems.

Generate a full persona prompt from a small spec, composing block types (system, persona, rules, output)
PLUS a cognition-chain DSL block (a chain-of-reasoning, which itself nests an attention chain). So you can
spin up personas — even ones with complex reasoning DSLs — in ONE call, deterministically.

    make_persona(spec) -> prompt        # spec = {name, role, voice?, reasoning?, rules?, output?}
    make_persona_file(path) -> prompt   # spec from JSON

`reasoning` = {foci: [...], held: "...", decision: "..."} → a CoR DSL block (the complex part).
Same spec → same persona prompt, every time.
"""

import json
from pathlib import Path
from typing import Any, Dict, Union

try:
    from .prompt_engine import render
    from .cognition import render_cor
except ImportError:
    from prompt_engine import render
    from cognition import render_cor


def _block(values: Dict[str, Any], name: str, func: str) -> str:
    return render({"values": values, "methods": [{"name": name, "func": func, "add_to_sequence": True}]})


def make_persona(spec: Dict[str, Any]) -> str:
    """Compose a persona prompt from a small spec — block types + a cognition DSL block."""
    blocks = []
    # system block — the role
    blocks.append(_block({"role": spec["role"]}, "format_system", "return f'You are {self.role}.'"))
    # persona block — name + voice
    blocks.append(_block(
        {"name": spec["name"], "voice": spec.get("voice", "")},
        "format_persona",
        "return f'## Persona\\nYou are {self.name}.' + (f' Voice: {self.voice}.' if self.voice else '')",
    ))
    # reasoning DSL block — a chain-of-reasoning (nests an attention chain): the COMPLEX block
    r = spec.get("reasoning")
    if r:
        blocks.append(render_cor(spec["name"], r["foci"], r["held"], r["decision"]))
    # rules block
    if spec.get("rules"):
        blocks.append(_block({"rules": spec["rules"]}, "format_rules",
                             "return '## Rules\\n' + '\\n'.join(f'- {r}' for r in self.rules)"))
    # output-format block
    if spec.get("output"):
        blocks.append(_block({"fmt": spec["output"]}, "format_output",
                             "return '## Output format\\n' + self.fmt"))
    return "\n\n".join(blocks)


def make_persona_file(path: Union[str, Path]) -> str:
    return make_persona(json.loads(Path(path).read_text()))


__all__ = ["make_persona", "make_persona_file"]
