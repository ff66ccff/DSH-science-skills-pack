---
name: citation-checker
description: >-
  Audits scientific bibliographies and fact-checks attributed claims against
  cited papers. Extracts references and attributed claims from manuscripts or
  standalone reference lists, verifies reference metadata via CrossRef/OpenAlex
  and web search, and—when checkable attributed claims are present—downloads
  full-text PDFs of claim-grounding papers to check whether they support the claims made (skipping entailment checks for
  reference-only inputs). Use when auditing citation accuracy, verifying
  bibliography or reference-list integrity, detecting fabricated references, or
  fact-checking academic documents. Don't use for general literature search (use
  literature-search-openalex or literature-search-arxiv), generic PDF reading
  (use pdf-reader), or non-academic web URLs.
metadata:
  publisher: google
---

# Scientific Citation Auditing & Verification

> **DSH (DeepSeek Harness) port.** Antigravity's Language Server, its model
> tiers and the `citations_viewer_mcp` sidecar viewer do not exist in DSH.
> The LLM steps are done by the DSH agent itself (Step 1 extraction, Step 3
> claim entailment), the deterministic steps keep running through the scripts
> (PDF→Markdown, Crossref/OpenAlex lookup, schema validation), and the audit is
> presented through this pack's static HTML viewer (Step 4). Everything else —
> web-search fallback, full-text download, schemas — is unchanged.

## Prerequisites

1.  **`uv`**: Read the `uv` skill and follow its Setup instructions. After
    setup, verify with `uv --version`. If `uv` is still not found, STOP
    immediately. Show the user the error and do NOT continue with any further
    steps until the user resolves the `uv` installation issue.
2.  **License Notification**: If `.licenses/citation_checker_LICENSE.txt` does
    not exist in the workspace root, notify the user about the terms for both
    APIs:

    -   CrossRef:
        https://www.crossref.org/documentation/retrieve-metadata/rest-api/tips-for-using-the-crossref-rest-api/
    -   OpenAlex: https://help.openalex.org/

    Then create the file recording the notification text and timestamp.
3.  **API Keys**: Use the `credentials` skill to check and prompt for
    `OPENALEX_API_KEY` on first use (free keys are available at
    https://openalex.org/settings/api; optional — do not block keyless runs if
    the user declines). If `OPENALEX_API_KEY` is not set and there are >5
    references, warn the user about potential rate limits and suggest adding it.
    `CROSSREF_API_KEY` is optional; never prompt for it. Scripts load keys
    automatically from `~/.env` or the environment — never pass API keys as CLI
    flags.
4.  **DSH Environment (no Antigravity Language Server)**: In Antigravity the
    scripts call the host Language Server for LLM parsing, reference comparison
    and claim verification. DSH has no such service, so those LLM steps run in
    **your** context instead: you extract references/claims (Step 1) and judge
    claim entailment (Step 3), while the scripts keep the deterministic work
    (PDF→Markdown, Crossref/OpenAlex lookup, schema validation). Do not set
    `ANTIGRAVITY_LS_ADDRESS`/`ANTIGRAVITY_CSRF_TOKEN`; do not pass
    `--parse_model`/`--compare_model`/`--dataclass_model`/`--claim_model`,
    and run `check_existence.py` with `--no_overwrite --no_llm` (Step 1).
5.  **Required Skills**: `uv`, `paper-finder`, `credentials`, and the
    `citation-check-viewer` skill in this pack (DSH static-viewer fallback; the
    Antigravity sidecar viewer is not bundled).

## Core rules

-   Use `check_existence.py` for reference metadata verification,
    [Web Search](references/web_search.md) (`web_search` and `web_fetch`)
    for the references it lists on its `Needs web search` line, and the
    `paper-finder` skill for full-text PDF retrieval. Never use `curl` or
    `wget`: in DSH, download open-access PDFs with `paper-finder`, or, only as a
    last resort for a direct open-access URL, `Invoke-WebRequest` in `pwsh` —
    never for paywalled content.
