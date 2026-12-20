#!/usr/bin/env python3
"""Build the être/avoir Anki packages from src/*.yaml.

    python fr/etre-avoir/tools/build.py

Writes:
    dist/French_Etre_Avoir.apkg     all tense sub-decks in one package
    dist/decks/NN-slug.apkg         one package per tense

Each note yields up to three cards (French → English, English → French,
sentence). The tense table and the "how it's built" line on the back are
generated from verbecc, never typed by hand. Note GUIDs come from
(deck number, note id), so re-importing updates notes instead of duplicating.
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import genanki

sys.path.insert(0, str(Path(__file__).resolve().parent))
import forms  # noqa: E402
from eadeck import BLANK_RE, ROOT, USES, Deck, Note, load_decks, md, typo  # noqa: E402

PARENT = "French::Être & avoir (every tense)"
MODEL_ID = 1735040222
GUID_NS = "fr-etre-avoir"
FIELDS = ["ID", "French", "English", "Verb", "Tense", "Sentence", "SentenceFull", "SentenceEnglish",
          "SentenceAnswer", "SentencePlain", "Cue", "Use", "Built", "Paradigm", "Note",
          "GenFrEn", "GenEnFr", "GenSentence", "DeckTitle"]
TEMPLATES = [("French → English", "fr_en"), ("English → French", "en_fr"), ("Sentence", "sentence")]
DIST = ROOT / "dist"


def model() -> genanki.Model:
    nt = ROOT / "note_type"
    return genanki.Model(
        MODEL_ID,
        "French être/avoir form (fr-etre-avoir)",
        fields=[{"name": f} for f in FIELDS],
        templates=[{"name": name,
                    "qfmt": (nt / f"{stem}_front.html").read_text(encoding="utf-8"),
                    "afmt": (nt / f"{stem}_back.html").read_text(encoding="utf-8")}
                   for name, stem in TEMPLATES],
        css=(nt / "style.css").read_text(encoding="utf-8"),
        sort_field_index=FIELDS.index("French"),
    )


def deck_id(name: str) -> int:
    return (1 << 30) + int(hashlib.sha1(name.encode()).hexdigest()[:7], 16)


def fields_for(n: Note) -> list[str]:
    text = typo(n.sentence)
    has_sentence = bool(n.sentence)
    return [
        n.uid,
        n.fr,
        n.en,
        n.verb,
        forms.label(n.tense),
        BLANK_RE.sub('<span class="blank">&nbsp;</span>', text) if has_sentence else "",
        BLANK_RE.sub(lambda m: f'<span class="ans">{m.group(1)}</span>', text) if has_sentence else "",
        n.sentence_en,
        n.answer,
        n.sentence_plain if has_sentence else "",
        f"{n.verb} · {forms.label(n.tense)}",
        f'<div><span class="use {n.use}">{USES[n.use]}</span></div>' if has_sentence else "",
        forms.built(n.verb, n.tense, n.person),
        forms.paradigm(n.verb, n.tense, n.person),
        md(n.note),
        "y" if "fr-en" in n.cards else "",
        "y" if "en-fr" in n.cards else "",
        "y" if "sentence" in n.cards and has_sentence else "",
        n.deck.full_title,
    ]


def tags_for(n: Note) -> list[str]:
    return [f"fr::etre-avoir::{n.deck.number:02d}-{n.deck.slug}", f"fr::tense::{n.tense}",
            f"fr::verb::{'etre' if n.verb == 'être' else 'avoir'}", f"fr::use::{n.use}"]


def build(decks: list[Deck]) -> int:
    m = model()
    DIST.mkdir(exist_ok=True)
    (DIST / "decks").mkdir(exist_ok=True)
    parent = genanki.Deck(deck_id(PARENT), PARENT, description=(
        "Être and avoir in every tense — the auxiliaries behind every compound tense. "
        "Study the numbered sub-decks in order."))
    all_decks, due, cards = [parent], 0, 0
    for d in decks:
        name = f"{PARENT}::{d.full_title}"
        gd = genanki.Deck(deck_id(name), name, description=md(d.description).replace("\n", "<br>"))
        for n in d.notes:
            due += 1
            note = genanki.Note(model=m, fields=fields_for(n), tags=tags_for(n),
                                guid=genanki.guid_for(GUID_NS, d.number, n.id), due=due)
            cards += len(note.cards)
            gd.add_note(note)
        genanki.Package(gd).write_to_file(DIST / "decks" / f"{d.number:02d}-{d.slug}.apkg")
        all_decks.append(gd)
    genanki.Package(all_decks).write_to_file(DIST / "French_Etre_Avoir.apkg")
    notes = sum(len(d.notes) for d in decks)
    print(f"Built {notes} notes → {cards} cards in {len(decks)} sub-decks → {DIST.relative_to(ROOT.parent.parent)}")
    return cards


if __name__ == "__main__":
    build(load_decks())
