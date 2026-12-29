# The skill writer — the code, line by line

REFERENCE DETAIL — READ when its topic is the active task; NOT deprecated, NOT skippable

It details [DESIGN.md](../DESIGN.md) §3: the one place a skill folder's `SKILL.md` is written, every frontmatter value
as YAML reads it back, skills placed as a coordinate-addressed tree through `skilltree`, and APE's own build functions
written as skills. The design of the group is §3; this page holds its code.

## `prompt_engineering/skillpack.py` — 121 lines

The one writer of a skill's `SKILL.md`: a markdown body and its name and description into a skill folder. Without it
each compiler would write its own frontmatter, and a description holding a colon or a hash would not read back as
itself. It imports `skilltree` only inside `cohere_skills`; `meta_ape.py` and `__init__.py` import it; outside APE,
ChainCompiler's `chaincompiler/skillpack.py` imports `slugify` and `skill_markdown`.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-12 | the module docstring | one writer shared by the compilers; moved down from ChainCompiler; skills placed by `skilltree` when asked | — | — |
| 13-19 | the imports | `json`, `os`, `pathlib`, `re` | — | — |
| 20-24 | `slugify` | a name into a folder's name: lower case, every run of other characters a hyphen, `skill` when nothing is left | `skill_markdown`, `write_skill`, `scripts/new_template_skill.py`, ChainCompiler's `chaincompiler/skillpack.py` | `re.sub` |
| 25-31 | `_YAML_WORDS` · `_UNSAFE_QUOTED` | the words YAML reads as a boolean or null; the characters a JSON string leaves raw that a YAML double-quoted value cannot hold as themselves | `yaml_scalar` | — |
| 32-35 | `_YAML_NUMBER_SLUG` | the slugs YAML would read as a number or a date | `_name_scalar` | — |
| 36-41 | `_name_scalar` | a skill's name as frontmatter: its slug plain, quoted only where YAML would read it as a number, a date, a truth value or null | `skill_markdown` | `_YAML_WORDS`, `_YAML_NUMBER_SLUG` |
| 42-54 | `yaml_scalar` | a value written plain when that is safe — trimmed, printable, starting with a letter, holding no `: ` or ` #`, not ending in a colon, no YAML word, no unsafe character — else as a double-quoted JSON string with each unsafe character written as its `\u` escape | `skill_markdown`, `test_skillpack.py` | `json.dumps`, `_UNSAFE_QUOTED` |
| 55-64 | `skill_markdown` | the `SKILL.md` text: frontmatter of the slug as `name` through `_name_scalar`, the description and any extra fields, each through `yaml_scalar`, then the body | `write_skill`, `test_skillpack.py`, `scripts/new_template_skill.py`, ChainCompiler's `chaincompiler/skillpack.py` | `slugify`, `_name_scalar`, `yaml_scalar` |
| 65-70 | `_page` | where a skill's page goes, `<out_dir>/<slug>/SKILL.md`, or below `<out_dir>/.claude/skills/` with `coordinate` | `write_skill`, `meta_ape.emit_meta_ape` | `slugify` |
| 71-80 | `refuse_other_pages` | refuses, before the first is written, pages of which one stands there and says anything else, each named: a person's own skill, or one changed since; a page that says the same already passes | `write_skill`, `meta_ape.emit_meta_ape` | — |
| 81-107 | `write_skill` | writes the page `_page` names, ready to be placed by `cohere_skills` with `coordinate`; refuses one that says anything else (`refuse_other_pages`); answers the path | `meta_ape.emit_meta_ape`, `test_skillpack.py` | `_page`, `refuse_other_pages`, `skill_markdown` |
| 108-119 | `cohere_skills` | places every skill under a folder as a coordinate-addressed tree through `skilltree.emit` with a root made for the forest; answers `emit`'s report | `meta_ape.emit_meta_ape`, `test_skillpack.py` | `skilltree.emit` |
| 120-121 | `__all__` | the module's public names | `__init__.py` | — |

## `prompt_engineering/meta_ape.py` — 128 lines

APE's own build functions — compose a prompt, make a persona, the big generator, the persona generator — as a
catalog of capabilities, each written as a skill with APE's own writer. Without it the plugin that ships these skills
would hold their text by hand. It imports `skillpack.py`; `__init__.py` re-exports it; outside APE, ChainCompiler's
`scripts/build_meta_ape_skills.py` extends the catalog with ChainCompiler's own capabilities and writes the skills the
ChainCompiler plugin ships.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-14 | the module docstring | each build function a skill, written with APE's own writer; the catalog is data and may be extended | — | — |
| 15-27 | the imports | `os`, `dataclass`, `pathlib`, `typing`, and the writer, as a package or alone | — | `skillpack.py` |
| 28-35 | `Capability` | one build function: a skill name, a description and a `SKILL.md` body | `APE_CAPABILITIES`, ChainCompiler's `build_meta_ape_skills.py` | — |
| 36-96 | `APE_CAPABILITIES` | the catalog, four `Capability` entries each with its worked call: `make-prompt` composes a prompt from blocks, `make-persona` makes a persona prompt from a small spec, `big-generator` rolls a chain sequence into one callable, `persona-generator` makes a named persona of a role block and a chain sequence, in XML or markdown | `emit_meta_ape`, `__init__.py`, `test_capstone.py`, ChainCompiler's `build_meta_ape_skills.py` | `Capability` |
| 97-126 | `emit_meta_ape` | writes one skill per capability of the catalog given, APE's own by default, placed as a tree and cohered once when `coordinate`; refuses them all before the first is written where one of the pages says anything else, and with `coordinate` where the folder, or a project directly in it, holds skills or a tree already, since placing would move and rename them; answers the paths and the cohering's report | `__init__.py`, `test_capstone.py`, `test_skillpack.py`, ChainCompiler's `build_meta_ape_skills.py` | `refuse_other_pages`, `write_skill`, `cohere_skills` |
| 127-128 | `__all__` | the module's public names | `__init__.py` | — |
