"""D4 metaformal test: write_skill places skills COORDINATE-ADDRESSED via skilltree.
Trigger the substrate (skilltree.emit), OBSERVE the state change (skilltree.json + the emit report).
No API; needs the `agent-skilltree` dep (declared in pyproject)."""
import tempfile
from pathlib import Path

from prompt_engineering import write_skill, cohere_skills


def test_write_skill_plain_unchanged():
    """Default (coordinate=False) preserves the original behavior — no skilltree side-effect."""
    with tempfile.TemporaryDirectory() as t:
        p = write_skill("Plain One", "the plain skill", "# Plain\nbody", out_dir=t)
        assert p.name == "SKILL.md" and p.exists()
        assert (Path(t) / "plain-one" / "SKILL.md").exists()
        assert not (Path(t) / "skilltree.json").exists(), "default must not touch skilltree"
    print("ok  write_skill default behavior unchanged (no skilltree side-effect)")


def test_write_skill_coordinate():
    """D4 — coordinate=True places the skill as a coordinate-addressed node (skilltree.json written)."""
    with tempfile.TemporaryDirectory() as t:
        import skilltree
        write_skill("Alpha One", "the alpha skill", "# Alpha\nbody", out_dir=t, coordinate=True)
        write_skill("Beta Two", "the beta skill", "# Beta\nbody", out_dir=t, coordinate=True)
        report = cohere_skills(t)                       # cohere the finished forest ONCE
        assert report.get("ok"), report
        assert (Path(t) / "skilltree.json").exists(), "cohere must write skilltree.json"
        # OBSERVE the substrate: discover the tree back; each skill is a node with a hierarchical coord
        coords = {}
        def walk(n):
            coords[skilltree.skill_name(n)] = n.coord
            for c in n.children:
                walk(c)
        walk(skilltree.discover(t).root)
        placed = {nm: c for nm, c in coords.items() if "alpha-one" in nm or "beta-two" in nm}
        assert len(placed) == 2, f"both skills must be placed: {coords}"
        assert all(c and "." in c for c in placed.values()), f"skills must have child coordinates: {placed}"
    print("ok  D4: write_skill(coordinate=True) + cohere_skills -> coordinate-addressed", placed)



def test_frontmatter_reads_back_whatever_the_description_holds():
    """A description with a colon-space, a hash, a leading bracket, a quote, a line break or a YAML word comes back
    from a YAML reader as the same string; a plain description is written plain, as before."""
    import yaml
    from prompt_engineering.skillpack import skill_markdown, yaml_scalar
    hard = ["Skillchain: forge then gate", "[0.3] attend (compiloape)", "uses # as a mark", 'says "hello"',
            "ends with a colon:", "two\nlines", "true", "42", "- a dash first", "it's fine", "",
            "a\tb", "a\rb", "a\x85b", "a\u2028b", "a\u2029b", "a\x07", "a\x7fb", "a\x9fb", "\x85abc",
            "a\ufeffb", "a\ufffeb", "back\\slash", "é — ñandú 中 🙂", " leading and trailing "]
    for d in hard:
        front = skill_markdown("x", d, "body", extra={"version": d}).split("---")[1]
        got = yaml.safe_load(front)
        assert got["description"] == d and got["version"] == d, (d, front)
    assert yaml_scalar("the plain skill") == "the plain skill"
    assert "description: the plain skill\n" in skill_markdown("x", "the plain skill", "b")
    print("ok  frontmatter reads back unchanged for every hard description")


def test_frontmatter_reads_back_for_random_strings():
    """Ten thousand random strings over letters, punctuation YAML gives meaning to, whitespace and control characters:
    each comes back from a YAML reader as itself."""
    import random
    import yaml
    from prompt_engineering.skillpack import yaml_scalar
    rng = random.Random(7)
    alphabet = list("abcXYZ019 :#-[]{}\"'|>&*!%@`,?\\\t\n\r") + ["\x00", "\x07", "\x7f", "\x85", "\x9f",
                                                                   "\u2028", "\u2029", "\ufeff", "é", "中", "🙂"]
    for _ in range(10000):
        s = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 12)))
        assert yaml.safe_load("k: " + yaml_scalar(s))["k"] == s, repr(s)
    print("ok  ten thousand random strings read back unchanged")


