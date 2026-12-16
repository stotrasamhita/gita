# Mahādeva Śāstrī's translation (1901): proofreading draft

English verse translations from *The Bhagavad-Gita with the commentary of
Sri Sankaracharya*, translated by A. Mahadeva Sastri, 2nd edition, Mysore 1901.
The book is in the public domain. Only the verse translations are drafted
here, not the commentary.

Two scans of the same edition are on archive.org:

- UC: <https://archive.org/details/bhagavadgitawith00maharich> (University of California)
- UM: <https://archive.org/details/bhagavadgitwith00agoog> (University of Michigan, Google)

## Files

- `mahadeva-sastri-1901.md`: the draft to proofread, one block per verse.
  The book translates some verses together (for example 1.20-22); those
  share one block. Each block has a link to its scan page in a comment.
- `extract.py`: makes the draft from the OCR (hOCR) of both scans.
  It finds each verse by its number in the margin, follows it across page
  turns, and stops at the commentary, which is printed wider than the verse.
  Where the two scans' OCR disagree it keeps both, unless only one of them
  is a word found elsewhere in the book.
- `to-check.md`: the blocks that, even after the site's clean-up (garbled names put right, the
  English modernised: `scripts/gita_meaning.py` in stotrasamhita.github.io), still show OCR errors
  or look cut short, with a scan link for each. A good place to start proofreading. That script
  writes it; rerun it after fixing blocks here.
- `iast.tsv`: the IAST spelling of each Sanskrit name and word in the translation (Krishna:
  Kṛṣṇa, Pandavas: Pāṇḍavas), which the site shows in place of the book's plain spelling. The
  draft keeps the book's spelling; correct or add a spelling here, and rerun the same script.
- `build_json.py`: turns the proofread file into `mahadeva-sastri-1901.json`,
  keyed by verse (`"2.47"`), for the site. Unfinished blocks are skipped and
  listed.

## Proofreading

In `mahadeva-sastri-1901.md`:

- `⟦a | b⟧`: the scans read differently. Keep the right reading and remove
  the marks. Most are names with diacritics (the book prints ṭ, ṇ, ś... in
  italics, which the OCR turns into `/`, `w`, `;` and similar).
- `⟦…?⟧`: the text may go on past where the script stopped. Check the scan.
- `TODO`: not found. Copy the verse from the scan.
- Blocks without marks still need a read. The script sometimes keeps the
  first line of the commentary (it usually starts by quoting a word of the
  verse, then a colon), and both scans can share an OCR error.

Run `python3 build_json.py` at any point to see how many blocks are left.

To rebuild the draft (it overwrites the proofread file, so only before
proofreading starts):

    curl -LO https://archive.org/download/bhagavadgitawith00maharich/bhagavadgitawith00maharich_hocr.html
    curl -LO https://archive.org/download/bhagavadgitwith00agoog/bhagavadgitwith00agoog_hocr.html
    python3 extract.py bhagavadgitawith00maharich_hocr.html bhagavadgitwith00agoog_hocr.html > mahadeva-sastri-1901.md

## State of the first draft

- 696 of 700 verses found, in 673 blocks (644 of them read from both scans).
- 4 verses are `TODO`: 6.41, 9.8, 10.41, 17.6.
- 250 blocks have marks to resolve; the unmarked blocks cover 432 verses.
