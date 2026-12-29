# The tests and the scripts — the code, line by line

REFERENCE DETAIL — READ when its topic is the active task; NOT deprecated, NOT skippable

It details [DESIGN.md](../DESIGN.md) §4: one test file per module group, the three scripts that render a block, a
template or a persona from the command line and stamp a prompt template as a skill of its own. The design of the
group is §4; this page holds its code.

## `test_prompt_engine.py` — 84 lines

Proves the engine: a block renders the same every time, a template's blocks compose in order, a template is found by
its folder, every example block renders, a worked persona template stacks its blocks, a prompt is a `MetaStack`, and a
template is stamped as a skill that renders on its own. It imports `prompt_engine.py`, `blocks.py` and
`scripts/new_template_skill.py` as modules of their folders, and `pydantic_stack_core`.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-4 | the docstring | what the file proves | — | — |
| 5-17 | the imports | the package folder and `scripts/` put first on the path; the engine's functions and `scaffold_skill` | — | `prompt_engine.py`, `new_template_skill.py` |
| 18-25 | `main`, determinism | `examples/deity_template.json` rendered twice, the same, starting `# Worldsmith` | running the file | `render` |
| 26-33 | `main`, a template | `five_level` composes its five levels in order, and renders block by block | running the file | `render_template`, `render_template_blocks` |
| 34-39 | `main`, found by folder | `five_level`, `simple_agent` and `persona` among the templates | running the file | `list_templates`, `render_template` |
| 40-46 | `main`, the block types | every `examples/block_*.json`, at least six, renders | running the file | `render_file` |
| 47-53 | `main`, the persona template | `persona` holds its persona, rules and output sections | running the file | `render_template` |
| 54-62 | `main`, the engine | a `Template` spec renders, two blocks compose to the exact text, a prompt is a `MetaStack` | running the file | `render`, `render_prompt`, `prompt`, `Role`, `BulletList`, `pydantic_stack_core.MetaStack` |
| 63-73 | `main`, the stamped skill | `persona` stamped as a skill, its `SKILL.md`, its copied engine and its template there, its template rendered | running the file | `scaffold_skill`, `render_template` |
| 74-77 | the ending | the pass line | — | — |
| 78-82 | `test_main` | pytest's entry: every check of `main` run as one test | pytest | `main` |
| 83-84 | the entry | `main` run when the file is run | running the file | `main` |

## `test_persona.py` — 46 lines

Proves `make_persona`: three example specs make three different personas, the first with its chain of reasoning nesting
an attention chain and its rules and output sections, the other two each with its own chain, and one spec makes the same persona every time. It imports `persona.py` as a module of its folder.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-3 | the docstring | what the file proves | — | — |
| 4-10 | the imports | the package folder first on the path; `make_persona`, `make_persona_file` | — | `persona.py` |
| 11-27 | `main`, three personas | `examples/persona_debugger.json` with its chain, its nested attention chain, its rules and output; `persona_socratic.json` and `persona_code_reviewer.json`, each its name and its chain | running the file | `make_persona_file` |
| 28-36 | `main`, one spec | an inline spec rendered twice, the same, holding its chain | running the file | `make_persona` |
| 37-39 | the ending | the pass line | — | — |
| 40-44 | `test_main` | pytest's entry: every check of `main` run as one test | pytest | `main` |
| 45-46 | the entry | `main` run when the file is run | running the file | `main` |

## `test_cognition.py` — 68 lines

Proves the chains: each kind renders, a chain of reasoning nests its attention chain, the skeleton and its order to
surface each cue appear only with cues, the shape check refuses a chain with no held focus or a focus outside the
vocabulary, and the notation reads back. It imports `cognition.py` as a module of its folder.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-4 | the docstring | what the file proves | — | — |
| 5-12 | the imports | the package folder first on the path; the chain functions | — | `cognition.py` |
| 13-19 | `main`, the attention chain | its head and its chain rendered | running the file | `render_attention_chain` |
| 20-26 | `main`, the chain of reasoning | its heading, its chain, its decision and its nested attention chain | running the file | `render_cor` |
| 27-36 | `main`, the cues | the skeleton's exact text, and the cued rendering, absent without cues | running the file | `cor_skeleton`, `render_cor` |
| 37-41 | `main`, the skill chain | its steps and its goal | running the file | `render_skillchain` |
| 42-52 | `main`, the shape check | a chain in its vocabulary passes; no held focus and a focus outside the vocabulary refused | running the file | `validate_chain` |
| 53-57 | `main`, the notation | written and read back the same | running the file | `chain_notation`, `parse_chain` |
| 58-61 | the ending | the pass line | — | — |
| 62-66 | `test_main` | pytest's entry: every check of `main` run as one test | pytest | `main` |
| 67-68 | the entry | `main` run when the file is run | running the file | `main` |

