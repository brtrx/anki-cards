# anki-cards

Anki decks, organised by subject. Each deck is kept as plain-text source
(YAML) with its own build and verification tools, so changes are reviewable
in Git and every release is checked before it's built.

| Subject | Deck | Level | Cards | Download |
|---|---|---|---:|---|
| 🇫🇷 French (`fr/`) | [French Verbs in Context](fr/verbs-intermediate/) — tenses, moods & verb forms in real sentences | B1–B2 | 488 | [`.apkg`](fr/verbs-intermediate/dist/French_Verbs_B1-B2.apkg) |
| 🇫🇷 French (`fr/`) | [Être & avoir — every tense](fr/etre-avoir/) — both directions + sentence completion, the auxiliaries behind every compound tense | A2–B1 | 414 | [`.apkg`](fr/etre-avoir/dist/French_Etre_Avoir.apkg) |

## Layout

```
<subject>/                    one folder per subject (ISO 639-1 code for languages: fr, es, de…)
  README.md                   index of that subject's decks
  tools/                      tooling shared by that subject's decks (e.g. fr/tools: conjugation
                              reference, LanguageTool runner)
  <deck-name>/
    README.md                 what's in it, how to study it, pedagogy, how it's checked
    src/*.yaml                the cards — the only files you edit by hand
    note_type/                card templates and CSS
    tools/                    build.py, verify.py, test_verify.py, …
    dist/*.apkg               built packages, ready to import into Anki
    VERIFICATION.md           latest automated check report + human-review checklist
```

## Using a deck

Download the `.apkg` from the deck's `dist/` folder and open it with Anki
(desktop, AnkiDroid or AnkiMobile). Each deck's README has recommended
settings and study advice.

## Building and checking

```bash
pip install -r requirements.txt
python fr/<deck>/tools/test_verify.py   # self-test of that deck's checker
python fr/<deck>/tools/verify.py        # check every card
python fr/<deck>/tools/build.py         # rebuild the .apkg files
python fr/tools/grammar_check.py --fetch   # optional: LanguageTool over every French deck
```

GitHub Actions runs the same checks on every push and pull request
([`.github/workflows/verify.yml`](.github/workflows/verify.yml)).

## Adding a subject or deck

Create `<subject>/<deck-name>/` with its own `README.md`, sources, tools and
`dist/`, add it to the table above and to the subject's README, and add its
checks to the CI workflow. Keep decks small and focused: several sub-decks
of 20–50 cards beat one deck of 500.
