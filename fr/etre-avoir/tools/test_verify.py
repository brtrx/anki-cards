#!/usr/bin/env python3
"""Self-test: prove the être/avoir checker catches the classic mistakes.

    python fr/etre-avoir/tools/test_verify.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eadeck import Deck, Note  # noqa: E402
from verify import Report, check_forms, coverage, lint  # noqa: E402

S = "Une phrase."
# (should_fail, kind, verb, tense, person, fr, en, sentence)
FIXTURES = [
    # --- must be accepted ---
    (False, None, "être", "present", "1s", "je suis", "I am", "Je {{suis}} fatigué."),
    (False, None, "avoir", "present", "1s", "j'ai", "I have", "{{J'ai}} faim."),
    (False, None, "être", "passe-compose", "3s", "il a été", "he has been / he was", "Le vol {{a été}} annulé."),
    (False, None, "avoir", "subjonctif", "1s", "que j'aie", "(that) I have", "Il faut que {{j'aie}} mon passeport."),
    (False, None, "être", "imperatif", "2s", "sois", "Be! (tu)", "{{Sois}} prudent !"),
    (False, None, "avoir", "imperatif", "2p", "ayez", "Have! (vous)", "{{N'ayez pas}} peur !"),
    (False, None, "être", "participe-passe-compose", None, "ayant été", "having been", "{{Ayant été}} malade, elle est restée."),
    (False, None, "être", "conditionnel-passe", "1p", "nous aurions été", "we would have been", "Sans GPS, nous {{aurions été}} perdus."),
    (False, None, "avoir", "plus-que-parfait", "3s", "il avait eu", "he had had", "Il y {{avait eu}} un accident."),
    # --- wrong forms ---
    (True, "forms", "être", "passe-compose", "1s", "je suis été", "I have been / I was", "{{Je suis été}} malade."),
    (True, "forms", "être", "subjonctif", "1p", "que nous soyions", "(that) we are", "Il faut que nous {{soyions}} là."),
    (True, "forms", "avoir", "subjonctif", "1s", "que j'ai", "(that) I have", "Il faut que {{j'ai}} le temps."),
    (True, "forms", "avoir", "futur", "1s", "je aurai", "I will have", "Je {{aurai}} le temps."),
    (True, "forms", "avoir", "present", "3p", "ils sont", "they have", "Ils {{sont}} faim."),
    (True, "forms", "avoir", "imperatif", "2s", "aies", "Have! (tu)", "{{Aies}} confiance !"),
    (True, "forms", "avoir", "conditionnel", "1s", "j'aurai", "I would have", "{{J'aurai}} besoin d'aide."),
    (True, "forms", "être", "plus-que-parfait", "2p", "vous étiez été", "you had been (vous)", "Vous {{étiez été}} prévenus."),
    (True, "forms", "être", "subjonctif", "3s", "qu'il soie", "(that) he is", "Il faut qu'il {{soie}} là."),
    # --- sentence doesn't use the card's form ---
    (True, "sentences", "être", "conditionnel", "1s", "je serais", "I would be", "Je {{serai}} ravi."),
    # --- lint ---
    (True, "english", "être", "present", "2s", "tu es", "you are", "Tu {{es}} là ?"),
    (True, "english", "être", "subjonctif", "1s", "que je sois", "I am", "Il faut que je {{sois}} là."),
    (True, "english", "avoir", "imperatif", "1p", "ayons", "We have!", "{{Ayons}} confiance !"),
    (True, "lint", "être", "present", "1p", "vous êtes", "we are", "Nous {{sommes}} là."),
    (True, "lint", "être", "present", "1s", "je suis", "I am", "Tu {{suis}} là."),
    (True, "lint", "être", "present", "3s", "il est", "he is", "Il {{est}} là et il {{est}} content."),
]


def run_fixture(i, should_fail, kind, verb, tense, person, fr, en, sentence) -> bool:
    deck = Deck(number=99, slug="t", title="t", tense=tense, cards=("fr-en", "en-fr", "sentence"),
                description="", path=Path("99-t.yaml"))
    deck.notes = [Note(deck=deck, id=i, verb=verb, tense=tense, person=person, fr=fr, en=en,
                       sentence=sentence, sentence_en=S)]
    rep = Report()
    lint([deck], rep)
    check_forms([deck], rep)
    kinds = {k for _, k, _ in rep.errors}
    ok = bool(kinds) == should_fail and (kind is None or kind in kinds)
    want = f"reject ({kind})" if should_fail else "accept"
    print(f"{'ok  ' if ok else 'FAIL'} {want:18} {verb:5} {tense:24} {fr!r}"
          + ("" if ok else f"   → {rep.errors}"))
    return ok


def test_coverage() -> bool:
    deck = Deck(number=98, slug="c", title="c", tense="present", cards=("fr-en",), description="",
                path=Path("98-c.yaml"))
    deck.notes = [Note(deck=deck, id=1, verb="être", tense="present", person="1s", fr="je suis", en="I am")]
    rep = Report()
    coverage([deck], rep)
    missing = [m for _, k, m in rep.errors if k == "coverage"]
    ok = len(missing) == 11  # 12 cells (2 verbs × 6 persons) minus the one present
    print(f"{'ok  ' if ok else 'FAIL'} coverage: a deck with 1 of 12 cells reports {len(missing)} missing")
    return ok


def main() -> int:
    results = [run_fixture(i, *f) for i, f in enumerate(FIXTURES, 1)] + [test_coverage()]
    print(f"\n{sum(results)}/{len(results)} checks behaved as expected")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
