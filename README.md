# The Red Badge of Courage — TEI P5 Critical Edition

An electronic critical edition of Stephen Crane's *The Red Badge of Courage*
(D. Appleton & Company, 1895), encoded in [TEI P5](https://tei-c.org/guidelines/p5/)
and rendered in the browser with [CETEIcean](https://github.com/TEIC/CETEIcean).

All twenty-four chapters carry semantic encoding for named entities, dialogue
attribution, dialect regularization, critical apparatus, and editorial commentary.
The site is a portable folder of static files — no build step, no server-side
dependencies, and no JavaScript frameworks beyond the CETEIcean rendering library.

- **Live viewer:** run `python3 serve.py` and open <http://localhost:8080>
- **TEI source:** [`red-badge.xml`](red-badge.xml) (≈315 KB, one file)
- **License:** public domain text + CC BY 4.0 on the editorial layer

---

## Table of contents

1. [Quick start](#quick-start)
2. [What's in the box](#whats-in-the-box)
3. [How to view it](#how-to-view-it)
4. [What's encoded](#whats-encoded)
5. [Reader interface](#reader-interface)
6. [TEI schema reference](#tei-schema-reference)
7. [Editorial principles](#editorial-principles)
8. [Editing the edition](#editing-the-edition)
9. [Validation](#validation)
10. [Deployment](#deployment)
11. [Citation](#citation)
12. [Troubleshooting](#troubleshooting)
13. [Acknowledgements](#acknowledgements)
14. [License](#license)

---

## Quick start

```bash
git clone <your-fork-url> tei-red-badge
cd tei-red-badge
python3 serve.py
```

Open <http://localhost:8080>. The homepage lists four sections; click one to
enter the reader. There is no installation step and no dependencies beyond
Python 3 (for the dev server) and a modern browser.

## What's in the box

```
tei-red-badge/
├── index.html               Homepage: section grid, colophon, downloads
├── section.html             Reader page: loads red-badge.xml via CETEIcean
├── style.css                Styling for both pages (CSS variables, flat specificity)
├── red-badge.xml            Master TEI P5 source — 24 chapters, fully encoded
├── serve.py                 Minimal Python dev server (port 8080)
├── README.md                This file
├── LICENSE                  CC BY 4.0 for the editorial layer
└── scripts/
    ├── bootstrap_tei.py     PROVENANCE: pulled base text from Gutenberg,
    │                        built structural skeleton (run once, do not re-run)
    └── enrich_chapters.py   PROVENANCE: applied semantic enrichment across
                             all 24 chapters (run once, do not re-run)
```

The two scripts in `scripts/` are part of the edition's provenance trail.
They shaped `red-badge.xml` during the initial encoding pass and both carry
warning headers explaining why they should not be re-run. Future enrichments
are made by hand-editing the XML.

## How to view it

The entire site is static HTML, CSS, JS, and one XML file. Any static web
server works.

**Recommended (included):**

```bash
python3 serve.py
# Serving TEI viewer at http://localhost:8080
```

`serve.py` is a 13-line wrapper around Python's built-in `http.server`. You
can override the port with an environment variable: `PORT=9000 python3 serve.py`.

**Alternatives:**

```bash
python3 -m http.server 8080        # Python's one-liner (no custom wrapper)
npx serve .                         # Node / npm ecosystem
php -S localhost:8080               # PHP built-in server
caddy file-server                   # Caddy 2.x
```

**Why not open `index.html` directly?** The reader page (`section.html`)
uses `fetch()` to load `red-badge.xml`, and modern browsers block
`fetch()` from `file://` URLs for security reasons. You need a real HTTP
origin, even on localhost.

## What's encoded

Current element counts across all 24 chapters:

| Element                               | Count | Purpose                                          |
|---------------------------------------|------:|--------------------------------------------------|
| `<div type="chapter">`                |    24 | Chapter structure                                |
| `<person>` (in `<listPerson>`)        |     8 | Character registry with biographical notes      |
| `<place>` (in `<listPlace>`)          |     4 | Geographical registry with notes                 |
| `<persName ref="…">`                  |    86 | Tagged personal names (inline)                   |
| `<rs ref="…">` (generic reference)    |   467 | Epithets and pronouns resolving to characters    |
| `<placeName ref="…">`                 |    15 | Tagged place names (inline)                      |
| `<said who="…">`                      |   486 | Attributed dialogue                              |
| `<choice><orig/><reg/></choice>`      |   225 | Dialect regularization pairs                     |
| `<app>` (apparatus entries)           |     4 | Substantive variants from manuscript             |
| `<note resp="#editor">` (editorial)   |    16 | Scholarly commentary                             |
| `<note type="textual">`               |     4 | Philological notes attached to apparatus         |

**Encoding density:** roughly 1,300 tagged elements across ~55,000 words of
base text — an average of one semantic annotation every ~40 words.

## Reader interface

The reader page (`section.html?s=1` through `?s=4`) loads the full TEI
document once and hides chapters that don't belong to the current section.
Three toggles control the visible layers:

### Named Entities
Highlights `<persName>`, `<rs>`, and `<placeName>` elements in color-coded
spans. Hovering any tagged element reveals a tooltip populated from the
corresponding `<person>` or `<place>` entry in the `teiHeader`. The tooltip
includes both the canonical name and the biographical/geographical note.

### Variant Readings
Shows the critical apparatus inline. When enabled, `<app>` elements display
the base-text `<lem>` reading followed by a marker linking to the
manuscript's `<rdg>`. When disabled, only the base text is shown — a clean
reading view.

### Regularize Dialect
Toggles between Crane's eye-dialect spellings (`<orig>`, the default) and
modern regularized spellings (`<reg>`). For example:

- `yeh` ↔ `you`
- `th'` ↔ `the`
- `wa'n't` ↔ `wasn't`
- `t'-day` ↔ `today`
- `behint` ↔ `behind`

This is implemented with a body-level CSS class (`show-regularized`) that
swaps the display of the two child elements of each `<choice>`. Toggling is
client-side and instant; nothing is re-fetched.

## TEI schema reference

This edition uses a conservative subset of TEI P5. The elements are listed
here for anyone extending the encoding or re-using the source.

### Header elements

| Element           | Used for                                                       |
|-------------------|----------------------------------------------------------------|
| `<titleStmt>`     | Work title, subtitle, author, encoder                          |
| `<publicationStmt>` | Publisher, date, CC0 for text, CC BY for editorial layer   |
| `<sourceDesc>`    | Contains `<listWit>` with the three witnesses                  |
| `<witness>`       | `#A1895` (base), `#MS` (manuscript), `#VA1982` (Bowers)       |
| `<projectDesc>`   | Summary of the encoding project                                |
| `<editorialDecl>` | Statement of editorial policy                                  |
| `<refsDecl>`      | Citation structure using chapter `@n`                          |
| `<listPerson>`    | Character registry (see counts above)                          |
| `<listPlace>`     | Place registry                                                 |
| `<revisionDesc>`  | Change log with `<change>` entries keyed to encoder            |

### Body elements

| Element                       | Used for                                                    |
|-------------------------------|-------------------------------------------------------------|
| `<div type="chapter" n="N">`  | Chapter container; `N` is the Arabic chapter number         |
| `<head>`                      | Chapter heading ("Chapter I", "Chapter II", …)              |
| `<p>`                         | Paragraphs                                                  |
| `<said who="#id">`            | Direct speech; `who` points to a `<person>` in the header   |
| `<said>` (no `who`)           | Unattributed dialogue (crowd speech, distant voices, etc.)  |
| `<persName ref="#id">`        | Explicit naming of a character                              |
| `<rs ref="#id" type="person">`| Generic reference (epithet, pronoun phrase) to a character  |
| `<placeName ref="#id">`       | Named place reference                                       |
| `<choice><orig/><reg/></choice>` | Dialect pair: original spelling + modern regularization |
| `<app>`                       | Critical apparatus entry                                    |
| `<lem wit="#A1895">`          | Base-text reading (the lemma)                               |
| `<rdg wit="#MS">`             | Variant reading from the manuscript                         |
| `<note type="editorial" resp="#encoder">` | Scholarly commentary                             |
| `<note type="textual" resp="#encoder">`   | Philological note on a variant                  |

### Key conventions

- **Person IDs** are short, lowercase, and semantic: `henry`, `jim`, `wilson`,
  `tattered`, `lieutenant`, `mother`, `cheery`, `colonel`.
- **Place IDs** follow the same rule: `camp`, `river`, `battlefield`,
  `washington`.
- **Epithets** are tagged with `<rs>` rather than `<persName>`. Crane's
  characters are usually referred to as "the youth," "the tall soldier,"
  "the loud soldier," and so on. `<persName>` is reserved for moments when
  the text uses an actual name.
- **Witness identifiers** are stable across the whole file: `#A1895` for the
  1895 Appleton first edition, `#MS` for Crane's manuscript, `#VA1982` for
  the Bowers/Virginia scholarly edition.

### Example: an apparatus entry

From Chapter IX (the "fierce wafer" passage):

```xml
<app>
  <lem wit="#A1895">The red sun was pasted in the sky like a wafer.
    <note type="editorial" resp="#encoder" place="end">
      This single sentence closes the chapter on Jim Conklin's death
      and is the most debated line in the novel…
    </note>
  </lem>
  <rdg wit="#MS">The red sun was pasted in the sky like a fierce wafer.</rdg>
  <note type="textual" resp="#encoder">
    The manuscript reads "fierce wafer"; the adjective was removed in the
    1895 edition. Scholars debate whether "wafer" alludes to a communion
    wafer…
  </note>
</app>
```

### Example: a dialect choice

```xml
<said who="#jim">"We're goin' t' move
  <choice><orig>t'</orig><reg>to</reg></choice>morrah—sure,"
</said>
```

## Editorial principles

- **Base text.** The 1895 D. Appleton & Company first edition, sourced from
  [Project Gutenberg](https://www.gutenberg.org/ebooks/73). The Gutenberg
  transcription was preserved verbatim except for the structural TEI wrap.
- **Witnesses cited in apparatus.** A1895 (the 1895 Appleton first), MS
  (Crane's holograph manuscript, now at the University of Virginia), VA1982
  (the Bowers/Virginia scholarly edition, which restored manuscript
  readings).
- **Apparatus scope.** The apparatus records substantive variants only —
  primarily readings restored from the manuscript that the 1895 edition
  altered or omitted. The four apparatus entries target:
  - Chapter I: Henry's initial naming (delayed in A1895)
  - Chapter I: the longer pre-war fantasy passage
  - Chapter IX: the "fierce wafer" sun image
  - Chapter XII: the deleted self-justification passage
- **Dialect.** Crane's eye-dialect is preserved in the base reading and
  paired with a modern regularization in `<choice><orig/><reg/></choice>`.
  Readers toggle between the two from the reader page. This approach keeps
  the base text authentic without penalizing modern readers who find
  Crane's orthography hard to parse.
- **Editorial notes** are scoped via `resp="#editor"` and explain historical,
  literary, or contextual material the modern reader needs. They never
  appear inline in the text; they're anchored to a position and surfaced
  on demand.
- **No silent emendation.** Every departure from A1895 is recorded as
  either an apparatus entry or a textual `<note>`.

## Editing the edition

### Adding a new apparatus entry

1. Find the passage in `red-badge.xml`.
2. Wrap the base-text reading in `<app>`/`<lem wit="#A1895">`.
3. Add one or more `<rdg>` elements with the variant text and appropriate
   `wit="#…"` attribute.
4. Optionally add a `<note type="textual" resp="#encoder">` explaining the
   variant.
5. Refresh the browser — no rebuild.

### Adding a new character

1. Add a `<person xml:id="newid">` entry to `<listPerson>` in the
   `teiHeader`, with a `<persName>` and a `<note>`.
2. Tag references in the body with `<persName ref="#newid">` (for explicit
   names) or `<rs ref="#newid" type="person">` (for epithets).
3. If the character speaks, attribute dialogue with `<said who="#newid">`.

### Adding a new dialect pair

Wrap the original form in `<choice><orig>original</orig><reg>modern</reg></choice>`.
The dialect toggle in the reader will switch between them automatically.
The regex patterns that produced the initial 225 pairs are in
`scripts/enrich_chapters.py` for reference, but do not re-run the script.

### Adding a new editorial note

```xml
<note type="editorial" resp="#encoder" place="end">
  Your commentary here.
</note>
```

Place the note immediately after the sentence or phrase it annotates.
`place="end"` tells CETEIcean to anchor it rather than display it inline.

## Validation

The edition is valid TEI P5 and references the TEI Relax NG schema in the
XML's processing instruction:

```xml
<?xml-model href="http://www.tei-c.org/release/xml/tei/custom/schema/relaxng/tei_all.rng"
  type="application/xml" schematypens="http://relaxng.org/ns/structure/1.0"?>
```

**Check well-formedness:**

```bash
python3 -c "import xml.etree.ElementTree as ET; ET.parse('red-badge.xml'); print('OK')"
```

**Count elements (sanity check after edits):**

```bash
python3 -c "
import xml.etree.ElementTree as ET
root = ET.parse('red-badge.xml').getroot()
ns = {'tei': 'http://www.tei-c.org/ns/1.0'}
for name, path in [
    ('chapters',   './/tei:div[@type=\"chapter\"]'),
    ('persons',    './/tei:person'),
    ('places',     './/tei:place'),
    ('apparatus',  './/tei:app'),
    ('said',       './/tei:said'),
    ('choices',    './/tei:choice'),
    ('ed_notes',   './/tei:note[@resp]'),
]:
    print(f'{name:12} {len(root.findall(path, ns))}')
"
```

**Full Relax NG validation** (requires `jing` or `xmllint`):

```bash
# Using xmllint (comes with libxml2, often pre-installed on macOS)
xmllint --noout --relaxng \
  http://www.tei-c.org/release/xml/tei/custom/schema/relaxng/tei_all.rng \
  red-badge.xml
```

## Deployment

The site is a portable folder of static files.

### GitHub Pages (simplest)

1. Create a repository and push everything in this directory.
2. In repository settings → Pages, set the source to your default branch
   (`main`) and the folder to `/` (root).
3. Wait a minute; your site will be live at
   `https://<user>.github.io/<repo>/`.

No workflow file is required. If you want auto-validation on push, you can
add a `.github/workflows/validate.yml` that runs the well-formedness check
above; it's not included by default.

### Netlify / Vercel / Cloudflare Pages

Connect the repo (or drag-and-drop the folder) with these settings:

- Build command: *(leave empty)*
- Publish directory: `.`

### Any web host

`scp -r tei-red-badge/ user@host:/var/www/red-badge/`. Point your server at
the directory. Done.

### Local archive

`tar czf red-badge.tar.gz tei-red-badge/` or `zip -r red-badge.zip
tei-red-badge/`. The archive is fully self-contained — a recipient can
extract it and run `python3 serve.py` to browse the edition offline.

## Citation

If you use or reference this edition, please cite it as:

> Crane, Stephen. *The Red Badge of Courage: An Episode of the American
> Civil War.* TEI P5 Critical Edition, edited by [Your Name Here]. Digital
> Humanities Workshop, 2026. &lt;https://your-deploy-url/&gt;.

For BibTeX:

```bibtex
@misc{crane_red_badge_tei_2026,
  author       = {Crane, Stephen},
  editor       = {Your Name Here},
  title        = {The Red Badge of Courage: An Episode of the American Civil War},
  howpublished = {TEI P5 Critical Edition},
  year         = {2026},
  publisher    = {Digital Humanities Workshop},
  url          = {https://your-deploy-url/}
}
```

Replace `[Your Name Here]` in both forms with the editor credit from the
`<respStmt>` block in the TEI header when you personalize the edition.

## Troubleshooting

### "Failed to load resource: red-badge.xml"
You're viewing `index.html` over `file://`. Use `python3 serve.py` or any
static HTTP server instead.

### The tooltips show element IDs instead of names
Check that the `ref` attribute matches an `xml:id` in the header exactly
(including the `#` prefix in `ref` but not in `xml:id`). Case-sensitive.

### Dialect toggle doesn't swap anything
Make sure the passage is inside a `<choice><orig/><reg/></choice>` —
not just tagged with `<orig>` or `<reg>` alone. The CSS rules require both
siblings.

### XML parse error after editing
Run the well-formedness check from the [Validation](#validation) section.
The most common cause is an unescaped `&` (use `&amp;`) or an unclosed
tag.

### CETEIcean fails silently
Open the browser console. If you see a CORS error, your server isn't
serving with the right origin. Use `python3 serve.py` rather than opening
the file directly.

## Acknowledgements

- **Project Gutenberg** for the public-domain base text.
- **The TEI Consortium** for the P5 guidelines.
- **CETEIcean** by Hugh Cayless and Raffaele Viglianti for in-browser TEI
  rendering.
- **Fredson Bowers** whose Virginia edition established the manuscript
  readings cited in this apparatus.

## License

Stephen Crane's text is in the public domain.

The editorial layer of this edition — the TEI markup, apparatus, editorial
notes, dialect regularizations, website templates, stylesheets, and
supporting scripts — is released under
[Creative Commons Attribution 4.0 International](LICENSE) (CC BY 4.0). You
are free to share and adapt the work with appropriate credit.
