# The chains and the gate — the code, line by line

REFERENCE DETAIL — READ when its topic is the active task; NOT deprecated, NOT skippable

It details [DESIGN.md](../DESIGN.md) §2: the three chain kinds as blocks, the check a chain's shape makes of itself,
and the two gates that learn a chain language's grammar from examples with `rulecatcher` — one in a single call, one
kept in a database. The design of the group is §2; this page holds its code.

## `prompt_engineering/cognition.py` — 192 lines

The three chain kinds — the attention chain, the chain of reasoning, the skill chain — as blocks, with the notation
they are written in and a check of a chain's shape that needs no learned grammar. Without it no chain could be
rendered as part of a prompt. It imports `blocks.py`; `persona.py`, `generator.py`, `gate.py` and `__init__.py`
import it, and so does `languages.py`, whose rune gate reads a chain with `parse_chain` and writes it with
`chain_notation`; outside APE, ChainCompiler's `chaincompiler/__init__.py` imports `cor_skeleton`.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-15 | the module docstring | the three chain kinds, and the check derived from the chain's shape | — | — |
| 16-28 | the imports | `re`, `typing`, `pydantic.Field`, and the blocks, as a package or alone | — | `blocks.py` |
| 29-32 | `ARROW` · `_FOCUS` · `_HELD` | the arrow `⇒`, and the patterns of a focus `[X]` and of a held focus `\|X\|` | `chain_notation`, `parse_chain`, `validate_chain` | — |
| 33-40 | `chain_notation` | foci and a held focus written as one chain, `[A] ⇒ [B] ⇒ \|H\|` | `AttentionChain.notation`, `ChainOfReasoning.render`, `test_cognition.py` | — |
| 41-46 | `parse_chain` | a chain's text read back into its foci and its held focus | `validate_chain`, `test_cognition.py` | `_FOCUS`, `_HELD` |
| 47-69 | `validate_chain` | the shape check: at least the least number of foci, a held focus when required, every focus in the vocabulary when one is given, the held focus too, and the arrows' count equal to what the foci and the held focus need; answers whether it passed and every error | `gate.gate` when `rulecatcher` cannot be imported, `test_cognition.py` | `parse_chain` |
| 70-80 | `cor_skeleton` | the chain of reasoning's fill-in paragraph, one `[move: …cue…]` clause per move, its cue given by the move's name or by its place, the name shown where there is none | `ChainOfReasoning.render`, `test_cognition.py`, ChainCompiler's `chaincompiler/__init__.py` | — |
| 81-100 | `AttentionChain` | a block holding foci and a held focus; renders a head saying it is an inner template for how to think, the chain in a fenced block, and the order to attend in | `ChainOfReasoning.inner_chain`, `render_attention_chain`, `generator.CHAIN_TYPES` | `chain_notation`, `Fenced`, `Text`, `MetaStack`, `generate_output_from_metastack`; registered by `register_block` |
| 101-160 | `ChainOfReasoning` | the one chain-of-reasoning type: a block holding a name, foci, a held focus, a decision (the held focus when none is named), cues (a `{move: phrase or [phrases]}` dict, or a list aligned to the moves) and a blurb; `from_moves` builds it from ordered (move, cue phrases) pairs, the last the held convergence, refusing none, and holding the cues as a list where two moves share a name; `moves` gives every move with its cue phrases, a list of cues read by place; a persona block, never a persona: renders a `Chain of reasoning: <name>` heading, the blurb, the chain to say ending in the decision, with cues the paragraph's skeleton (each move's first cue) and the order to surface each cue, and the attention chain it nests | `persona.make_persona`, `render_cor`, `generator.CHAIN_TYPES`, `persona_syntax.Persona.check`, a declarative spec through `block_from_dict` | `inner_chain`, `cor_skeleton`, `chain_notation`, `Heading`, `Fenced`, `Text`, `MetaStack`; registered by `register_block` |
| 161-176 | `SkillChain` | a block holding ordered `[kind:ref]` steps and a goal; renders them as numbered steps and the goal | `render_skillchain`, `generator.CHAIN_TYPES` | `Text`, `MetaStack`, `generate_output_from_metastack`; registered by `register_block` |
| 177-189 | `render_attention_chain` · `render_cor` · `render_skillchain` | each chain kind rendered from its fields in one call; `render_cor`'s decision and blurb optional | `__init__.py`, `test_cognition.py` | the three blocks |
| 190-192 | `__all__` | the module's public names | `__init__.py` | — |

## `prompt_engineering/languages.py` — 82 lines

The registry of the languages a persona's sections are written in, each named with its gate: a gate takes a body and
returns its violations, none when the body keeps to the language. Without it a persona's language could not be
checked, and a section drifting out of it would pass. The rune chain's gate is built in, written on `cognition.py`
alone: a body is gated against its own canonical skeleton, so prose hidden between foci, a missing arrow or a misplaced
held focus is a violation — the check ChainCompiler's personacc makes by forging a language from that skeleton. It
imports `cognition.py`; `persona_syntax.py` and `__init__.py` import it.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-13 | the module docstring | a language, its gate, its grade, and the persona's one language with its legend | — | — |
| 14-26 | the imports · `Gate` | `typing`, the chain parser and writer, as a package or alone; the type of a gate | — | `cognition.py` |
| 27-31 | `_rune_parses` | whether a body is a rune chain at all: at least one focus and a held focus | `grade`, through `PARSES` | `parse_chain` |
| 32-44 | `rune_gate` | the rune chain's gate: refuses a body that is no chain, and one whose whitespace-folded text is not its canonical skeleton | `gate_body`, `Persona.check`, `test_persona_syntax.py` | `parse_chain`, `chain_notation` |
| 45-47 | `LANGUAGES` · `PARSES` | each registered language's gate, and its test of whether a body is written in it | `register_language`, `grade`, `gate_body`, `persona_syntax.register_syntax` | — |
| 48-63 | `register_language` | registers a language with its gate, so every body in it is gated, and an optional test of whether a body is in it; takes the name without surrounding space; refuses a name that is empty, and a name registered already, so no caller replaces another's gate | `test_persona_syntax.py`, a caller | — |
| 64-67 | `list_languages` | the registered languages' names | `gate_body`, `test_persona_syntax.py` | — |
| 68-74 | `grade` | `chain` for a body in a registered language (a rune body only when it parses), `prose` otherwise | `Persona.check`, `test_persona_syntax.py` | `PARSES` |
| 75-81 | `gate_body` | a body's violations against its language; refuses a language no one registered | `Persona.check`, `test_persona_syntax.py` | `LANGUAGES` |
| 82-82 | `__all__` | the module's public names | `__init__.py` | — |

