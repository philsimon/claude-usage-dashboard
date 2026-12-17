"""Aggregate Claude Code transcript usage into hourly rows by model and project.

Usage: claude-usage-build.py <rows+meta.json> [<one-record-per-line.json>]

Reads ~/.claude/projects/**/*.jsonl, de-duplicates assistant messages by
(message id, request id), and groups by local date, hour, model, and project.
"""
import json, os, glob, sys
from datetime import datetime, timezone
from collections import defaultdict

root = os.path.expanduser("~/.claude/projects")
best = {}  # (msg id, request id) -> record with the largest output
first_seen = {}  # session -> earliest timestamp
for path in glob.glob(root + "/**/*.jsonl", recursive=True):
    try:
        fh = open(path, encoding="utf-8", errors="replace")
    except OSError:
        continue
    with fh:
        for line in fh:
            if '"usage"' not in line:
                continue
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("type") != "assistant":
                continue
            m = d.get("message") or {}
            u = m.get("usage")
            model = m.get("model")
            ts = d.get("timestamp")
            if not u or not model or not ts or model.startswith("<"):
                continue
            key = (m.get("id") or d.get("uuid"), d.get("requestId"))
            out = u.get("output_tokens", 0) or 0
            old = best.get(key)
            if old is None or out >= old["out"]:
                best[key] = {
                    "ts": ts, "model": model, "sid": d.get("sessionId"),
                    "cwd": d.get("cwd") or "", "inp": u.get("input_tokens", 0) or 0,
                    "out": out, "cr": u.get("cache_read_input_tokens", 0) or 0,
                    "cc": u.get("cache_creation_input_tokens", 0) or 0,
                }
for r in best.values():
    t = datetime.fromisoformat(r["ts"].replace("Z", "+00:00")).astimezone()
    r["t"] = t
    s = r["sid"]
    if s and (s not in first_seen or t < first_seen[s]):
        first_seen[s] = t

def project(cwd):
    p = cwd.rstrip("/")
    home = os.path.expanduser("~")
    if p == home:
        return "Home folder"
    return os.path.basename(p) or "Other"

agg = defaultdict(lambda: [0, 0, 0, 0, 0, 0])
for r in best.values():
    t = r["t"]
    k = (t.strftime("%Y-%m-%d"), t.hour, r["model"], project(r["cwd"]))
    a = agg[k]
    a[0] += r["inp"]; a[1] += r["out"]; a[2] += r["cr"]; a[3] += r["cc"]; a[4] += 1
    if r["sid"] and first_seen.get(r["sid"]) == t and t.hour == k[1]:
        a[5] += 1
rows = [
    {"date": k[0], "hour": k[1], "model": k[2], "project": k[3],
     "input_tokens": a[0], "output_tokens": a[1], "cache_read_tokens": a[2],
     "cache_write_tokens": a[3], "messages": a[4], "new_sessions": a[5]}
    for k, a in sorted(agg.items())
]
code = open(__file__).read()
meta = [
    {"label": "build.py", "value": code, "type": "code", "lang": "python"},
    {"label": "Input", "value": "~/.claude/projects/**/*.jsonl (Claude Code transcripts on this Mac)"},
    {"label": "Built", "value": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
]
out = sys.argv[1]
with open(out, "w") as f:
    json.dump({"rows": rows, "meta": meta}, f, separators=(",", ":"))
if len(sys.argv) > 2:
    with open(sys.argv[2], "w") as f:
        f.write("[\n" + ",\n".join(json.dumps(r, separators=(",", ":")) for r in rows) + "\n]\n")
print(len(best), "messages;", len(rows), "rows;", os.path.getsize(out), "bytes")
print(rows[0]["date"], rows[-1]["date"], sorted({r["model"] for r in rows}))
