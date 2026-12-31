#!/usr/bin/env python3
"""GSC Insights - find keyword opportunities in Search Console exports.

Designed by Asad Sharif
"""
import argparse
import csv
import sys
from collections import defaultdict
from statistics import median

COLUMNS = {
    "query": ("query", "top queries", "queries"),
    "page": ("page", "top pages", "pages", "landing page"),
    "clicks": ("clicks",), "impressions": ("impressions",), "position": ("position", "average position"),
}
MIN_PEERS = 5


def number(text):
    return float((text or "0").replace(",", "").replace("%", "").strip() or 0)


def read_rows(path):
    """Read a Search Console CSV that has queries, and optionally pages."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        names = {(n or "").strip().lower(): n for n in reader.fieldnames or []}
        cols = {k: next((names[a] for a in v if a in names), None) for k, v in COLUMNS.items()}
        missing = [k for k in ("query", "clicks", "impressions", "position") if not cols[k]]
        if missing:
            raise ValueError(f"missing column(s): {', '.join(missing)}")
        rows = []
        for r in reader:
            row = {"query": r[cols["query"]], "page": r[cols["page"]] if cols["page"] else "",
                   "clicks": number(r[cols["clicks"]]), "impressions": number(r[cols["impressions"]]),
                   "position": number(r[cols["position"]])}
            if row["impressions"] > 0:
                row["ctr"] = row["clicks"] / row["impressions"]
                rows.append(row)
    return rows


def striking_distance(rows, min_impressions, low=4, high=20):
    """Queries just below the top results."""
    found = [r for r in rows if low <= r["position"] <= high and r["impressions"] >= min_impressions]
    return sorted(found, key=lambda r: -r["impressions"])


def low_ctr(rows, min_impressions, max_position=10):
    """Queries with under half the median CTR of this site's other queries at that position."""
    buckets = defaultdict(list)
    for r in rows:
        if r["impressions"] >= min_impressions and r["position"] <= max_position:
            buckets[round(r["position"])].append(r)
    found = []
    for group in buckets.values():
        if len(group) < MIN_PEERS:
            continue
        typical = median(r["ctr"] for r in group)
        for r in group:
            if r["ctr"] < typical / 2:
                missed = round((typical - r["ctr"]) * r["impressions"])
                found.append({**r, "typical_ctr": typical, "missed_clicks": missed})
    return sorted(found, key=lambda r: -r["missed_clicks"])


def cannibalization(rows, min_impressions, min_share=0.2):
    """Queries where two or more pages each get a real share of impressions."""
    groups = defaultdict(list)
    for r in rows:
        if r["page"]:
            groups[r["query"]].append(r)
    found = []
    for group in groups.values():
        total = sum(r["impressions"] for r in group)
        competing = [r for r in group if r["impressions"] / total >= min_share]
        if total >= min_impressions and len({r["page"] for r in competing}) > 1:
            found.append((total, sorted(competing, key=lambda r: -r["impressions"])))
    return [r for _, g in sorted(found, key=lambda x: -x[0]) for r in g]


def write_report(sections, path):
    fields = ["report", "query", "page", "clicks", "impressions", "ctr", "position",
              "typical_ctr", "missed_clicks"]

    def safe(v):
        return "'" + v if isinstance(v, str) and v.startswith(("=", "+", "-", "@")) else v

    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields, restval="")
        w.writeheader()
        for name, rows in sections.items():
            for r in rows:
                out = {k: round(v, 4) if isinstance(v, float) else safe(v) for k, v in r.items()}
                w.writerow({"report": name, **out})


def main():
    p = argparse.ArgumentParser(description="Find keyword opportunities in a Search Console CSV.")
    p.add_argument("csv", help="CSV with query, clicks, impressions, position (page optional)")
    p.add_argument("-m", "--min-impressions", type=int, default=100)
    p.add_argument("--exclude", action="append", default=[], metavar="WORD",
                   help="skip queries containing this word, e.g. your brand (repeatable)")
    p.add_argument("-o", "--output", default="gsc_report.csv")
    args = p.parse_args()
    try:
        rows = read_rows(args.csv)
    except (OSError, ValueError) as exc:
        sys.exit(f"Error: {exc}")
    skip = [w.lower() for w in args.exclude]
    rows = [r for r in rows if not any(w in r["query"].lower() for w in skip)]
    sections = {"striking distance": striking_distance(rows, args.min_impressions),
                "low CTR": low_ctr(rows, args.min_impressions),
                "cannibalization": cannibalization(rows, args.min_impressions)}
    print(f"Rows analyzed: {len(rows)}")
    for name, found in sections.items():
        print(f"\n{name.upper()} ({len(found)} rows)")
        for r in found[:10]:
            print(f"  pos {r['position']:>5.1f}  impr {r['impressions']:>7.0f}  "
                  f"ctr {r['ctr']:>6.1%}  {r['query']}  {r['page']}".rstrip())
    if not any(r["page"] for r in rows):
        print("\nNo page column, so cannibalization was not checked.")
    write_report(sections, args.output)
    print(f"\nReport saved to {args.output}")


if __name__ == "__main__":
    main()
