"""
prompt_engineering — the deterministic prompt-engine base.

THE shared foundation of the chaincompiler ecosystem (rule: everyone imports DOWN from here).
Three layers, all stdlib except the optional `rulecatcher` dep behind the gate:
  - prompt_engine + template_mixins : data -> prompt, deterministic (same input -> same output)
  - cognition                       : attention-chain / chain-of-reasoning / skill-chain as templates
  - gate (optional)                 : learned-grammar lint on the `rulecatcher` package

P1 (see chaincompiler/REBUILD-SPEC.md) — now folded in so accc/corcc/sccc import DOWN from here:
  - grammar  : the rulecatcher seam (learn / gate / grammar_lines / foreign_tokens), PERSISTENT scope
  - skillpack: write_skill / slugify / skill_markdown  (D4: skilltree-aware placement is the next step)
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
    cor_skeleton,
    cor_payload,
    skillchain_payload,
    render_attention_chain,
    render_cor,
    render_skillchain,
)
from .persona import make_persona, make_persona_file
from .gate import gate
# the rulecatcher seam (PERSISTENT, connection-based) — moved down from chaincompiler.bridge (§4).
# NOTE: the persistent gate(connection, chain, *, scope) is intentionally NOT re-exported at top level
# (it would clash with the ephemeral gate(text, exemplars) above) — use `prompt_engineering.grammar.gate`.
from .grammar import learn, grammar_lines, foreign_tokens
# the skill-packager — moved down from chaincompiler.skillpack (§7); skilltree-aware (D4).
from .skillpack import slugify, skill_markdown, write_skill, cohere_skills

__all__ = [
    # deterministic prompt engine
    "Template", "build_template", "render", "render_file", "templates_root",
    "list_templates", "load_template", "render_template", "render_template_blocks",
    "TemplateAttributeMixin", "TemplateMethodMixin",
    # cognition chains
    "chain_notation", "parse_chain", "validate_chain",
    "attention_block_payload", "cor_skeleton", "cor_payload", "skillchain_payload",
    "render_attention_chain", "render_cor", "render_skillchain",
    # personas
    "make_persona", "make_persona_file",
    # optional grammar gate (ephemeral) + the persistent rulecatcher seam (grammar.py)
    "gate", "learn", "grammar_lines", "foreign_tokens",
    # skill-packager (skilltree-aware, D4)
    "slugify", "skill_markdown", "write_skill", "cohere_skills",
]

__version__ = "0.1.0"
