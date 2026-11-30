# META-APE / CHAINCOMPILER REBUILD — THE SPEC

> This is the source of truth. It was written after ~a week was wasted building chaincompiler (CC) on the
> WRONG foundation. Read §1 (what NOT to do) before anything.
>
> **STATUS — BUILT (2026-06-30).** All phases executed:
> - Foundation: `pydantic-stack-core` (RenderablePiece + MetaStack).
> - APE 0.2.0 rebuilt on it — every prompt is a MetaStack of RenderablePiece blocks (the dict-payload/exec
>   `template_mixins` reinvention is DELETED). 6/6 APE suites green.
> - CC is the BASE (`chaincompiler.forge` = the generic compiler-compiler core); the *CC are MADE FROM CC
>   (accc→CC, corcc→accc, sccc→corcc+accc+cc); CC imports only APE. The Bandit AIOS app was extracted to a
>   new top package `chainaios` so CC no longer imports the *CC. 182 tests green; import-linter KEPT on the
>   DAG `chainaios > sccc > corcc > accc > chaincompiler > prompt_engineering`.
> - Capstone: BigGenerator (§4.1) + PersonaGenerator (§4.2, XML default / markdown mode) + meta-APE (§4.4,
>   each build-function → a coordinate-addressed SKILL).
> - Plugin (§6): 8 meta-APE capability skills emitted into the chaincompiler plugin (4 APE + 4 *CC).
>
> REMAINING (outward, needs the author's go-ahead): push the commits + PUBLISH `agent-prompt-engineering` 0.2.0
> (the external plugin install depends on it). The rest below is the original spec, kept as the record.

---

## 0. The mission

Build a self-hosting prompt/cognition compiler stack where **every class is made by the templating
system** and **every prompt is made of blocks**, the chain-compilers are built ON chaincompiler, and at
the end chaincompiler ships as ONE Claude Code PLUGIN whose skills are the compiler functions themselves.
**No heaven anywhere in the ship.**

---

## 1. WHAT WAS BUILT WRONG — do NOT repeat (this is why a week was lost)

1. **Reinvented the blocks.** APE shipped hand-rolled dict-payload "blocks" instead of using
   **`pydantic-stack-core`** (`RenderablePiece` / `MetaStack`). WRONG. **Use `pydantic-stack-core` — that
   is the whole foundation.** (TemplatedClass/template_mixins are a LATER, post-meta-APE concern.)
2. **Inverted CC ↔ the \*CC.** The rebuild made the \*CC import APE and made CC import the \*CC. WRONG.
   **The \*CC are built FROM CC** (accc imports CC; corcc imports accc; sccc imports corcc+accc+cc). CC
   does NOT import the \*CC. CC sits BELOW the \*CC.
3. **Chased dead/irrelevant sources.** `youknow_kernel` is **deprecated — SOMA replaced it** (do not use
   it). **dogworld is NOT the foundation** — it's a code generator for AGENTS; it only matters at the very
   END (the prompts we make ARE *parts of* dogworld agents — dogworld is a downstream consumer).
4. **OWL is OPTIONAL, not the point.** Time was burned trying to put prompts "on OWL" (python2owl2 / SOMA
   vault). SOMA does **not** have the class-templating we need, and **OWL may not matter** for the core.
   Do NOT block on OWL. Build the templating + blocks + the CC chain first; OWL is an optional later layer.

---

## 2. THE FOUNDATION — `pydantic-stack-core` (the blocks). Nothing else at the bottom.

The foundation is **`pydantic-stack-core`** (PyPI): `RenderablePiece` (a block) + `MetaStack` (a stack of
blocks that renders to one output). **That is the ENTIRE bottom layer** — `pip install pydantic-stack-core`,
then build APE on it. Every prompt in the stack is a `MetaStack` of `RenderablePiece`s. Dep: `pydantic`.

**DEFERRED until AFTER meta-APE is done — do NOT touch these during the foundation → APE → CC → \*CC →
meta-APE build:**
- `TemplatedClass` + `template_mixins` (the class-templating) — **not needed until way later, AFTER
  meta-APE.** Source for then: `~/fable_test/progenitor_review/core_progenitor/`.
- `dogworld` — irrelevant to this build (it is a downstream AGENT code-generator; the prompts this stack
  makes become *parts of* dogworld agents only at the very end).
- OWL / `python2owl2` / SOMA `vault` — optional, maybe never (SOMA doesn't even have the class-templating).

Ignore everything in this DEFERRED list and in §6 until meta-APE exists.

---

## 3. THE BUILD CHAIN (bottom → top). "X imports Y" ⇒ X is ABOVE Y, built ON Y.

```
0. FOUNDATION   pydantic-stack-core (RenderablePiece + MetaStack — the blocks). NOTHING else at the bottom.
1. APE          imports FOUNDATION   — the prompt engine: makes prompts as MetaStacks of RenderablePieces;
                                       all its classes are TemplatedClasses. (rebuild — supersede the reinvention)
2. CC           imports APE          — chaincompiler, the compiler-compiler
3. ACCC         imports CC
4. CORCC        imports ACCC
5. SCCC         imports CORCC + ACCC + CC
```
- **CC does NOT import the \*CC.** The \*CC are built FROM CC. (This is the inversion that wasted the week.)
- Publish order / dependency order is exactly this chain.

### Invariants (every layer obeys)
- **Every prompt is a `MetaStack` of `RenderablePiece`s** (pydantic-stack-core blocks). ← the foundation rule.
- **Every chain type (AC / CoR / SC) is its own system, made of CC.**
- **CC is made of this system; every \*CC is made from CC.**
- (DEFERRED, AFTER meta-APE only: every class is a `TemplatedClass`. NOT during this build.)

---

## 4. THE CAPSTONE (the roll-up — this is the end state)

1. **Big generator (the prompt generator):** rolls all the per-chain-type generators into ONE generator
   that takes **any template-sequence of chains** and returns **ONE callable that renders**.
2. **Persona prompt generator:** `subclass(BigGenerator)` + a required **system-prompt name** + a **ROLE-
   intro block format** — *the author supplies the ROLE-block format at this step; pause and ask only here.*
3. **Extrude:** use the big generator to make your versions of everything, stack them, extrude artifacts.
4. **meta-APE (self-compile):** make a new APE that is **meta-compiled** — the functions you BUILT APE
   with now live INSIDE APE's functions, and **each of those functions becomes a real SKILL**. Everything
   in meta-APE is **made of CC/\*CC objects**, and the **CC/\*CCs make everything in meta-APE**.

### Ship
- **The chaincompiler PLUGIN** ships: **meta-APE skills** (one per CC/\*CC capability) + the **APE dep** +
  **all \*CC deps**. "CC makes everything." Every package → CC. **No heaven shipped.**
- **Downstream:** the prompts this stack makes are **parts of dogworld agents** (dogworld = the agent code
  generator that consumes them). dogworld is the END consumer, not part of this build.

---

## 5. CURRENT ARTIFACTS (status — what exists, what to supersede)

| artifact | where | status |
|---|---|---|
| `owl22python` 0.1.0 | PyPI + the `owl22python` repository | PUBLISHED. Contains the **real lifted** `pydantic_stack` + `template_mixins` + `templated_class` (reusable) **+ a naive `python2owl2` to ignore**. Repurpose its lifted parts as the foundation. |
| `agent-prompt-engineering` 0.1.0 | PyPI + the `prompt-engineering` repository | The **REINVENTION** of the foundation. Supersede: rebuild APE on the real template system (§2), publish 0.2.0. |
| `rulecatcher` 0.1.1 | PyPI + `chaincompiler/packages/rulecatcher` | Fine as-is (the gate). |
| `chaincompiler` rebuild branch | the `chaincompiler` repository (`rebuild/prompt-engine-base`, merged to main, pushed) | **WRONG layering** (inverted CC↔\*CC; \*CC import APE; CC imports \*CC). REDO per §3. |
| the \*CC | `chaincompiler/packages/{accc,corcc,sccc}` | exist; re-layer to build FROM CC. |

---

## 6. OWL — optional, deferred, do not block on it

The author wanted each made-thing to carry its **OWL** (python2owl2) so it "knows its own ontology." But:
**SOMA does not have the class-templating** (that's `TemplatedClass`, §2), and **OWL may not matter** for
the core. So: build §2–§4 first **without OWL**. If/when OWL is wanted, the canonical `python2owl2` is
**SOMA's `vault()`** — `gnosys-plugin-v2/base/soma-prolog/soma_prolog/vault.py` (container): introspects a
class/Pydantic model → declares it a `system_type` with each arg as a restriction → POSTs to the SOMA
daemon (the DB *is* the OWL; `promote_to_owl` projects to `.owl` for Pellet). A SOMA-free version would
lift `vault.py` and swap the daemon-POST for a local OWL projection, same `vault(obj, soma_url=…)` signature
(pass `soma_url` to rejoin SOMA). **This is a LATER optional layer, not the foundation.**

---

## 7. EXECUTION ORDER (for the fresh session)

1. **Foundation = `pip install pydantic-stack-core`** — no package to build at the bottom. Prove a prompt
   renders as a `MetaStack` of `RenderablePiece`s. (TemplatedClass / mixins / dogworld / OWL: NOT NOW —
   after meta-APE.)
2. Rebuild **APE** on it (every prompt = MetaStack of blocks; every class = TemplatedClass). Supersede
   `agent-prompt-engineering` → 0.2.0.
3. Build **CC** on APE.
4. Build **ACCC** on CC, **CORCC** on ACCC, **SCCC** on CORCC+ACCC+CC. (CC never imports the \*CC.)
5. Capstone §4: big generator → persona generator (**ask the author for the ROLE-block format here, only
   here**) → meta-APE (functions become skills).
6. Ship the **chaincompiler plugin**: meta-APE skills + APE dep + all \*CC deps. No heaven.
7. (Optional, later) OWL layer per §6.

Reference impls to MIRROR (never reinvent): the progenitor template files (§2), `pydantic-stack-core`,
the existing \*CC (`chaincompiler/packages`), and — for the agent-consumer shape only —
`dogworld/dogworld/template_agent.py` (state from a generated class, verbs from `add_method`).
