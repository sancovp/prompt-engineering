# prompt-engineering — TASKS

<docsys kind="states" role="instance"/>

TRIGGER:[work in `base/prompt-engineering`] · N tables, one per WORKFLOW TYPE · prose → `../../DESIGN.md` · history → `../../CHANGELOG.md`

## OPEN

A question only *USER* can answer. Phases: RAISED → PUT → RULED → CLEARED.

| question for *USER* | RAISED | PUT | RULED | CLEARED |
|---|:-:|:-:|:-:|:-:|
| a stamped prompt-template skill: a self-contained copy of APE's engine in its `lib/`, as its test asserts, which no later release of APE reaches, or the installed package — `../../design/the-tests-and-scripts.md`, `scaffold_skill` | ● | | | |
| the one-call gate's fallback to the shape check when `rulecatcher` cannot be imported, though the build file requires it and the database gate has none: keep it, or remove it — `../../design/the-chains.md`, `gate.py` `:40-53` | ● | | | |

## THE VERSIONS

One row per version (`../../DESIGN.md` §4). Phases: BUILT (its change is made and its tests pass) → MERGED (on the
default branch) → PUBLISHED (its public repository and PyPI hold it).

| version | BUILT | MERGED | PUBLISHED |
|---|:-:|:-:|:-:|
| 0.2.0 — the package as it stood in its standalone repository — `../../CHANGELOG.md` | ● | ● | ● |
| 0.2.1 — frontmatter values written as YAML reads them; the fold — `../../DESIGN.md` §3 | ● | ● | ● |
| 0.2.2 — the tests collected by pytest, the version read from the build file, the stamped skill written by the one writer — `../../DESIGN.md` §4 | ● | ● | ● |
| 0.2.3 — the stamped skill's folder its name's slug, as its frontmatter name is (the review of pull request 3011) — `../../DESIGN.md` §4 | | | |
| 0.3.0 — the persona's one template and its syntax at two grains (layout, and the language with its legend and gate); open kinded blocks; the one chain of reasoning; both makers filling it; the mode instruction — `../../DESIGN.md` §1, §2, §4 | ● | ● | ● |

## THE REVIEWS' OWED FINDINGS

A finding the reviewer names on a merged tip (`automation/cicd-reviewer/DESIGN.md` §11). Phases: RAISED (named on the
tip) → FIXED (a change answers it) → MERGED (that change on the default branch).

| finding | RAISED | FIXED | MERGED |
|---|:-:|:-:|:-:|
| the second review's changelog entry lists its files without `DESIGN.md` (the review of pull request 3012) — `../../CHANGELOG.md` | ● | ● | ● |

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
| `../../DESIGN.md` | ● | |
| `../../design/META-APE-ARCHITECTURE.md`, a build record that still held what was built when | ● | ● |
