# APE's terms — one registry, each term's defining sentence as the system's own definition

REFERENCE DETAIL — READ when its topic is the active task; NOT deprecated, NOT skippable.

Every term APE owns is defined here once: its defining sentence copied exactly from where it was given, only capitals
and punctuation set right, filler left out. Every other page — APE's and every project above it — refers to a term by
its name and this page, and never restates or re-words it. What is not settled about a term is a row of the project's
board. A field's word for a term is a mapping beside it, with its grade, and never takes its place.

## block

A `RenderablePiece`: typed fields + a pure `render()` → a chunk of prompt.

- Source: the package's skill, `SKILL.md:20`.

## prompt

A `MetaStack` of blocks, built with `prompt(...)` / `render_prompt(...)`.

- Source: the package's skill, `SKILL.md:23`.

## prompt template

A stored, ordered set of block files (a folder under `templates/`) → one prompt.

- Source: the package's skill, `SKILL.md:24`.

## persona

A persona is not a folder. A persona is more technically the entire sequence of text blobs that are active in the
context and intended to be constant for that agent. That is abstract. Instance-wise, you see a CLAUDE.md, a CLAUDE.md
made of a string found in a file produced by a daemon, etc.: they are all making personas. But not every prompt makes a
persona. Every persona is a context sequence like that, but not every context sequence is one. The persona is the
context within those things that specifically makes it specialized for that domain (of that intended
workflow/situation/etc. the agent is designed to encounter).

- Mapping: the standing part of an agent's context window — its system prompt and every instruction loaded and kept
  for it — G7 under the rule "constant for that agent and specializing it to the domain it is designed for"; it keeps
  the constancy and the specialization, not where the text is stored or what writes it.
- Mapping in the stack: the skill manager's and CartON's word `frame` — G5 under the rule "the persona held as one
  text, delivered when the persona is equipped"; it keeps the specializing text, not its composition into blocks or the
  carriers it can travel by. The skill manager's `Persona` is that frame wrapped with a skill set, a tool set and an
  identity, which are the parts of an agent (the PAIA builder's registry).

## persona carrier

A CLAUDE.md or any such persona carrier is a different object from the persona. The persona is configured using the
array of options for carrying a persona block.

- Mapping: a delivery channel into an agent's context (an instruction file, an agent file, a system-prompt field, a
  hook's injection, a skill) — G7 under the rule "it puts a block into the context and holds no persona of its own".

## persona syntax

It is meant to be adaptable, any way the user wants it; those are examples of ways you could do it. The point is to
make a syntax and have it work.

- Mapping: the progenitor's species (a named, stored structure of sections in their order, each section's rendering
  declared, filled by an agent DNA) — G4 under the rule "the structure is declared by its user and filled by a small
  spec"; it keeps the declared structure and the filling, not the code strings the species' methods were written in,
  which typed blocks replace.
- Mapping: a document type's template or schema with a reader for it (a grammar with its parser) — G6; it keeps the
  declared shape and the read-back, not the persona's parts.

## persona language

Usually there is only one language, because you want the persona to be fully understood. The language key is usually
given (a legend of terms) in a rule or in the persona in a section.

- Mapping: a controlled vocabulary with its glossary, the notation a document is written in and its key — G6 under the
  rule "one notation per persona, its key carried with it"; it keeps the one language and the key, not the gate that
  checks a section against it.
- Mapping in the stack: GlyphSteer's legend, which ChainCompiler's glyph persona makes from its `[VarDefs]` — G5 under
  the rule "the key is a legend of the persona's terms".

## persona block

A persona is made of any number of blocks, which can be turned into sections which are also blocks, etc., all the way
up to compilers making types of persona compilers making persona blocks for personas.

- Mapping: a composable prompt unit, closed under composition (a section of blocks is a block) — G3 with this
  package's typed blocks and their stacks (`blocks.py`, pydantic-stack-core's renderable pieces); it keeps
  the closure and the compiler tower above it.
