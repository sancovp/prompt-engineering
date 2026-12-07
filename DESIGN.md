# prompt-engineering (APE) — DESIGN

## READ ORDER

APE is the base of the prompt-engineering stack, under ChainCompiler, the PAIA builder and every program that makes a
prompt: a deterministic prompt builder. Read this page whole; before any term of APE's is used, its registry,
`design/terms.md` (block, prompt, prompt template, persona, persona syntax, persona language, persona block, persona carrier). Each section's code, line
by line, is the page its last line links. A change follows §4. It has no child design.

ARCHIVE AND PROGRAM FOLDERS: `examples` · `prompt_engineering/templates`

## §0 What it is

A PROGRAM: the Python package `agent-prompt-engineering` on PyPI, imported as `prompt_engineering`, with its own
`SKILL.md` so an agent can use it. Same inputs give the same prompt every time: no model call, no randomness. It
depends on `pydantic-stack-core` (the block base), `rulecatcher` (the grammar learner) and `agent-skilltree` (where
a coordinate-addressed skill is placed). It is the base of the prompt-engineering stack: anything that belongs to
the prompt domain is made here first and used from here by what stands above and beside it — ChainCompiler's packages,
OnionMorph and cave-teams import it, and the PAIA builder and the Cybermagic
SDK build on it, and it imports none of them, so a fault here
is fixed here first. It is configurable: it names no person, machine or path.

The model using it decides what blocks to write; APE guarantees how they render: each block's `render` is a pure
function of its typed fields, and a stack joins the rendered pieces in order with a separator, so an agent can rely on
it to make the same prompt on every run. `SKILL.md` at the root is the package's own skill, through which an agent
uses it, and its PyPI readme, as the build file names it; it says nothing the design does not.

**Its place in the build chain.** `pydantic-stack-core` is the whole layer beneath it, and nothing else is: APE adds
no block base of its own. Above it, in this order, each importing the one below and never the reverse: ChainCompiler's
base, the attention-chain compiler, the chain-of-reasoning compiler, the skill-chain compiler; packages are published
in the same order. Every chain kind is a system of its own made with ChainCompiler. No agent framework ships inside
it. The prompts this stack makes become parts of the agents a downstream generator makes, such as dogworld, which
consumes APE and is no part of it.

## §1 The blocks and the prompt

APE bakes in no structure and no levels: a caller brings its own, through blocks and templates. A caller defines a
block of its own by subclassing `RenderablePiece` and, to name it in a declarative spec, registering it
(`register_block`). A prompt template is added by dropping a folder holding `template.json` and its block files;
nothing in the engine changes. Three worked templates ship inside the package, `five_level`, `simple_agent` and
`persona`; `examples/` holds single-block specs of each kind and whole persona specs, read to learn the declarative
format and used by the tests.

- `prompt_engineering/blocks.py` — the block library. Every prompt is a stack of typed blocks (`Text`, `Heading`,
  `Section`, `Role`, `BulletList`, `KeyValue`, `Fenced`, `Template`, `Group`), each rendering itself; `prompt` and
  `render_prompt` compose them, `block_from_dict` and `register_block` read a block from data. Built on
  `pydantic_stack_core`; every block, chain, persona and generator module builds on it.
- `prompt_engineering/prompt_engine.py` — renders one block spec or a stored template (a folder of block files under
  `prompt_engineering/templates/`) into one prompt; uses `blocks.py`.
- `prompt_engineering/persona_syntax.py` — the persona's one template, `Persona`, and the registered persona syntaxes
  it is written in: the section pieces (`Identity`, `Modes`), the registry (`register_syntax`, `persona_syntax`,
  `render_persona`, `read_persona`), and the syntaxes APE ships, the two makers' shapes and the five-level species;
  uses `blocks.py`.
- `prompt_engineering/persona.py` — a whole persona prompt from a small spec, filling the `make_persona` syntax; uses
  `blocks.py`, `cognition.py` and `persona_syntax.py`.
