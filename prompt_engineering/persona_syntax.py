"""
persona_syntax.py — the persona's one template, `Persona`, and the persona syntaxes it is written in.

A persona syntax is a template built the way pydantic-stack-core builds one: a `MetaStack` whose typed fields are
its sections, each section a `RenderablePiece` that may hold further typed pieces. A syntax declares its sections and
their order (`SECTIONS`), how each section renders (a `format_<section>` method, else the piece's own `render`), the
marker tokens that bound each section (`MARKERS`) and the frame around the whole (`frame`). A spec — the content the
template is made from — fills it. Every persona is a `Persona`, and every syntax a registered subclass of it, so a
persona is a block like any other (it sits in a `Group` or a `MetaStack`) and a template like any other.

A syntax works when a persona rendered in it gives the declared shape every time, and that text read back through the
same syntax (`read`) gives the persona's sections again (`parts`).

    PersonaSyntax subclass  → declare SECTIONS, MARKERS, typed section fields, format_<section>, frame
    register_syntax(cls)    → name it (cls.SYNTAX) so render_persona(name, spec) can make it
    render_persona(name, spec) / read_persona(name, text)
"""

from __future__ import annotations

import re
from typing import Annotated, Any, ClassVar, Dict, List, Optional, Tuple, Type

from pydantic import BeforeValidator, Field

try:
    from .blocks import (RenderablePiece, MetaStack, Text, Section, Role, BulletList, register_block,
                         block_from_dict)
    from .cognition import AttentionChain, ChainOfReasoning, chain_notation
    from .languages import LANGUAGES, grade, gate_body
except ImportError:  # standalone
    from blocks import (RenderablePiece, MetaStack, Text, Section, Role, BulletList, register_block,
                        block_from_dict)
    from cognition import AttentionChain, ChainOfReasoning, chain_notation
    from languages import LANGUAGES, grade, gate_body


def as_piece(value: Any) -> Any:
    """A section's value as a piece: a block is kept, a declarative spec ({"type": …}) built, a string made Text."""
    if isinstance(value, str):
        return Text(text=value)
    if isinstance(value, dict) and "type" in value:
        return block_from_dict(value)
    return value


def as_pieces(value: Any) -> Any:
    """A list section's values, each made a piece by `as_piece`."""
    if isinstance(value, (list, tuple)):
        return [as_piece(v) for v in value]
    return value


def to_spec(value: Any) -> Any:
    """A value as declarative data: every piece written with its block type, so `as_piece` builds it again."""
    if isinstance(value, RenderablePiece):
        out: Dict[str, Any] = {"type": type(value).__name__}
        for name in type(value).model_fields:
            out[name] = to_spec(getattr(value, name))
        return out
    if isinstance(value, (list, tuple)):
        return [to_spec(v) for v in value]
    if isinstance(value, dict):
        return {k: to_spec(v) for k, v in value.items()}
    return value


Piece = Annotated[RenderablePiece, BeforeValidator(as_piece)]
Pieces = Annotated[List[RenderablePiece], BeforeValidator(as_pieces)]

MODE_INSTRUCTION = ("When you become aware of work, load the persona for that context at once if you do not see it "
                    "loaded. A summary or a note saying it was loaded counts for nothing.")


def mission_line(role: Optional[str], mission: Optional[str]) -> str:
    """The role line, with its mission; a mission given with no role still said."""
    if role:
        return Role(role=role, mission=mission).render()
    return f"Your mission is to {mission}." if mission else ""


@register_block
class Identity(RenderablePiece):
    """Who a persona is: its name, its role, its mission, its voice and any further named fields."""
    name: str
    role: Optional[str] = None
    mission: Optional[str] = None
    voice: Optional[str] = None
    fields: Dict[str, str] = Field(default_factory=dict)

    def render(self) -> str:
        lines = [f"You are {self.name}" + (f", {self.role}" if self.role else "") + ".",
                 f"Your mission is to {self.mission}." if self.mission else ""]
        if self.voice:
            lines.append(f"Voice: {self.voice}.")
        lines += [f"{k}: {v}" for k, v in self.fields.items()]
        return "\n".join(line for line in lines if line)


