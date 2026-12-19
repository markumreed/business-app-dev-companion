# Business Application Development in the Age of AI: companion materials

These are the student materials for *Business Application Development in the Age of AI*.
Kestrel Ridge Outfitters, its people, and all of its data are fictional; the records are
synthetic. So are the organizations in the capstone briefs.

The book is free to read and download, as a PDF or an EPUB, from its own repository:
[business-app-dev](https://github.com/markumreed/business-app-dev).

| Folder | What it holds |
| :--- | :--- |
| `examples/` | Every example program in the book, by chapter and appendix |
| `datasets/` | The employees and expense lines (read `datasets/README.md` first) |
| `templates/` | The templates from Appendices G, H, and I, one file each |

## Getting started

The examples were run with Python 3.12 and the package versions in `requirements.txt`.
Create a virtual environment (Chapter 2), then install the packages and pytest:

    python -m pip install -r requirements.txt pytest

Run an example from its own folder. For example:

    cd examples/ch01
    python prototype.py
    python -m pytest -q

Keep `examples/` and `datasets/` side by side, because many examples read the data.
Each chapter's folder holds the application as it stood at that chapter. Work in a copy
when an exercise asks you to change one.

Some code here is wrong on purpose. Files whose names begin with `ai_` or `assistant_`
are constructed teaching examples of what an assistant might return, and the book
reviews each of them. `examples/ch14/before/` is the release whose defects Chapter 14
investigates. Don't build on either.

Chapter 21 names one file that isn't here, `test_briefs.py`. It works out part of the
briefs, which is your job in the capstone.

## Using these materials

Publish only synthetic, course-provided, or explicitly approved public data. Never
commit a password, token, or other credential. If one is published by accident, revoke
or replace it first (Chapter 10).

## License

Copyright (c) 2026 Markum Reed.

- **Code**, the programs, their tests, and their settings: the MIT License
  (`LICENSE-CODE`).
- **Everything else**, including the datasets and templates: the Creative Commons
  Attribution 4.0 International License, CC BY 4.0 (`LICENSE`). You may share and adapt
  it for any purpose if you credit the author, link to the license, and say whether you
  changed anything.

Suggested credit: Reed, M. (2026). *Business Application Development in the Age of AI*.
Licensed under CC BY 4.0. <https://github.com/markumreed/business-app-dev-companion>

Quotations from other works, product names, and trademarks belong to their owners and
are not covered.