-   Write all output to files (`--output` or `> file.json`) to keep the context
    window small.
-   Never fabricate references or results. Be honest in your responses.
-   Mention data sources and cite URLs/IDs in output.
-   Save all downloaded papers and output files to the **artifacts directory**,
    not `/tmp`.
-   Read `references/schemas.md` for the JSON output schemas before producing
    any output file.
-   **Strict Execution**: Python scripts in this skill (`scripts/*.py`) contain
    inline PEP 723 metadata for dependencies. You MUST run them using `uv run
    scripts/<script>.py`. Never run them with standard `python3` or try to
    rewrite them to pure python, as this will lead to dependency import errors.
-   Run one `uv run` command at a time. Wait for it to finish before you start
    the next one, even if the shell tool moves it to the background. Never start
    two at once. The scripts already run their own work in parallel.
-   Run only the scripts this document names. Do not call other skills' scripts,
    such as `openalex_cli.py`.
-   If a script prints nothing for 15 minutes, stop it and run it once more on
    its own. If it stalls again, stop and show the user its last lines of
    output.
-   Strictly adhere to the order of steps and subskills as set out below. Do not
    skip steps or subskills except where a conditional skip is explicitly
    specified below (such as skipping Steps 2 and 3 when no checkable attributed
    claims are extracted). Only proceed to the next step once the current step
    has been fully completed (or skipped per its explicit condition).
-   Stick to the workflow set out in this document, do not explore or try to
    discover alternatives. Do not run unnecessary helper scripts. Do not
    explore, just execute. Do not look into files unless it is required.

## Step 0: Prepare Input

-   Set `OUTPUT_DIR="<artifact_dir>"` so all intermediate and final outputs are
    written under the artifact directory.
-   **DSH path mapping**: DSH has no conversation artifact directory. In this
    pack `<artifact_dir>` means `<project>/artifacts/citation-check`; create it
    (or use a directory the user names) and keep every file below inside it.
-   **PDF input** (full manuscript or reference-only PDF): Save `manuscript.pdf`
    in the artifact directory and set
    `INPUT_PATH="<artifact_dir>/manuscript.pdf"`.
-   **Pasted text or standalone list of references** (no PDF provided): Save the
    text directly as `manuscript.md` inside the artifact directory and set
    `INPUT_PATH="<artifact_dir>/manuscript.md"` (do **not** render a synthetic
    PDF, which can introduce font ligatures that degrade API lookups).

## Step 1: Citation Existence Check.

1.  **Extract references and attributed claims yourself (replaces the Gemini
    parse).** Read `references/schemas.md`, open the manuscript with `read`
    (for a PDF, first convert it:
    `uv run scripts/pdf_to_markdown.py --input "${INPUT_PATH}" --output "${OUTPUT_DIR}/manuscript.md"`),
    then write `${OUTPUT_DIR}/extraction.json` in the `ExtractionResponse`
    shape. Set `directly_verifiable`/`unambiguously_attributed` only when the
    manuscript really states the claim. Copy titles/authors/DOIs verbatim from
    the document; never fill them from memory. Validate it:
    `uv run scripts/validate_output.py "${OUTPUT_DIR}/extraction.json" references/extraction.schema.json`.
2.  **Run deterministic verification.** With `extraction.json` in place, run
    (it detects the existing file, keeps it with `--no_overwrite`, and
    `--no_llm` disables the Language-Server comparison pass):

    ```bash
    uv run ./scripts/check_existence.py \
        --input_file "${INPUT_PATH}" \
        --output_dir "${OUTPUT_DIR}" \
        --no_overwrite --no_llm
    ```

    This runs Markdown extraction for PDFs, Crossref/OpenAlex verification,
    deterministic verdict classification, and validates the reports against
    `references/verification.schema.json`. It ends by printing a summary such
    as:

    ```text
    Needs web search: 3 (ref-4, ref-10, ref-53)
    ```

