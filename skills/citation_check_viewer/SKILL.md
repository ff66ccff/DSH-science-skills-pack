---
name: citation-check-viewer
description: >-
  Renders citation-audit results — bibliography verification, claim fact-check
  verdicts and evidence quotes — as a standalone interactive HTML page. Use
  after a citation audit, or when the user asks to visualise citation audit
  results, display fact-checking findings, review bibliography discrepancies, or
  inspect citation evidence. In DSH this replaces Antigravity's sidecar
  Citations Viewer.
metadata:
  publisher: google
---

# Citations Viewer (DSH static fallback)

> **DSH (DeepSeek Harness) port.** Antigravity ships this as a sidecar pane fed
> by the `citations_viewer_mcp` server (`load_audit` / `get_state`). DSH has no
> sidecar pane, so this copy renders a self-contained `audit.html` from the audit
> files with `scripts/render_static_audit.py` and links it in chat. The page
> shows statuses, matched title/authors, discrepancies, claim verdicts and
> evidence quotes; the upstream PDF page-highlight jump is not reproduced.

## Prerequisites

-   `uv` (to run the renderer; it is standard-library only).
-   The audit files produced by `citation-checker`, all in one directory:
    `extraction.json` (required), `verification.json`, `fact_check.json`
    (optional, only when claim checking ran).

## Core rules

1.  **The audit JSON is the source of truth.** Never edit it just to make the
    page look right; fix the data instead.
2.  **One command renders the page.** Do not hand-write HTML.
3.  **Read the JSON with `read`** when answering questions; the page is for the
    user, not a substitute for the data.
4.  Paths use `/`. The renderer accepts ordinary project paths — there is no
    conversation-scoped file sandbox in DSH.

## Render and present

```bash
uv run "<citation_check_viewer skill_dir>/scripts/render_static_audit.py" \
  --dir "<artifact_dir>" \
  --out "<artifact_dir>/audit.html"
```

`<artifact_dir>` is the directory holding the audit files, for example
`<project>/artifacts/citation-check`. The script prints the number of references
and claims it rendered. Then link the HTML file (and, if useful, the JSON files)
in your reply:

```markdown
Audit complete for <N> references.

🔎 [Citations Viewer](<artifact_dir>/audit.html)
```

Keep the chat summary short: reference count, every `MAJOR_INCONSISTENCY` /
`SKIPPED` reference id, and claim verdict counts. Do not repeat the tables.

## What the page shows

| Tab | Content |
|---|---|
| Bibliography | `ref_id`, status badge, title, authors, year, venue, DOI, matched source, discrepancies; filter box, sortable columns, CSV export |
| Claims | `ref_id`, verdict badge, claim, verbatim evidence, rationale; filter box |

The cards at the top count references per status (`CORRECT`,
`MINOR_INCONSISTENCY`, `MAJOR_INCONSISTENCY`, `SKIPPED`) and claims per
verdict (`SUPPORTED`, `INCONCLUSIVE`, `NO_FULLTEXT`).

## Answering questions about findings

1.  If a file is missing or invalid, fix that first (rerun the renderer and see
    its message).
2.  Read `verification.json`, `fact_check.json` and `extraction.json` with
    `read`.
3.  Answer strictly from that data.
4.  Use the viewer labels: Major inconsistency, Minor inconsistency, Correct,
    Skipped for references; Supported, Inconclusive, No full text for claims.
5.  Include the `audit.html` link.

## Reference PDF uploads and reruns

There is no upload widget in DSH. If the user adds `ref-N.pdf` to
`<artifact_dir>` (or gives you a path), follow
[citation-checker](../citation_checker/SKILL.md) Step 3: convert the PDF to
Markdown, update `fact_check.json`, then re-render `audit.html`.

## Upstream sidecar (not available in DSH)

For reference only: upstream exposes
`load_audit(extractionPath, verificationPath, factCheckPath, manuscriptPath, referencesPaths, tab)`
and `get_state()` on `citations_viewer_mcp`, with conversation-scoped paths and
`sidecar://` links. Those tools, paths and links do not exist in DSH — use the
static renderer above instead.
