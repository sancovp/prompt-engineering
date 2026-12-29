#!/usr/bin/env python3
"""new_template_skill.py — scaffold a NEW Claude Code skill package for a prompt template.

Each prompt template can become its own skill: this writes a complete, self-contained skill directory
(the engine in lib/, a SKILL.md, a make_prompt.py, and templates/<slug>/ with the blocks) so the new
template ships as an installable skill. The name is text; every path and call in the skill uses its slug.

  # clone an existing template into a new skill:
  python scripts/new_template_skill.py --name my-reviewer --out ~/.claude/skills --from-template persona

  # build from your own block payload files:
  python scripts/new_template_skill.py --name my-reviewer --out DIR --blocks sys.json persona.json rules.json
"""
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

ENGINE_LIB = Path(__file__).resolve().parent.parent / "prompt_engineering"
TEMPLATES = Path(__file__).resolve().parent.parent / "prompt_engineering" / "templates"

sys.path.insert(0, str(ENGINE_LIB))
from prompt_engine import render_file  # noqa: E402
from skillpack import skill_markdown, slugify  # noqa: E402  (APE's one writer of a SKILL.md, and a skill's folder name)

DESCRIPTION = ('Renders the "{name}" prompt template deterministically (built from blocks). '
               'Use to produce the {name} prompt the same way every time.')
WHEN_TO_USE = "Whenever you need the {name} prompt; same spec renders the same prompt every time."

SKILL_BODY = '''# {name} — a prompt-template skill

This skill renders one prompt template, **{name}**, built from the blocks in `templates/{slug}/`.

```python
import sys
from pathlib import Path
SKILL = Path(".")   # this skill's folder; from anywhere else, its full path (${{CLAUDE_SKILL_DIR}})
sys.path.insert(0, str(SKILL / "lib"))
from prompt_engine import render_template
print(render_template("{slug}", base=SKILL / "templates"))   # the same prompt every time
```

Or from the shell: `python3 scripts/make_prompt.py`. Both need `pydantic-stack-core` installed.

## Files (relative to this skill)
- `lib/prompt_engine.py`, `lib/blocks.py` — the deterministic engine (on pydantic-stack-core)
- `templates/{slug}/template.json` + block payloads — the prompt template
- `scripts/make_prompt.py` — render it from the command line
'''

MAKE_PROMPT = '''#!/usr/bin/env python3
import sys
from pathlib import Path
SKILL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL / "lib"))
from prompt_engine import render_template
print(render_template("{slug}", base=SKILL / "templates"))
'''


def _checked_blocks(from_template, block_paths):
    """The block files to copy, in order, each one read and rendered: a missing file, one that is no block, or two
    that would land on one name are refused here, before anything is written."""
    if from_template:
        src = TEMPLATES / from_template
        paths = [src / b for b in json.loads((src / "template.json").read_text(encoding="utf-8")).get("blocks", [])]
    elif block_paths:
        paths = [Path(p) for p in block_paths]
    else:
        raise ValueError("provide from_template or block_paths")
    names = [p.name for p in paths]
    clash = sorted({n for n in names if names.count(n) > 1 or n == "template.json"})
    if clash:
        raise ValueError(f"each block file needs a file name of its own, and none may be template.json: {clash}")
    for p in paths:
        try:
            render_file(p)
        except Exception as e:
            raise ValueError(f"{p} is not a block that renders: {type(e).__name__}: {e}") from e
    return paths


WROTE = ".new-template-skill-wrote.json"      # the sum of every file a stamp wrote, left in the skill's folder


def _sum(held):
    return hashlib.sha256(held).hexdigest()[:16]


def _refuse_what_is_not_ours(out, files):
    """Refuse to write `files` (path in `out` -> bytes) where one of them stands and is neither the same nor as an earlier stamp
    left it: a person's own file, or one they changed since. Each is named, and nothing is written."""
    try:
        told = json.loads((out / WROTE).read_text(encoding="utf-8"))["files"]
        told = told if isinstance(told, dict) else {}
    except (OSError, ValueError, KeyError, TypeError):
        told = {}
    theirs = []
    for rel, new in files.items():
        at = out / rel
        if os.path.lexists(at):
            held = at.read_bytes() if at.is_file() and not at.is_symlink() else None
            if held is None or (held != new and told.get(rel) != _sum(held)):
                theirs.append(rel)
    if theirs:
        raise FileExistsError(f"{out} holds {', '.join(theirs)}, not made by this script or changed since, so nothing was written; "
                              f"choose another name or folder, or move {'it' if len(theirs) == 1 else 'them'} out first")


def scaffold_skill(name, out_dir, from_template=None, block_paths=None):
    """Create a self-contained skill package for a prompt template, its folder its name's slug. Returns its path.

    Stamping the same name again renews that skill. A folder already holding any other skill is refused, and so is one where a
    file it would write is somebody's own or was changed since it was stamped."""
    name = " ".join(str(name).split())
    slug = slugify(name)
    paths = _checked_blocks(from_template, block_paths)
    out = Path(out_dir).expanduser() / slug
    manifest = out / "templates" / slug / "template.json"
    if (out / "SKILL.md").exists():
        held = json.loads(manifest.read_text(encoding="utf-8")).get("name") if manifest.exists() else None
        if held != name:
            raise FileExistsError(f"{out} already holds another skill ({held or 'not stamped by this script'}); "
                                  f"choose another name or folder")
    files = {"lib/blocks.py": (ENGINE_LIB / "blocks.py").read_bytes(),
             "lib/prompt_engine.py": (ENGINE_LIB / "prompt_engine.py").read_bytes(),
             **{f"templates/{slug}/{p.name}": p.read_bytes() for p in paths},
             f"templates/{slug}/template.json": (json.dumps({"name": name, "description": f"The {name} prompt template.",
                                                             "blocks": [p.name for p in paths]}, indent=2) + "\n").encode("utf-8"),
             "SKILL.md": skill_markdown(name, DESCRIPTION.format(name=name), SKILL_BODY.format(name=name, slug=slug),
                                        extra={"when_to_use": WHEN_TO_USE.format(name=name)}).encode("utf-8"),
             "scripts/make_prompt.py": MAKE_PROMPT.format(slug=slug).encode("utf-8")}
    _refuse_what_is_not_ours(out, files)
    for rel, held in files.items():
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        (out / rel).write_bytes(held)
    (out / WROTE).write_text(json.dumps({"files": {rel: _sum(held) for rel, held in files.items()}}, indent=1) + "\n", encoding="utf-8")
    return str(out)


def main():
    ap = argparse.ArgumentParser(description="Scaffold a new skill package for a prompt template.")
    ap.add_argument("--name", required=True, help="skill / template name")
    ap.add_argument("--out", required=True, help="directory to create the skill in")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--from-template", help="clone an existing stored template's blocks")
    g.add_argument("--blocks", nargs="+", help="block payload JSON files to include")
    args = ap.parse_args()
    try:
        path = scaffold_skill(args.name, args.out, from_template=args.from_template, block_paths=args.blocks)
    except (OSError, ValueError) as e:
        ap.error(str(e))
    print(f"Created skill package: {path}")


if __name__ == "__main__":
    main()
