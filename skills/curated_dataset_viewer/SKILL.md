---
name: curated-dataset-viewer
description: >-
  Renders curated scientific datasets as an interactive HTML table with source
  evidence quotes and file/source labels, with filtering, sorting and CSV
  export. Use when showing curation results, checking extracted values against
  their sources, or exporting a curated dataset. In DSH this replaces
  Antigravity's sidecar dataset viewer.
metadata:
  publisher: google
---

# Curated Dataset Viewer (DSH static fallback)

> **DSH (DeepSeek Harness) port.** Antigravity ships this as a sidecar pane fed
> by the `dataset_viewer` MCP server. DSH has no sidecar pane, so this copy
> renders the dataset JSON with `scripts/render_static_viewer.py` into a
> self-contained HTML page that you open or link in chat. The page gives the
> Data Table (filter, sort, CSV export, provenance quotes) and one tab per input
> file; it does not reproduce the live Pipeline tab or the PDF page-highlight
> jump.

## 1. When to use

Use the viewer to:

-   Show the output of a curation run (`curated_dataset.json`,
    `final_output.json`, or any JSON record list) so the user can sort, filter,
    search and export it as CSV.
-   Let the user check extracted values against their source `provenance` (or
    the older flat `verbatim_source_text` and `local_file_path` fields).
-   Show several output tables side by side (one tab per file).

For one record or a few values, answer in chat instead.

## 2. Render the page

```bash
uv run "<curated_dataset_viewer skill_dir>/scripts/render_static_viewer.py" \
  --data "curation_outputs/*.json" \
  --out "curation_outputs/dataset_viewer.html"
```

-   `--data` accepts one or more file paths; patterns are expanded by the
    script itself (quote the argument so the shell does not expand it first).
-   `--out` defaults to `dataset_viewer.html` next to the first input.
-   The script prints how many datasets and records it rendered.

Then link the page in chat:

```markdown
[Curated Dataset Viewer](curation_outputs/dataset_viewer.html)
```

**Call the renderer as soon as the first output file exists** and tell the user
where the page is; re-run it as later batches finish. There is no server, no
revision state and no background process — re-rendering is the update mechanism.

## 3. Data file shapes

The renderer accepts:

-   a JSON list `[...]` of record objects, or
-   a wrapper `{"status": "...", "answer": [...]}`; a non-empty `status` is
    shown in the header.

For every record:

-   **Structured `provenance`** (object, or list of objects): the page shows a
    `quote` expander per row with `paper_id`, `file_path`, `page_number`,
    `row_anchor`/`target_text`, per-column `provenance.fields` quotes and
    `table_locator` (`sheet_name`, `row_index`). The `provenance` key itself
    is hidden from the columns.
-   **Older flat fields**: when `provenance` is absent, the page falls back to
    `verbatim_source_text`.
-   Other fields, such as `local_pdf_path` or `{value, evidence_quote}`
    objects, are shown as plain data.

Column order follows the first record; later-only keys are appended.

## 4. Paths and limits

-   Paths are ordinary filesystem paths; absolute paths are fine. There is no
    conversation-scoped sandbox, no `<appDataDir>/brain/<conversation-id>`
    lookup and no `sidecar://` link in DSH.
-   The page is static: filtering, sorting and CSV export run in the browser.
-   **Not available**: XLSX export (use CSV), live Pipeline progress, per-cell
    PDF highlighting, viewer state (`run`/`view` revisions). If the user asks
    for live progress, summarize `data/downloads/` and `curation_outputs/` in
    chat instead.

## 5. Full field reference

`curated_dataset_viewer`'s `references/run_fields.md` documents the upstream
MCP run/view fields; keep it for schema details (`dataFile`, `dataFiles`,
`schemaFile`, `status`, `message`) but remember the DSH renderer only reads the
data files, not a run object.

## Upstream sidecar (not available in DSH)

For reference only: upstream exposes `get_state()`, `get_progress()`,
`open_run(...)`, `update_run(...)`, `set_view(...)` and `clear_run()` on the
`dataset_viewer` MCP server, scoped to the active conversation. Those tools do
not exist in DSH — use the static renderer above.
