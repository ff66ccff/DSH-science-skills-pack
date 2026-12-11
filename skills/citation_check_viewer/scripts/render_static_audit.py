#!/usr/bin/env python3
"""Render a self-contained HTML report for a citation audit.

DSH fallback for the Antigravity citations_viewer_mcp sidecar viewer. Reads
extraction.json, verification.json and (optionally) fact_check.json from an
audit directory and writes one standalone audit.html with a Bibliography tab
and a Claims tab. No network access and no third-party dependencies.

Usage:
  python render_static_audit.py --dir artifacts/citation-check
  python render_static_audit.py --dir . --out .custom.html
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any

STATUS_ORDER = ["CORRECT", "MINOR_INCONSISTENCY", "MAJOR_INCONSISTENCY", "SKIPPED"]
VERDICT_ORDER = ["SUPPORTED", "INCONCLUSIVE", "NO_FULLTEXT"]


def load_json(path: str) -> Any:
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def as_list(value: Any) -> list:
    return value if isinstance(value, list) else []


def author_names(authors: Any) -> str:
    if not isinstance(authors, list):
        return ""
    names = []
    for entry in authors:
        if isinstance(entry, list) and len(entry) >= 2:
            names.append(str(entry[1]))
        elif isinstance(entry, str):
            names.append(entry)
    return ", ".join(names)


def ref_number(ref_id: str) -> int:
    tail = ref_id.split("-")[-1]
    return int(tail) if tail.isdigit() else 10 ** 9


def build_rows(extraction: Any, verification: Any, fact_check: Any) -> tuple[list[dict], list[dict]]:
    refs: dict[str, dict] = {}
    for ref in as_list((extraction or {}).get("references")):
        if isinstance(ref, dict) and ref.get("id"):
            refs[str(ref["id"])] = dict(ref)
    for entry in as_list(verification):
        if not isinstance(entry, dict):
            continue
        ref_id = str(entry.get("ref_id") or "")
        if not ref_id:
            continue
        ref = refs.setdefault(ref_id, {"id": ref_id})
        ref["_verification"] = entry

    bib_rows = []
    for ref_id in sorted(refs, key=ref_number):
        ref = refs[ref_id]
        verification = ref.get("_verification") or {}
        matches = verification.get("matched_fields") or {}
        title = ref.get("title") or (matches.get("title") or {}).get("found") or ""
        authors = author_names(ref.get("authors")) or author_names((matches.get("authors") or {}).get("found"))
        bib_rows.append(
            {
                "ref_id": ref_id,
                "status": verification.get("status") or "UNVERIFIED",
                "title": title,
                "authors": authors,
                "year": ref.get("year") or "",
                "journal": ref.get("journal") or "",
                "doi": ref.get("doi") or "",
                "source": verification.get("matched_source") or "",
                "fulltext": verification.get("fulltext_source") or "",
                "discrepancies": "; ".join(as_list(verification.get("discrepancies"))),
            }
        )

    claims = []
    for entry in as_list(fact_check):
        if not isinstance(entry, dict):
            continue
        evidence = entry.get("evidence")
        if isinstance(evidence, list):
            evidence = "\n".join(str(item) for item in evidence)
        claims.append(
            {
                "ref_id": entry.get("ref_id") or "",
                "claim": entry.get("claim") or "",
                "verdict": entry.get("verdict") or "",
                "evidence": evidence or "",
                "rationale": entry.get("rationale") or "",
            }
        )
    return bib_rows, claims


def ordered_counts(rows: list[dict], key: str, order: list[str]) -> list[tuple[str, int]]:
    counts: dict[str, int] = {}
    for row in rows:
        counts[row[key]] = counts.get(row[key], 0) + 1
    keys = [item for item in order if item in counts] + sorted(item for item in counts if item not in order)
    return [(item, counts[item]) for item in keys]


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Citation audit</title>
<style>
:root{--bg:#0f172a;--panel:#1e293b;--line:#334155;--text:#e2e8f0;--muted:#94a3b8;--accent:#38bdf8;
--ok:#22c55e;--warn:#f59e0b;--bad:#ef4444}
*{box-sizing:border-box}body{margin:0;font:14px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;background:var(--bg);color:var(--text)}
header{padding:18px 22px;border-bottom:1px solid var(--line);display:flex;gap:18px;align-items:baseline;flex-wrap:wrap}
h1{font-size:18px;margin:0}
.cards{display:flex;gap:10px;flex-wrap:wrap;padding:14px 22px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:8px 12px;min-width:110px}
.card b{display:block;font-size:20px}
.card span{color:var(--muted);font-size:12px}
.tabs{display:flex;gap:6px;padding:0 22px}
.tab{background:transparent;border:1px solid var(--line);color:var(--muted);padding:6px 14px;border-radius:8px 8px 0 0;cursor:pointer}
.tab.active{color:var(--text);background:var(--panel);border-bottom-color:var(--panel)}
.panel{display:none;padding:12px 22px 40px}.panel.active{display:block}
.toolbar{display:flex;gap:10px;margin:8px 0 12px;flex-wrap:wrap;align-items:center}
input[type=search]{background:var(--panel);border:1px solid var(--line);color:var(--text);padding:7px 10px;border-radius:8px;min-width:280px}
button{background:var(--panel);border:1px solid var(--line);color:var(--text);padding:6px 12px;border-radius:8px;cursor:pointer}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{border-bottom:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top}
th{color:var(--muted);font-weight:600;cursor:pointer;white-space:nowrap;user-select:none}
tbody tr:hover{background:#172033}
.badge{display:inline-block;padding:2px 8px;border-radius:999px;font-size:11px;font-weight:700;white-space:nowrap}
.SUPPORTED,.CORRECT{background:rgba(34,197,94,.15);color:var(--ok)}
.INCONCLUSIVE,.MINOR_INCONSISTENCY{background:rgba(245,158,11,.15);color:var(--warn)}
.MAJOR_INCONSISTENCY{background:rgba(239,68,68,.15);color:var(--bad)}
.NO_FULLTEXT,.SKIPPED,.UNVERIFIED{background:rgba(100,116,139,.2);color:var(--muted)}
.quote{white-space:pre-wrap;color:var(--muted);max-width:520px}
.empty{color:var(--muted);padding:24px 0}
</style>
</head>
<body>
<header><h1>Citation audit</h1><span id="source"></span><span id="manuscript"></span></header>
<div class="cards" id="cards"></div>
<div class="tabs">
  <button class="tab active" data-tab="bib">Bibliography</button>
  <button class="tab" data-tab="claims">Claims</button>
</div>
<section class="panel active" id="panel-bib">
  <div class="toolbar">
    <input type="search" id="bibSearch" placeholder="Filter references (title, author, DOI, status...)">
    <button id="bibCsv">Export CSV</button>
    <span id="bibCount" class="empty"></span>
  </div>
  <table><thead><tr>
    <th data-key="ref_id">ID</th><th data-key="status">Status</th><th data-key="title">Title</th>
    <th data-key="authors">Authors</th><th data-key="year">Year</th><th data-key="journal">Venue</th>
    <th data-key="doi">DOI</th><th data-key="source">Matched via</th><th data-key="discrepancies">Discrepancies</th>
  </tr></thead><tbody></tbody></table>
</section>
<section class="panel" id="panel-claims">
  <div class="toolbar">
    <input type="search" id="claimSearch" placeholder="Filter claims (text, reference, verdict...)">
    <span id="claimCount" class="empty"></span>
  </div>
  <table><thead><tr>
    <th data-key="ref_id">Ref</th><th data-key="verdict">Verdict</th><th data-key="claim">Claim</th>
    <th data-key="evidence">Evidence</th><th data-key="rationale">Rationale</th>
  </tr></thead><tbody></tbody></table>
</section>
<script>
const DATA = __DATA__;
document.getElementById('source').textContent = DATA.bibliography.length + ' references';
document.getElementById('manuscript').textContent = DATA.manuscript ? 'manuscript: ' + DATA.manuscript : '';
const cards = document.getElementById('cards');
DATA.statusCounts.forEach(([label, count]) => {
  const el = document.createElement('div'); el.className = 'card';
  el.innerHTML = '<b>' + count + '</b><span>' + label.replaceAll('_', ' ').toLowerCase() + '</span>';
  cards.appendChild(el);
});
if (DATA.claims.length) {
  const el = document.createElement('div'); el.className = 'card';
  el.innerHTML = '<b>' + DATA.claims.length + '</b><span>claims checked</span>'; cards.appendChild(el);
  DATA.verdictCounts.forEach(([label, count]) => {
    const v = document.createElement('div'); v.className = 'card';
    v.innerHTML = '<b>' + count + '</b><span>' + label.replaceAll('_', ' ').toLowerCase() + '</span>';
    cards.appendChild(v);
  });
}
function esc(value) {
  return String(value ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}
function badge(value) {
  return '<span class="badge ' + esc(value) + '">' + esc(String(value).replaceAll('_', ' ')) + '</span>';
}
const STATE = {bib: {rows: DATA.bibliography.slice(), key: 'ref_id', dir: 1, q: ''},
  claims: {rows: DATA.claims.slice(), key: 'ref_id', dir: 1, q: ''}};
function draw(kind) {
  const s = STATE[kind];
  const q = s.q.toLowerCase();
  const rows = s.rows.filter(r => !q || Object.values(r).some(v => String(v).toLowerCase().includes(q)));
  rows.sort((a, b) => {
    const x = String(a[s.key] ?? '').toLowerCase(), y = String(b[s.key] ?? '').toLowerCase();
    const n = parseFloat(x), m = parseFloat(y);
    const cmp = (!isNaN(n) && !isNaN(m) && s.key === 'ref_id') ? n - m : x.localeCompare(y);
    return cmp * s.dir;
  });
  const tbody = document.querySelector('#panel-' + kind + ' tbody');
  if (!rows.length) { tbody.innerHTML = '<tr><td colspan="9" class="empty">No rows.</td></tr>'; }
  else if (kind === 'bib') {
    tbody.innerHTML = rows.map(r => '<tr><td>' + esc(r.ref_id) + '</td><td>' + badge(r.status) +
      '</td><td>' + esc(r.title) + '</td><td>' + esc(r.authors) + '</td><td>' + esc(r.year) +
      '</td><td>' + esc(r.journal) + '</td><td>' + esc(r.doi) + '</td><td>' + esc(r.source) +
      '</td><td>' + esc(r.discrepancies) + '</td></tr>').join('');
  } else {
    tbody.innerHTML = rows.map(r => '<tr><td>' + esc(r.ref_id) + '</td><td>' + badge(r.verdict) +
      '</td><td class="quote">' + esc(r.claim) + '</td><td class="quote">' + esc(r.evidence) +
      '</td><td class="quote">' + esc(r.rationale) + '</td></tr>').join('');
  }
  const counter = document.getElementById(kind === 'bib' ? 'bibCount' : 'claimCount');
  if (counter) counter.textContent = rows.length + ' shown';
}
document.querySelectorAll('.tab').forEach(tab => tab.addEventListener('click', () => {
  document.querySelectorAll('.tab').forEach(t => t.classList.toggle('active', t === tab));
  document.querySelectorAll('.panel').forEach(p => p.classList.toggle('active', p.id === 'panel-' + tab.dataset.tab));
}));
document.querySelectorAll('th[data-key]').forEach(th => th.addEventListener('click', () => {
  const kind = th.closest('.panel').id.endsWith('bib') ? 'bib' : 'claims';
  const s = STATE[kind];
  s.dir = s.key === th.dataset.key ? -s.dir : 1;
  s.key = th.dataset.key;
  draw(kind);
}));
document.getElementById('bibSearch').addEventListener('input', e => { STATE.bib.q = e.target.value; draw('bib'); });
document.getElementById('claimSearch').addEventListener('input', e => { STATE.claims.q = e.target.value; draw('claims'); });
document.getElementById('bibCsv').addEventListener('click', () => {
  const keys = ['ref_id','status','title','authors','year','journal','doi','source','discrepancies'];
  const quote = v => '"' + String(v ?? '').replace(/"/g, '""') + '"';
  const csv = [keys.join(',')].concat(STATE.bib.rows.map(r => keys.map(k => quote(r[k])).join(','))).join(String.fromCharCode(10));
  const url = URL.createObjectURL(new Blob([csv], {type: 'text/csv;charset=utf-8'}));
  const a = document.createElement('a'); a.href = url; a.download = 'citation_audit.csv'; a.click();
  URL.revokeObjectURL(url);
});
draw('bib'); draw('claims');
</script>
</body>
</html>
"""