@register_block
class Modes(RenderablePiece):
    """The instruction that switches a persona's modes, with the other personas the agent carries."""
    others: List[str] = Field(default_factory=list)

    def render(self) -> str:
        if not self.others:
            return MODE_INSTRUCTION
        return MODE_INSTRUCTION + " The other personas you carry: " + ", ".join(self.others) + "."


KIND = re.compile(r"^[A-Za-z][A-Za-z0-9_-]*$")


@register_block
class KindedBlock(RenderablePiece):
    """One block of an open kind: its kind any name (never a closed list), the language its body is written in
    (the persona's own when none is given) and its body. A block's type stands apart from its syntax."""
    kind: str
    body: str
    lang: Optional[str] = None

    def model_post_init(self, __context: Any) -> None:
        if not KIND.match(self.kind):
            raise ValueError(f"a block's kind is a name of letters, digits, '-' and '_': {self.kind!r}")

    def render(self) -> str:
        return self.body


@register_block
class Legend(RenderablePiece):
    """The key of a persona's language: each term with what it means."""
    terms: Dict[str, str] = Field(default_factory=dict)
    title: str = "Legend"

    def render(self) -> str:
        if not self.terms:
            return ""
        return f"## {self.title}\n" + "\n".join(f"- **{t}**: {m}" for t, m in self.terms.items())


SYNTAXES: Dict[str, Type["Persona"]] = {}


