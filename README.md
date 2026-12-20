# Where Canadian and Ontario tax money goes

Personal research notes on how federal and Ontario tax revenue is spent, written for a Toronto resident. Published as a static site from `docs/` (planned address: https://taxes.snappeas.ca).

Status: all 15 pages written (tax bill, big picture, proportions, trends, federal spending, federal transfers to Ontario, Ontario spending, deep dives on health care, education, debt interest, roads and transit, police, fire and ambulance, and mental health crisis response, planned versus actual, and oversight). See HANDOFF.md for open questions.

## How it works

- `docs/pages/`: plain-language summary pages. Every claim has a reference tag; hover it to preview the source, click to open it in a new tab.
- `docs/sources/`: simplified local copies of each source, with the original URL, author, publish and update dates, and collection date in the footer.
- `docs/index.html`: table of contents. `docs/sources/index.html`: list of all sources.
- `RESEARCH.md`: the research method, written so it can be reused for other topics.
- `HANDOFF.md`: current status and next steps.
- `lectures.md` and `lectures/`: how to give a spoken lecture on a topic (on a voice call), and the saved lecture scripts.

## Common commands

Convert a downloaded page or PDF into a source copy:

```
/usr/bin/python3 -I scripts/make_source.py --input raw/<slug>/page.html --url "<url>" --out docs/sources/<slug>.html
```

Rebuild the trends page (after changing its data or template):

```
/usr/bin/python3 -I scripts/build_trends.py "$PWD" templates/trends.html
```

Regenerate the contents and source lists:

```
/usr/bin/python3 -I scripts/build_index.py
```

Preview locally:

```
/usr/bin/python3 -m http.server 8000 --directory docs
```

## Publishing

GitHub Pages: Settings, Pages, deploy from branch `main`, folder `/docs`. `docs/CNAME` holds `taxes.snappeas.ca`; the DNS record should be a `CNAME` for `taxes` pointing at `chris-snapops.github.io`.

## Licence

Our own writing and code are released under the [Unlicense](LICENSE). Source copies in `docs/sources/` remain under their original publishers' terms, recorded in each file's footer.
