# French (fr)

| Deck | Level | Cards | What it's for |
|---|---|---:|---|
| [Être & avoir — every tense](etre-avoir/) | A2–B1 | 414 in 12 sub-decks | The two auxiliaries in every tense — French → English, English → French and sentence completion. Do this first if compound tenses keep tripping you up |
| [French Verbs in Context](verbs-intermediate/) | B1–B2 | 488 in 14 sub-decks | Irregular forms, auxiliaries & agreement, and choosing the right tense or mood — every card is a real sentence, many of them quotations and proverbs |

Shared tooling lives in [`tools/`](tools/): `conj.py` (the independent
conjugation reference both decks are checked against) and `grammar_check.py`
(LanguageTool over every deck that provides `tools/sentences.py`).

Planned decks should follow the same pattern: real sentences, one thing tested
per card, automated checks plus a human-review list (see the verbs deck's
README for the approach).
