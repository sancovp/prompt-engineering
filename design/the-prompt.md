# The blocks and the prompt — the code, line by line

REFERENCE DETAIL — READ when its topic is the active task; NOT deprecated, NOT skippable

It details [DESIGN.md](../DESIGN.md) §1: the typed blocks every prompt is a stack of, the engine that renders a block
or a stored template, the persona made from a small spec, the generators that roll a sequence of chains into one
prompt, and the package's public names. The design of the group is §1; this page holds its code.

## `prompt_engineering/blocks.py` — 192 lines

The base every other module builds on: each block is a typed `RenderablePiece` of `pydantic-stack-core` that renders
itself, and a prompt is a `MetaStack` of them. Without it no module here has a block to render. It imports
`pydantic` and `pydantic_stack_core`; `prompt_engine.py`, `persona.py`, `generator.py`, `cognition.py` and
`__init__.py` import it, and so do the packages above APE through `__init__.py`.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-14 | the module docstring | says a prompt is a `MetaStack` of `RenderablePiece`s, lists the blocks, the composition and the declarative read | — | — |
| 15-22 | the imports | brings in `typing`, `pydantic.Field` and `RenderablePiece`, `MetaStack`, `generate_output_from_metastack` | — | `pydantic`, `pydantic_stack_core` |
| 23-31 | `Text` | raw text, rendered as given | `generator.py` (`PersonaGenerator.blocks`), `cognition.py`, a block spec of type `Text` | — |
| 32-40 | `Heading` | a markdown heading of level 1 to 6 | `generator.py` (`PersonaGenerator.blocks`), `cognition.py`, a block spec | — |
| 41-50 | `Section` | a heading and a body paragraph | `persona.py` (`make_persona`), a block spec | — |
| 51-62 | `Role` | the line `You are {role}.`, with `Your mission is to {mission}.` when a mission is given | `persona.py` (`make_persona`), a block spec | — |
| 63-73 | `BulletList` | a bullet list, under a `## title` when one is given | `persona.py` (`make_persona`), a block spec | — |
| 74-83 | `KeyValue` | a list of `**key**: value` lines, under a `## title` when one is given | a block spec | — |
| 84-92 | `Fenced` | a fenced code block with its language | `cognition.py`, a block spec | — |
| 93-105 | `Template` | a `str.format` template filled from `values`, with no code run | a block spec, OnionMorph's `server.py` | `str.format` |
| 106-119 | `Group` | a bundle of pieces that is itself a piece, so it nests inside another stack; `add_piece` appends one | a block spec with `pieces`, through `block_from_dict`; no module of the package | each piece's `render` |
| 120-129 | `REGISTRY` | the block types by name, which a declarative spec names in its `type` | `register_block`, `block_from_dict`, `__init__.py` | — |
| 130-136 | `register_block` | adds a block type to `REGISTRY`, as a call or a class decorator | `cognition.py` (its chain blocks), `__init__.py`; no program outside APE | — |
| 137-154 | `block_from_dict` | builds a block from `{"type": <name>, **fields}`, building nested `pieces` from their own specs; refuses a spec with no type or an unknown type | `_coerce`, `prompt_engine.render`, `prompt_engine.render_template` through `render_prompt`, `__init__.py` | `REGISTRY`, itself |
| 155-162 | `PieceLike` · `_coerce` | a piece or its spec, and the turn of a spec into a piece | `prompt` | `block_from_dict` |
| 163-172 | `prompt` | composes pieces and specs, lists flattened, into one `MetaStack` | `render_prompt`, `generator.BigGenerator.metastack`, `test_prompt_engine.py`, `__init__.py` | `_coerce`, `MetaStack` |
| 173-177 | `render_prompt` | composes and renders a prompt in one call | `persona.make_persona`, `prompt_engine.render_template`, `test_prompt_engine.py`, `__init__.py`, OnionMorph's `server.py` | `prompt`, `generate_output_from_metastack` |
| 178-181 | `render_blocks` | `render_prompt` under a second name, kept for earlier callers | `__init__.py` | — |
| 182-192 | `__all__` | the module's public names, the foundation's three re-exported so the packages above import them from APE | `__init__.py` | — |

## `prompt_engineering/prompt_engine.py` — 85 lines

The engine that renders one block spec, or a stored prompt template — a folder of block specs and its manifest — into
one prompt. Without it a template would have no loader. It imports `blocks.py`; `__init__.py` re-exports it, and
`scripts/make_prompt.py` and `test_prompt_engine.py` call it.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-20 | the module docstring | the vocabulary (block, prompt, prompt template) and the top-level functions | — | — |
| 21-30 | the imports | `json`, `pathlib`, `typing`, and the blocks, read as a package or, loaded alone, from the folder | — | `blocks.py` |
| 31-36 | `render` | one block or block spec into its prompt chunk | `render_file`, `render_template_blocks`, `test_prompt_engine.py` | `block_from_dict`, the block's `render` |
| 37-41 | `render_file` | a block spec read from a JSON file, rendered | `scripts/make_prompt.py`, `test_prompt_engine.py` | `render` |
| 42-49 | the template convention | a comment: a template is a folder holding `template.json` and its block files, added by dropping a folder | — | — |
| 50-53 | `templates_root` | the folder templates are read from: the one given, else `templates/` beside this file | `list_templates`, `load_template` | — |
| 54-61 | `list_templates` | the names of every folder holding a `template.json` | `scripts/make_prompt.py`, `test_prompt_engine.py` | `templates_root` |
| 62-71 | `load_template` | the manifest and each block spec it lists, in order | `render_template`, `render_template_blocks` | `templates_root` |
| 72-77 | `render_template` | a template into one prompt, its blocks composed in order | `scripts/make_prompt.py`, `test_prompt_engine.py`, cave-teams' `cave.py` | `load_template`, `render_prompt` |
| 78-83 | `render_template_blocks` | each block of a template rendered on its own, by its file's name | `scripts/make_prompt.py`, `test_prompt_engine.py` | `load_template`, `render` |
| 84-85 | `__all__` | the module's public names | `__init__.py` | — |

