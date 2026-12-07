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


if __name__ == "__main__":
    test_write_skill_plain_unchanged()
    test_write_skill_coordinate()
    test_frontmatter_reads_back_whatever_the_description_holds()
    test_frontmatter_reads_back_for_random_strings()
    test_version_is_the_build_files()
    test_stamped_skill_frontmatter_reads_back()
    print("\nSKILLPACK TESTS PASSED")
