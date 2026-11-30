# prompt-engineering (APE) — DESIGN

## READ ORDER

APE is the base layer under ChainCompiler: a deterministic prompt builder. Read this page whole; for the reasons
behind the rebuild onto `pydantic-stack-core` and the capstone generators, read `design/META-APE-ARCHITECTURE.md`.
A change follows §4. It has no child design.

ARCHIVE AND PROGRAM FOLDERS: `examples` · `prompt_engineering/templates`

## §0 What it is

A PROGRAM: the Python package `agent-prompt-engineering` on PyPI, imported as `prompt_engineering`, with its own
`SKILL.md` so an agent can use it. Same inputs give the same prompt every time: no model call, no randomness. It
depends on `pydantic-stack-core` (the block base), `rulecatcher` (the grammar learner) and `agent-skilltree` (where
a coordinate-addressed skill is placed). ChainCompiler's packages import it and it imports none of them, so a fault
here is fixed here first. It is configurable: it names no person, machine or path.

## §1 The blocks and the prompt

- `prompt_engineering/blocks.py` — the block library. Every prompt is a stack of typed blocks (`Text`, `Heading`,
  `Section`, `Role`, `BulletList`, `KeyValue`, `Fenced`, `Template`, `Group`), each rendering itself; `prompt` and
  `render_prompt` compose them, `block_from_dict` and `register_block` read a block from data. Built on
  `pydantic_stack_core`; every other module here builds on it.
- `prompt_engineering/prompt_engine.py` — renders one block spec or a stored template (a folder of block files under
  `prompt_engineering/templates/`) into one prompt; uses `blocks.py`.
- `prompt_engineering/persona.py` — a whole persona prompt from a small spec; uses `blocks.py` and `cognition.py`.
- `prompt_engineering/generator.py` — the generators that roll a sequence of chains into one prompt
  (`big_generator`, `persona_generator`); uses `blocks.py` and `cognition.py`.
- `prompt_engineering/__init__.py` — the package's public names, re-exported from the modules above and below.

## §2 The chains and the gate

- `prompt_engineering/cognition.py` — the three chain kinds as blocks: the attention chain, the chain of reasoning
  (which nests an attention chain) and the skill chain; `parse_chain`, `validate_chain`, `cor_skeleton`. ChainCompiler's
  compilers render through these.
- `prompt_engineering/gate.py` — the one-call gate: given example chains, it learns their grammar with `rulecatcher`
  and says whether a candidate is in the language, and whether a miss is steerable or foreign.
- `prompt_engineering/grammar.py` — the same gate kept in a database: learn once into a scope, gate many times,
  list the grammar for a prompt. ChainCompiler's compilers import it.

## §3 The skill writer

- `prompt_engineering/skillpack.py` — the one place a skill folder's `SKILL.md` is written (`skill_markdown`,
  `write_skill`), shared by every ChainCompiler compiler; `cohere_skills` places skills as a coordinate-addressed
  tree through `skilltree`. Every frontmatter value is written so a YAML reader gets the same string back
  (`yaml_scalar`): plain when a plain value is safe, double-quoted otherwise with every character YAML would refuse or fold written as its escape, so a description may
  hold a colon and a space, a hash, a leading bracket, a tab, a line break or a control character.
- `prompt_engineering/meta_ape.py` — writes APE's own build functions as skills, through `skillpack.py`.

## §4 Tests, scripts and release

- `test_prompt_engine.py` · `test_persona.py` · `test_cognition.py` · `test_gate.py` · `test_capstone.py` ·
  `test_skillpack.py` — one test file per module group, run with `python3 -m pytest`; each also runs as a script.
- `scripts/make_prompt.py` · `scripts/make_persona.py` — render a block, a template or a persona from the command
  line. `scripts/new_template_skill.py` — stamps a new prompt-template skill.
- `pyproject.toml` — the package's name, version and dependencies.
- A change is made in a worktree, its version raised in `pyproject.toml`, its entry written in `CHANGELOG.md`, its
  tests and ChainCompiler's suite run against it, then merged; the monorepo's publisher mirrors this folder to its
  public repository and uploads the new version to PyPI.
