Writing the docs {#writing_docs}
================

[TOC]

These pages and the class reference are built by Doxygen from two sources: the
`"""!` comments in the code, and the Markdown pages in `documentation/doxygen/pages`.

# Build the HTML

Install Doxygen 1.18 or newer (`brew install doxygen`, or the Doxygen app from
doxygen.nl). Clone the three repositories next to each other and keep these folder names:

```
documentation/          Doxyfile, pages, theme, html output
image_blending_pbl4/    the code: main.py and pbl4_g2/
uml_diagrams/           the UML pictures
```

Run the following commands from a clean working copy of `documentation`. Keep the three folders side by side. Use Python 3.10 or newer and Doxygen 1.18.0. On macOS, if needed, run `export PATH="/Applications/Doxygen.app/Contents/Resources:$PATH"`.

```bash
python3 -m venv ../.venv-overlap
source ../.venv-overlap/bin/activate
python3 -m pip install -r tools/requirements.txt
python3 tools/package.py
open html/index.html
```

The checked build verifies the seven original template files, matches Doxygen XML to Python declarations, checks local links and creates the PDF and offline ZIP. It uses local fonts in the generated pages. Review `doxygen-warnings.log` if the check fails. Install Graphviz to refresh the import diagram after dependency changes.

The repository tracks `html/`. The full build replaces that generated folder only after its checks pass. Review the changes before committing. For a basic preview in a fresh copy, use `doxygen doxygen/Doxyfile`. This writes HTML directly and skips coverage, offline packaging and PDF generation.

Extract `../2-Documentation/doxygen-html.zip` on another Mac. With Wi-Fi off, open `index.html`, inspect the Design diagrams and Testing images, search for MaskGenerator and follow its source link.

# Files

| File | What it is |
|---|---|
| `doxygen/Doxyfile` | The shared settings. Reads the Python and UML repositories beside this folder |
| `doxygen/theme/header.html`, `footer.html` | Page frame with the OverLap mark and wordmark |
| `doxygen/theme/overlap.css` | Colors, fonts and boxes, light and dark |
| `doxygen/theme/DoxygenLayout.xml` | Order of the top tabs |
| `doxygen/theme/*.svg` | The mark for light and dark pages, and the tab icon |
| `doxygen/pages/*.md` | The pages: overview, setup, running, settings, design, testing, this page, team |
| `doxygen/pages/modules.dox` | One line per Python module. Add a block for each new module, or links to it break |
| `../uml_diagrams/*.png` | UML pictures used on the Design page |

# Comment style (Python)

Every file, class, method, function and module-level constant gets a Doxygen comment.

| Where | How |
|---|---|
| File | `"""!` docstring at the top with `@file` and `@brief` |
| Class, method, function | `"""!` docstring as the first line inside, with `@brief` |
| Constant, attribute | `##` comment on the line above it |
| Parameters | `@param[in] name Meaning [unit].` One line each, units in square brackets |
| Return value | `@return What comes back.` |
| Errors | `@exception ValueError When it is raised.` |
| Open work | `@todo JIRA-KEY: what is missing.` These appear on a "To-do list" page, made when there is at least one |
| Warnings to callers | `@attention` |

Rules:

- `@brief` is one sentence that says what the thing does or is, not how.
- Write units: px for the projector, m for the room, ms for time.
- Write plain English sentences. Name the Jira key in a `@todo`.
- Do not repeat the code. Explain *why* when it is not obvious.
- Keep the `!` after `"""`: without it Doxygen treats the text as plain and ignores the `@` commands.

## Files generated with M+

The files in `pbl4_g2/` were generated with M+. It keeps only the text between `# ˅` and `# ˄` when
it generates again, so **every comment must be inside such a region**:

| Comment | Where |
|---|---|
| File | First region, above the imports |
| Class | Region directly under `class ...:` |
| Method | First lines of the method's region |
| Constructor | `## @fn __init__(self, ...)` block at the start of its region. M+ writes the start values above the region, so a docstring there is not recognised |
| Attribute | `## @var name` above the assignment inside the constructor's region |
| Class constant | `## @var NAME` in the region under `class ...:` |

The `@fn` line must repeat the exact parameter list. Update it when the constructor changes.
Leave an empty line between a `##` block and the closing `# ˄`, otherwise the marker becomes part
of the text.

## Template

A new class in the M+ layout:

\include comment_template.py

## Real example

pbl4_g2::mask_generator::MaskGenerator is a complete example: the file comment explains the
idea, the constants and attributes have a comment, and the methods document their parameters and return values where applicable. Open it from the **Classes** tab and compare with its
[source](mask__generator_8py_source.html).

# Adding a page

1. Make a Markdown file in `doxygen/pages`, for example `results.md`.
2. Start it with a title and a label:
   ```
   Results {#results}
   =======
   ```
3. Link to it from other pages with `@ref results`.
4. Link new pages from an existing guide page. The seven theme files, including the navigation layout, must match the team template for the checked build to pass.
5. Save pictures in a folder listed in `IMAGE_PATH` and include them with `\image html file.png "Caption" width=80%`.

# Look

The theme follows the OverLap brand kit (`Brand/` in the shared folder): blue `#2457e6`,
dark ground `#0f1115`, Space Grotesk for headings and Inter for text. The page follows the
computer's light or dark setting; the switch in the top bar changes it. Keep titles plain.