## `test_gate.py` — 48 lines

Proves the one-call gate: it learns rules from three example chains with `rulecatcher` rather than the fallback, a
chain of the language is clean, a chain opening on a focus the examples never open with is refused with a verdict and
its fixes. It imports `gate.py` as a module of its folder.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-3 | the docstring | what the file proves | — | — |
| 4-8 | the imports | the package folder first on the path; `gate` | — | `gate.py` |
| 9-16 | `EXEMPLARS` | three attention chains the grammar is learned from | `main` | — |
| 17-24 | `main`, clean | the engine is `rulecatcher`, rules were learned, a chain of the language is clean | running the file | `gate` |
| 25-33 | `main`, refused | a chain opening on `[Goal]` is not clean, its verdict `orthogonal` or `syntax_break`, with violations | running the file | `gate` |
| 34-38 | `main`, the fixes | a violation carries candidates or an action | running the file | — |
| 39-41 | the ending | the pass line | — | — |
| 42-46 | `test_main` | pytest's entry: every check of `main` run as one test | pytest | `main` |
| 47-48 | the entry | `main` run when the file is run | running the file | `main` |

## `test_capstone.py` — 78 lines

Proves the generators and meta-APE: the big generator renders all three chain kinds as one `MetaStack`, the persona
generator wraps them in its role element or, in markdown, a heading and a line, and meta-APE writes its four skills as
a cohered tree. It imports the package and `pydantic_stack_core`, and `skilltree` inside `main`.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-4 | the docstring | what the file proves | — | — |
| 5-14 | the imports | the package folder first on the path; `MetaStack`, and the generators and meta-APE from the package | — | `pydantic_stack_core`, `prompt_engineering` |
| 15-22 | `SEQ` · `FIELDS` | an attention chain, a chain of reasoning and a skill chain; a mission and a law | `main` | — |
| 23-31 | `main`, the big generator | callable, a `MetaStack`, all three kinds in its text | running the file | `big_generator` |
| 32-41 | `main`, the XML persona | a `<role>` element holding the mission and the law, wrapping the chains | running the file | `persona_generator` |
| 42-49 | `main`, the markdown persona | a heading, the role and mission line, the law, no element | running the file | `persona_generator` |
| 50-67 | `main`, meta-APE | four skills written, cohered, `skilltree.json` written, each capability found in the tree | running the file | `emit_meta_ape`, `skilltree.discover`, `skilltree.skill_name` |
| 68-71 | the ending | the pass line | — | — |
| 72-76 | `test_main` | pytest's entry: every check of `main` run as one test | pytest | `main` |
| 77-78 | the entry | `main` run when the file is run | running the file | `main` |

## `test_persona_syntax.py` — 338 lines