@register_block
class Persona(MetaStack, RenderablePiece):
    """The persona's one template. A subclass is a persona syntax: it declares its sections in `SECTIONS`, a typed
    field for each, and may declare `format_<section>`, `MARKERS` and `frame`. Every syntax carries `modes`, the
    instruction that switches modes; `blocks`, an open list of kinded blocks, each between its own kind's markers;
    and `extra`, further blocks a caller adds (the `MetaStack`'s own `pieces` render there too). `separator` joins
    the sections and the pieces of a list section. `LANGUAGE` is the one language the persona is written in."""

    SYNTAX: ClassVar[str] = "persona"
    SECTIONS: ClassVar[Tuple[str, ...]] = ("blocks", "modes", "extra")
    MARKERS: ClassVar[Tuple[str, str]] = ("<!-- {section} -->", "<!-- /{section} -->")
    LANGUAGE: ClassVar[str] = "rune"

    separator: str = "\n\n"
    pieces: Pieces = Field(default_factory=list)
    blocks: List[KindedBlock] = Field(default_factory=list)
    modes: Modes = Field(default_factory=Modes)
    extra: Pieces = Field(default_factory=list)

    def model_post_init(self, __context: Any) -> None:
        if self.blocks and "blocks" not in self.SECTIONS:
            raise ValueError(f"persona syntax {self.SYNTAX!r} has no place for kinded blocks (`blocks` is none of "
                             f"its SECTIONS)")
        taken = sorted({b.kind for b in self.blocks} & set(self.SECTIONS))
        if taken:
            raise ValueError(f"persona syntax {self.SYNTAX!r}: a block's kind may not be one of its sections: {taken}")

    def format_section(self, section: str) -> str:
        """One section's text: the syntax's `format_<section>` if it declares one, else the piece's own render."""
        value = getattr(self, section)
        if section == "extra":
            value = list(self.extra) + list(self.pieces)
        formatter = getattr(self, f"format_{section}", None)
        if formatter is not None:
            return formatter(value)
        if value is None:
            return ""
        if isinstance(value, list):
            return self.separator.join(p.render() for p in value if p.render())
        return value.render()

    def parts(self) -> Dict[str, Any]:
        """Each section this persona holds, in the syntax's order, as its text; the kinded blocks as [kind, body]
        pairs; an empty section is left out."""
        out: Dict[str, Any] = {}
        for section in self.SECTIONS:
            if section == "blocks":
                if self.blocks:
                    out[section] = [[b.kind, b.render()] for b in self.blocks]
                continue
            text = self.format_section(section)
            if text:
                out[section] = text
        return out

    def spec(self) -> Dict[str, Any]:
        """The content this persona is made from, as declarative data: the syntax made from it renders the same."""
        return {name: to_spec(getattr(self, name)) for name in type(self).model_fields}

    def marked(self, section: str, text: str) -> str:
        """A section's text between the syntax's marker tokens for it."""
        opening, closing = (m.format(section=section) for m in self.MARKERS)
        return f"{opening}\n{text}\n{closing}"

    def frame(self, body: str) -> str:
        """The whole persona around its marked sections; a syntax overrides it to wrap or head the whole."""
        return body

    def render(self) -> str:
        """The sections marked, joined and framed; refused when the text would not read back to the same sections,
        a section's or the frame's text holding a marker of this syntax."""
        parts = self.parts()
        for block in self.blocks:
            if self._marker_in(block.body):
                raise ValueError(f"persona syntax {self.SYNTAX!r}: block {block.kind!r} holds a marker of one of "
                                 f"this persona's sections or blocks, which its reader would take for that marker")
        marked = []
        for s, t in parts.items():
            if s == "blocks":
                marked.append(self.separator.join(self.marked(kind, body) for kind, body in t))
            else:
                marked.append(self.marked(s, t))
        text = self.frame(self.separator.join(marked))
        back = type(self).read(text)
        if back != parts:
            wrong = sorted(s for s in set(parts) | set(back) if parts.get(s) != back.get(s))
            raise ValueError(f"persona syntax {self.SYNTAX!r}: the text does not read back for {wrong}; "
                             f"a section's or the frame's text holds one of the syntax's markers")
        return text

    def _marker_in(self, text: str) -> bool:
        """Whether a text holds an opening or a closing marker this persona's text is read by: one of its syntax's
        sections or one of its blocks' kinds. A token of the same shape naming anything else reads back as text."""
        names = sorted(set(self.SECTIONS) | {b.kind for b in self.blocks})
        for marker in self.MARKERS:
            for name in names:
                if marker.format(section=name) in text:
                    return True
        return False

    def check(self) -> Dict[str, List[str]]:
        """The persona against its language. Every kinded block is graded in its language (the persona's own when
        it names none) and, written in it, gated: `melts` lists a body that drifts out of its language, `prose` a
        body not written in it, tolerated and named; a block naming a language registered nowhere is refused. Every
        attention chain and chain of reasoning in a section is gated as a rune chain, its drift listed in `melts`."""
        melts: List[str] = []
        prose: List[str] = []
        for block in self.blocks:
            lang = block.lang or self.LANGUAGE
            if lang not in LANGUAGES:
                raise ValueError(f"block {block.kind!r} names the language {lang!r}, registered nowhere")
            if grade(block.body, lang) == "chain":
                melts += [f"block {block.kind!r} ({lang}): {v}" for v in gate_body(block.body, lang)]
            else:
                prose.append(f"block {block.kind!r} is not written in {lang}")
        for section in self.SECTIONS:
            value = getattr(self, section, None)
            for piece in (value if isinstance(value, list) else [value]):
                if isinstance(piece, (AttentionChain, ChainOfReasoning)):
                    notation = chain_notation(piece.foci, piece.held)
                    melts += [f"{section}: {v}" for v in gate_body(notation, "rune")]
        return {"melts": melts, "prose": prose}

    @classmethod
    def _read_blocks(cls, text: str, at: int) -> Tuple[List[List[str]], int]:
        """The kinded blocks read from `at`: consecutive marked blocks, only whitespace between them, whose kind is
        no section of the syntax."""
        opening, closing = cls.MARKERS
        kind = r"(?P<kind>[A-Za-z][A-Za-z0-9_-]*)"
        first = re.compile(re.escape(opening).replace(re.escape("{section}"), kind) + r"\n(?P<body>.*?)\n"
                           + re.escape(closing).replace(re.escape("{section}"), r"(?P=kind)"), re.S)
        nxt = re.compile(r"\s*" + first.pattern, re.S)
        out: List[List[str]] = []
        found = first.search(text, at)
        while found and found.group("kind") not in cls.SECTIONS:
            out.append([found.group("kind"), found.group("body")])
            at = found.end()
            found = nxt.match(text, at)
        return out, at

    @classmethod
    def read(cls, text: str) -> Dict[str, Any]:
        """The sections read back from text this syntax rendered, by their marker tokens, in the syntax's order,
        each section searched for after the one before it ends."""
        out, at = {}, 0
        for section in cls.SECTIONS:
            if section == "blocks":
                found_blocks, at = cls._read_blocks(text, at)
                if found_blocks:
                    out[section] = found_blocks
                continue
            opening, closing = (m.format(section=section) for m in cls.MARKERS)
            found = re.compile(re.escape(opening) + r"\n(.*?)\n" + re.escape(closing), re.S).search(text, at)
            if found:
                out[section] = found.group(1)
                at = found.end()
        return out


