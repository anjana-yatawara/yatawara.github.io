# Interactive slides for statistics: source

Everything in the folder above this one is generated. To change the book, edit the files here and rebuild.

| File | What it holds |
|---|---|
| `src/decks_a.py` to `src/decks_d.py` | Every example deck: its Quarto source and the short text shown beside it |
| `src/decks_all.py` | Three house-style passes applied to every deck |
| `src/pages.py` | The four prose pages: set up, accessibility, present and share, the course map |
| `web/book.css`, `web/book.js` | The look and the behavior of the book |
| `render_decks.py` | Writes each deck to `decks/` and renders it with Quarto |
| `check_decks.py` | Opens every deck in Chrome, operates every control, runs axe-core, saves the poster images |
| `build_site.py` | Builds the book into `site/` |
| `check_site.py` | Checks links, copy buttons and accessibility on every page |

Needs: Quarto 1.11, R with knitr, rmarkdown, ggplot2 and plotly, Python 3 with pygments, pillow and playwright, Chrome, and `npm install axe-core` in `tools/`.

```
python3 render_decks.py      # about 40 seconds
python3 check_decks.py       # about 8 minutes
python3 build_site.py
python3 check_site.py
```

Then copy `site/` over this book's folder.
