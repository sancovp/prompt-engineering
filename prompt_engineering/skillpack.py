"""skillpack.py — a markdown body → a publishable `<name>/SKILL.md` dir.

The canonical output of every *CC is a MARKDOWN FILE carrying the chain / instructions in its custom
syntax; wrapping it as `<name>/SKILL.md` is the easiest way to publish it so any agent auto-loads it.
This is the one place that wrapper is written, shared by ACCC / CORCC / SCCC.

Moved DOWN from `chaincompiler.skillpack` (REBUILD-SPEC.md §7) so the *CC import it from the base.

D4: `write_skill(..., coordinate=True)` and `cohere_skills(root)` place skills as COORDINATE-ADDRESSED
nodes via `skilltree` (rule 25) — ALL skill stuff is built on skilltree. The default (`coordinate=False`)
preserves the exact original behavior, so the *CC and their tests keep working unchanged.
"""
from __future__ import annotations

import json
from pathlib import Path
import re


def slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "skill"


_YAML_WORDS = {"true", "false", "null", "yes", "no", "on", "off", "~"}
# what a JSON string leaves raw and a YAML double-quoted scalar cannot hold as itself: DEL and the C1 controls, the
# Unicode line and paragraph separators (YAML folds them as line breaks), the byte-order mark, the two non-characters,
# and a surrogate standing alone
_UNSAFE_QUOTED = re.compile("[\x7f-\x9f\u2028\u2029\ufeff\ufffe\uffff\ud800-\udfff]")


def yaml_scalar(value) -> str:
    """A frontmatter value as YAML reads it back unchanged: written plain when a plain scalar is safe, and as a
    double-quoted scalar otherwise — a colon followed by a space, a ` #`, a leading bracket, quote or other
    indicator, a trailing colon, a tab, a line break or any other character that does not print, a word YAML reads
    as a boolean or null, a number. In the quoted form every character YAML would refuse or fold is written as its
    escape."""
    s = str(value)
    plain = (bool(s) and s == s.strip() and s.isprintable() and s[0].isalpha() and ": " not in s and " #" not in s
             and not s.endswith(":") and s.lower() not in _YAML_WORDS and not _UNSAFE_QUOTED.search(s))
    if plain:
        return s
    return _UNSAFE_QUOTED.sub(lambda m: "\\u%04x" % ord(m.group()), json.dumps(s, ensure_ascii=False))


def skill_markdown(name: str, description: str, body: str, *, extra: dict[str, str] | None = None) -> str:
    """Render the SKILL.md text (frontmatter + body). This IS the artifact. Every frontmatter value is written so a
    YAML reader gets the same string back (`yaml_scalar`)."""
    fm = [f"name: {slugify(name)}", f"description: {yaml_scalar(description)}"]
    for k, v in (extra or {}).items():
        fm.append(f"{k}: {yaml_scalar(v)}")
    front = "\n".join(fm)
    return f"---\n{front}\n---\n\n{body.rstrip()}\n"


def write_skill(
    name: str,
    description: str,
    body: str,
    *,
    out_dir: str | Path,
    extra: dict[str, str] | None = None,
    coordinate: bool = False,
) -> Path:
    """Write `<out_dir>/<slug>/SKILL.md` and return its path.

    D4 — if `coordinate=True`, the skill is written into skilltree's recursive `.claude/skills/` layout
    (`<out_dir>/.claude/skills/<slug>/SKILL.md`), ready to be COORDINATE-ADDRESSED (rule 25). Write all
    your skills with `coordinate=True`, then call `cohere_skills(out_dir)` ONCE: skilltree assigns each a
    hierarchical coordinate (e.g. `0.1`, `0.2`), rewrites breadcrumbs, and writes `skilltree.json`.
    (Cohering once over the finished forest is skilltree's idiom — emitting after every write would keep
    re-rooting the tree.) Default `False` keeps the plain loose-dir behavior.
    """
    slug = slugify(name)
    base = Path(out_dir)
    # coordinate mode → skilltree's `.claude/skills/` root; else the plain `<out_dir>/<slug>/` loose dir.
    parent = base / ".claude" / "skills" if coordinate else base
    pkg = parent / slug
    pkg.mkdir(parents=True, exist_ok=True)
    md = skill_markdown(name, description, body, extra=extra)
    skill_path = pkg / "SKILL.md"
    skill_path.write_text(md, encoding="utf-8")
    return skill_path


def cohere_skills(root: str | Path, *, forest_name: str | None = None) -> dict:
    """Place every skill under `root` as a COORDINATE-ADDRESSED node (D4, rule 25).

    Thin wrapper over `skilltree.emit(root, root_forest=True)`: assigns hierarchical coordinates,
    rewrites breadcrumbs, synthesizes a forest root, and writes `skilltree.json`. `skilltree` is imported
    lazily so the pure deterministic prompt engine carries no hard skilltree requirement. Returns
    skilltree's emit report: `{ok, nodes, synthesized_root, root, moves, journal}`.
    """
    from skilltree import emit
    return emit(str(root), root_forest=True, forest_name=forest_name)


__all__ = ["slugify", "skill_markdown", "write_skill", "cohere_skills"]