def register_syntax(cls: Type[Persona]) -> Type[Persona]:
    """Register a persona syntax by its `SYNTAX` name (and as a block, so `block_from_dict` builds it). Refused: a
    class that is no persona; one that declares no `SYNTAX` of its own, or a name another syntax holds; markers that
    do not name their section, or more or fewer than two; sections without `modes`; a language registered nowhere; a
    section that is no field, or a field that is no section (`blocks` excepted: a syntax that leaves it out of its
    sections has no place for kinded blocks)."""
    if not (isinstance(cls, type) and issubclass(cls, Persona)):
        raise TypeError(f"{cls!r} is not a Persona syntax")
    name = cls.__dict__.get("SYNTAX")
    if not name:
        raise ValueError(f"{cls.__name__} declares no SYNTAX name of its own")
    if SYNTAXES.get(name, cls) is not cls:
        raise ValueError(f"persona syntax {name!r} is already {SYNTAXES[name].__name__}")
    if len(cls.MARKERS) != 2:
        raise ValueError(f"{cls.__name__}: MARKERS is an opening and a closing marker, exactly two")
    if not all("{section}" in m for m in cls.MARKERS):
        raise ValueError(f"{cls.__name__}: each of MARKERS must name its section with {{section}}")
    if "modes" not in cls.SECTIONS:
        raise ValueError(f"{cls.__name__}: every persona carries `modes`; SECTIONS lacks it")
    if cls.LANGUAGE not in LANGUAGES:
        raise ValueError(f"{cls.__name__}: its language {cls.LANGUAGE!r} is registered nowhere")
    fields = set(cls.model_fields) - set(MetaStack.model_fields)
    if set(cls.SECTIONS) - fields:
        raise ValueError(f"{cls.__name__}: sections that are no field: {sorted(set(cls.SECTIONS) - fields)}")
    if fields - set(cls.SECTIONS) - {"blocks"}:
        raise ValueError(f"{cls.__name__}: fields that are no section: "
                         f"{sorted(fields - set(cls.SECTIONS) - {'blocks'})}")
    register_block(cls)
    SYNTAXES[name] = cls
    return cls


def persona_syntax(name: str) -> Type[Persona]:
    """The registered syntax of that name."""
    if name not in SYNTAXES:
        raise ValueError(f"unknown persona syntax {name!r}; known: {sorted(SYNTAXES)}")
    return SYNTAXES[name]


def list_syntaxes() -> List[str]:
    return sorted(SYNTAXES)


def render_persona(syntax: str, spec: Dict[str, Any]) -> str:
    """A persona made from its spec in the named syntax, rendered."""
    return persona_syntax(syntax)(**spec).render()