## `prompt_engineering/persona.py` — 54 lines

A whole persona prompt from a small spec: a role block, a persona section, a chain of reasoning, rules and an output
section, composed as one stack. It is the worked example of a persona made of APE's blocks, which the persona
generator rolls up. It imports `blocks.py` and `cognition.py`; `__init__.py` re-exports it, and
`scripts/make_persona.py` and `test_persona.py` call it.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-13 | the module docstring | the spec's fields: name, role, voice, mission, reasoning, rules, output | — | — |
| 14-25 | the imports | `json`, `pathlib`, `typing`, the blocks and `ChainOfReasoning`, as a package or alone | — | `blocks.py`, `cognition.py` |
| 26-48 | `make_persona` | a `Role` from role and mission; a `Persona` section from name and voice; a `ChainOfReasoning` when reasoning is given; a `Rules` list; an `Output format` section; rendered as one prompt | `make_persona_file`, `test_persona.py`, cave-teams' `cave.py` | `Role`, `Section`, `ChainOfReasoning`, `BulletList`, `render_prompt` |
| 49-52 | `make_persona_file` | the spec read from a JSON file | `scripts/make_persona.py`, `test_persona.py` | `make_persona` |
| 53-54 | `__all__` | the module's public names | `__init__.py` | — |

## `prompt_engineering/generator.py` — 149 lines

The generators that roll a sequence of chains into one prompt: the big generator over attention chains, chains of
reasoning and skill chains, and the persona generator built on it, which wraps the chains in a role block. Outside APE,
OnionMorph's `lib/persona.py` renders through it, and ChainCompiler ships it as two capability skills,
`big-generator` and `persona-generator`. It imports `blocks.py`
and `cognition.py`; `__init__.py` re-exports it; `test_capstone.py` calls it.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-11 | the module docstring | a template sequence of `(kind, spec)` entries into one callable that renders it | — | — |
| 12-25 | the imports | `typing`, `pydantic.Field`, the blocks and the three chain blocks, as a package or alone | — | `blocks.py`, `cognition.py` |
| 26-32 | `CHAIN_TYPES` | the chain block for each kind: `ac`, `cor`, `sc` | `chain_block` | — |
| 33-37 | `ChainEntry` | a `(kind, spec)` pair, or a piece passed through as it is | — | — |
| 38-48 | `chain_block` | the piece for one entry; refuses an unknown kind | `BigGenerator.blocks`, `PersonaGenerator.chain_blocks` | `CHAIN_TYPES` |
| 49-73 | `BigGenerator` | holds the sequence; `blocks` builds each entry's piece, `metastack` composes them, `render` and a call render the prompt | `big_generator`, `PersonaGenerator`, `test_capstone.py` | `chain_block`, `prompt` |
| 74-78 | `big_generator` | a `BigGenerator` for a sequence | `test_capstone.py` | `BigGenerator` |
| 79-99 | `XmlRole` | the role block: a `<role name=…>` element holding a description and named fields, wrapping the chain blocks | `PersonaGenerator.blocks` | each inner piece's `render` |
| 100-138 | `PersonaGenerator` | a big generator with a name, a role and fields; in `xml` mode one `XmlRole` wrapping the chains, in `markdown` mode a `# name` heading, a `You are …` line and the fields, then the chains; refuses any other mode | `persona_generator`, `test_capstone.py` | `BigGenerator`, `chain_block`, `XmlRole`, `Heading`, `Text` |
| 139-146 | `persona_generator` | a `PersonaGenerator` for a name and a sequence | `test_capstone.py`, OnionMorph's `lib/persona.py`, ChainCompiler's `persona-generator` skill | `PersonaGenerator` |
| 147-149 | `__all__` | the module's public names | `__init__.py` | — |

## `prompt_engineering/__init__.py` — 78 lines

The package's public names, gathered from every module so a program imports APE as one name. Without it each caller
would import module by module. It imports every module of the package; every program above APE imports it.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-16 | the package docstring | what each module holds, `generator.py` and `meta_ape.py` left out | — | — |
| 17-24 | the blocks' names | re-exported from `blocks.py` | every caller of APE | `blocks.py` |
| 25-29 | the engine's names | re-exported from `prompt_engine.py` | every caller of APE | `prompt_engine.py` |
| 30-35 | the chains' names | re-exported from `cognition.py` | every caller of APE | `cognition.py` |
| 36-37 | the persona's names | re-exported from `persona.py` | every caller of APE | `persona.py` |
| 38-40 | the generators' names | re-exported from `generator.py` | every caller of APE | `generator.py` |
| 41-42 | meta-APE's names | re-exported from `meta_ape.py` | every caller of APE | `meta_ape.py` |
| 43-47 | the gates' names | the one-call `gate` and the database gate's `learn`, `grammar_lines`, `foreign_tokens`; the database `gate` left under `prompt_engineering.grammar`, since its name would clash | every caller of APE | `gate.py`, `grammar.py` |
| 48-49 | the skill writer's names | re-exported from `skillpack.py` | every caller of APE | `skillpack.py` |
| 50-51 | `__version__` | the package's version string | — | — |
| 52-78 | `__all__` | every public name of the package | `from prompt_engineering import *` | — |
