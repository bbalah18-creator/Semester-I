# Fallback builds and the current source (not served)

This branch is a storage branch. GitHub Pages publishes only `main`, so nothing
here appears on the live site.

## `build/` - the Doctor Doom build and how to regenerate it

- `build/doom2.py` - the generator. It reads a base page, applies every change
  as an asserted string patch, and writes the finished single-file page.
  Constants at the top: `SRC='/downloads/Semester-I/index.html'` (input) and
  `OUT` from the `OUT` environment variable (default
  `/downloads/doom2/index.html`).
- `build/base-index.html` - the exact input the generator expects, so the run is
  reproducible: copy it to `/downloads/Semester-I/index.html` first.
- `build/index.html` - the build that was live at commit 8c6eb30 (231,660 bytes,
  sha256 8921541a141f3aeccd5111cfb0a01e2275ef60b45e8ab1a97d0d8ce515e3ebda).

To regenerate:

    cp build/base-index.html /downloads/Semester-I/index.html
    OUT=/tmp/out/index.html python3 build/doom2.py

Never hand-edit the output. Change `doom2.py`, rerun, and check the result in a
browser before publishing to `main`.

## `loki4/index.html` - Loki skin fallback

Kept permanently as a fallback at the user's request (9 Dec 2026, 226,879 bytes,
sha256 cf1f3c48a6bc18c1aa05cfe8016664f30a6838c2faa912aef3db03a808275ce3).
It is the Loki skin v2 build, the one with the helmet marker on the bar tips.

To restore any of these, copy the file over `index.html` on `main`.