def test_version_is_the_build_files():
    """The package states the version its build file states, so an installed package answers what it is."""
    import re
    import prompt_engineering
    build = (Path(__file__).parent / "pyproject.toml").read_text(encoding="utf-8")
    stated = re.search(r'^version = "([^"]+)"', build, re.M).group(1)
    assert prompt_engineering.__version__ == stated, (prompt_engineering.__version__, stated)
    print("ok  __version__ equals the build file's version")


def test_stamped_skill_frontmatter_reads_back():
    """A prompt template stamped as a skill under a name holding a colon and a space gives a SKILL.md YAML reads back."""
    import sys
    import yaml
    sys.path.insert(0, str(Path(__file__).parent / "scripts"))
    from new_template_skill import scaffold_skill
    with tempfile.TemporaryDirectory() as t:
        skill = Path(scaffold_skill("review: strict", t, from_template="persona"))
        front = yaml.safe_load((skill / "SKILL.md").read_text(encoding="utf-8").split("---")[1])
        assert front["name"] == "review-strict", front
        assert front["description"].startswith('Renders the "review: strict" prompt template'), front
        assert front["when_to_use"].startswith("Whenever you need the review: strict prompt"), front
    print("ok  a stamped skill's frontmatter reads back")


def _runs_alone(skill):
    """What a stamped skill prints by itself: its own script, and the block its SKILL.md teaches, each a process."""
    import subprocess
    import sys
    taught = (skill / "SKILL.md").read_text(encoding="utf-8").split("```python\n")[1].split("```")[0]
    out = []
    for call in ([str(skill / "scripts" / "make_prompt.py")], ["-c", taught]):
        ran = subprocess.run([sys.executable, *call], capture_output=True, text=True, cwd=skill)
        assert ran.returncode == 0, ran
        out.append(ran.stdout.strip())
    assert out[0] == out[1], out
    return out[0]


def test_stamped_skill_stands_by_itself():
    """Whatever its name holds, a stamped skill is one folder, its frontmatter `name`, and renders by itself."""
    import sys
    import yaml
    from prompt_engineering import render_template
    sys.path.insert(0, str(Path(__file__).parent / "scripts"))
    from new_template_skill import scaffold_skill
    want = render_template("persona").strip()
    with tempfile.TemporaryDirectory() as t:
        assert Path(scaffold_skill("My Reviewer", t, from_template="persona")).name == "my-reviewer"
    for name in ('a "quoted" name', "line one\nline two", "/abs/outside", "../../up", "``` {x}", "审查", "123", "true",
                 "2024-01-01", "0x1f", "1e5"):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t) / "in" / "skills"
            skill = Path(scaffold_skill(name, root, from_template="persona"))
            front = yaml.safe_load((skill / "SKILL.md").read_text(encoding="utf-8").split("---")[1])
            assert front["name"] == skill.name, (name, front)
            assert [p.name for p in root.iterdir()] == [skill.name] and [p.name for p in Path(t).iterdir()] == ["in"], name
            assert _runs_alone(skill) == want, name