-   **Review deterministic verdicts (DSH replaces the LLM comparison pass).**
    `--no_llm` leaves every attribute mismatch to you. For each entry with
    status `MAJOR_INCONSISTENCY` or `MINOR_INCONSISTENCY`, check
    `matched_fields` against the Field Match Rules in `references/schemas.md`
    and correct `match`, `discrepancies` and the resulting `status` where the
    deterministic comparison was too strict - for example a bibliography that
    lists only the first two authors while the record lists all of them is
    `partial`, not `no`. Be conservative: never promote a reference to
    `CORRECT` when title/authors or the DOI really disagree, and keep
    `MAJOR_INCONSISTENCY` for genuinely different papers. Then re-run
    `uv run scripts/validate_output.py "${OUTPUT_DIR}/verification.json"
    references/verification.schema.json`.
-   **Agentic Web Search**: Follow [Web Search](references/web_search.md) for
    each reference on the `Needs web search` line, and for no other reference.
    These are the references whose status is still `MAJOR_INCONSISTENCY` after
    CrossRef/OpenAlex and your review, and the `SKIPPED` ones (blog posts,
    tweets, datasets, software, and other non-paper sources). Then re-run
    `uv run scripts/validate_output.py "${OUTPUT_DIR}/verification.json"
    references/verification.schema.json`. Skip this step when the count is 0.
-   **Entailment-Check Gate (Skip Steps 2 & 3 When No Checkable Claims Exist)**:
    After `check_existence.py` completes, inspect
    `${OUTPUT_DIR}/extraction.json` once. A cited paper (`ref-N`) has a
    **checkable claim** only if `ref-N` appears in `citations[].reference_ids`
    on an entry with at least one `attributed_points` item having non-empty
    `text`, `directly_verifiable: true`, and `unambiguously_attributed: true`.
    If `extraction.json` contains **zero checkable claims** across all
    references, **skip Step 2 and Step 3** (do not download full-text PDFs and
    do not run the claim check) and proceed directly to **Step 4**.

## Step 2: Download Full Text where possible

Skip this entire step and proceed directly to Step 4 if no checkable claims were
extracted in `${OUTPUT_DIR}/extraction.json`.

**Claim-Grounding Filter (Default)**: By default (unless the user explicitly
asks to download all cited papers), **only attempt to download full-text PDFs
for cited papers that have at least one checkable claim as defined in the Step 1
Entailment-Check Gate**. If a cited paper
(`ref-N`) has no checkable claims in `${OUTPUT_DIR}/extraction.json`, do **not**
attempt to download or convert that paper.

Download PDFs for the remaining claim-grounding references using the
`paper-finder` skill. Skip references that already have `ref-N.pdf` or
`ref-N.md` from Step 1. Skip references that are not for a scientific paper (but
e.g. a book, dataset, software, etc). Skip references that were not successfully
matched in Step 1 (i.e. references that have a major mismatch or were not
found). When inspecting the parsed claims and verification report from Step 1,
read each file once in full to get all required information; avoid reading the
files multiple times with different bits of python helper code. Download into
`"${OUTPUT_DIR}/downloads"`.

