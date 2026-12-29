#!/usr/bin/env python3
"""the persona's one template and its syntaxes (DESIGN §1, version 0.3.0): a syntax declared here, none of the shipped
ones, renders a persona in its shape and reads it back; every shipped syntax does the same; the spec round-trips; a
persona is a block like any other; both makers fill the one template; every persona carries the mode instruction."""
import json
import sys
from pathlib import Path
from typing import ClassVar, Optional, Tuple

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from prompt_engineering import (  # noqa: E402
    Persona, Identity, MakePersonaSyntax, GeneratorXmlSyntax, GeneratorMarkdownSyntax, FiveLevelSyntax,
    register_syntax, persona_syntax, list_syntaxes, render_persona, read_persona, MODE_INSTRUCTION,
    ChainOfReasoning, SkillChain, Section, BulletList, block_from_dict, make_persona, persona_generator,
    KindedBlock, Legend, register_language, list_languages, grade, gate_body,
)
from prompt_engineering.persona_syntax import Piece  # noqa: E402


@register_syntax
class CardSyntax(Persona):
    """A syntax declared only here: a title, a mood and a body, each between square-bracket markers."""
    SYNTAX: ClassVar[str] = "test_card"
    SECTIONS: ClassVar[Tuple[str, ...]] = ("title", "mood", "body", "modes", "extra")
    MARKERS: ClassVar[Tuple[str, str]] = ("[{section}]", "[/{section}]")

    title: Piece
    mood: Optional[Piece] = None
    body: Optional[Piece] = None

    def format_mood(self, mood) -> str:
        return f"mood = {mood.render()}" if mood is not None else ""

    def frame(self, body: str) -> str:
        return f"=== CARD ===\n{body}\n=== END ==="


SPEC = {"identity": {"name": "Ada", "role": "a senior reviewer", "mission": "find the bug", "voice": "terse"},
        "chains": [{"type": "ChainOfReasoning", "name": "Ada", "foci": ["Diff", "Contract"], "held": "Verdict",
                    "decision": "block or approve"},
                   {"type": "SkillChain", "steps": [["ac", "focus"]], "goal": "Done"}],
        "rules": {"type": "BulletList", "title": "Rules", "items": ["Cite file:line."]},
        "output": {"type": "Section", "heading": "Output format", "body": "A table."}}


def check_round_trip(syntax: str, spec: dict) -> str:
    cls = persona_syntax(syntax)
    made = cls(**spec)
    text = made.render()
    assert text == cls(**spec).render(), f"{syntax}: the same spec renders differently"
    assert read_persona(syntax, text) == made.parts(), f"{syntax}: the text does not read back to its sections"
    again = cls(**json.loads(json.dumps(made.spec())))
    assert again.render() == text, f"{syntax}: the spec, as data, does not make the same persona"
    assert MODE_INSTRUCTION in text, f"{syntax}: no mode instruction"
    return text


