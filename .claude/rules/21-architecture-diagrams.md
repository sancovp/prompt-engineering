# 21 — THE STACK (prompt-engineering)

<docsys kind="arch-map" role="instance"/>

TRIGGER:[a change to `../../DESIGN.md` that adds, removes or renames a module or a dependency (⇒ redraw this stack the same change)]

```mermaid
flowchart TB
  classDef use fill:#ede7f6,stroke:#4527a0;
  classDef core fill:#e3f2fd,stroke:#1565c0;
  classDef dep fill:#fff8e1,stroke:#ff8f00,stroke-dasharray:4 3;
  subgraph USERS["WHO IMPORTS IT"]
    CC["ChainCompiler's packages — their compilers render chains, gate text and write skills through APE, and output persona blocks"]:::use
    PAIAB["the PAIA builder — its specs describe a persona by APE's blocks, and its CLAUDE.md writer renders through APE"]:::use
    OTHERS["OnionMorph · cave-teams · the Cybermagic SDK — persona and template rendering"]:::use
  end
  subgraph PROMPT["THE PROMPT (§1)"]
    ENGINE["prompt_engine.py · persona.py · generator.py — a block spec, a template, a persona or a chain sequence into one prompt"]:::core
    SYNTAX["persona_syntax.py — the persona's one template and its registered syntaxes, each a MetaStack of typed sections and open kinded blocks, read back by its markers and checked in its one language"]:::core
    BLOCKS["blocks.py — the typed blocks every prompt is a stack of"]:::core
  end
  subgraph CHAINS["THE CHAINS AND THE GATE (§2)"]
    COG["cognition.py — the attention chain, the chain of reasoning, the skill chain"]:::core
    GATE["gate.py · grammar.py — learn a grammar from examples, gate a candidate"]:::core
    LANG["languages.py — the registry of languages a persona is written in, each with its gate; the rune chain's built in"]:::core
  end
  subgraph SKILL["THE SKILL WRITER (§3)"]
    PACK["skillpack.py — writes a skill's SKILL.md, every frontmatter value as YAML reads it"]:::core
    META["meta_ape.py — APE's own build functions as skills"]:::core
  end
  subgraph DEPS["OUTSIDE — their internals are not ours"]
    PSC["pydantic-stack-core · SEAM: RenderablePiece / MetaStack"]:::dep
    RC["rulecatcher · SEAM: learn and lint"]:::dep
    ST["agent-skilltree · SEAM: emit a coordinate-addressed tree"]:::dep
  end
  CC --> ENGINE
  PAIAB --> ENGINE
  PAIAB --> BLOCKS
  OTHERS --> ENGINE
  CC --> PAIAB
  CC --> COG
  CC --> GATE
  CC --> PACK
  ENGINE --> BLOCKS
  ENGINE --> SYNTAX
  SYNTAX --> BLOCKS
  SYNTAX --> LANG
  SYNTAX --> COG
  LANG --> COG
  OTHERS --> SYNTAX
  ENGINE --> COG
  COG --> BLOCKS
  GATE --> COG
  META --> PACK
  BLOCKS --> PSC
  GATE --> RC
  PACK --> ST
```
