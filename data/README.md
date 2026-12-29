# Data

## Page images (`CMT/CMT_pNNN.jpg`)

- **Book**: Y. T. Woo (trans.), *Chinese Merry Tales*, Shanghai, 1909.
- **Copy**: Cornell University Library, digitised and served by the Internet
  Archive as item `cu31924023401411`:
  <https://archive.org/details/cu31924023401411>
- **How they got here**: `python scripts/fetch_pages.py` downloads the JPEG
  that the Internet Archive serves for each scanned leaf
  (`https://archive.org/download/cu31924023401411/page/n<leaf>.jpg`).
  The images are stored as downloaded (1415 × 2316 px); no cropping,
  binarisation or other processing was applied.
- **Downloaded on**: 2026-12-29.
- **Naming**: `CMT_pNNN.jpg`, where `NNN` is the page number *printed in the
  book*, with leading zeros. The Internet Archive counts scanned leaves
  instead; for the pages used here, leaf = printed page + 13.
- **Which pages**: only the pages that carry the tales edited in depth.
  `CMT/pages.csv` lists each printed page, its Internet Archive leaf, the tale
  on it and the file name.

| Printed page | Tale |
|---:|---|
| 2 | III |
| 3 | IV |
| 10 | XVIII |
| 26 | L |
| 28–29 | LV |
| 36 | LXVIII |
| 37 | LXX |

Pages 2, 3, 10, 26, 28, 36 and 37 also carry parts of neighbouring tales,
which are not edited here.

## Still to be added

TODO: the TEI file, the sources of the Chinese texts, the numbering of the
tales, and the overview table.