1.  **Bulk download via `paper-finder`** — Read the `paper-finder` skill,
    complete its prerequisite checks (`.licenses/paper_finder_LICENSE.txt` and
    optional `OPENALEX_API_KEY` / `USER_EMAIL` polite-pool check), and invoke
    its `scripts/get_papers.py` in a single bulk call across all eligible
    claim-grounding references:

    -   Build a JSON list of `TargetPaper` objects (e.g. saved to
        `"${OUTPUT_DIR}/paper_finder_targets.json"`) using **only** verified
        or extracted identifiers from Step 1 (`${OUTPUT_DIR}/verification.json`
        and `${OUTPUT_DIR}/extraction.json` — never from parametric memory). Do
        **not** add extra keys such as `ref_id` to `TargetPaper` objects (which
        will raise a `TypeError`); instead, keep a parallel ordered list of
        `ref-N` IDs in the exact same order as `paper_finder_targets.json` so
        you can map each entry in `logs.json` (which preserves the input list
        order) back to its `ref-N`. Omit any identifier field whose value is
        empty or `null` (never pass `""`):
        -   `openalex`: `openalex_id` (bare `W...` ID; strip any
            `https://openalex.org/` prefix)
        -   `doi`: `crossref_doi`, `matched_fields.doi.found`, or extracted
            `doi` (bare `10.xxxx/...` without `doi:` or URL prefix)
        -   `arxiv`: `arxiv_id` (bare arXiv ID without `arXiv:` prefix)
        -   `title`: `matched_fields.title.found` or extracted `title`
        -   `name_by`: set to the first non-null identifier field on that object
            in priority order (`"doi"`, `"arxiv"`, `"openalex"`, `"title"`)
        -   `content_needed`: `["fulltext_pdf"]`
    -   Run `get_papers.py` using its path in the `paper-finder` skill
        directory. Set `POLITE_HTTP_LOCK_DIR` to the `.polite_http` folder that
        Step 1 reset, so stale rate-limit files elsewhere can't stall it:

        ```bash
        POLITE_HTTP_LOCK_DIR="${OUTPUT_DIR}/.polite_http" \
          uv run <paper_finder_skill_dir>/scripts/get_papers.py \
          --input_json_path "${OUTPUT_DIR}/paper_finder_targets.json" \
          --download_dir "${OUTPUT_DIR}/downloads/paper_finder"
        ```

        In PowerShell (Windows), set the variable in the same command as
        `uv run`, since each shell call may start a new session:

        ```powershell
        $env:POLITE_HTTP_LOCK_DIR = "${OUTPUT_DIR}/.polite_http"; uv run <paper_finder_skill_dir>/scripts/get_papers.py --input_json_path "${OUTPUT_DIR}/paper_finder_targets.json" --download_dir "${OUTPUT_DIR}/downloads/paper_finder"
        ```

        If `get_papers.py` raises `ValueError: Invalid ...` during upfront
        identifier validation (for example, on a malformed extracted DOI or
        arXiv ID), remove the offending identifier field from that target entry
        in `paper_finder_targets.json` (updating `name_by` if needed) and
        re-run `get_papers.py`.

    -   Inspect `"${OUTPUT_DIR}/downloads/paper_finder/logs.json"` (matching
        each entry by index to your ordered `ref-N` list). For each reference
        where `found.fulltext_pdf.source` is non-null:

        -   Copy `<download_dir>/<dirname>/main.pdf` (using the top-level
            `dirname` field on the `logs.json` entry) to
            `"${OUTPUT_DIR}/ref-N.pdf"`.
        -   Map `found.fulltext_pdf.source` to `fulltext_source` and
            `fulltext_url`:
            -   `"pmc_s3"` → `fulltext_source: "pmc"` (and set `fulltext_url` to
                `"https://pmc.ncbi.nlm.nih.gov/articles/<pmcid>/"` if top-level
                `pmcid` on the `logs.json` entry is present, else `null`)
            -   `"openalex_content"` → `fulltext_source: "openalex"`
            -   `"arxiv_gcp"` or `"arxiv_export_domain"` →
                `fulltext_source: "arxiv"` (and set `fulltext_url` to
                `"https://arxiv.org/pdf/<arxiv>.pdf"` if top-level `arxiv` on
                the `logs.json` entry is present, else `null`)
            -   Any HTTP(S) URL (from publisher PDF or landing page sources) →
                `fulltext_source: "publisher"` and `fulltext_url: <source URL>`
2.  **Fallback** — For any reference where `paper-finder` did not obtain a PDF
    (`found.fulltext_pdf.source` is `null`), set `fulltext_source` and
    `fulltext_url` to `null` and move on.

For every reference, update `fulltext_source` (`openalex`, `arxiv`, `pmc`,
`publisher`, `web_search`, or `null`) and `fulltext_url` on its
`${OUTPUT_DIR}/verification.json` entry, then re-run the validation step: `uv
run scripts/validate_output.py "${OUTPUT_DIR}/verification.json"
references/verification.schema.json`.

Save in the artifacts directory. Once you have downloaded all available PDFs,
proceed to Step 3.

