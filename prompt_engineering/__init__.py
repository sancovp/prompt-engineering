"""
prompt_engineering — the deterministic prompt-engine base.

THE shared foundation of the chaincompiler ecosystem (rule: everyone imports DOWN from here).
Three layers, all stdlib except the optional `rulecatcher` dep behind the gate:
  - prompt_engine + template_mixins : data -> prompt, deterministic (same input -> same output)
  - cognition                       : attention-chain / chain-of-reasoning / skill-chain as templates
  - gate (optional)                 : learned-grammar lint on the `rulecatcher` package

ASPIRATIONAL (P1, see chaincompiler/REBUILD-SPEC.md): skillpack (write_skill/slugify/skill_markdown),
learn / grammar_lines, and the persistent-scope gate get folded in here so accc/corcc/sccc import
them DOWN from this package instead of UP from chaincompiler.
"""

from .prompt_engine import (
    Template,
    build_template,
    render,
    render_file,
    templates_root,
    list_templates,
    load_template,
    render_template,
    render_template_blocks,
)
from .template_mixins import TemplateAttributeMixin, TemplateMethodMixin
from .cognition import (
    chain_notation,
    parse_chain,
    validate_chain,
    attention_block_payload,
    cor_payload,
    skillchain_payload,
    render_attention_chain,
    render_cor,
    render_skillchain,
)
from .persona import make_persona, make_persona_file
from .gate import gate

__all__ = [
    # deterministic prompt engine
    "Template", "build_template", "render", "render_file", "templates_root",
    "list_templates", "load_template", "render_template", "render_template_blocks",
    "TemplateAttributeMixin", "TemplateMethodMixin",
    # cognition chains
    "chain_notation", "parse_chain", "validate_chain",
    "attention_block_payload", "cor_payload", "skillchain_payload",
    "render_attention_chain", "render_cor", "render_skillchain",
    # personas
    "make_persona", "make_persona_file",
    # optional grammar gate
    "gate",
]

__version__ = "0.1.0"