## `prompt_engineering/gate.py` — 71 lines

The gate in one call: it learns the grammar of example chains with `rulecatcher` in a database held in memory, then
says of a candidate whether it is clean, steerable (in the language, a token in the wrong place) or foreign (a token
the language does not hold), with every violation and its fix. Without it a caller would need a database to gate one
chain. It imports `rulecatcher` and `cognition.py`; `__init__.py` re-exports `gate`; outside APE, CompiloApe's
`aegis/forge_aegis.py` and `autogenes/forge_tower.py` call it.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-14 | the module docstring | the grammar learned, never hand-written; the verdicts; the fallback | — | — |
| 15-23 | the `rulecatcher` imports | `connect`, `list_rules`, `catch_patterns`, `adopt_rules`, `ArtifactInput`; `_RC_OK` false when they cannot be imported | `gate` | `rulecatcher` |
| 24-28 | the `cognition` import | `validate_chain`, as a package or alone | — | `cognition.py` |
| 29-39 | `_learn` | catches the patterns of the examples at full confidence and adopts the pending rules of the given types; answers how many it adopted | `gate` | `catch_patterns`, `list_rules`, `adopt_rules` |
| 40-53 | `gate` — its signature, its docstring of both branches, and the fallback branch | when `rulecatcher` cannot be imported, the shape check stands in, every error a `syntax_break` | `__init__.py`, `test_gate.py`, CompiloApe's two forges | `validate_chain` |
| 54-69 | `gate` — the `rulecatcher` branch, its `lint_text` imported inside the function | learns in a database held in memory, lints the candidate, and answers `clean`, `syntax_break` when any violation is foreign, else `orthogonal`, with the rules' count and every violation's found and expected token, candidates and action | `__init__.py`, `test_gate.py`, CompiloApe's two forges | `connect`, `_learn`, `lint_text` |
| 70-71 | `__all__` | the module's public name | `__init__.py` | — |

## `prompt_engineering/grammar.py` — 123 lines

The same gate kept in a database the caller holds: a language's grammar learned once into a scope, a candidate gated
against it many times, the grammar written out for a prompt, and a strict check that refuses a fixed-class token the
examples never held. Without it each compiler would learn its language again at every gate. It imports `rulecatcher`;
`__init__.py` re-exports `learn`, `grammar_lines` and `foreign_tokens`; outside APE, ChainCompiler's `forge.py`
(`learn`, `grammar_lines`, `gate`) and `bridge.py` (all five public names) import it.

| lines | what it is | what it does | what calls it | what it calls |
|---|---|---|---|---|
| 1-10 | the module docstring | the persistent gate, moved down from ChainCompiler so its compilers import it from the base | — | — |
| 11-22 | the imports | `json`, `dataclass`, `Connection`, and `rulecatcher`'s database, engine, linting, models and tokenizer | — | `rulecatcher` |
| 23-26 | `_CLOSED_KINDS` | the token kinds of a language's fixed vocabulary — symbols, operators, delimiters, separators, keywords; identifiers and numbers fill slots and are always allowed | `_closed_vocab`, `foreign_tokens` | — |
| 27-34 | `ForeignToken` | a fixed-class token the learned vocabulary lacks, its verdict `syntax_break` | `foreign_tokens` | — |
| 35-45 | `_closed_vocab` | every fixed-class token's text in the scope's learned examples | `foreign_tokens` | `fetch_artifacts`, `tokenize_text`, `line_token_texts`, `line_token_kinds` |
| 46-60 | `foreign_tokens` | every fixed-class token of a candidate whose text the vocabulary lacks; none when nothing was learned | `gate` (strict), `__init__.py`, ChainCompiler's `bridge.py` | `_closed_vocab`, the tokenizer |
| 61-98 | `learn` | catches the grammar of the chains into the scope and adopts the rules of the given types at or above the confidence asked, `next_kind` alone by default — the notation's shape, never its step names; answers the adopted rules | `__init__.py`, ChainCompiler's `forge.py` and `bridge.py` | `catch_patterns`, `list_rules`, `adopt_rules` |
| 99-110 | `gate` | lints a candidate against the adopted grammar and answers its violations and the fixes suggested; strict adds the foreign tokens | ChainCompiler's `forge.py` and `bridge.py` | `lint_text`, `build_normalization_suggestions`, `foreign_tokens` |
| 111-121 | `grammar_lines` | the adopted rules written one line each, longest prefix first, for a prompt | `__init__.py`, ChainCompiler's `forge.py` and `bridge.py` | — |
| 122-123 | `__all__` | the module's public names | `__init__.py` | — |