def render(bib_rows: list[dict], claims: list[dict], manuscript: str | None) -> str:
    payload = {
        "bibliography": bib_rows,
        "claims": claims,
        "statusCounts": ordered_counts(bib_rows, "status", STATUS_ORDER),
        "verdictCounts": ordered_counts(claims, "verdict", VERDICT_ORDER),
        "manuscript": os.path.basename(manuscript) if manuscript else None,
    }
    data = json.dumps(payload, ensure_ascii=False)
    data = data.replace("</", "<" + chr(92) + "/")
    return TEMPLATE.replace("__DATA__", data)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render a standalone HTML citation-audit report.")
    parser.add_argument("--dir", default=".", help="Audit directory (default: current directory).")
    parser.add_argument("--out", default=None, help="Output HTML path (default: <dir>/audit.html).")
    parser.add_argument("--extraction", default="extraction.json", help="Extraction JSON file name.")
    parser.add_argument("--verification", default="verification.json", help="Verification JSON file name.")
    parser.add_argument("--fact-check", default="fact_check.json", help="Optional fact-check JSON file name.")
    args = parser.parse_args(argv)

    extraction = load_json(os.path.join(args.dir, args.extraction))
    if extraction is None:
        print("[error] " + os.path.join(args.dir, args.extraction) + " not found", file=sys.stderr)
        return 2
    verification = load_json(os.path.join(args.dir, args.verification))
    if verification is None:
        print("[warn] " + os.path.join(args.dir, args.verification) + " not found; statuses will show as UNVERIFIED", file=sys.stderr)
    fact_check = load_json(os.path.join(args.dir, args.fact_check))

    manuscript = None
    for name in ("manuscript.pdf", "manuscript.md"):
        candidate = os.path.join(args.dir, name)
        if os.path.exists(candidate):
            manuscript = candidate
            break

    bib_rows, claims = build_rows(extraction, verification, fact_check)
    out_path = args.out or os.path.join(args.dir, "audit.html")
    with open(out_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(render(bib_rows, claims, manuscript))
    print("[ok] wrote " + out_path + " (" + str(len(bib_rows)) + " references, " + str(len(claims)) + " claims)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
