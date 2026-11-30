# prompt-engineering — TASKS

<docsys kind="states" role="instance"/>

TRIGGER:[work in `base/prompt-engineering`] · N tables, one per WORKFLOW TYPE · prose → `../../DESIGN.md` · history → `../../CHANGELOG.md`

## THE VERSIONS

One row per version (`../../DESIGN.md` §4). Phases: BUILT (its change is made and its tests pass) → MERGED (on the
default branch) → PUBLISHED (its public repository and PyPI hold it).

| version | BUILT | MERGED | PUBLISHED |
|---|:-:|:-:|:-:|
| 0.2.0 — the package as it stood in its standalone repository — `../../design/META-APE-ARCHITECTURE.md` | ● | ● | ● |
| 0.2.1 — frontmatter values written as YAML reads them; the fold — `../../DESIGN.md` §3 | ● | | |

## THE FOLD

One home per unit. Phases: PORTED (every tracked file brought here) → SEALED (the registry names this home only and
the standalone copy is removed).

| copy | PORTED | SEALED |
|---|:-:|:-:|
| the standalone repository the project registry names — `../../CHANGELOG.md` | ● | |

## THE DESIGN

Phases: COVERS (every code file has its line) → ABSORBED (every document about the project is a page of the design).

| document | COVERS | ABSORBED |
|---|:-:|:-:|
| `../../DESIGN.md` | ● | ● |
| `../../design/META-APE-ARCHITECTURE.md`, a build record that still holds what was built when | ● | |