def test_a_refused_stamp_changes_nothing():
    """A block that is missing, broken or shares a file name, and a folder holding another skill, are refused with the
    skills already there untouched; the same name stamped again renews its skill."""
    import json
    import sys
    sys.path.insert(0, str(Path(__file__).parent / "scripts"))
    from new_template_skill import scaffold_skill
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)

        def block(path, spec):
            (t / path).parent.mkdir(exist_ok=True)
            (t / path).write_text(spec if isinstance(spec, str) else json.dumps(spec), encoding="utf-8")
            return t / path

        one = block("a/x.json", {"type": "Text", "text": "ONE"})
        two = block("b/x.json", {"type": "Text", "text": "TWO"})
        root = t / "skills"
        skill = Path(scaffold_skill("My Tool", root, block_paths=[one]))
        (root / "by-hand").mkdir()
        (root / "by-hand" / "SKILL.md").write_text("mine", encoding="utf-8")
        before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
        for name, kw in (("My Tool", {"block_paths": [two, t / "missing.json"]}), ("My Tool", {"block_paths": [one, two]}),
                         ("My Tool", {"block_paths": [block("a/template.json", {"type": "Text", "text": "T"})]}),
                         ("New", {"block_paths": [block("a/n.json", {"type": "Nope"})]}),
                         ("New", {"block_paths": [block("a/j.json", "{not json")]}),
                         ("New", {"from_template": "nosuch"}), ("New", {}),
                         ("my-tool", {"block_paths": [two]}), ("by hand", {"block_paths": [two]})):
            try:
                scaffold_skill(name, root, **kw)
            except (OSError, ValueError):
                pass
            else:
                raise AssertionError(f"not refused: {name} {kw}")
            assert {p: p.read_bytes() for p in root.rglob("*") if p.is_file()} == before, (name, kw)
            assert not (root / "new").exists(), kw
        assert _runs_alone(skill) == "ONE"
        assert Path(scaffold_skill("My Tool", root, block_paths=[two])) == skill and _runs_alone(skill) == "TWO"


def _held(folder):
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in Path(folder).rglob("*") if p.is_file()}


def _refused(call):
    try:
        call()
    except FileExistsError as e:
        return str(e)
    raise AssertionError("not refused")


def test_a_skill_of_a_persons_own_is_never_written_over():
    """`write_skill`, plain and coordinate-placed, and the meta-APE set refuse a page that says anything else, name it and write
    nothing; the same page again passes, and it is written once theirs is moved away."""
    from prompt_engineering import emit_meta_ape
    for coordinate in (False, True):
        with tempfile.TemporaryDirectory() as t:
            skills = Path(t) / ".claude" / "skills" if coordinate else Path(t)
            for name in ("letters", "persona-generator"):
                (skills / name).mkdir(parents=True)
                (skills / name / "SKILL.md").write_text("mine\n", encoding="utf-8")
            (Path(t) / "CLAUDE.md").write_text("my rules\n", encoding="utf-8")
            before = _held(t)
            write = lambda: write_skill("Letters", "d", "b", out_dir=t, coordinate=coordinate)
            assert str(Path("letters") / "SKILL.md") in _refused(write)
            assert "persona-generator" in _refused(lambda: emit_meta_ape(t, coordinate=coordinate))
            assert _held(t) == before, "a refusal wrote something"
            (skills / "letters" / "SKILL.md").rename(skills / "letters" / "mine.md")
            page = write()
            assert page.read_text(encoding="utf-8").startswith("---\nname: letters") and write() == page
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "notes.md").write_text("mine\n", encoding="utf-8")
        (Path(t) / "x").mkdir()
        (Path(t) / "x" / "SKILL.md").symlink_to(Path(t) / "notes.md")
        _refused(lambda: write_skill("x", "d", "b", out_dir=t))
        assert (Path(t) / "notes.md").read_text(encoding="utf-8") == "mine\n"


def test_the_meta_ape_set_takes_no_skill_of_a_persons_along():
    """Placed as a tree, its default, the set is refused where any other skill, whatever its name, or a tree stands, or a project in
    the folder has skills of its own: placing would move and rename them all. Without a tree it goes in beside them, and into a folder with no skills it goes either way."""
    from prompt_engineering import emit_meta_ape
    for theirs in (".claude/skills/letters/SKILL.md", ".claude/skills/notes.md", "skilltree.json", "letters/.claude/skills/letters/SKILL.md"):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            (t / theirs).parent.mkdir(parents=True, exist_ok=True)
            (t / theirs).write_text("---\nname: letters\ndescription: mine\n---\nmine\n", encoding="utf-8")
            before = _held(t)
            said = _refused(lambda: emit_meta_ape(t))
            assert {"SKILL.md": "letters"}.get(Path(theirs).name, Path(theirs).name) in said and "coordinate=False" in said
            assert _held(t) == before, theirs
            emit_meta_ape(t, coordinate=False)
            assert {k: v for k, v in _held(t).items() if k in before} == before
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "CLAUDE.md").write_text("my rules\n", encoding="utf-8")
        assert emit_meta_ape(t)["cohere"]["ok"] and (Path(t) / "CLAUDE.md").read_text(encoding="utf-8") == "my rules\n"


