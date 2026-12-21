# Être & avoir — every tense

**146 forms → 414 cards · 12 tense sub-decks · French → English, English → French and sentence completion**

Every compound tense in French is *être* or *avoir* plus a participle:
*j'**ai** mangé, je **suis** parti, j'**avais** fini, j'**aurais** dû, je **serais** venu…*
Until these two verbs are automatic in every tense, the passé composé, the
plus-que-parfait and the conditionnel passé stay hard. This deck drills them
until they are.

![Three cards: French → English, English → French and a sentence, front and back](docs/card-preview.png)

## Contents

| # | Sub-deck | Forms | Cards | Notes |
|---|---|---:|---:|---|
| 01 | Présent | 12 | 36 | also the auxiliary of the passé composé |
| 02 | Imparfait | 12 | 36 | auxiliary of the plus-que-parfait |
| 03 | Futur simple | 12 | 36 | auxiliary of the futur antérieur |
| 04 | Conditionnel présent | 12 | 36 | auxiliary of the conditionnel passé (*j'aurais dû*) |
| 05 | Subjonctif présent & impératif | 18 | 54 | *soyons, ayez* — no *i*; *sois, aie* |
| 06 | Participles & past infinitive | 8 | 24 | *été, eu, étant, ayant, ayant été, avoir eu* — the bridge |
| 07 | Passé composé | 12 | 36 | *j'ai été* (never *je suis été*), *j'ai eu* |
| 08 | Plus-que-parfait | 12 | 36 | *j'avais été, j'avais eu* |
| 09 | Futur antérieur | 12 | 36 | *j'aurai été, j'aurai eu* |
| 10 | Conditionnel passé | 12 | 36 | *j'aurais été, j'aurais eu* |
| 11 | Subjonctif passé | 12 | 36 | *que j'aie été, que j'aie eu* |
| 12 | Passé simple | 12 | 12 | recognition only (French → English) |

Each sub-deck has all six persons of **both** verbs, so *serai / serais*,
*aurons / aurions / avions* and *ils sont / ils ont* sit side by side.

## The three card types

Each form is one note that makes three cards:

| Card | Front | You produce |
|---|---|---|
| **French → English** | *nous aurions été* | "we would have been" — and the tense |
| **English → French** | "we would have been" · *être · conditionnel passé* | *nous aurions été* |
| **Sentence** | *Sans GPS, nous ____ perdus.* (*être · conditionnel passé*) | *aurions été* |

English → French cards always name the tense (English "I was" could be four
French tenses), and "you" is always marked **(tu)** or **(vous)**, so every card
has exactly one right answer.

The back of every card shows:
- **the whole tense** for that verb, with your form highlighted;
- for compound tenses, **how it's built**:
  *nous aurions été = **nous aurions** (avoir · conditionnel présent) + **été***;
- a **real sentence** using the form, with translation, and a badge saying whether
  the verb is the **main verb**, an **auxiliary** (*Tu **es** déjà rentré ?*) or the
  **passive** auxiliary (*Le vol **a été** annulé*);
- a short note (traps, pronunciation, useful expressions such as *avoir
  raison*, *il y a eu*, *j'aurais dû*), and ▶ audio.

## How the deck is designed

- **Simple tenses first, then compound ones.** Decks 01–05 are the six simple
  tenses — which are exactly the auxiliary forms. Deck 06 adds *été* and *eu*.
  Decks 07–11 then show every compound tense as "avoir in a simple tense +
  été / eu", so you build them rather than memorise them.
- **Auxiliary use in context.** About a third of the sentences in decks 01–05
  use *être/avoir* as the auxiliary of another verb (*nous avions réservé*,
  *ils seraient venus*, *que tu aies compris*) — the direct link to getting the
  passé composé and conditionnel passé right.
- **Recognition, then production, then context.** French → English is the
  easiest card, English → French makes you build the form, and the sentence
  makes you use it. Anki shows them in that order.
- **Contrasts kept together.** Both verbs in every deck, so the near-identical
  forms (*serai/serais*, *ai/aie*, *a/ait*, *sont/ont*) are learnt against each
  other, with notes pointing out the difference.
- **Passé simple for reading only**, so it doesn't compete with the tenses you
  actually speak.

## Installation and settings

Download **[`dist/French_Etre_Avoir.apkg`](dist/French_Etre_Avoir.apkg)** (all
12 sub-decks) — or a single tense from [`dist/decks/`](dist/decks/) — and open
it with Anki (desktop, AnkiDroid or AnkiMobile). Packages share note IDs, so
you can mix them and re-import updates without duplicates.

Recommended deck options for *French::Être & avoir (every tense)*:

| Setting | Value | Why |
|---|---|---|
| New cards/day | 12–15 | ≈ 4–5 weeks for the whole deck |
| Bury new siblings / Bury review siblings | off (Anki's default) | a form's three cards can come up close together, so each one reinforces the others |
| New card gather order | Deck | sub-decks arrive in order, 01 → 12 |

Study from the parent deck so reviews from all unlocked tenses are mixed.
For the sentence cards, **say the whole sentence aloud** before you flip.

**Want to type your answers?** In *Tools → Manage Note Types → Cards*, add
`{{type:French}}` to the front and back of the *English → French* card, or
`{{type:SentenceAnswer}}` to the *Sentence* card.

## How accuracy is checked

```bash
pip install -r requirements.txt                   # from the repository root
python fr/etre-avoir/tools/test_verify.py         # proves the checker catches mistakes
python fr/etre-avoir/tools/verify.py              # checks every card → VERIFICATION.md
python fr/tools/grammar_check.py --deck fr/etre-avoir --fetch   # optional LanguageTool pass
```

1. **Exact forms.** Every French form must equal, character for character, the
   form computed independently by [verbecc](https://github.com/bretttolbert/verbecc)
   (Verbiste data) for that verb, tense and person — pronoun, elision
   (*j'ai*, *qu'ils aient*) and *que* included.
2. **Sentences match their card.** The blank in each sentence must be the same form.
3. **Coverage.** Every sub-deck must contain every person of both verbs.
4. **One right answer.** The English must say (tu)/(vous) where needed, start
   with "(that)" for subjunctives and "Let's" for *nous* imperatives, and the
   subject pronouns of the French form and the sentence must match the person.
5. **Spelling** of all French and English, against dictionaries plus an allowlist.
6. **Generated, not typed:** the tense tables and the "how it's built" lines on
   the back of each card come straight from verbecc.
7. **Human review:** every sentence is listed in [`VERIFICATION.md`](VERIFICATION.md)
   for a fluent reader to tick off in [`reviewed.yaml`](reviewed.yaml).

The self-test feeds the checker the classic mistakes — *je suis été*,
*que nous soyions*, *que j'ai* for the subjunctive, *je aurai*, *ils sont* for
"they have", *aies* as an imperative, *j'aurai* where the conditional is
needed — and fails if any of them gets through. CI runs all of it on every push.

## Editing

Cards live in [`src/`](src/), one YAML file per tense; the format is documented
at the top of [`tools/eadeck.py`](tools/eadeck.py). After editing:

```bash
python fr/etre-avoir/tools/verify.py   # must report 0 errors
python fr/etre-avoir/tools/build.py    # rebuilds dist/*.apkg
```