## Step 3: Fact-Check Claims against Full-Text PDFs (agent-driven in DSH)

Skip this step and proceed directly to Step 4 if no checkable claims were
extracted in Step 1 (for example, when auditing a standalone list of references
or a PDF containing only references).

Otherwise, check each claim yourself against the downloaded full text (the
upstream script needs the Antigravity Language Server, which DSH does not have):

1.  Convert every `ref-N.pdf` in `${OUTPUT_DIR}` to Markdown:
    `uv run scripts/pdf_to_markdown.py --input "${OUTPUT_DIR}/ref-N.pdf" --output "${OUTPUT_DIR}/ref-N.md"`
    (`ref-N.md` files from Step 1/2 are already usable).
2.  For each entry in `extraction.json` with a checkable claim, search the cited
    reference's `ref-N.md` for the passage that bears on the claim. Verdicts:
    -   `SUPPORTED`: a verbatim passage backs the claim; put the quote(s) in
        `evidence` and set `evidence_full` to the main quote.
    -   `INCONCLUSIVE`: the paper contradicts, only partly supports, or does not
        address the claim; `evidence` may list relevant passages or `[]`.
    -   `NO_FULLTEXT`: no `ref-N.pdf`/`ref-N.md` was available.
    Read the full text in chunks instead of trusting an abstract; never invent
    quotes. `evidence_tags` are dataclass coordinates from the Antigravity
    parser: set `[]` in DSH.
3.  Write `${OUTPUT_DIR}/fact_check.json` as one entry per claim per
    `references/schemas.md` (`ref_id`, `claim`, `verdict`, `evidence`,
    `evidence_full`, `evidence_tags`, `rationale`), then validate:
    `uv run scripts/validate_output.py "${OUTPUT_DIR}/fact_check.json" references/fact_check.schema.json`.

If a small number of references (<20%) could not be converted or read, proceed
with the rest and record `NO_FULLTEXT` for the missing ones; otherwise ask the
user for help.

## Step 4: Present Results in Citations Viewer

Read and follow the `citation-check-viewer` skill. In DSH there is no sidecar
Citations Viewer, so use its static fallback: render
`${OUTPUT_DIR}/audit.html` from `extraction.json`, `verification.json` and
`fact_check.json` (only when Step 3 ran), then link that HTML file plus the
JSON files in your reply and give a short summary (reference count, statuses
that need attention, claim verdict counts). Do not create a separate
`audit_report.json`.

## Reference

-   **Output Schemas**: See `references/schemas.md`.
-   **Web Search**: See `references/web_search.md`.
-   **Validation**: `uv run scripts/validate_output.py <file> <schema>`
-   **Script CLI Flags**: All scripts use single canonical `--snake_case` flags
    (run `<script>.py --help` for full descriptions):
    -   `scripts/check_existence.py`: `--input_file`, optional `--output_dir`,
        `--parsed_refs_dir`, `--reports_dir`, `--parse_model`,
        `--compare_model`, `--no_llm`, `--workers`, `--no_overwrite`,
        `--uri_resolve_method` (`pdfium2`|`none`, default `pdfium2`).
    -   `scripts/check_claims_against_fulltext_pdf.py`:
        `--claims_and_refs_json`, `--output_dir`, optional `--output_json`,
        `--work_dir`, `--pdf_dir`, `--glob`, `--exclude_ranges`, `--overwrite`,
        `--dataclass_model`, `--dataclass_parser` (`regex`|`llm`, default
        `regex`), `--claim_model`, `--workers`, `--uri_resolve_method`
        (`pdfium2`|`none`, default `pdfium2`).
    -   `scripts/pdf_to_markdown.py`: `--input`, `--output`, optional
        `--exclude_ranges`, `--uri_resolve_method` (`pdfium2`|`none`, default
        `pdfium2`).
-   The `--parse_model`, `--compare_model`, `--dataclass_model` and
    `--claim_model` flags only matter with the Antigravity Language Server; in
    DSH they are not used (the agent does those steps).
