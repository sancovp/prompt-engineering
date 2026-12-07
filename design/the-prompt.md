# The blocks and the prompt — the code, line by line

REFERENCE DETAIL — READ when its topic is the active task; NOT deprecated, NOT skippable

It details [DESIGN.md](../DESIGN.md) §1: the typed blocks every prompt is a stack of, the engine that renders a block
or a stored template, the persona's one template and its syntaxes, the persona made from a small spec, the generators that roll a sequence of chains into one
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
| 23-31 | `Text` | raw text, rendered as given | `persona_syntax.as_piece` (a section given as a string), `cognition.py`, a block spec of type `Text` | — |
| 32-40 | `Heading` | a markdown heading of level 1 to 6 | `cognition.py`, a block spec | — |
| 41-50 | `Section` | a heading and a body paragraph | `persona.py` (`make_persona`), `persona_syntax.MakePersonaSyntax`, a block spec | — |
| 51-62 | `Role` | the line `You are {role}.`, with `Your mission is to {mission}.` when a mission is given | `persona_syntax.py` (`Identity`, the makers' syntaxes), a block spec | — |
| 63-73 | `BulletList` | a bullet list, under a `## title` when one is given | `persona.py` (`make_persona`), a block spec | — |
| 74-83 | `KeyValue` | a list of `**key**: value` lines, under a `## title` when one is given | a block spec | — |
| 84-92 | `Fenced` | a fenced code block with its language | `cognition.py`, a block spec | — |
| 93-105 | `Template` | a `str.format` template filled from `values`, with no code run | a block spec, OnionMorph's `server.py` | `str.format` |
| 106-119 | `Group` | a bundle of pieces that is itself a piece, so it nests inside another stack; `add_piece` appends one | a block spec with `pieces`, through `block_from_dict`; no module of the package | each piece's `render` |
| 120-129 | `REGISTRY` | the block types by name, which a declarative spec names in its `type` | `register_block`, `block_from_dict`, `__init__.py` | — |
| 130-136 | `register_block` | adds a block type to `REGISTRY`, as a call or a class decorator | `cognition.py` (its chain blocks), `persona_syntax.py` (`Identity`, `Modes`, `Persona`, `register_syntax`), `__init__.py`; no program outside APE | — |
| 137-154 | `block_from_dict` | builds a block from `{"type": <name>, **fields}`, building nested `pieces` from their own specs; refuses a spec with no type or an unknown type | `_coerce`, `prompt_engine.render`, `prompt_engine.render_template` through `render_prompt`, `persona_syntax.as_piece`, `__init__.py` | `REGISTRY`, itself |
| 155-162 | `PieceLike` · `_coerce` | a piece or its spec, and the turn of a spec into a piece | `prompt` | `block_from_dict` |
| 163-172 | `prompt` | composes pieces and specs, lists flattened, into one `MetaStack` | `render_prompt`, `generator.BigGenerator.metastack`, `test_prompt_engine.py`, `__init__.py` | `_coerce`, `MetaStack` |
| 173-177 | `render_prompt` | composes and renders a prompt in one call | `prompt_engine.render_template`, `test_prompt_engine.py`, `__init__.py`, OnionMorph's `server.py` | `prompt`, `generate_output_from_metastack` |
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

## `prompt_engineering/persona.py` — 49 lines

A whole persona prompt from a small spec: the one template, in the syntax registered as `make_persona` — a role line, a
persona section, a chain of reasoning, rules and an output section. It is the worked example of a persona made of APE's
blocks. It imports `blocks.py`, `cognition.py` and `persona_syntax.py`; `__init__.py` re-exports it, and
`scripts/make_persona.py`, `test_persona.py`, `test_persona_syntax.py`, cave-teams' `cave.py` and OnionMorph's
`custodian.py` call it.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-15 | the module docstring | the spec's fields: name, role, voice, mission, reasoning, rules, output; the syntax it fills | — | — |
| 16-30 | the imports | `json`, `pathlib`, `typing`, `BulletList`, `Section`, `ChainOfReasoning`, `Identity` and `MakePersonaSyntax`, as a package or alone | — | `blocks.py`, `cognition.py`, `persona_syntax.py` |
| 31-44 | `make_persona` | fills `MakePersonaSyntax` from the spec: an `Identity` from name, role, mission and voice; a `ChainOfReasoning` when reasoning is given; a `Rules` list; an `Output format` section; renders it | `make_persona_file`, `test_persona.py`, `test_persona_syntax.py`, cave-teams' `cave.py`, OnionMorph's `custodian.py` | `Identity`, `ChainOfReasoning`, `BulletList`, `Section`, `MakePersonaSyntax` |
| 45-48 | `make_persona_file` | the spec read from a JSON file | `scripts/make_persona.py`, `test_persona.py` | `make_persona` |
| 49-49 | `__all__` | the module's public names | `__init__.py` | — |

## `prompt_engineering/persona_syntax.py` — 439 lines

The persona's one template, `Persona`, and the persona syntaxes it is written in (§1). A syntax is a subclass of
`Persona` built the way pydantic-stack-core builds a template: a `MetaStack` whose typed fields are its sections, each a
`RenderablePiece` that may nest further pieces; it declares its sections and their order, a `format_<section>` method
where a section renders its own way, the marker tokens that bound each section, the frame around the whole and the one
language it is written in, and it reads its own text back into its sections by those markers. Beside its fixed
sections a syntax may hold an open list of kinded blocks, each between its own kind's markers. A persona whose text
would not read back is refused, and a syntax that cannot work is refused at registration; a persona is checked against
its language by `check`. `Persona` is also a `RenderablePiece`, so a persona is a block like any other. It imports
`blocks.py`, `cognition.py` and `languages.py`; `persona.py`, `generator.py` and `__init__.py` import it, and
`test_persona_syntax.py` proves it.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-17 | the module docstring | what a persona syntax declares, and when it works | — | — |
| 18-37 | the imports | `re`, `typing`, `pydantic`'s `BeforeValidator` and `Field`, the blocks, the two chain blocks and their notation, and the language registry, as a package or alone | — | `blocks.py`, `cognition.py`, `languages.py` |
| 38-46 | `as_piece` | a section's value as a piece: a block kept, a declarative spec built, a string made `Text` | `Piece`, `as_pieces` | `Text`, `block_from_dict` |
| 47-53 | `as_pieces` | each value of a list section made a piece | `Pieces` | `as_piece` |
| 54-67 | `to_spec` | a value as declarative data, every piece written with its block type, nested pieces included | `Persona.spec`, itself | — |
| 68-70 | `Piece`, `Pieces` | the field types a section takes: one piece, or a list of pieces, each coerced on the way in | every syntax's section fields | `as_piece`, `as_pieces` |
| 71-74 | `MODE_INSTRUCTION` | the instruction that switches a persona's modes, as the agent is told it | `Modes.render`, `__init__.py`, `test_persona_syntax.py` | — |
| 75-81 | `mission_line` | the role line with its mission; a mission given with no role still said | `MakePersonaSyntax`, `GeneratorMarkdownSyntax` | `Role` |
| 82-99 | `Identity` | who a persona is: name, role, mission, voice and further named fields; renders the name and the role in one line, `You are <name>, <role>.`, then the mission, the voice and the fields | the makers' syntaxes, `persona.make_persona`, `generator.PersonaGenerator.blocks` | — |
| 100-110 | `Modes` | the mode instruction, with the other personas the agent carries | `Persona.modes` | `MODE_INSTRUCTION` |
| 111-113 | `KIND` | the pattern a block's kind matches: a name of letters, digits, `-` and `_` | `KindedBlock` | — |
| 114-129 | `KindedBlock` | one block of an open kind: its kind, its body and the language it is written in (the persona's own when none is given); refuses a kind that is no name; renders its body | `Persona.blocks`, `Persona.check`, `test_persona_syntax.py` | `KIND`; registered by `register_block` |
| 130-141 | `Legend` | the key of a persona's language: each term with what it means, rendered under its title; placed in a section | a syntax's section, `test_persona_syntax.py` | registered by `register_block` |
| 142-144 | `SYNTAXES` | the registered syntaxes by name | `register_syntax`, `persona_syntax`, `list_syntaxes` | — |
| 145-163 | `Persona`, its declarations | the template's base: its syntax name, its sections, its marker tokens, its one language (`rune` by default), the separator joining sections and list pieces, the stack's own pieces typed so a spec builds them again, and the three sections it carries, `blocks`, `modes` and `extra` | every syntax, `block_from_dict` | `MetaStack`, `RenderablePiece` |
| 164-171 | `Persona.model_post_init` | refuses blocks given to a syntax with no place for them, and a block whose kind is one of the syntax's sections | pydantic, when a persona is made | — |
| 172-185 | `Persona.format_section` | one section's text: the syntax's `format_<section>`, else the piece's own render, a list's pieces joined; `extra` with the `MetaStack`'s own `pieces` after it | `parts`, `FiveLevelSyntax.format_section` | each piece's `render` |
| 186-199 | `Persona.parts` | every section held, in the syntax's order, an empty one left out; the kinded blocks as `[kind, body]` pairs | `render`, `test_persona_syntax.py` | `format_section` |
| 200-203 | `Persona.spec` | every field as data, the same syntax made from it again | `test_persona_syntax.py` | `to_spec` |
| 204-208 | `Persona.marked` | a section's text between its opening and closing markers | `render` | — |
| 209-212 | `Persona.frame` | the whole around the marked sections; a syntax overrides it | `render` | — |
| 213-234 | `Persona.render` | refuses a kinded block holding one of the syntax's markers; the sections marked, each kinded block between its own kind's markers, joined and framed; refused, naming the sections, when the text does not read back to the same sections | every caller that renders a persona | `_marker_in`, `parts`, `marked`, `frame`, `read` |
| 235-244 | `Persona._marker_in` | whether a text holds an opening or a closing marker this persona's text is read by — one naming a section of its syntax or the kind of one of its blocks; a token of the same shape naming anything else reads back as text | `render` | — |
| 245-267 | `Persona.check` | the persona against its language: each kinded block graded and, written in its language, gated, a drift listed as a melt and a body in no language listed as prose; each chain section's notation gated as a rune chain; a block naming a language registered nowhere refused | `test_persona_syntax.py`, a caller | `grade`, `gate_body`, `chain_notation` |
| 268-284 | `Persona._read_blocks` | the kinded blocks read from a place in the text: consecutive marked blocks, only whitespace between them, whose kind is no section | `read` | `re` |
| 285-303 | `Persona.read` | the sections read back by their markers, in the syntax's order, each searched for after the one before ends; the kinded blocks where the syntax places them | `render`, `read_persona`, `test_persona_syntax.py` | `_read_blocks`, `re` |
| 304-335 | `register_syntax` | registers a syntax by its own `SYNTAX` name and as a block; refuses a class that is no persona, an inherited or taken name, markers other than two or not naming their section, sections without `modes`, a language registered nowhere, a section that is no field and a field that is no section, `blocks` excepted | every shipped syntax, a caller's own syntax | `register_block`, `LANGUAGES` |
| 336-342 | `persona_syntax` | the registered syntax of a name; refuses an unknown name | `render_persona`, `read_persona`, `test_persona_syntax.py` | `SYNTAXES` |
| 343-346 | `list_syntaxes` | the registered names | `__init__.py`, `test_persona_syntax.py` | `SYNTAXES` |
| 347-351 | `render_persona` | a persona made from its spec in a named syntax, rendered | `test_persona_syntax.py`, a caller | `persona_syntax` |
| 352-356 | `read_persona` | the sections of a persona's text read through a named syntax | `test_persona_syntax.py`, a caller | `persona_syntax` |
| 357-367 | `SpecSections` | the sections both makers fill: identity, blocks, modes, chains, rules, output, extra | the three makers' syntaxes | `Persona` |
| 368-379 | `MakePersonaSyntax` | `make_persona`'s shape: the role line and a `## Persona` section for the identity | `persona.make_persona` | `mission_line`, `Section` |
| 380-395 | `GeneratorMarkdownSyntax` | `persona_generator`'s markdown shape: a `# name` frame, the role line and the further fields as a list | `generator.PersonaGenerator.blocks` | `mission_line` |
| 396-415 | `GeneratorXmlSyntax` | `persona_generator`'s XML shape: a `<role name=…>` frame, each section and each kinded block a named element, the identity's description and fields as indented elements | `generator.PersonaGenerator.blocks` | — |
| 416-435 | `FiveLevelSyntax` | the progenitor's five-level species: world, egregore, deity, progenitor and agent, each headed by its name, then the kinded blocks | `test_persona_syntax.py`, a caller | `Persona.format_section` |
| 436-439 | `__all__` | the module's public names | `__init__.py` | — |

## `prompt_engineering/generator.py` — 141 lines

The generators that roll a sequence of chains into one prompt: the big generator over attention chains, chains of
reasoning and skill chains, and the persona generator built on it, which fills the one persona template in one of two
registered syntaxes. Outside APE, OnionMorph's `lib/persona.py` renders through it, and ChainCompiler ships it as two
capability skills, `big-generator` and `persona-generator`. It imports `blocks.py`, `cognition.py` and
`persona_syntax.py`; `__init__.py` re-exports it; `test_capstone.py` and `test_persona_syntax.py` call it.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-11 | the module docstring | a template sequence of `(kind, spec)` entries into one callable that renders it | — | — |
| 12-28 | the imports | `typing`, `pydantic.Field`, the blocks, the three chain blocks, `Identity` and the persona generator's two syntaxes, as a package or alone | — | `blocks.py`, `cognition.py`, `persona_syntax.py` |
| 29-35 | `CHAIN_TYPES` | the chain block for each kind: `ac`, `cor`, `sc` | `chain_block` | — |
| 36-40 | `ChainEntry` | a `(kind, spec)` pair, or a piece passed through as it is | — | — |
| 41-51 | `chain_block` | the piece for one entry; refuses an unknown kind | `BigGenerator.blocks`, `PersonaGenerator.chain_blocks` | `CHAIN_TYPES` |
| 52-76 | `BigGenerator` | holds the sequence; `blocks` builds each entry's piece, `metastack` composes them, `render` and a call render the prompt | `big_generator`, `PersonaGenerator`, `test_capstone.py` | `chain_block`, `prompt` |
| 77-81 | `big_generator` | a `BigGenerator` for a sequence | `test_capstone.py` | `BigGenerator` |
| 82-102 | `XmlRole` | a role block: a `<role name=…>` element holding a description and named fields, wrapping inner pieces; a public name, no maker of APE's renders through it | `__init__.py` | each inner piece's `render` |
| 103-131 | `PersonaGenerator` | a big generator with a name, a role and fields; its one block the persona template, `GeneratorXmlSyntax` in `xml` mode and `GeneratorMarkdownSyntax` in `markdown` mode, the chains its chains section, its separator the persona's; refuses any other mode | `persona_generator`, `test_capstone.py` | `BigGenerator`, `chain_block`, `Identity`, the two syntaxes |
| 132-139 | `persona_generator` | a `PersonaGenerator` for a name and a sequence | `test_capstone.py`, `test_persona_syntax.py`, OnionMorph's `lib/persona.py`, ChainCompiler's `persona-generator` skill | `PersonaGenerator` |
| 140-141 | `__all__` | the module's public names | `__init__.py` | — |

## `prompt_engineering/__init__.py` — 88 lines

The package's public names, gathered from every module so a program imports APE as one name. Without it each caller
would import module by module. It imports every module of the package; every program above APE imports it.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-17 | the package docstring | what each module holds, `generator.py` and `meta_ape.py` left out | — | — |
| 18-25 | the blocks' names | re-exported from `blocks.py` | every caller of APE | `blocks.py` |
| 26-30 | the engine's names | re-exported from `prompt_engine.py` | every caller of APE | `prompt_engine.py` |
| 31-36 | the chains' names | re-exported from `cognition.py` | every caller of APE | `cognition.py` |
| 37-42 | the persona's names | re-exported from `persona.py`, `persona_syntax.py` and `languages.py` | every caller of APE | `persona.py`, `persona_syntax.py`, `languages.py` |
| 43-45 | the generators' names | re-exported from `generator.py` | every caller of APE | `generator.py` |
| 46-47 | meta-APE's names | re-exported from `meta_ape.py` | every caller of APE | `meta_ape.py` |
| 48-52 | the gates' names | the one-call `gate` and the database gate's `learn`, `grammar_lines`, `foreign_tokens`; the database `gate` left under `prompt_engineering.grammar`, since its name would clash | every caller of APE | `gate.py`, `grammar.py` |
| 53-54 | the skill writer's names | re-exported from `skillpack.py` | every caller of APE | `skillpack.py` |
| 55-57 | `__version__` | the package's version string | `test_skillpack.py` | — |
| 58-88 | `__all__` | every public name of the package | `from prompt_engineering import *` | — |
