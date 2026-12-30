# AI use log

A running record of how AI tools were used in this project: date, tool, what
it was used for, and how the result was checked. The AI statement in the
reflection is written from this log.

Rule followed throughout: the argument, the transcriptions, the TEI encoding
and the editorial notes are my own work. AI was used for reading and
searching, for scripts and site code, and for drafts that I then checked.

## What I did myself

This log lists AI use only, so it does not show most of the work. What I did
by hand, without AI:

- **Transcription.** 21 texts: the English, Mandarin and literary Chinese
  versions of seven tales. I corrected the English against the page images,
  typed the Mandarin from my scan of Vitale (1908), and typed the literary
  Chinese from page images of Qing woodblock editions, which have no modern
  punctuation.
- **Sources.** I located each literary Chinese parallel in a scanned Qing
  edition (volume, folio, page of the file) and chose which parallel to use
  where two exist.
- **TEI.** The whole file `data/tei/chinese_merry_tales.xml` (about 590
  lines): header, two taxonomies, structure, every `<seg>`, every
  correspondence between the versions, both levels of annotation.
- **Judgements and notes.** The Level 1 judgement for each tale and stage,
  the Level 2 code of each passage, and all editorial notes.
- **Argument and guidelines.** The research question, the argument, the
  choice of tales, the two-level scheme and `guidelines.md`.
- **Checking.** Everything in the last column of the table below.

## AI use

| Date | Tool | Used for | How I checked it / status |
|---|---|---|---|
| 2026-12-28 | Claude (Claude Code desktop app) | Explaining the project brief and summarising the course materials into a project plan | I checked the project plan against the assignment brief and relevant lecture materials. The main requirements are covered, although some copyright information still needs verification. |
| 2026-12-28 | Claude | Looking up facts about the book, the translator and Vitale's Chinese text (Internet Archive, Wikisource, HathiTrust) | I verified Woo’s death year through a scholarly article and supporting archival correspondence, and Vitale’s through the Enciclopedia Italiana. It also checked the copyright terms against Belgian and EU sources. |
| 2026-12-28 | Claude | Matching Woo's 101 tales against Qing joke collections on Chinese Wikisource (86 matched) | I cross-checked 10 of the 86 proposed matches, including all seven selected tales. No clear mismatches were found. |
| 2026-12-29 | Claude | Classifying the 86 matched tales by joke mechanism, from the OCR English and the classical texts | First pass by AI; several judgements were later corrected in discussion |
| 2026-12-29 | Claude | Reading the scanned pages of Vitale's 1908 Chinese text and comparing each tale with its classical version | Seven parallel AI readers; the AI spot-checked 14 tales against the page images. Not otherwise checked by me yet |
| 2026-12-29 | Claude | Giving me cleaned-up English reading texts of several tales | Reading copies only; not used as the edition's transcription |
| 2026-12-29 | Claude | Discussing and refining the argument, the choice of seven tales and the list of TEI elements to consider | The argument and the final choices are mine |
| 2026-12-29 | Claude | Setting up this repository: folder structure, conda environment, `requirements.txt`, `environment.yml`, `.gitignore`, licences, README skeleton, `scripts/fetch_pages.py`, downloading the eight page images | Script run once; all eight images complete. I checked all eight page images against the printed page numbers and chapter headings and confirmed that they cover the seven selected tales in full. |
| 2026-12-29 | Claude | Counting, from the two earlier AI surveys, how many tales are affected at each of the two stages | Rough tally from AI notes, not a re-reading. It showed the two stages to be about equal, so I changed my argument from "most is lost in English" to a comparison of how the stages differ |
| 2026-12-29 | Claude | Commenting on my research framework (two-level annotation, argument, sampling) and rewriting the project plan to match | Framework, argument and decisions are mine; the AI pointed out problems (e.g. the cumulative Level 1, the missing "softening" example) |
| 2026-12-29 | Claude | Compiling `data/overview.csv` (101 tales: page, titles, parallels) and the skeleton of `guidelines.md` | AI compared the titles of tales IV, XVIII and LXVIII with the page images. I checked 10 rows (the seven edited tales and tales XXV, LII and XCV) and set `checked_by_editor` to `yes` for them; the other 91 rows are unchecked |
| 2026-12-29 | Claude | Searching for a scanned edition of《笑得好》二集 to check tale LXVIII | The AI found two leads on Wikimedia Commons without opening them. I found the tale myself in the 1739《傳家寶四集》from Tianjin Library (vol. 14, PDF pp. 45–46) and wrote the source description; the AI then opened the two pages to confirm the location and commented on my `<sourceDesc>` |
| 2026-12-29 | Claude | Reviewing my Day 1 files: repairing the Markdown of `guidelines.md` (table rows, code formatting, "Two judgements"), rewording one sentence of the marking rule, filling in the names of the two collections, correcting the description of how `overview.csv` was made | Formatting repairs only, apart from one reworded sentence, which I read and accepted |
| 2026-12-29, 12-30 | Claude | Writing `scripts/fetch_ocr.py`, saving the Internet Archive OCR of the eight pages to `data/CMT/ocr/`, and cutting the OCR lines of the seven tales into working files in `data/transcription/` | Script run; AI compared three OCR files with what it had read on the page images. The working files are uncorrected OCR; I correct them by hand against the page images |
| 2026-12-30 | Claude | Writing `scripts/build_edition.py`, `assets/edition.css` and `assets/edition.js`, which turn my TEI into the three-column pages in `edition/`. To make the TEI parse, the AI corrected three tag errors in it: `</fileDesc>` for `<fileDesc>`, a missing `</seg>` after 低 in `t04-cmn-4`, and `#weakend` for `#weakened` | Pages built and looked at in a browser by the AI. I checked the three corrections in the TEI, rebuilt the pages myself and looked at them |
| 2026-12-30 | Claude | Writing `scripts/error_rates.py` (CER and WER of the Internet Archive OCR against my corrected English, strict and relaxed, with a list of confusions) and `data/transcription/ocr_lines.csv` | The AI tested the distance function on known examples and ran the script. I ran the script and read the list of confusions. Most of them are quotation marks (the book prints curly quotes, the OCR gives straight ones) and spaces before punctuation; I checked the quotation marks against a page image and my transcription follows the book. Real misreadings of letters are few (e.g. Books → Booh, Dynasty → Dynasby), and the OCR cannot read the Chinese characters |
| 2026-12-30 | Claude | Extending `scripts/build_edition.py` and the stylesheet and JavaScript: poems, page images, previous/next links, the reading paths page, the comparison page (judgements and counts of codes), the index of 101 tales, and the two readings of tale LXVIII. Adding the three pages to the side menu in `_config.yml` | The AI opened every page in a browser and tested the linked highlighting and the two readings. The paths, the judgements and the counts all come from my TEI and my plan |
| 2026-12-30 | Claude | Writing the tests in `tests/` (16 tests of the scripts and of the TEI file), a test job in `.github/workflows/ci.yml`, the run instructions in the README, `CITATION.cff`, and the empty headings of `about.md`; changing the site title in `_config.yml`; cloning the repository afresh and rebuilding it to check that nothing changes | Tests pass; the fresh clone rebuilt without any difference. The text of the About page and of the README is mine |
