Writing the docs {#writing_docs}
================

[TOC]

These pages and the class reference are built by Doxygen from two sources: the
`"""!` comments in the code, and the Markdown pages in `docs/doxygen/pages`.

# Build the HTML

Install Doxygen 1.18 or newer (`brew install doxygen`, or the Doxygen app from
doxygen.nl). From the repository folder, the one with main.py:

```bash
doxygen docs/doxygen/Doxyfile
open docs/html/index.html
```

On a Mac with only the Doxygen app, run
`/Applications/Doxygen.app/Contents/Resources/doxygen docs/doxygen/Doxyfile`.

Warnings go to `docs/doxygen-warnings.log`. The file should be empty before a release:
each line names a file, a line number and what is missing. `docs/html` is not committed;
build it again after pulling.

# Files

| File | What it is |
|---|---|
| `docs/doxygen/Doxyfile` | The shared settings. Lists only what differs from the defaults |
| `docs/doxygen/theme/header.html`, `footer.html` | Page frame with the OverLap mark and wordmark |
| `docs/doxygen/theme/overlap.css` | Colors, fonts and boxes, light and dark |
| `docs/doxygen/theme/DoxygenLayout.xml` | Order of the top tabs |
| `docs/doxygen/theme/*.svg` | The mark for light and dark pages, and the tab icon |
| `docs/doxygen/pages/*.md` | The pages: overview, setup, running, settings, design, testing, this page, team |
| `docs/uml/*.png` | UML pictures used on the Design page |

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
| Open work | `@todo JIRA-KEY: what is missing.` These appear on the \ref todo "To-do list" |
| Warnings to callers | `@attention` |

Rules:

- `@brief` is one sentence that says what the thing does or is, not how.
- Write units: px for the projector, cm for the wall, s for time.
- Write plain English sentences. Name the Jira key in a `@todo`.
- Do not repeat the code. Explain *why* when it is not obvious.
- Keep the `!` after `"""`: without it Doxygen treats the text as plain and ignores the `@` commands.

## Template

Copy this into a new module and replace the text:

\include comment_template.py

## Real example

stitcher::blend_mask::BlendMask is a complete example: the file comment explains the
formula, the constant `CURVES` has a `##` comment, and every method has `@brief`,
`@param[in]` and `@return`. Open it from the **Classes** tab and compare with its
[source](blend__mask_8py_source.html).

# Adding a page

1. Make a Markdown file in `docs/doxygen/pages`, for example `results.md`.
2. Start it with a title and a label:
   ```
   Results {#results}
   =======
   ```
3. Link to it from other pages with `@ref results`.
4. To put it in the top menu, add a line to `docs/doxygen/theme/DoxygenLayout.xml`:
   ```
   <tab type="user" url="@ref results" title="Results"/>
   ```
5. Pictures: put the file in `docs/uml` or `assets` and write
   `\image html file.png "Caption" width=80%`.

# Look

The theme follows the OverLap brand kit (`Brand/` in the shared folder): blue `#2457e6`,
dark ground `#0f1115`, Space Grotesk for headings and Inter for text. The page follows the
computer's light or dark setting; the switch in the top bar changes it. Keep titles plain.