Proves the persona's one template and its syntaxes (§1, version 0.3.0): a syntax declared only in the test renders in
its shape and reads back; every shipped syntax renders, reads back and is made again from its own spec as data; the
sections nest; a persona is a block built from data inside a `Group`; an unknown syntax and a class that is no persona
are refused; both makers fill the one template; the chain of reasoning is titled as one; every persona carries the mode
instruction; the separator is honoured; a persona that would not read back is refused; a syntax that cannot work is
refused at registration; a mission with no role is still said; the identity says who it is once; kinded blocks of any
kind render and read back in every syntax, and a misplaced one is refused; the persona's language gates its blocks, a
drift melting and prose named, a declared language with its legend among them; a language registered nowhere and markers
other than two are refused; the one chain of reasoning holds several cue phrases per move and a blurb. It imports the package and `persona_syntax.Piece`.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-4 | the docstring | what the file proves | — | — |
| 5-20 | the imports | the folder first on the path; the template, the syntaxes, the registry's functions, the chain blocks and both makers from the package | — | `prompt_engineering`, `prompt_engineering.persona_syntax` |
| 21-38 | `CardSyntax` | a syntax declared only here: three sections between square-bracket markers, a formatter for one, a frame | `main` | `register_syntax`, `Persona` |
| 39-46 | `SPEC` | a makers' spec as data: an identity, a chain of reasoning and a skill chain, rules and an output format | `main` | — |
| 47-58 | `check_round_trip` | one syntax: the same spec renders the same, the text reads back to its sections, the spec as JSON makes the same text, the mode instruction is there | `main` | `persona_syntax`, `read_persona` |
| 59-66 | `main`, the declared syntax | the card renders in its frame and markers and reads back | running the file | `check_round_trip`, `read_persona` |
| 67-74 | `main`, the shipped syntaxes | every one registered, each round-tripped; the five-level species headed by its levels | running the file | `list_syntaxes`, `check_round_trip` |
| 75-81 | `main`, nesting | the sections are typed pieces holding pieces | running the file | `MakePersonaSyntax` |
| 82-86 | `main`, a block | the persona built by `block_from_dict` inside a `Group` renders the same | running the file | `block_from_dict` |
| 87-99 | `main`, the refusals | an unknown syntax and a class that is no persona refused | running the file | `persona_syntax`, `register_syntax` |
| 100-114 | `main`, the makers | `make_persona` and both modes of `persona_generator` read back through the syntaxes named after them | running the file | `make_persona`, `persona_generator`, `read_persona` |
| 115-119 | `main`, the title | the chain of reasoning titled as one, never as a persona | running the file | `ChainOfReasoning` |
| 120-124 | `main`, the modes | the other personas named after the mode instruction | running the file | `render_persona` |
| 125-132 | `main`, the separator | a generator's separator joins the chains; a piece added to the stack renders among the further blocks | running the file | `persona_generator`, `MakePersonaSyntax.add_piece`, `read_persona` |
| 133-148 | `main`, read-back and collisions | another section's markers inside a section read back exactly; a section holding its own closing marker and a frame holding a marker refused | running the file | `MakePersonaSyntax`, `GeneratorXmlSyntax` |
| 149-196 | `main`, registration | an inherited name, a taken name, no `modes`, a section that is no field, a field that is no section and markers that name no section, each refused; the shipped syntax kept | running the file | `register_syntax`, `persona_syntax` |
| 197-202 | `main`, the mission | a mission with no role rendered by `make_persona`, `Identity` and the markdown generator | running the file | `make_persona`, `Identity`, `persona_generator` |
| 203-208 | `main`, the identity | the name and the role said in one line, the mission after, `You are` once | running the file | `Identity` |
| 209-246 | `main`, the kinded blocks | blocks of a kind the syntax never named render between their own markers and read back as `[kind, body]` pairs in the make-persona, XML and five-level syntaxes; a kind that is no name, a kind that is a section and blocks in a syntax with no place for them, a block holding another section's closing marker and one holding another block's marker, refused; a tag `<b>` in an XML block and an HTML comment in a make-persona block, naming none of the persona's sections or blocks, read back as text | running the file | `check_round_trip`, `read_persona`, `KindedBlock`, `MakePersonaSyntax`, `CardSyntax` |
| 247-252 | `main`, a piece on the stack | a `Section` given as data among the stack's own pieces round-trips through `spec()` and renders from its spec | running the file | `check_round_trip`, `render_persona` |
| 253-267 | `main`, the rune language | a clean chain graded a chain and passing; prose graded prose; prose hidden between foci melting; an unregistered language graded prose and refused by the gate; a persona's `check` naming the one block that drifts and the one written in prose | running the file | `list_languages`, `grade`, `gate_body`, `MakePersonaSyntax.check` |
| 268-283 | `main`, a declared language | a `kv` language registered with its gate and a syntax written in it, its legend in a section of its own; the legend rendered, and the one block that drifts melting | running the file | `register_language`, `register_syntax`, `Legend`, `Persona.check` |
| 284-304 | `main`, the language and marker refusals | a syntax in a language registered nowhere, one with three markers, a language name registered already (the test's own, `rune`, and `rune` with spaces around it), and a block in a language registered nowhere, refused | running the file | `register_syntax` |
| 305-328 | `main`, the chain of reasoning | one built from moves with several cue phrases each and a blurb: its foci, held move, moves and render; the older list of cues and a named decision still rendered as before; two moves of one name, given as pairs and as an aligned list, each keeping its own cues; a list shorter than the moves; no moves refused | running the file | `ChainOfReasoning.from_moves`, `ChainOfReasoning` |
| 329-331 | `main`, the ending | the pass line | running the file | — |
| 332-336 | `test_main` | pytest's entry: every check of `main` run as one test | pytest | `main` |
| 337-338 | the entry | `main` run when the file is run | running the file | `main` |

## `test_skillpack.py` — 303 lines

Proves the skill writer: a plain write touches no tree, a coordinate write and one cohering place two skills at child
coordinates, every frontmatter value — hard cases and ten thousand random strings — reads back from YAML as itself, the
package states its build file's version, a template stamped as a skill under a name holding a colon and a space
gives a frontmatter YAML reads back, a stamped skill stands by itself whatever its name holds, a refused stamp changes
nothing, and no writer here writes over a page or a file that is somebody's own. It imports the package, and `skilltree`, `yaml`, `re`, `json`, `os`, `shutil`, `subprocess` and `scripts/new_template_skill.py` inside its
tests.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-8 | the docstring and the imports | what the file proves; `write_skill`, `cohere_skills` | — | `prompt_engineering` |
| 9-18 | `test_write_skill_plain_unchanged` | a plain write makes `plain-one/SKILL.md` and no `skilltree.json` | pytest, running the file | `write_skill` |
| 19-42 | `test_write_skill_coordinate` | two coordinate writes and one cohering; `skilltree.json` written; both skills at child coordinates | pytest, running the file | `write_skill`, `cohere_skills`, `skilltree` |
| 43-60 | `test_frontmatter_reads_back_whatever_the_description_holds` | each hard description and extra field reads back from YAML as itself; a plain one is written plain | pytest, running the file | `skill_markdown`, `yaml_scalar`, `yaml.safe_load` |
| 61-75 | `test_frontmatter_reads_back_for_random_strings` | ten thousand random strings, each read back as itself | pytest, running the file | `yaml_scalar`, `yaml.safe_load` |
| 76-85 | `test_version_is_the_build_files` | the package's `__version__` equals the `version` its `pyproject.toml` states | pytest, running the file | `prompt_engineering.__version__`, `re` |
| 86-100 | `test_stamped_skill_frontmatter_reads_back` | the `persona` template stamped as `review: strict`; its `SKILL.md`'s name, description and `when_to_use` read back from YAML | pytest, running the file | `scaffold_skill`, `yaml.safe_load` |
| 101-114 | `_runs_alone` | what a stamped skill prints by itself: its own script and the block its `SKILL.md` teaches, each run in a process of its own from the skill's folder, the two the same | the two tests below | `subprocess.run` |
| 115-135 | `test_stamped_skill_stands_by_itself` | `My Reviewer` makes the folder `my-reviewer`; then names holding quotes, a line break, an absolute path, `../`, backticks and braces, Chinese, numbers, a date and a truth word: each makes one folder, named as its frontmatter reads back from YAML, nothing outside it, and the skill gives the template's prompt alone | pytest, running the file | `scaffold_skill`, `_runs_alone`, `render_template`, `yaml.safe_load` |
| 136-175 | `test_a_refused_stamp_changes_nothing` | a missing block, two of one file name, one named `template.json`, one of no known type, one that is not JSON, a template not there, no source, and a folder holding another skill, stamped or written by hand: each refused with every file as it was; the same name stamped again renews its skill | pytest, running the file | `scaffold_skill`, `_runs_alone` |
| 176-187 | `_held` · `_refused` | every file of a folder with what it holds; the words of a refusal, which has to come | the tests below | — |
| 188-214 | `test_a_skill_of_a_persons_own_is_never_written_over` | in a folder with skills and a `CLAUDE.md` of somebody's own, `write_skill`, plain and with `coordinate`, and `emit_meta_ape` name the page and write nothing; it is written once theirs is moved away, and the same page again passes; a link in the page's place is not followed | pytest, running the file | `write_skill`, `emit_meta_ape` |
| 215-234 | `test_the_meta_ape_set_takes_no_skill_of_a_persons_along` | the set placed as a tree is refused where any skill or a tree stands, or a project in the folder has skills of its own, all as it was; without a tree it goes in beside them; a folder with no skills takes it | pytest, running the file | `emit_meta_ape` |
| 235-267 | `test_a_stamp_never_writes_over_a_persons_file_or_change` | a file of somebody's own at each kind of path a stamp writes, and a line added to a stamped file: refused, named, all as it was; an untouched skill is renewed and a letter in it stays | pytest, running the file | `scaffold_skill`, `_runs_alone` |
| 268-289 | `test_the_pages_line_keeps_a_skill_that_is_there` | the `README.md`'s lines that fetch the skill, run by `sh`, `bash` and `zsh` in a home of their own with a stand-in for `curl`: fetched where there is none, left where there is one | pytest, running the file | `subprocess.run` |
| 290-303 | the entry | all twelve tests run when the file is run | running the file | the twelve tests |

## `scripts/make_prompt.py` — 40 lines

Renders a prompt from the command line: the stored templates listed, a template rendered whole or block by block, or
one block file rendered. It imports `prompt_engine.py` as a module of the package folder.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-8 | the docstring | its four uses | — | — |
| 9-15 | the imports | the package folder first on the path; four engine functions | — | `prompt_engine.py` |
| 16-37 | `main` | one of `--list`, `--template` (with `--blocks` block by block) or `--block`, its output printed | running the file | `list_templates`, `render_template`, `render_template_blocks`, `render_file` |
| 38-40 | the entry | `main` run when the file is run | — | `main` |

## `scripts/make_persona.py` — 22 lines

Renders a persona from a spec file on the command line. It imports `persona.py` as a module of the package folder.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-5 | the docstring | its use | — | — |
| 6-11 | the imports | the package folder first on the path; `make_persona_file` | — | `persona.py` |
| 12-19 | `main` | one spec path, its persona printed; a usage line and exit 2 otherwise | running the file | `make_persona_file` |
| 20-22 | the entry | `main` run when the file is run | — | `main` |

## `scripts/new_template_skill.py` — 159 lines

Stamps a stored prompt template, or a set of block files, as a skill folder of its own: the engine copied into its
`lib/`, its template, a `SKILL.md` written by APE's one writer, and a script that renders it. It reads `blocks.py`,
`prompt_engine.py` and the templates from the package folder and imports `prompt_engine.py` and `skillpack.py` from it;
`test_prompt_engine.py` and `test_skillpack.py` call `scaffold_skill`.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-13 | the docstring | its two uses; the name is text, every path and call its slug | — | — |
| 14-27 | the imports, the paths and the writer | `argparse`, `hashlib`, `json`, `os`, `sys`; the package folder and its templates; the package folder put first on the path, and `render_file`, `skill_markdown` and `slugify` imported from it | — | `prompt_engine.py`, `skillpack.py` |
| 28-31 | `DESCRIPTION` · `WHEN_TO_USE` | the stamped skill's description and when to use it, its name filled in | `scaffold_skill` | — |
| 32-52 | `SKILL_BODY` | the stamped skill's `SKILL.md` body, its name and slug filled in; the block it teaches prints the prompt from the skill's own `templates/` | `scaffold_skill` | — |
| 53-62 | `MAKE_PROMPT` | the stamped skill's script, which prints its template's prompt from the skill's own `templates/`, wherever it is run from | `scaffold_skill` | — |
| 63-84 | `_checked_blocks` | the block files to copy, a stored template's or the ones given, each read and rendered; refuses neither source, two files of one name, one named `template.json`, and one that is missing or does not render | `scaffold_skill` | `render_file` |
| 85-90 | `WROTE` · `_sum` | the file a stamp leaves in the skill's folder with the sum of every file it wrote, in the form ChainCompiler's writers leave theirs, and that sum | `_refuse_what_is_not_ours`, `scaffold_skill` | `hashlib` |
| 91-111 | `_refuse_what_is_not_ours` | refuses a stamp where a file it would write stands there and is neither the same nor as the last stamp left it, each such file named | `scaffold_skill` | `_sum` |
| 112-142 | `scaffold_skill` | checks the blocks, then refuses a folder that holds another skill or a file of somebody's own, then makes the skill's folder, named by its name's slug: `blocks.py` and `prompt_engine.py` copied into `lib/`, the blocks and the template's manifest into `templates/<slug>/`, the `SKILL.md` through `skill_markdown` with `when_to_use` an extra field, the script, and the record of them all | `main`, `test_prompt_engine.py`, `test_skillpack.py` | `_checked_blocks`, `_refuse_what_is_not_ours`, `slugify`, `skill_markdown`, `SKILL_BODY`, `MAKE_PROMPT` |
| 143-156 | `main` | `--name`, `--out`, and one of `--from-template` or `--blocks`; a refusal printed as one line, exit 2 | running the file | `scaffold_skill` |
| 157-159 | the entry | `main` run when the file is run | — | `main` |
