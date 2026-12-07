"""
persona.py — a full persona prompt from a small spec, composed as a MetaStack of blocks.

Compose block types (role, persona, rules, output) PLUS a cognition-chain block (a chain-of-reasoning,
which itself NESTS an attention chain) into ONE persona prompt — deterministically (same spec → same
prompt). This is the worked example of 'a prompt is a MetaStack of RenderablePieces'; the capstone
persona-GENERATOR (META-APE spec §4) is the parameterized, rolled-up version of this.

    make_persona(spec) -> prompt        # spec = {name, role, voice?, mission?, reasoning?, rules?, output?}
    make_persona_file(path) -> prompt   # spec from JSON

`reasoning` = {foci:[...], held:"...", decision:"...", cues?:...} → a CoR block (the complex part).
The persona is the one template, `Persona`, written in the syntax registered as `make_persona`
(persona_syntax.py); this function fills it from the small spec.
"""

import json
from pathlib import Path
from typing import Any, Dict, Union

try:
    from .blocks import BulletList, Section
    from .cognition import ChainOfReasoning
    from .persona_syntax import Identity, MakePersonaSyntax
except ImportError:  # standalone
    from blocks import BulletList, Section
    from cognition import ChainOfReasoning
    from persona_syntax import Identity, MakePersonaSyntax


def make_persona(spec: Dict[str, Any]) -> str:
    """Compose a persona prompt from a small spec: the one template, in the `make_persona` syntax."""
    r = spec.get("reasoning")
    chains = [ChainOfReasoning(name=spec["name"], foci=r["foci"], held=r["held"], decision=r["decision"],
                               cues=r.get("cues"))] if r else []
    return MakePersonaSyntax(
        identity=Identity(name=spec["name"], role=spec["role"], mission=spec.get("mission"),
                          voice=spec.get("voice") or None),
        chains=chains,
        rules=BulletList(title="Rules", items=spec["rules"]) if spec.get("rules") else None,
        output=Section(heading="Output format", body=spec["output"]) if spec.get("output") else None,
    ).render()


def make_persona_file(path: Union[str, Path]) -> str:
    return make_persona(json.loads(Path(path).read_text()))


__all__ = ["make_persona", "make_persona_file"]
