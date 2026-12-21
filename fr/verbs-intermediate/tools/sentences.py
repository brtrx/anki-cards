"""Sentences for fr/tools/grammar_check.py: (card id, full French sentence)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from deckdata import load_decks  # noqa: E402


def sentences() -> list[tuple[str, str]]:
    return [(c.uid, c.plain) for d in load_decks() for c in d.cards]