def read_persona(syntax: str, text: str) -> Dict[str, str]:
    """The sections of a persona read back from its text through the named syntax."""
    return persona_syntax(syntax).read(text)


# ── the syntaxes APE ships: examples, none the canonical one ─────────────────────────────────────────
class SpecSections(Persona):
    """The sections both of APE's makers fill: who it is, its chains, its rules, its output format."""
    SECTIONS: ClassVar[Tuple[str, ...]] = ("identity", "blocks", "modes", "chains", "rules", "output", "extra")

    identity: Identity
    chains: Pieces = Field(default_factory=list)
    rules: Optional[Piece] = None
    output: Optional[Piece] = None


@register_syntax
class MakePersonaSyntax(SpecSections):
    """`make_persona`'s shape: a role line, a `## Persona` section, the chains, a rules list, an output format."""
    SYNTAX: ClassVar[str] = "make_persona"

    def format_identity(self, who: Identity) -> str:
        pieces = [mission_line(who.role, who.mission)]
        body = f"You are {who.name}." + (f" Voice: {who.voice}." if who.voice else "")
        pieces.append(Section(heading="Persona", body=body).render())
        return self.separator.join(p for p in pieces if p)


@register_syntax
class GeneratorMarkdownSyntax(SpecSections):
    """`persona_generator`'s markdown shape: a `# name` heading, a role line, the further fields, then the chains."""
    SYNTAX: ClassVar[str] = "persona_generator_markdown"

    def format_identity(self, who: Identity) -> str:
        lines = [mission_line(who.role, who.fields.get("mission") or who.mission)]
        extra = [f"- **{k}**: {v}" for k, v in who.fields.items() if k != "mission"]
        if extra:
            lines.append("\n".join(extra))
        return self.separator.join(line for line in lines if line)

    def frame(self, body: str) -> str:
        return f"# {self.identity.name}\n\n{body}"


@register_syntax
class GeneratorXmlSyntax(SpecSections):
    """`persona_generator`'s XML shape: a `<role name=…>` element, every section a named element inside it."""
    SYNTAX: ClassVar[str] = "persona_generator"
    MARKERS: ClassVar[Tuple[str, str]] = ("<{section}>", "</{section}>")

    def format_identity(self, who: Identity) -> str:
        lines = []
        if who.role:
            lines.append(f"  <description>{who.role}</description>")
        fields = dict(who.fields)
        if who.mission and "mission" not in fields:
            fields = {"mission": who.mission, **fields}
        lines += [f"  <{k}>{v}</{k}>" for k, v in fields.items()]
        return "\n".join(lines)

    def frame(self, body: str) -> str:
        return f'<role name="{self.identity.name}">\n{body}\n</role>'


@register_syntax
class FiveLevelSyntax(Persona):
    """The progenitor's five-level species: world, egregore, deity, progenitor, agent, each a headed section."""
    SYNTAX: ClassVar[str] = "five_level"
    SECTIONS: ClassVar[Tuple[str, ...]] = ("world", "egregore", "deity", "progenitor", "agent", "blocks", "modes",
                                           "extra")

    world: Optional[Piece] = None
    egregore: Optional[Piece] = None
    deity: Optional[Piece] = None
    progenitor: Optional[Piece] = None
    agent: Optional[Piece] = None

    def format_section(self, section: str) -> str:
        text = super().format_section(section)
        if text and section in ("world", "egregore", "deity", "progenitor", "agent"):
            return f"## {section.upper()}\n{text}"
        return text


__all__ = ["Persona", "Identity", "Modes", "SpecSections", "MakePersonaSyntax", "GeneratorMarkdownSyntax",
           "GeneratorXmlSyntax", "FiveLevelSyntax", "SYNTAXES", "register_syntax", "persona_syntax",
           "list_syntaxes", "render_persona", "read_persona", "as_piece", "to_spec", "mission_line", "KindedBlock",
           "Legend", "MODE_INSTRUCTION"]
