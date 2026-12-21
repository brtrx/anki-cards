"""Reference forms of être and avoir, computed by verbecc (via fr/tools/conj.py).

Used to check every hand-written form, and to generate the parts of each card
that are pure conjugation — the full table for the tense and the
"how the compound tense is built" line — so those are never typed by hand.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import conj  # noqa: E402

PERSONS6 = ("1s", "2s", "3s", "1p", "2p", "3p")
IMPERATIVE = ("2s", "1p", "2p")
NONFINITE = ("participe-present", "participe-passe", "participe-passe-compose", "infinitif-passe")
# compound tense -> the simple tense its auxiliary is in
SIMPLE_OF = {
    "passe-compose": "present", "plus-que-parfait": "imparfait", "futur-anterieur": "futur",
    "conditionnel-passe": "conditionnel", "subjonctif-passe": "subjonctif",
    "participe-passe-compose": "participe-present", "infinitif-passe": "infinitif",
}
NONFINITE_LABELS = {"participe-present": "participe présent", "participe-passe": "participe passé",
                    "participe-passe-compose": "participe passé composé", "infinitif-passe": "infinitif passé"}


def label(tense: str) -> str:
    return conj.TENSES[tense][0]


def persons_for(tense: str) -> tuple:
    if tense == "imperatif":
        return IMPERATIVE
    if tense in NONFINITE:
        return (None,)
    return PERSONS6


def full_forms(verb: str, tense: str, person: str | None) -> list[str]:
    """Every form verbecc accepts, with subject pronoun (and que), e.g. ['que nous ayons'].

    3rd person uses il / ils. Non-finite forms come without a pronoun.
    """
    if tense in NONFINITE or tense == "infinitif":
        cores, _ = conj.expected(verb, tense, None, None)
        return [" ".join(c) for c in cores]
    _, mood, vtense = conj.TENSES[tense]
    p, n = conj.PERSONS[person]
    rows = conj._pick(conj.rows(verb, mood, vtense), p, n, "m")
    return [f for r in rows for f in r["c"]]


def participle(verb: str) -> str:
    return conj.participles(verb)[("m", "s")][0]


def built(verb: str, tense: str, person: str | None) -> str:
    """HTML: how a compound form is built, e.g. 'nous aurions (avoir · conditionnel présent) + été'."""
    simple = SIMPLE_OF.get(tense)
    if not simple:
        return ""
    aux = conj.auxiliary(verb)  # verbecc's own choice: avoir for both être and avoir
    if simple == "infinitif":
        return f"<b>{aux}</b> <span class='muted'>(infinitif)</span> + <b>{participle(verb)}</b>"
    aux_form = full_forms(aux, simple, person)[0]
    return (f"<b>{aux_form}</b> <span class='muted'>({aux} · {label(simple)})</span> "
            f"+ <b>{participle(verb)}</b>")


def paradigm(verb: str, tense: str, person: str | None) -> str:
    """HTML table of the whole tense (or of all non-finite forms), current form highlighted."""
    def cell(text: str, current: bool) -> str:
        return f"<td class='cur'>{text}</td>" if current else f"<td>{text}</td>"

    if tense in NONFINITE:
        rows = [f"<tr><td class='lab'>{NONFINITE_LABELS[t]}</td>"
                + cell(full_forms(verb, t, None)[0], t == tense) + "</tr>" for t in NONFINITE]
        return f"<table class='paradigm'>{''.join(rows)}</table>"
    if tense == "imperatif":
        rows = ["<tr>" + cell(full_forms(verb, tense, p)[0], p == person) + "</tr>" for p in IMPERATIVE]
        return f"<table class='paradigm'>{''.join(rows)}</table>"
    rows = []
    for sing, plur in (("1s", "1p"), ("2s", "2p"), ("3s", "3p")):
        rows.append("<tr>" + cell(full_forms(verb, tense, sing)[0], sing == person)
                    + cell(full_forms(verb, tense, plur)[0], plur == person) + "</tr>")
    return f"<table class='paradigm'>{''.join(rows)}</table>"
