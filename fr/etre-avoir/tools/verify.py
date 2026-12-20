#!/usr/bin/env python3
"""Double-check every être/avoir card. Writes VERIFICATION.md; exits non-zero on errors.

    python fr/etre-avoir/tools/verify.py            # all checks
    python fr/etre-avoir/tools/verify.py --strict   # warnings also fail
    python fr/etre-avoir/tools/verify.py --no-spell

Checks
  1. lint       structure, valid verb/tense/person, unique ids and cells,
                subject pronoun of the French form and of the sentence match the
                person, the English says (tu)/(vous) and "(that)" where needed so
                English → French has exactly one answer, French typography.
  2. forms      every French form must equal, character for character, what
                verbecc (Verbiste data) produces for that verb/tense/person —
                pronoun, elision (j'ai, qu'ils) and que included.
  3. sentences  the blank in each sentence is the same form as the card.
  4. coverage   every tense sub-deck has every person of both verbs.
  5. spelling   French and English words against dictionaries + an allowlist.
  6. manual     sentences and auxiliary explanations listed for a human reviewer.
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import forms  # noqa: E402
from forms import conj  # noqa: E402
from eadeck import BLANK_RE, CARD_TYPES, ROOT, USES, VERBS, Deck, Note, load_decks  # noqa: E402

TOOLS = Path(__file__).resolve().parent
PRONOUN = {"1s": ("je", "j'"), "2s": ("tu",), "3s": ("il",), "1p": ("nous",), "2p": ("vous",), "3p": ("ils",)}
SUBJECTS = {"je": "1s", "j'": "1s", "tu": "2s", "il": "3s", "elle": "3s", "on": "3s",
            "nous": "1p", "vous": "2p", "ils": "3p", "elles": "3p"}
EN_START = {"1s": r"i\b", "2s": r"you\b", "3s": r"he\b", "1p": r"we\b", "2p": r"you\b", "3p": r"they\b"}
SUBJUNCTIVE = {"subjonctif", "subjonctif-passe"}
ELISIONS = {"l", "d", "j", "m", "t", "s", "n", "c", "qu", "jusqu", "lorsqu", "puisqu", "quoiqu", "presqu"}


class Report:
    def __init__(self):
        self.errors, self.warnings, self.manual = [], [], []

    def e(self, u, kind, msg): self.errors.append((u, kind, msg))
    def w(self, u, kind, msg): self.warnings.append((u, kind, msg))
    def m(self, u, kind, msg): self.manual.append((u, kind, msg))


def french_person(fr: str) -> str | None:
    s = re.sub(r"^(que |qu')", "", fr.lower())
    for person, pronouns in PRONOUN.items():
        for p in pronouns:
            if s.startswith(p + " ") or (p.endswith("'") and s.startswith(p)):
                return person
    return None


def sentence_person(n: Note) -> str | None:
    if n.answer.lower().startswith("j'"):
        return "1s"
    before = n.sentence.split("{{", 1)[0].rstrip()
    if before.lower().endswith("j'"):
        return "1s"
    words = before.split()
    if not words:
        return None
    last = words[-1].lower().strip(",;:«»\"(")
    if "'" in last:
        last = last.split("'")[-1]
    return SUBJECTS.get(last)


def check_english(n: Note, rep: Report) -> None:
    en = n.en.strip()
    low = en.lower()
    if n.tense == "imperatif":
        if "!" not in en:
            rep.e(n.uid, "english", f"imperative English should end with '!': {en!r}")
        if n.person == "1p" and not low.startswith("let's"):
            rep.e(n.uid, "english", f"1st person plural imperative should start 'Let's': {en!r}")
    elif n.tense not in forms.NONFINITE:
        if n.tense in SUBJUNCTIVE:
            if not low.startswith("(that) "):
                rep.e(n.uid, "english", f"subjunctive English should start '(that) ': {en!r}")
            low = low[len("(that) "):]
        if n.person in EN_START and not re.match(EN_START[n.person], low):
            rep.e(n.uid, "english", f"English pronoun doesn't match {n.person}: {en!r}")
        if n.tense == "passe-simple" and "(literary)" not in low:
            rep.w(n.uid, "english", f"passé simple English should say (literary): {en!r}")
    if n.person == "2s" and "(tu)" not in en:
        rep.e(n.uid, "english", f"2nd person singular must say (tu) so English → French is unambiguous: {en!r}")
    if n.person == "2p" and "(vous)" not in en:
        rep.e(n.uid, "english", f"2nd person plural must say (vous): {en!r}")


def lint(decks: list[Deck], rep: Report) -> None:
    seen_cells, seen_numbers = {}, set()
    for d in decks:
        if d.number in seen_numbers:
            rep.e(d.path.name, "lint", "duplicate deck number")
        seen_numbers.add(d.number)
        if not set(d.cards) <= set(CARD_TYPES):
            rep.e(d.path.name, "lint", f"unknown card types {set(d.cards) - set(CARD_TYPES)}")
        for i, k in Counter(n.id for n in d.notes).items():
            if k > 1:
                rep.e(f"EA{d.number:02d}-{i:02d}", "lint", f"id used {k} times")
        for n in d.notes:
            u = n.uid
            if n.verb not in VERBS:
                rep.e(u, "lint", f"verb must be être or avoir, got {n.verb!r}")
                continue
            if n.tense not in conj.TENSES:
                rep.e(u, "lint", f"unknown tense {n.tense!r}")
                continue
            if n.person not in forms.persons_for(n.tense):
                rep.e(u, "lint", f"person {n.person!r} not valid for {n.tense}")
                continue
            if n.use not in USES:
                rep.e(u, "lint", f"use must be one of {sorted(USES)}")
            if not n.en:
                rep.e(u, "lint", "missing English")
            cell = (n.verb, n.tense, n.person)
            if cell in seen_cells:
                rep.e(u, "lint", f"same verb/tense/person as {seen_cells[cell]}")
            seen_cells[cell] = u
            if n.person and n.tense != "imperatif" and french_person(n.fr) != n.person:
                rep.e(u, "lint", f"subject pronoun of {n.fr!r} doesn't match person {n.person}")
            check_english(n, rep)
            needs_sentence = "sentence" in d.cards
            if needs_sentence or n.sentence:
                blanks = BLANK_RE.findall(n.sentence)
                if len(blanks) != 1:
                    rep.e(u, "lint", f"sentence needs exactly one {{{{…}}}} blank, found {len(blanks)}")
                    continue
                if not n.sentence_en:
                    rep.e(u, "lint", "sentence has no English translation")
                elif not re.search(r"[.!?…»\"”)]$", n.sentence_en.strip()):
                    rep.w(u, "lint", "sentence translation lacks final punctuation")
                if n.person and n.tense != "imperatif":
                    sp = sentence_person(n)
                    if sp and sp != n.person:
                        rep.e(u, "lint", f"pronoun before the blank suggests {sp}, note says {n.person}")
                plain = BLANK_RE.sub(lambda m: m.group(1), n.sentence)
                if re.search(r"[^\s«(\-]([?!;])", plain) or re.search(r"[^\s\d]:", plain):
                    rep.w(u, "typography", "French needs a space before ? ! ; : — " + plain)
                if re.search(r"«\S|\S»", plain):
                    rep.w(u, "typography", "French needs spaces inside « »")
                rep.m(u, "sentence", f"natural French, right translation, right use ({USES[n.use]})? "
                                     f"«{n.sentence_plain}» — {n.sentence_en}")


def check_forms(decks: list[Deck], rep: Report) -> None:
    for d in decks:
        for n in d.notes:
            if n.verb not in VERBS or n.tense not in conj.TENSES or n.person not in forms.persons_for(n.tense):
                continue
            try:
                expected = forms.full_forms(n.verb, n.tense, n.person)
            except Exception as ex:  # noqa: BLE001
                rep.e(n.uid, "forms", f"verbecc could not produce {n.verb}/{n.tense}/{n.person}: {ex}")
                continue
            if n.fr not in expected:
                rep.e(n.uid, "forms", f"{n.verb} · {n.tense} · {n.person}: {n.fr!r} ≠ verbecc {expected}")
            if n.sentence and len(BLANK_RE.findall(n.sentence)) == 1:
                want = conj.core(conj.strip_subject(n.fr.lower()))
                got = conj.core(n.answer)
                if got != want:
                    rep.e(n.uid, "sentences", f"blank {n.answer!r} is not the card's form {n.fr!r}")


def coverage(decks: list[Deck], rep: Report) -> None:
    for d in decks:
        present = {(n.verb, n.tense, n.person) for n in d.notes}
        for tense in sorted({n.tense for n in d.notes} | ({d.tense} if d.tense else set())):
            if tense not in conj.TENSES:
                continue
            for verb in VERBS:
                for person in forms.persons_for(tense):
                    if (verb, tense, person) not in present:
                        rep.e(d.path.name, "coverage", f"missing {verb} · {tense} · {person or '—'}")


def _fr_words(s: str) -> list[str]:
    s = s.replace("’", "'")
    s = re.sub(r"(?i)aujourd'hui", "aujourd_hui", s)
    out = []
    for tok in re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿŒœÆæ_']+", s):
        parts = tok.split("'")
        for i, p in enumerate(parts):
            if p and not (i < len(parts) - 1 and p.lower() in ELISIONS):
                out.append(p)
    return out


def spelling(decks: list[Deck], rep: Report) -> None:
    from spellchecker import SpellChecker
    fr, en = SpellChecker(language="fr", distance=1), SpellChecker(language="en", distance=1)
    allow = {"fr": set(), "en": set()}
    f = TOOLS / "spelling_allowlist.txt"
    if f.exists():
        section = "fr"
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("[") and line.endswith("]"):
                section = line[1:-1]
            elif line and not line.startswith("#"):
                allow[section].add(line.lower())
    verb_words = conj.all_forms("être") | conj.all_forms("avoir")

    def fr_ok(w: str) -> bool:
        lw = w.lower()
        return (lw in allow["fr"] or lw in verb_words or lw == "aujourd_hui"
                or bool(fr.known([lw])) or bool(fr.known([lw.replace("œ", "oe")])))

    hyphenated = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿŒœ]+(?:-[A-Za-zÀ-ÖØ-öø-ÿŒœ]+)+")
    for d in decks:
        for n in d.notes:
            text = hyphenated.sub(lambda m: " " if fr_ok(m.group(0)) else m.group(0),
                                  f"{n.fr} {n.sentence_plain}")
            for w in dict.fromkeys(_fr_words(text)):
                if not fr_ok(w):
                    rep.w(n.uid, "spelling-fr", f"unknown word {w!r} in «{n.sentence_plain or n.fr}»")
            for w in re.findall(r"[A-Za-zÀ-ÿ]+(?:'[a-z]+)?", f"{n.en} {n.sentence_en}"):
                if "'" in w and not w.endswith("'s"):
                    continue
                base = re.sub(r"'s$", "", w)
                lw = base.lower()
                if lw in allow["en"] or en.known([lw]) or (base[0].isupper() and lw not in en):
                    continue
                rep.w(n.uid, "spelling-en", f"unknown English word {w!r}: {n.en} / {n.sentence_en}")


def load_reviewed() -> set[str]:
    import yaml
    f = ROOT / "reviewed.yaml"
    if not f.exists():
        return set()
    data = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
    return {str(e["id"]) for e in (data.get("reviewed") or [])}


def write_report(decks: list[Deck], rep: Report, path: Path, ran: list[str]) -> None:
    def deck_key(u: str) -> str:  # "EA07-03" or "07-passe-compose.yaml" -> "07"
        return u[2:4] if u.startswith("EA") else u[:2]

    per_e, per_w = Counter(), Counter()
    for u, *_ in rep.errors:
        per_e[deck_key(u)] += 1
    for u, *_ in rep.warnings:
        per_w[deck_key(u)] += 1
    lines = ["# Verification report — être & avoir", "",
             "Generated by `tools/verify.py` — do not edit by hand. See the README section "
             "*How accuracy is checked*.", "", f"Checks run: {', '.join(ran)}", "",
             "| Deck | Notes | Cards | Errors | Warnings |", "|---|---:|---:|---:|---:|"]
    tn = tc = 0
    for d in decks:
        k = f"{d.number:02d}"
        nc = sum((("fr-en" in d.cards) + ("en-fr" in d.cards) + ("sentence" in d.cards and bool(n.sentence)))
                 for n in d.notes)
        tn += len(d.notes)
        tc += nc
        lines.append(f"| {d.full_title} | {len(d.notes)} | {nc} | {per_e[k]} | {per_w[k]} |")
    lines += [f"| **Total** | **{tn}** | **{tc}** | **{len(rep.errors)}** | **{len(rep.warnings)}** |", ""]
    done = load_reviewed()

    def section(title, items, intro=""):
        lines.append(f"## {title} ({len(items)})")
        lines.append("")
        if intro:
            lines.extend([intro, ""])
        if not items:
            lines.extend(["None.", ""])
            return
        grouped = defaultdict(list)
        for u, kind, msg in items:
            grouped[kind].append((u, msg))
        for kind, rows in grouped.items():
            lines.append(f"### {kind} ({len(rows)})")
            lines.append("")
            for u, msg in sorted(rows):
                box = "" if title != "For human review" else ("[x] " if u in done else "[ ] ")
                lines.append(f"- {box}`{u}` {msg}")
            lines.append("")

    section("Errors", rep.errors)
    section("Warnings", rep.warnings)
    pending = len({u for u, *_ in rep.manual} - done)
    section("For human review", rep.manual,
            f"Machine-checked, but naturalness and translations need a fluent reader. **{pending} pending.** "
            "Add checked ids to `reviewed.yaml` and re-run `verify.py` to tick them off.")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-spell", action="store_true")
    ap.add_argument("--strict", action="store_true", help="fail on warnings too")
    ap.add_argument("--report", default=str(ROOT / "VERIFICATION.md"))
    args = ap.parse_args()
    decks = load_decks()
    rep = Report()
    ran = ["lint", "forms", "sentences", "coverage"]
    lint(decks, rep)
    check_forms(decks, rep)
    coverage(decks, rep)
    if not args.no_spell:
        spelling(decks, rep)
        ran.append("spelling")
    write_report(decks, rep, Path(args.report), ran)
    n = sum(len(d.notes) for d in decks)
    print(f"{n} notes in {len(decks)} decks: {len(rep.errors)} errors, {len(rep.warnings)} warnings, "
          f"{len(rep.manual)} items for human review → {Path(args.report).name}")
    for u, kind, msg in rep.errors:
        print(f"  ERROR   {u} [{kind}] {msg}")
    for u, kind, msg in rep.warnings:
        print(f"  warning {u} [{kind}] {msg}")
    return 1 if rep.errors or (args.strict and rep.warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