def test_a_stamp_never_writes_over_a_persons_file_or_change():
    """A folder without a `SKILL.md` that holds a file of the same name as one the stamp writes is refused with that file named; so is
    a stamped skill whose files were changed since, all as they were. An untouched one is renewed, and other files there stay."""
    import json
    import sys
    sys.path.insert(0, str(Path(__file__).parent / "scripts"))
    from new_template_skill import scaffold_skill
    for theirs in ("lib/blocks.py", "scripts/make_prompt.py", "templates/my-tool/template.json", "templates/my-tool/x.json"):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            blocks = []
            for n, text in enumerate(("ONE", "TWO")):
                (t / str(n)).mkdir()
                blocks.append(t / str(n) / "x.json")
                blocks[-1].write_text(json.dumps({"type": "Text", "text": text}), encoding="utf-8")
            stamp = lambda n: scaffold_skill("My Tool", t / "skills", block_paths=[blocks[n]])
            skill = t / "skills" / "my-tool"
            (skill / theirs).parent.mkdir(parents=True)
            (skill / theirs).write_text("mine", encoding="utf-8")
            (skill / "letter.txt").write_text("Dear mother", encoding="utf-8")
            before = _held(skill)
            assert theirs in _refused(lambda: stamp(0)) and _held(skill) == before
            (skill / theirs).unlink()
            assert Path(stamp(0)) == skill and Path(stamp(1)) == skill and _runs_alone(skill) == "TWO"
            assert (skill / "letter.txt").read_text(encoding="utf-8") == "Dear mother"
            for own in ("SKILL.md", "lib/blocks.py"):
                kept = (skill / own).read_bytes()
                (skill / own).write_bytes(kept + b"\n# a line of mine\n")
                before = _held(skill)
                assert own in _refused(lambda: stamp(0)) and _held(skill) == before
                (skill / own).write_bytes(kept)


def test_the_pages_line_keeps_a_skill_that_is_there():
    """The README's lines that fetch the skill, typed into sh, bash and zsh in a home of their own, with a stand-in for curl."""
    import os
    import shutil
    import subprocess
    readme = (Path(__file__).parent / "README.md").read_text(encoding="utf-8")
    lines = next(b for b in readme.split("```")[1::2] if "curl" in b)
    for shell in filter(None, map(shutil.which, ("sh", "bash", "zsh"))):
        with tempfile.TemporaryDirectory(prefix="a home ") as t:
            t = Path(t)
            (t / "bin").mkdir()
            (t / "bin" / "curl").write_text('#!/bin/sh\nfor last; do :; done\nmkdir -p "$(dirname "$last")"\necho fetched > "$last"\n', encoding="utf-8")
            (t / "bin" / "curl").chmod(0o755)
            page = t / "h" / ".claude" / "skills" / "prompt-engineering" / "SKILL.md"
            (t / "h").mkdir()
            env = {"HOME": str(t / "h"), "PATH": f"{t / 'bin'}:{os.environ['PATH']}"}
            run = lambda: subprocess.run([shell, "-c", lines], env=env, capture_output=True, text=True)
            assert run().returncode == 0 and page.read_text(encoding="utf-8") == "fetched\n", shell
            page.write_text("mine\n", encoding="utf-8")
            assert "stays" in run().stdout and page.read_text(encoding="utf-8") == "mine\n", shell


if __name__ == "__main__":
    test_write_skill_plain_unchanged()
    test_write_skill_coordinate()
    test_frontmatter_reads_back_whatever_the_description_holds()
    test_frontmatter_reads_back_for_random_strings()
    test_version_is_the_build_files()
    test_stamped_skill_frontmatter_reads_back()
    test_stamped_skill_stands_by_itself()
    test_a_refused_stamp_changes_nothing()
    test_a_skill_of_a_persons_own_is_never_written_over()
    test_the_meta_ape_set_takes_no_skill_of_a_persons_along()
    test_a_stamp_never_writes_over_a_persons_file_or_change()
    test_the_pages_line_keeps_a_skill_that_is_there()
    print("\nSKILLPACK TESTS PASSED")
