# Interactive slides for statistics: source

Everything in the folder above this one is generated. To change the book, edit the files here and rebuild.

| File | What it holds |
|---|---|
| `src/decks_a.py` to `src/decks_d.py` | The 19 steps and the first ready-made slides: Quarto source and the short text shown beside each |
| `src/tools_1.py` to `src/tools_5.py` | The newer ready-made slides, from boxplots to k-nearest neighbors |
| `src/decks_all.py` | House-style passes applied to every deck (live sentences, plot sizes, setup lines) |
| `src/meta.py` | Plain-English titles, groups, numbers and download file names |
| `src/pages2.py` | Set up, other ways, accessibility, present and share, and the course map |
| `web/book.css`, `web/book.js` | The look and the behavior of the book |
| `web/setup/` | The RStudio screenshots on the set-up page (`annotate_setup.py` draws the outlines) |
| `render_decks.py` | Writes each deck to `decks/` and renders it with Quarto |
| `check_decks.py` | Opens every deck in Chrome, operates every control, runs axe-core, checks layout, saves the posters |
| `check_controls.py` | Confirms that every control changes what its slide shows |
| `test_numbers.py`, `tests/` | Sets the controls, reads the numbers each slide shows, and compares them with R |
| `build_site.py` | Builds the book into `site/` |
| `check_site.py` | Checks links, copy buttons, page width and accessibility on every page |

Needs: Quarto 1.10 or newer, R with knitr, rmarkdown, ggplot2, plotly, jsonlite and class, Python 3 with pygments, pillow and playwright, Chrome, and `npm install axe-core` in `tools/`.

```
python3 render_decks.py      # about 80 seconds
python3 check_decks.py       # about 40 minutes
python3 check_controls.py    # about 25 minutes
python3 test_numbers.py      # about 30 minutes
python3 build_site.py
python3 check_site.py
```

Then copy `site/` over this book's folder.
