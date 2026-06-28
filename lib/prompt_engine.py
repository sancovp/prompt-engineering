"""
prompt_engine.py — the Prompt Engineering System (a deterministic prompt builder).

A payload (data) → a prompt. The SAME inputs give the SAME output every time — no model call, no
randomness, pure composition. That determinism is the point: an agent reads this and makes prompts
consistently.

Vocabulary
  block            — one payload (values + methods-as-code-strings + a template_sequence) → a prompt chunk
  prompt template  — a stored, ordered set of blocks (a folder under templates/) → one full prompt
  (There is NO baked-in structure or "levels"; bring your own via blocks/templates.)

Top-level API
  render(payload)                 → prompt chunk for one block
  render_file(path)               → render a block payload from a JSON file
  list_templates()                → names of stored prompt templates
  load_template(name)             → {name, description, blocks:[payload...], block_files:[...]}
  render_template(name)           → ONE prompt (the template's blocks, joined in order)
  render_template_blocks(name)    → {block_name: prompt} (each block separately)
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

try:
    from .template_mixins import TemplateAttributeMixin, TemplateMethodMixin
except ImportError:  # loaded standalone (lib/ on sys.path)
    from template_mixins import TemplateAttributeMixin, TemplateMethodMixin


class Template(TemplateAttributeMixin, TemplateMethodMixin):
    """A blank templated object — fresh per instance (no shared mutable state)."""

    def __init__(self):
        self._attributes: Dict[str, Any] = {}
        self._attribute_dependencies: Dict[str, list] = {}
        self._methods: Dict[str, Any] = {}
        self._template_sequence: list = []


def build_template(payload: Dict[str, Any]) -> Template:
    """payload keys: values {name: value}, attributes [{name,value,...}], methods [{name,func,add_to_sequence}],
    template_sequence [name,...]. Returns a ready-to-render Template."""
    t = Template()
    for name, value in (payload.get("values") or {}).items():
        t.add_attribute(name, value)
    for attr in payload.get("attributes", []):
        t.add_attribute_from_dict(attr)
    for method in payload.get("methods", []):
        t.add_method_from_dict(method)
    if payload.get("template_sequence"):
        t.set_template_sequence(payload["template_sequence"])
    return t


def render(payload: Dict[str, Any]) -> str:
    """One block payload → its prompt chunk (deterministic)."""
    return build_template(payload).execute_template_sequence()


def render_file(path: Union[str, Path]) -> str:
    """Render a block payload from a JSON file."""
    return render(json.loads(Path(path).read_text()))


# ── prompt templates: a stored, ordered set of BLOCKS (add one by DROPPING A FOLDER) ───────────────
#   templates/
#     {template_name}/
#       template.json   — manifest: {name, description, blocks: ["block1.json", "block2.json", ...]}
#       {block}.json    — the block payloads (any structure — no levels required)
# To add a prompt template: create the folder + template.json + block payloads. Nothing else changes.

def templates_root(base: Optional[Union[str, Path]] = None) -> Path:
    return Path(base) if base else (Path(__file__).resolve().parent.parent / "templates")


def list_templates(base: Optional[Union[str, Path]] = None) -> List[str]:
    """Discover prompt templates by the folder convention (any dir with a template.json)."""
    root = templates_root(base)
    if not root.exists():
        return []
    return sorted(p.name for p in root.iterdir() if (p / "template.json").exists())


def load_template(name: str, base: Optional[Union[str, Path]] = None) -> Dict[str, Any]:
    """Load a prompt template: manifest + each ordered block payload."""
    root = templates_root(base)
    manifest = json.loads((root / name / "template.json").read_text())
    block_files = manifest.get("blocks", [])
    blocks = [json.loads((root / name / f).read_text()) for f in block_files]
    return {"name": manifest.get("name", name), "description": manifest.get("description", ""),
            "blocks": blocks, "block_files": block_files}


def render_template(name: str, base: Optional[Union[str, Path]] = None) -> str:
    """Render a stored prompt template → ONE prompt (its blocks, joined in order). Deterministic."""
    t = load_template(name, base)
    return "\n\n".join(render(b) for b in t["blocks"])


def render_template_blocks(name: str, base: Optional[Union[str, Path]] = None) -> Dict[str, str]:
    """Render each block of a prompt template separately → {block_name: prompt}."""
    t = load_template(name, base)
    return {Path(f).stem: render(b) for f, b in zip(t["block_files"], t["blocks"])}


__all__ = ["Template", "build_template", "render", "render_file",
           "list_templates", "load_template", "render_template", "render_template_blocks",
           "templates_root"]
