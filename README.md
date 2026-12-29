# prompt-engineering

A Python package that builds prompts out of typed parts, so the same parts always give the same prompt, word for word. It
calls no model.

You describe a prompt as blocks: a role, a list of rules, a section, an output format. The package writes the text. An agent
can use it too, and then makes its prompts the same way every time.

## Get it

You need Python 3.11 or newer. `python3 --version` says which one you have; the one that comes with a Mac is older.

```
python3 -m venv prompts
prompts/bin/pip install agent-prompt-engineering
```

The package is called `agent-prompt-engineering` on PyPI, and `prompt_engineering` in your code.

## The smallest example

```
cat > review.py <<'END'
from prompt_engineering import Role, BulletList, render_prompt

print(render_prompt(
    Role(role="a senior Python code reviewer", mission="find correctness bugs"),
    BulletList(title="Rules", items=["Cite file:line.", "Never invent an API."]),
))
END
prompts/bin/python review.py
```

It prints:

```text
You are a senior Python code reviewer. Your mission is to find correctness bugs.

## Rules
- Cite file:line.
- Never invent an API.
```

## Check that a line keeps to a form

Show it a few lines that are right, and it learns their form. Then it tells you whether another line keeps to it, and what it
would put in place of the part that doesn't.

```
cat > check.py <<'END'
from prompt_engineering import gate

good = ["[Symptom] ⇒ [Repro] ⇒ |Localize|", "[Symptom] ⇒ [Bisect] ⇒ |RootCause|"]
said = gate("[Goal] ⇒ [Repro] ⇒ |Localize|", exemplars=good)
print(said["ok"], said["violations"][0]["found"], "->", said["violations"][0]["candidates"])
END
prompts/bin/python check.py
```

It prints:

```text
False Goal -> ['Symptom']
```

## Let Claude Code use it

The package comes with a skill, one page that tells an agent how to use it. This puts it among your own skills, and leaves
one of that name that you have already as it is:

```
S=~/.claude/skills/prompt-engineering/SKILL.md
test -e "$S" && echo "$S is there already and stays" || curl -fsSL --create-dirs https://raw.githubusercontent.com/sancovp/prompt-engineering/HEAD/SKILL.md -o "$S"
```

A new session of [Claude Code](https://code.claude.com/docs) then has the skill `prompt-engineering`. Tell it which Python has
the package, `prompts/bin/python` here.

## What else is in it

- **Whole personas** from a short description, `make_persona`, and shapes of your own for them, `register_syntax`.
- **Stored prompts:** a folder of small JSON files, one for each block, made into one prompt by `render_template`.
- **Your own blocks:** a class with typed fields and a `render` method.

[`SKILL.md`](https://github.com/sancovp/prompt-engineering/blob/HEAD/SKILL.md) shows each with an example, and
[`DESIGN.md`](https://github.com/sancovp/prompt-engineering/blob/HEAD/DESIGN.md) says how it is built.

## What needs a model, and whose key

Nothing here. The package asks no model, needs no key and sends nothing. Only what you do with a finished prompt may.

## Not yet

- It installs as a Python package and a page to copy, not as a Claude Code plugin.
- A stored prompt has no blanks to fill in: it always gives the same text.

MIT licence.