def main():
    # a syntax declared here, none of the shipped ones
    card = check_round_trip("test_card", {"title": "Sage", "mood": "calm", "body": {"type": "Text", "text": "Ask."}})
    assert card.startswith("=== CARD ===") and card.endswith("=== END ===")
    assert "[mood]\nmood = calm\n[/mood]" in card
    assert read_persona("test_card", card)["body"] == "Ask."
    print("  declared    a syntax declared in the test renders in its shape and reads back ✓")

    # every shipped syntax renders, reads back and round-trips its spec
    assert {"make_persona", "persona_generator", "persona_generator_markdown", "five_level"} <= set(list_syntaxes())
    for syntax in ("make_persona", "persona_generator", "persona_generator_markdown"):
        check_round_trip(syntax, SPEC)
    five = check_round_trip("five_level", {"world": "Skillcraft", "deity": "the Worldsmith", "agent": "a Crafter"})
    assert "## WORLD\nSkillcraft" in five and "EGREGORE" not in five
    print("  shipped     every shipped syntax renders, reads back and round-trips its spec ✓")

    # the sections nest: a section holds typed pieces holding pieces, and renders its children
    nested = MakePersonaSyntax(**SPEC)
    assert isinstance(nested.chains[0], ChainOfReasoning) and isinstance(nested.chains[1], SkillChain)
    assert isinstance(nested.rules, BulletList) and isinstance(nested.output, Section)
    assert "## Inner attention chain" in nested.render()
    print("  nested      sections are typed pieces, nested to any depth ✓")

    # a persona is a block like any other: built from data, inside a Group
    group = block_from_dict({"type": "Group", "pieces": [{"type": "MakePersonaSyntax", **SPEC}]})
    assert group.render() == nested.render()
    print("  block       a persona sits in a Group, built by block_from_dict ✓")

    # an unknown syntax and a class that is no persona are refused
    try:
        persona_syntax("nope")
        raise AssertionError("an unknown syntax was not refused")
    except ValueError:
        pass
    try:
        register_syntax(Section)
        raise AssertionError("a class that is no persona was registered")
    except TypeError:
        pass
    print("  refused     an unknown syntax and a non-persona class are refused ✓")

    # both makers fill the one template, through the syntaxes named after them, calls unchanged
    spec = {"name": "Quill", "role": "a tech writer", "voice": "crisp", "mission": "explain",
            "reasoning": {"foci": ["Audience", "Claim"], "held": "Draft", "decision": "the clearest sentence"},
            "rules": ["Active voice."], "output": "One paragraph."}
    made = make_persona(spec)
    assert read_persona("make_persona", made)["identity"].startswith("You are a tech writer. Your mission is to explain.")
    assert "## Rules\n- Active voice." in read_persona("make_persona", made)["rules"]
    xml = persona_generator("Quill", [("cor", {"name": "Quill", "foci": ["A"], "held": "B", "decision": "c"})],
                            role="a tech writer", fields={"mission": "explain", "law": "be brief"})()
    assert xml.startswith('<role name="Quill">') and xml.endswith("</role>")
    assert "<mission>explain</mission>" in read_persona("persona_generator", xml)["identity"]
    md = persona_generator("Quill", [], role="a tech writer", fields={"law": "be brief"}, mode="markdown")()
    assert md.startswith("# Quill") and "- **law**: be brief" in read_persona("persona_generator_markdown", md)["identity"]
    print("  makers      make_persona and persona_generator fill the one template ✓")

    # the chain of reasoning is a persona block, titled as a chain of reasoning
    cor = ChainOfReasoning(name="Quill", foci=["A"], held="B", decision="c").render()
    assert cor.startswith("# Chain of reasoning: Quill") and "Persona:" not in cor
    print("  title       the chain of reasoning is titled as one, never as a persona ✓")

    # the modes section names the other personas the agent carries
    other = render_persona("make_persona", {**SPEC, "modes": {"others": ["Reviewer", "Writer"]}})
    assert "The other personas you carry: Reviewer, Writer." in other
    print("  modes       every persona carries the mode instruction and the personas beside it ✓")

    # the separator joins the sections; pieces given to the MetaStack render with the further blocks
    two = [("cor", {"name": "Q", "foci": ["A"], "held": "B", "decision": "c"}), ("sc", {"steps": [], "goal": "G"})]
    assert "\n@@\n" in persona_generator("Q", two, role="r", separator="\n@@\n")()
    stacked = MakePersonaSyntax(identity={"name": "Q"})
    stacked.add_piece(Section(heading="Note", body="added"))
    assert "## Note\nadded" in read_persona("make_persona", stacked.render())["extra"]
    print("  separator   the separator is honoured; pieces added to the stack render ✓")

    # another section's markers inside a section read back exactly, each section searched after the last
    held = MakePersonaSyntax(identity={"name": "N", "voice": "<!-- rules -->\nfoo\n<!-- /rules -->"}, rules="real")
    assert read_persona("make_persona", held.render())["rules"] == "real"
    # text that would not read back is refused, never rendered wrong
    try:
        MakePersonaSyntax(identity={"name": "N"}, rules="x\n<!-- /rules -->\ny").render()
        raise AssertionError("a section holding its own closing marker was rendered")
    except ValueError:
        pass
    try:
        GeneratorXmlSyntax(identity={"name": "A\n<modes>\nX\n</modes>"}).render()
        raise AssertionError("a frame holding a marker was rendered")
    except ValueError:
        pass
    print("  collision   a section or frame holding a marker is refused ✓")

    # a syntax that would not work is refused at registration
    def refused(make):
        try:
            make()
        except ValueError:
            return
        raise AssertionError("a syntax that does not work was registered")

    def inherits():
        class Inherits(MakePersonaSyntax):
            pass
        register_syntax(Inherits)

    def taken():
        class Taken(MakePersonaSyntax):
            SYNTAX: ClassVar[str] = "make_persona"
        register_syntax(Taken)

    def no_modes():
        class NoModes(Persona):
            SYNTAX: ClassVar[str] = "no_modes"
            SECTIONS: ClassVar[Tuple[str, ...]] = ("t", "extra")
            t: Optional[Piece] = None
        register_syntax(NoModes)

    def ghost():
        class Ghost(Persona):
            SYNTAX: ClassVar[str] = "ghost"
            SECTIONS: ClassVar[Tuple[str, ...]] = ("nope", "modes", "extra")
        register_syntax(Ghost)

    def hidden():
        class Hidden(Persona):
            SYNTAX: ClassVar[str] = "hidden"
            secret: Optional[Piece] = None
        register_syntax(Hidden)

    def one_marker():
        class OneMarker(Persona):
            SYNTAX: ClassVar[str] = "one_marker"
            MARKERS: ClassVar[Tuple[str, str]] = ("<<", ">>")
        register_syntax(OneMarker)

    for make in (inherits, taken, no_modes, ghost, hidden, one_marker):
        refused(make)
    assert persona_syntax("make_persona") is MakePersonaSyntax
    print("  register    an inherited or taken name, no modes, a ghost section, a hidden field, unnamed markers refused ✓")

    # a mission given with no role is still said
    assert "Your mission is to m." in make_persona({"name": "N", "role": "", "mission": "m"})
    assert "Your mission is to m." in Identity(name="N", mission="m").render()
    assert "Your mission is to m." in persona_generator("N", [], fields={"mission": "m"}, mode="markdown")()
    print("  mission     a mission with no role is still rendered ✓")

    # the identity says who it is once: "You are Ada, a senior reviewer." — never two "You are" lines
    who = Identity(name="Ada", role="a senior reviewer", mission="find the bug").render()
    assert who.startswith("You are Ada, a senior reviewer.\nYour mission is to find the bug."), who
    assert who.count("You are") == 1, who
    print("  identity    the name and the role said in one line, the mission after ✓")

    # open kinded blocks: any kind, each between its own kind's markers, read back as [kind, body] pairs
    spec = dict(SPEC, blocks=[{"kind": "goal", "body": "[Read] ⇒ [Judge] ⇒ |Verdict|"},
                              {"kind": "my-own_kind", "body": "Speak plainly.", "lang": "plain"}])
    text = check_round_trip("make_persona", spec)
    assert "<!-- goal -->\n[Read] ⇒ [Judge] ⇒ |Verdict|\n<!-- /goal -->" in text
    assert "<!-- my-own_kind -->\nSpeak plainly.\n<!-- /my-own_kind -->" in text
    assert read_persona("make_persona", text)["blocks"] == [["goal", "[Read] ⇒ [Judge] ⇒ |Verdict|"],
                                                            ["my-own_kind", "Speak plainly."]]
    xml = check_round_trip("persona_generator", spec)
    assert "<goal>\n[Read] ⇒ [Judge] ⇒ |Verdict|\n</goal>" in xml
    check_round_trip("five_level", {"world": "Skillcraft", "blocks": [{"kind": "oath", "body": "I serve."}]})
    print("  blocks      blocks of any kind render between their own markers and read back, in every syntax ✓")

    def bad_kind():
        KindedBlock(kind="no spaces", body="x")

    def section_kind():
        MakePersonaSyntax(**dict(SPEC, blocks=[{"kind": "rules", "body": "x"}]))

    def no_place():
        CardSyntax(title="Sage", blocks=[{"kind": "goal", "body": "x"}])

    def block_marker():
        MakePersonaSyntax(identity={"name": "N"}, blocks=[{"kind": "goal", "body": "x\n<!-- /rules -->\ny"}]).render()

    def other_block_marker():
        MakePersonaSyntax(identity={"name": "N"}, blocks=[{"kind": "a", "body": "<!-- b -->"},
                                                          {"kind": "b", "body": "y"}]).render()

    for make in (bad_kind, section_kind, no_place, block_marker, other_block_marker):
        refused(make)
    # a token shaped like a marker that names none of this persona's sections or blocks reads back as text
    check_round_trip("persona_generator", {"identity": {"name": "A"},
                                           "blocks": [{"kind": "goal", "body": "see <b>bold</b>"}]})
    check_round_trip("make_persona", {"identity": {"name": "N"}, "blocks": [{"kind": "goal", "body": "<!-- note -->"}]})
    print("  blocks      a kind that is no name, a kind that is a section, blocks in a syntax with no place, a block "
          "holding a marker refused ✓")

    # a piece added to the stack itself is written by spec() as data the persona is made from again
    with_piece = {"identity": {"name": "N"}, "pieces": [{"type": "Section", "heading": "H", "body": "B"}]}
    check_round_trip("make_persona", with_piece)
    assert "## H\nB" in render_persona("make_persona", with_piece)
    print("  spec        a piece on the stack itself round-trips through spec() and renders from its spec ✓")

    # the persona's language: its blocks and chains gated in it; a drift melts, prose is named
    assert "rune" in list_languages()
    assert grade("[A] ⇒ [B] ⇒ |C|", "rune") == "chain" and gate_body("[A] ⇒ [B] ⇒ |C|", "rune") == []
    assert grade("Just talk.", "rune") == "prose"
    assert gate_body("[A] and then some prose ⇒ [B] ⇒ |C|", "rune"), "prose hidden between foci must melt"
    assert grade("anything", "nobody-registered") == "prose"
    refused(lambda: gate_body("x", "nobody-registered"))
    checked = MakePersonaSyntax(**dict(SPEC, blocks=[
        {"kind": "clean", "body": "[Read] ⇒ [Judge] ⇒ |Verdict|"},
        {"kind": "drift", "body": "[Read] then wander ⇒ [Judge] ⇒ |Verdict|"},
        {"kind": "talk", "body": "I like long answers."}])).check()
    assert len(checked["melts"]) == 1 and "'drift'" in checked["melts"][0], checked
    assert checked["prose"] == ["block 'talk' is not written in rune"], checked
    print("  language    a clean chain passes, a drifting one melts, prose is named, an unknown language refused ✓")

    # a language registered here: every body in it is gated by its gate, as the persona's one language
    register_language("kv", lambda body: [f"no '=' in {line!r}" for line in body.splitlines() if "=" not in line])

    @register_syntax
    class KvCard(Persona):
        SYNTAX: ClassVar[str] = "test_kv_card"
        LANGUAGE: ClassVar[str] = "kv"
        SECTIONS: ClassVar[Tuple[str, ...]] = ("legend", "blocks", "modes", "extra")
        legend: Legend = Legend(terms={"tone": "how it speaks", "goal": "what it is for"})

    kv = KvCard(blocks=[{"kind": "self", "body": "tone=dry\ngoal=ship"}, {"kind": "bad", "body": "tone dry"}])
    kv_text = kv.render()
    assert "## Legend\n- **tone**: how it speaks" in kv_text
    assert kv.check() == {"melts": ["block 'bad' (kv): no '=' in 'tone dry'"], "prose": []}, kv.check()
    print("  language    a declared language with its legend in a section; its gate melts what drifts ✓")

    def no_language():
        class Nowhere(Persona):
            SYNTAX: ClassVar[str] = "nowhere"
            LANGUAGE: ClassVar[str] = "unregistered-tongue"
        register_syntax(Nowhere)

    def three_markers():
        class Three(Persona):
            SYNTAX: ClassVar[str] = "three"
            MARKERS: ClassVar[Tuple[str, ...]] = ("<{section}>", "</{section}>", "<{section}/>")
        register_syntax(Three)

    refused(no_language)
    refused(three_markers)
    refused(lambda: register_language("kv", lambda body: []))
    refused(lambda: register_language("rune", lambda body: []))
    refused(lambda: register_language(" rune ", lambda body: []))
    refused(lambda: MakePersonaSyntax(**dict(SPEC, blocks=[{"kind": "g", "body": "x", "lang": "rune2"}])).check())
    print("  register    a language registered nowhere, markers other than two, a taken language name, and a block "
          "in a language registered nowhere refused ✓")

    # the one chain of reasoning: several cue phrases per move, a blurb, the decision optional
    cor = ChainOfReasoning.from_moves("Review", [("Diff", ("the diff shows", "lines changed")),
                                                 ("Contract", ("the contract says",)),
                                                 ("Verdict", ("so I",))],
                                      blurb="Reads a change against its contract.")
    assert cor.foci == ["Diff", "Contract"] and cor.held == "Verdict"
    assert cor.moves()[0] == ("Diff", ("the diff shows", "lines changed"))
    rendered = cor.render()
    assert "Reads a change against its contract." in rendered and "converge on: Verdict." in rendered
    assert "[Diff: …the diff shows…]" in rendered
    old = ChainOfReasoning(name="Old", foci=["A"], held="B", decision="d", cues=["a cue", "b cue"]).render()
    assert "[A: …a cue…] → [B: …b cue…]" in old and "converge on: d." in old
    # two moves of one name: each keeps its own cues, however they are given
    twice = [("Look", ("first look",)), ("Weigh", ()), ("Look", ("second look", "again")), ("Say", ("so",))]
    for same in (ChainOfReasoning.from_moves("Twice", twice),
                 ChainOfReasoning(name="Twice", foci=["Look", "Weigh", "Look"], held="Say",
                                  cues=[["first look"], None, ["second look", "again"], "so"])):
        assert same.moves() == twice, same.moves()
        assert "[Look: …first look…] → [Weigh: …Weigh…] → [Look: …second look…] → [Say: …so…]" in same.render()
    short = ChainOfReasoning(name="Short", foci=["A", "B"], held="C", cues=["a cue"])
    assert short.moves() == [("A", ("a cue",)), ("B", ()), ("C", ())]
    refused(lambda: ChainOfReasoning.from_moves("Empty", []))
    print("  chains      the one chain of reasoning: several cues per move, a blurb, the old forms kept ✓")

    print("PERSONA-SYNTAX PASS — one template, any declared syntax, read back, both makers filling it")


def test_main():
    """pytest's entry: every check above, run as one test."""
    main()


if __name__ == "__main__":
    main()
