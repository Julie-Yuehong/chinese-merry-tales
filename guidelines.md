---
title: Editorial guidelines
layout: default
nav_order: 5
---

# Editorial guidelines

*Draft. The definitions below are the working version of 29 December 2026.*

## 1. What is compared with what

| Version | Text | Role in this edition |
|---|---|---|
| Literary Chinese |《笑林廣記》and Shi Chengjin's《笑得好》| Earlier parallel, not a proven source |
| Mandarin | Guido Vitale, 1908 (second edition) | Comparison text |
| English | Y. T. Woo, 1909 | The object of the edition |

I refer to the earlier literary Chinese texts as parallels because there is no evidence that Vitale used these particular versions as his sources. I use Mandarin to refer to the colloquial Chinese found in Vitale’s collection, rather than modern Standard Chinese.

## 2. Level 1: what happened to the humour (one judgement per tale and stage)

| Value | Definition |
|---|---|
| Preserved | The central humorous effect remains substantially intact. |
| Weakened | The central humorous effect remains accessible but is diminished by textual changes. |
| Lost | The textual conditions necessary for the central humorous effect are no longer available. |
| Not applicable | Used when the earlier stage has already lost the effect. |

Two judgements are made for each tale:

1. the Mandarin version compared with the literary Chinese parallel;
2. the English version compared with the Mandarin version.

The rules of judgement:

1. Textual evidence: I consider the wording, the set-up, the narrative structure, and the Chinese characters and glosses printed in the original books. Notes added by me are excluded from the judgement.
2. Chinese characters and glosses: If the original characters or glosses allow readers to work out the joke themselves, I classify it as Preserved. If they explain the meaning but weaken the humorous effect, I use Weakened. If the central joke no longer works, I use Lost.
3. Multiple instances of wordplay: When a tale contains several instances of wordplay, I discuss them separately in the editorial notes. The overall judgement depends on how much each contributes to the central joke.
4. Uncertainty: Where a judgement is uncertain, I explain the reasons and possible alternative interpretations in an editorial note.

## 3. Level 2: Textual changes and retention (passage level)

### Selecting and linking passages

I use `<seg>` to mark words, phrases or sentences that contribute to the central joke, including its set-up and punchline. I give each segment a unique `xml:id` and use `corresp` to link it to the corresponding passage in the earlier version, where one exists.

A segment may correspond to more than one passage. Not every segment needs a Level 2 code.

| Code | Type | Definition |
|---|---|---|
| SUB | Lexical substitution | A word or phrase is replaced by another with a different meaning or association. |
| OMI | Omission | A word, phrase or passage present in one version is missing from the other. |
| EXP | Explicitation | Something that readers originally had to work out for themselves is made explicit in the text. |
| NAR | Narrative alteration | The characters, timing or sequence of events in the story changes. |
| FOR | Formal alteration | The form of the text changes, such as its rhyme, repetition or sentence structure. |
| ADD | Addition | A new heading, gloss or note is added. |
| RET | Retention | A word, phrase or Chinese character that plays a key role in the joke appears in both texts being compared. |

The same codes are used for both stages. I mark changes in the later version. Where more than one change occurs in the same passage, I use more than one code. I only mark differences that bear on the central joke. I mark RET only when the wording itself helps preserve the humour; I do not mark every word or character shared by the two texts.

**Rules for borderline cases**

- EXP or ADD depends on where the explanation appears. I use EXP when it is part of the narration or dialogue, and ADD when it appears in a heading, a note or parentheses.
- If the translator appears to have misunderstood a word or phrase in the Mandarin text, I mark the change as SUB and explain my interpretation in an editorial note.

## 4. Transcription

I keep the printing errors. If an error affects the understanding of a joke, I explain it in an editorial note. Handwritten notes and pencil marks made by earlier readers are excluded.

I keep the original wording, character forms and line breaks. Vitale’s Mandarin text (1908) and the two Qing editions (1739 and 1761) are printed vertically, from right to left. In my transcription, each vertical line is represented by a separate horizontal line. I use 、 to show where I can read a punctuation mark beside a character in the Qing editions. It records the position of the mark, not its shape or modern meaning. I leave doubtful marks out and add no punctuation of my own. Where a character is difficult to read, I mark it with `<unclear>` in the TEI.


## 5. Three kinds of explanation

I distinguish between the notes printed in the original books and those I add to this edition.

Vitale’s small-type notes and Woo’s parenthetical explanations and footnotes are encoded as `<note type="original">`. I keep them in their original positions as far as possible. Original notes may also carry a Level 2 code if they contribute to the humour. For example, a parenthetical explanation added in the English version is encoded as `<note type="original" ana="#ADD">`.

My own notes are encoded as `<note type="editorial">`. The original notes remain visible at all times.

Only the original notes are taken into account when assessing whether the humour is preserved.

## 6. Observation and interpretation

In my editorial notes, I first describe the differences between the texts and then explain how I think they affect the humour.

These notes provide the evidence for my Level 1 judgements.

I avoid making assumptions about why a particular change was made unless there is evidence to support it.