- `prompt_engineering/generator.py` — the generators that roll a sequence of chains into one prompt: the big
  generator rolls the generator of each chain kind into one, taking any sequence of chains and returning one callable
  that renders it; the persona generator is the big generator with a system-prompt name, filling the one persona
  template in its `persona_generator` syntax (an XML `<role>` element) by default or its `persona_generator_markdown`
  syntax (a heading and a role line); uses `blocks.py`, `cognition.py` and `persona_syntax.py`.
- `prompt_engineering/__init__.py` — the package's public names, re-exported from the modules above and below.

**The persona.** A [persona](design/terms.md#persona) is made of [persona blocks](design/terms.md#persona-block), and
its base is here: every persona-shaped thing of the prompt domain is one of this package's block types, or a stack of
them, before any package above uses it. `persona.py` and `generator.py` make a persona's blocks from a spec; a section
of blocks is a block, so a persona is one stack. APE renders a persona; it never carries one. What carries it into an
agent's context is a [persona carrier](design/terms.md#persona-carrier), an object outside APE: an instruction file, a
rule file, an agent file, a system-prompt field, a hook's injection, a skill. The best carrier is the instruction file
at the level a framework loads first — Claude Code's `CLAUDE.md` or its equal in another framework; where a framework
gives runtime access, the persona is coded into its system prompt and its conversation, set before the agent starts.
The skills, rules and tools an agent carries are parts of the agent, not of its persona (the PAIA builder's registry,
`../../application/paia-builder/design/terms.md`, the parts of an agent). An agent can carry several personas, and
activating one is the same agent switching modes, never a subagent started (the PAIA builder's types page, P4). The
PAIA builder above APE describes a persona in its specs by these blocks, and ChainCompiler's persona compilers output
them. The persona is reconciled across the stack from here: APE first, then the programs that make or deliver a
persona from its blocks, ChainCompiler and the skill manager, then the PAIA builder (its design, the whole page, its
place among the other systems).

**The persona's one template, and its syntax.** Every persona APE makes is one block, `Persona`, registered like any
block: its parts are the sections its syntax declares, in the syntax's order, and any further blocks a caller adds;
the syntax both makers fill declares who it is (name, role, mission, voice), its chains, its rules and its output
format. How a persona is written is never fixed:
it is written in a [persona syntax](design/terms.md#persona-syntax), a named and registered declaration of how each
part renders — what wraps it, what heads it, the order the parts take, what separates them, and the marker tokens
that bound each part — so a persona takes whatever shape its user or its carrier wants, and a new shape is a new
syntax declared, never a new maker. A persona syntax is the progenitor's species on typed blocks: a named, stored
structure of sections in their order, each section's rendering declared, filled by a small spec as the progenitor's
agent DNA filled its species; the five-level species (world, egregore, deity, progenitor, agent), which ships as the
`five_level` template, is one example structure, never the default. It is built the way pydantic-stack-core builds a
template: a `MetaStack` whose typed fields are its sections, each section a `RenderablePiece` that may hold further
typed pieces as its own fields, so sections nest to any depth and each renders its children; it is registered by name
with its defaults, as the metastack's registry registers a template, and the spec is the content it is made from. The
progenitor's settings classes, each formatting its own section, are that shape before it had a base. The levels whose agents take personas made this
way are the levels of an orchestration hierarchy, the superorchestrator's above its domain orchestrators, their
managers and their workers among them. APE ships some syntaxes as examples (a named XML element per part; markdown
headings), none of them the canonical one. A syntax works when a persona rendered in it gives the declared shape every
time, and that text read back through the same syntax, by the marker tokens that bound each part, gives the persona's
parts again.
A persona whose text would not read back to its sections, or a kinded block holding a marker of one of its sections or
blocks, is refused, never rendered; a syntax is registered only when
it can work: a name of its own, exactly two markers, an opening and a closing, each naming its section, `modes` among
its sections, a language registered in APE, every section a field and every field a section. Both makers fill this one template: `make_persona` and `persona_generator` keep their calls, and
each one's present shape, every section between its markers and the mode instruction added, is a syntax registered
under its own name. The instruction that switches modes is a part of every persona, whatever its syntax: an agent is
told that when it becomes aware of work it loads the persona for that context at once if it does not see it loaded,
and that a summary or a note saying it was loaded counts for nothing.

**A syntax at two grains.** A persona syntax is one thing at two grains: at the persona's grain its layout — its
sections, their order, their markers — and at the block's grain the language its sections are written in, the notation
a section's body is checked against. As a rule a persona is written in one language, so it is fully understood, and the
language's key, a legend of its terms, is given in a rule carried beside the persona or in a section of it
([persona language](design/terms.md#persona-language)). A syntax works at both grains: its text reads back into its
sections, and every section written in the persona's language passes that language's gate, a section that drifts out
of it melting. The languages are registered in APE, each named with the gate that checks it (§2). Beside its fixed
sections a syntax may hold an open list of kinded blocks, each a kind, a language and a body, written between its
kind's markers: any kind is legal and the kinds are never a closed list, a block's type standing apart from the syntax
it is written in; a block's kind is never one of the syntax's own sections, and a syntax that leaves the kinded blocks
out of its sections has no place for them, so a persona given blocks in it is refused. ChainCompiler's persona bundle — description blocks of any kind, attention chains and at least one
chain of reasoning that uses them — is a persona syntax declared on this template (ChainCompiler's `DESIGN.md` §6),
and every persona text ChainCompiler writes renders through it.

The code of this section, line by line: [design/the-prompt.md](design/the-prompt.md).

## §2 The chains and the gate

Rendering never touches a grammar engine or a database: the gate is a layer of its own, which a caller runs when it
wants a chain judged.

- `prompt_engineering/cognition.py` — the three chain kinds as blocks: the attention chain, the chain of reasoning
  (which nests an attention chain, and is titled as a chain of reasoning: a persona block, never a persona) and the
  skill chain; `parse_chain`, `validate_chain`, `cor_skeleton`. The chain of reasoning is the one type of it the stack
  holds: ordered moves, each with the cue phrases that count as evidence it was performed, the last move the held
  convergence, a blurb and the decision it ends in, the held move itself when no decision is named; ChainCompiler's corcc compiles it and gates a spoken one against
  it. ChainCompiler's compilers render through these.
- `prompt_engineering/gate.py` — the one-call gate: given example chains, it learns their grammar with `rulecatcher`
  and says whether a candidate is in the language, and whether a miss is steerable or foreign.
- `prompt_engineering/grammar.py` — the same gate kept in a database: learn once into a scope, gate many times,
  list the grammar for a prompt. ChainCompiler's compilers import it.
- `prompt_engineering/languages.py` — the registry of languages: each language a persona's sections may be written in,
  named with its gate — the rune chain's built in, written on `parse_chain`, a caller's registered under a name no other holds — so a body in a
  registered language grades a chain and is gated (a rune body only when it parses as a chain), a body in an
  unregistered language grades prose, and a chain that drifts out of its language melts (§1). ChainCompiler's personacc
  holds the same registry today and moves down onto this one. A persona's `check` gates its kinded blocks and its
  chain sections in its language, naming what melts and what is prose, and refuses a block in a language
  registered nowhere.

The code of this section, line by line: [design/the-chains.md](design/the-chains.md).

## §3 The skill writer

- `prompt_engineering/skillpack.py` — the one place a skill folder's `SKILL.md` is written (`skill_markdown`,
  `write_skill`), shared by every ChainCompiler compiler and by APE's own stamped skills; a skill's folder and its
  frontmatter `name` are its given name's slug; `cohere_skills` places skills as a coordinate-addressed
  tree through `skilltree`. Every frontmatter value is written so a YAML reader gets the same string back
  (`yaml_scalar`): plain when a plain value is safe, double-quoted otherwise with every character YAML would refuse or fold written as its escape, so a description may
  hold a colon and a space, a hash, a leading bracket, a tab, a line break or a control character.
- `prompt_engineering/meta_ape.py` — meta-APE: the functions APE is built with — compose a prompt, make a persona,
  the big generator, the persona generator — each written as a skill with APE's own writer; ChainCompiler's plugin adds its own compilers' capabilities to the
  catalog and ships the skills.

The code of this section, line by line: [design/the-skill-writer.md](design/the-skill-writer.md).

## §4 Tests, scripts and release

- `test_prompt_engine.py` · `test_persona.py` · `test_persona_syntax.py` · `test_cognition.py` · `test_gate.py` ·
  `test_capstone.py` · `test_skillpack.py` — one test file per module group, run with `python3 -m pytest`; each also runs as a script.
- `scripts/make_prompt.py` · `scripts/make_persona.py` — render a block, a template or a persona from the command
  line. `scripts/new_template_skill.py` — stamps a new prompt-template skill.
- `pyproject.toml` — the package's name, version and dependencies.
- **The next version, 0.2.2,** holds: every test file's checks are test functions pytest collects, each file still running all of them as a script; `__version__` is the build file's version; and
  `scripts/new_template_skill.py` writes its `SKILL.md` through `skillpack`'s writer, `skill_markdown`, so its frontmatter reads
  back as written; and `test_gate.py` names `rulecatcher` the dependency it is. Its proof: `pytest` collects every check of the six files and passes, each file run as a script
  passes, `prompt_engineering.__version__` equals the build file's, and a template stamped under a name holding
  `": "` gives a `SKILL.md` YAML reads back.
- **The version after it, 0.2.3,** holds: `scripts/new_template_skill.py` names the stamped skill's folder by its
  name's slug, as `skillpack.write_skill` names a skill's folder, so the folder and the frontmatter `name` agree (§3).
  Its proof: a template stamped as `My Reviewer` makes the folder `my-reviewer` holding `name: my-reviewer`.
- **The version after it, 0.3.0,** holds the persona's one template and its syntax (§1): the `Persona` block and the
  registered persona syntaxes, `make_persona` and `persona_generator` filling the one block through the syntaxes named
  after them, the instruction that switches modes rendered in every persona, and the chain of reasoning titled as a
  chain of reasoning; and, read against ChainCompiler, the syntax at its two grains (§1): the persona's language with
  its legend, the registry of languages and their gates, a syntax's open list of kinded blocks, and the one chain of
  reasoning holding several cue phrases per move, a blurb and the decision (§2). Its proof: a syntax declared in a test,
  none of the shipped ones, renders a persona in its shape and reads the text back to the same parts; every shipped
  syntax does the same; a persona whose section drifts out of its language is caught by the language's gate; kinded
  blocks of kinds the syntax never named render and read back; every call of `make_persona` and `persona_generator`
  that cave-teams, dogworld, OnionMorph and SOMA's example make still runs; ChainCompiler's suite passes; and the same
  spec gives the same text on every run.
- A change is made in a worktree, its version raised in `pyproject.toml`, its entry written in `CHANGELOG.md`, its
  tests and ChainCompiler's suite run against it, then merged; the monorepo's publisher mirrors this folder to its
  public repository and uploads the new version to PyPI.

The code of this section, line by line: [design/the-tests-and-scripts.md](design/the-tests-and-scripts.md).

## §5 The layers held for later

Three layers wait until meta-APE stands, and none blocks anything here:

- **Every class a templated class.** Each class of APE made by the class-templating system (`TemplatedClass` and its
  mixins), whose source is the progenitor template files.
- **meta-APE made of what it describes.** Each capability's skill rendered from the blocks and generators it
  describes, so APE is expressed through itself, never held as text written beside them.
- **Each made thing carrying its ontology.** A made thing declared as an OWL type, its fields its restrictions, through
  SOMA's `vault`, or a version of it that projects to a local OWL file instead of SOMA's daemon. Optional.
