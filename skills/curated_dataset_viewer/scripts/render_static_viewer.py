#!/usr/bin/env python3
"""Render curated datasets as a standalone interactive HTML table.

DSH fallback for the Antigravity dataset_viewer sidecar. Accepts one or more
JSON files (a record list, or a {"status": "...", "answer": [...]} wrapper) and
writes one self-contained HTML page with tabs per dataset, search, sorting,
provenance quotes and CSV export. No network access, no third-party packages.

Usage:
  python render_static_viewer.py --data curation_outputs/*.json
  python render_static_viewer.py --data curated_dataset.json --out viewer.html
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from typing import Any

HIDDEN_KEYS = {"provenance"}


def load_records(path: str) -> tuple[Any, list[dict]]:
    with open(path, "r", encoding="utf-8") as handle:
        payload = json.load(handle)
    status = None
    if isinstance(payload, dict):
        status = payload.get("status")
        records = payload.get("answer")
        if records is None:
            records = payload.get("records")
        if records is None:
            records = [payload]
    else:
        records = payload
    if not isinstance(records, list):
        raise ValueError("expected a JSON list or an object with an 'answer' list")
    return status, [item if isinstance(item, dict) else {"value": item} for item in records]


def columns_for(records: list[dict]) -> list[str]:
    columns: list[str] = []
    for record in records:
        for key in record:
            if key not in HIDDEN_KEYS and key not in columns:
                columns.append(key)
    return columns


def provenance_text(record: dict) -> str:
    provenance = record.get("provenance")
    if isinstance(provenance, list):
        provenance = next((item for item in provenance if isinstance(item, dict)), None)
    if not isinstance(provenance, dict):
        flat = record.get("verbatim_source_text")
        return str(flat) if flat else ""
    parts = []
    for key in ("paper_id", "file_path", "page_number", "row_anchor", "target_text", "verbatim_source_text"):
        value = provenance.get(key)
        if value not in (None, ""):
            parts.append(str(value))
    fields = provenance.get("fields")
    if isinstance(fields, dict):
        for name, entry in fields.items():
            if isinstance(entry, dict) and entry.get("target_text"):
                parts.append(str(name) + ": " + str(entry["target_text"]))
    locator = provenance.get("table_locator")
    if isinstance(locator, dict):
        label = ", ".join(str(locator.get(k)) for k in ("sheet_name", "row_index") if locator.get(k) is not None)
        if label:
            parts.append("table: " + label)
    return " | ".join(parts)


def cell_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def build_payload(files: list[str]) -> dict:
    datasets = []
    for path in files:
        try:
            status, records = load_records(path)
        except Exception as exc:  # noqa: BLE001 - report per file and continue
            print("[warn] skip " + path + ": " + str(exc), file=sys.stderr)
            continue
        rows = []
        for record in records:
            row = {key: cell_text(value) for key, value in record.items() if key not in HIDDEN_KEYS}
            row["_provenance"] = provenance_text(record)
            rows.append(row)
        datasets.append(
            {
                "file": os.path.basename(path),
                "status": status,
                "columns": columns_for(records),
                "rows": rows,
            }
        )
    return {"datasets": datasets}


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Curated dataset</title>
<style>
:root{--bg:#0f172a;--panel:#1e293b;--line:#334155;--text:#e2e8f0;--muted:#94a3b8;--accent:#38bdf8}
*{box-sizing:border-box}body{margin:0;font:14px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;background:var(--bg);color:var(--text)}
header{padding:16px 22px;border-bottom:1px solid var(--line);display:flex;gap:16px;align-items:baseline;flex-wrap:wrap}
h1{font-size:18px;margin:0}.meta{color:var(--muted)}
.tabs{display:flex;gap:6px;padding:10px 22px 0;flex-wrap:wrap}
.tab{background:transparent;border:1px solid var(--line);color:var(--muted);padding:6px 14px;border-radius:8px 8px 0 0;cursor:pointer}
.tab.active{color:var(--text);background:var(--panel);border-bottom-color:var(--panel)}
.panel{display:none;padding:12px 22px 40px}.panel.active{display:block}
.toolbar{display:flex;gap:10px;margin:8px 0 12px;flex-wrap:wrap;align-items:center}
input[type=search]{background:var(--panel);border:1px solid var(--line);color:var(--text);padding:7px 10px;border-radius:8px;min-width:300px}
button{background:var(--panel);border:1px solid var(--line);color:var(--text);padding:6px 12px;border-radius:8px;cursor:pointer}
.wrap{overflow:auto;max-height:72vh;border:1px solid var(--line);border-radius:10px}
table{border-collapse:collapse;font-size:13px;width:100%}
th,td{border-bottom:1px solid var(--line);padding:6px 9px;text-align:left;vertical-align:top;white-space:nowrap}
td.wrapcell{white-space:normal;max-width:420px}
th{position:sticky;top:0;background:#172033;color:var(--muted);font-weight:600;cursor:pointer;user-select:none}
tbody tr:hover{background:#172033}
.pill{display:inline-block;background:rgba(56,189,248,.15);color:var(--accent);padding:2px 8px;border-radius:999px;font-size:11px}
details summary{cursor:pointer;color:var(--accent)}
.empty{color:var(--muted);padding:24px 0}
</style>
</head>
<body>
<header><h1>Curated dataset</h1><span class="meta" id="meta"></span></header>
<div class="tabs" id="tabs"></div>
<div id="panels"></div>
<script>
const DATA = __DATA__;
if (!DATA.datasets.length) {
  document.getElementById('meta').textContent = 'No readable dataset JSON files.';
}
DATA.datasets.forEach((ds, index) => {
  const tab = document.createElement('button');
  tab.className = 'tab' + (index === 0 ? ' active' : '');
  tab.textContent = ds.file;
  tab.dataset.tab = 'ds-' + index;
  document.getElementById('tabs').appendChild(tab);

  const panel = document.createElement('section');
  panel.className = 'panel' + (index === 0 ? ' active' : '');
  panel.id = 'panel-ds-' + index;
  const status = ds.status ? 'status: ' + ds.status + ' · ' : '';
  panel.innerHTML = '<div class="toolbar"><input type="search" placeholder="Filter rows...">' +
    '<button data-csv="' + index + '">Export CSV</button>' +
    '<span class="meta">' + status + ds.rows.length + ' records</span></div>' +
    '<div class="wrap"><table><thead><tr></tr></thead><tbody></tbody></table></div>';
  document.getElementById('panels').appendChild(panel);

  const state = {rows: ds.rows.slice(), key: ds.columns[0] || '', dir: 1, q: '', csv: index};
  const head = panel.querySelector('thead tr');
  ds.columns.forEach(col => {
    const th = document.createElement('th');
    th.textContent = col;
    th.dataset.key = col;
    th.addEventListener('click', () => {
      state.dir = state.key === col ? -state.dir : 1;
      state.key = col;
      draw(panel, ds, state);
    });
    head.appendChild(th);
  });
  const sourceTh = document.createElement('th');
  sourceTh.textContent = 'Source';
  head.appendChild(sourceTh);

  const input = panel.querySelector('input');
  input.addEventListener('input', () => { state.q = input.value.toLowerCase(); draw(panel, ds, state); });
  panel.querySelector('button').addEventListener('click', () => exportCsv(ds));
  draw(panel, ds, state);
});
document.getElementById('tabs').addEventListener('click', event => {
  const tab = event.target.closest('.tab');
  if (!tab) return;
  document.querySelectorAll('.tab').forEach(t => t.classList.toggle('active', t === tab));
  document.querySelectorAll('.panel').forEach(p => p.classList.toggle('active', p.id === 'panel-' + tab.dataset.tab));
});
function esc(value) {
  return String(value ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}
function draw(panel, ds, state) {
  const rows = state.rows.filter(row => !state.q || Object.values(row).some(v => String(v).toLowerCase().includes(state.q)));
  rows.sort((a, b) => {
    const x = String(a[state.key] ?? '').toLowerCase(), y = String(b[state.key] ?? '').toLowerCase();
    const n = parseFloat(x), m = parseFloat(y);
    const cmp = (!isNaN(n) && !isNaN(m) && x.trim() !== '' && y.trim() !== '') ? n - m : x.localeCompare(y);
    return cmp * state.dir;
  });
  const tbody = panel.querySelector('tbody');
  if (!rows.length) { tbody.innerHTML = '<tr><td class="empty" colspan="' + (ds.columns.length + 1) + '">No rows.</td></tr>'; return; }
  tbody.innerHTML = rows.map(row => '<tr>' + ds.columns.map(col => {
    const value = row[col] ?? '';
    const long = String(value).length > 80;
    return '<td class="' + (long ? 'wrapcell' : '') + '">' + esc(value) + '</td>';
  }).join('') + '<td class="wrapcell">' + (row._provenance
    ? '<details><summary>quote</summary>' + esc(row._provenance) + '</details>'
    : '<span class="pill">none</span>') + '</td></tr>').join('');
  document.getElementById('meta').textContent = ds.rows.length + ' records in ' + ds.file;
}
function exportCsv(ds) {
  const quote = v => '"' + String(v ?? '').replace(/"/g, '""') + '"';
  const header = ds.columns.concat(['_provenance']);
  const lines = [header.map(quote).join(',')];
  ds.rows.forEach(row => lines.push(header.map(key => quote(row[key])).join(',')));
  const url = URL.createObjectURL(new Blob([lines.join(String.fromCharCode(10))], {type: 'text/csv;charset=utf-8'}));
  const link = document.createElement('a');
  link.href = url;
  link.download = ds.file.replace(/\.[^.]+$/, '') + '.csv';
  link.click();
  URL.revokeObjectURL(url);
}
</script>
</body>
</html>
"""


def render(payload: dict) -> str:
    data = json.dumps(payload, ensure_ascii=False)
    data = data.replace("</", "<" + chr(92) + "/")
    return TEMPLATE.replace("__DATA__", data)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render curated dataset JSON files as one standalone HTML table.")
    parser.add_argument("--data", nargs="+", required=True, help="Dataset JSON file(s); globs are expanded.")
    parser.add_argument("--out", default=None, help="Output HTML path (default: sibling of the first input).")
    args = parser.parse_args(argv)

    files: list[str] = []
    for pattern in args.data:
        matches = sorted(glob.glob(pattern)) or [pattern]
        files.extend(matches)
    if not files:
        print("[error] no input files", file=sys.stderr)
        return 2
    payload = build_payload(files)
    if not payload["datasets"]:
        print("[error] no readable datasets", file=sys.stderr)
        return 2
    out_path = args.out or os.path.join(os.path.dirname(os.path.abspath(files[0])), "dataset_viewer.html")
    with open(out_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(render(payload))
    total = sum(len(item["rows"]) for item in payload["datasets"])
    print("[ok] wrote " + out_path + " (" + str(len(payload["datasets"])) + " datasets, " + str(total) + " records)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
