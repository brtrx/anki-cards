"""Load the être/avoir deck sources (src/*.yaml).

One note = one form of être or avoir in one tense and person. Each note can
produce three cards: French → English, English → French and a sentence with
the form blanked out.

Source format (one YAML file per tense sub-deck)::

    deck:
      number: 7
      slug: passe-compose
      title: "Passé composé"
      tense: passe-compose          # default tense for the notes below
      cards: [fr-en, en-fr, sentence]
      description: |
        Shown on the deck overview screen in Anki.
    notes:
      - id: 3                       # stable; never renumber (it seeds the note GUID)
        verb: être                  # être | avoir
        person: 3s                  # 1s 2s 3s 1p 2p 3p (omit for participles/infinitives)
        fr: "il a été"              # the form, with its subject pronoun (and que for the subjunctive)
        en: "he has been / he was"  # 2s and 2p must say (tu) / (vous) so English → French is unambiguous
        sentence: "Le vol {{a été}} annulé à cause du brouillard."   # {{…}} = the blank
        sentence_en: "The flight was cancelled because of the fog."
        use: passive                # main | aux | passive: how the form works in the sentence
        note: "…"                   # optional, *italic* and **bold** allowed
        tense: …                    # optional: overrides the deck's tense for this note
"""
from __future__ import annotations

import html
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
BLANK_RE = re.compile(r"\{\{(.+?)\}\}")
CARD_TYPES = ("fr-en", "en-fr", "sentence")
USES = {"main": "main verb", "aux": "auxiliary", "passive": "auxiliary of the passive"}
VERBS = ("être", "avoir")


@dataclass
class Note:
    deck: "Deck"
    id: int
    verb: str
    tense: str
    person: str | None
    fr: str
    en: str
    sentence: str = ""
    sentence_en: str = ""
    use: str = "main"
    note: str = ""
    raw: dict = field(default_factory=dict)

    @property
    def uid(self) -> str:
        return f"EA{self.deck.number:02d}-{self.id:02d}"

    @property
    def answer(self) -> str:
        m = BLANK_RE.search(self.sentence)
        return m.group(1) if m else ""

    @property
    def sentence_plain(self) -> str:
        return typo(BLANK_RE.sub(lambda m: m.group(1), self.sentence))

    @property
    def cards(self) -> tuple[str, ...]:
        return self.deck.cards


@dataclass
class Deck:
    number: int
    slug: str
    title: str
    tense: str
    cards: tuple[str, ...]
    description: str
    path: Path
    notes: list[Note] = field(default_factory=list)

    @property
    def full_title(self) -> str:
        return f"{self.number:02d} · {self.title}"


def typo(s: str) -> str:
    """French typography: non-breaking spaces before ; : ! ? and inside « »."""
    s = re.sub(r" ([;!?])", "\u202f\\1", s)
    s = re.sub(r" :", "\u00a0:", s)
    return s.replace("« ", "«\u00a0").replace(" »", "\u00a0»")


def md(s: str) -> str:
    """Tiny markdown: **bold**, *italic*; everything else HTML-escaped."""
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)


def load_decks(src: Path = SRC) -> list[Deck]:
    decks = []
    for path in sorted(src.glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        d = data["deck"]
        deck = Deck(number=int(d["number"]), slug=d["slug"], title=d["title"], tense=d.get("tense", ""),
                    cards=tuple(d.get("cards", CARD_TYPES)), description=d.get("description", "").strip(),
                    path=path)
        for n in data.get("notes", []) or []:
            deck.notes.append(Note(
                deck=deck, id=int(n["id"]), verb=n["verb"], tense=n.get("tense", deck.tense),
                person=n.get("person"), fr=n["fr"], en=n.get("en", ""), sentence=n.get("sentence", ""),
                sentence_en=n.get("sentence_en", ""), use=n.get("use", "main"), note=n.get("note", ""), raw=n,
            ))
        decks.append(deck)
    return decks
