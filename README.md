# Chinese Merry Tales in three versions

A small digital edition of selected tales from Y. T. Woo, *Chinese Merry Tales*
(Shanghai, 1909), each shown in three versions: classical Chinese, Peking
colloquial Chinese (G. Vitale, 1908) and Woo's English.

Final project for *Text as Data* (MA Digital Text Analysis, University of
Antwerp, 2026–2027).

> Status: work in progress. Sections marked TODO are not written yet.

## 1. What this is and who made it

TODO: one paragraph on the edition and its argument. Editor: Yuehong Zhang.

- Edition (website): <https://julie-yuehong.github.io/chinese-merry-tales/>
- Reflection (PDF): TODO link

## 2. What is in this repository

| Path | Contents |
|---|---|
| `data/CMT/` | Page images (JPEG working copies) and, later, the TEI file |
| `data/README.md` | Where the data comes from and how it is named |
| `data/tei/chinese_merry_tales.xml` | The TEI file of the edition |
| `scripts/` | Python scripts; `fetch_pages.py` downloads the page images, `fetch_ocr.py` the OCR text, `build_edition.py` builds the reading pages, `error_rates.py` measures the OCR against the corrected transcription |
| `assets/` | Stylesheet and JavaScript of the reading pages |
| `edition/` | The reading pages, written by `scripts/build_edition.py`; never edited by hand |
| `index.md`, `_config.yml`, `Gemfile` | The website (Jekyll, Just the Docs theme) |
| `requirements.txt`, `environment.yml` | The Python environment |
| `tests/` | Tests for the scripts and checks of the TEI file (`python -m pytest`) |
| `AI_LOG.md` | Running log of AI use |
| `LICENSE`, `LICENSE-DATA.md` | Licences |

## 3. How to run it

```bash
conda env create -f environment.yml
```

```bash
conda activate merry-tales
```

```bash
python scripts/fetch_pages.py
```

The page images and the OCR text are already in the repository; the two
`fetch_` scripts only need to be run to download them again.

```bash
python scripts/build_edition.py
```

builds the reading pages in `edition/` from the TEI file.

```bash
python scripts/error_rates.py
```

measures the OCR against the corrected transcription.

```bash
python -m pytest
```

runs the tests.

Reproducibility check: on a fresh clone, run `python scripts/build_edition.py`
and `python scripts/error_rates.py`; `git status` must then report nothing to
commit. (Checked on 2026-12-30.)

## 4. Where the data comes from

See `data/README.md`.

## 5. Licence

Code: MIT (`LICENSE`). Texts and data: CC BY 4.0 (`LICENSE-DATA.md`).

## 6. How to cite

See `CITATION.cff`. TODO: add the Zenodo DOI.
