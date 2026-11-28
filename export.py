"""Markdown / text / CSV exports and optional chart."""
from __future__ import annotations

import csv
from datetime import datetime

from .storage import EXPORT_DIR
from .summary import compute_summary, render_summary, results_table

FIELDS = ["id", "timestamp", "name", "category", "total", "correct", "percent", "level", "duration_sec"]


def _stamp():
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def export_markdown(results, out_dir=EXPORT_DIR):
    out_dir.mkdir(parents=True, exist_ok=True)
    s = compute_summary(results)
    path = out_dir / f"report_{_stamp()}.md"
    md = ["# Cyber Safety Quiz Report", f"_Generated {datetime.now():%Y-%m-%d %H:%M}_", ""]
    if s["count"]:
        md += [f"- **Attempts:** {s['count']}", f"- **Average:** {s['average_pct']}%", f"- **Trend:** {s['trend']}",
               f"- **Weakest category:** {s['weakest_category']}", "", "## By category", "",
               "| Category | Attempts | Avg |", "|---|---|---|"]
        md += [f"| {c} | {v['attempts']} | {v['avg']}% |" for c, v in s["by_category"].items()]
        md += ["", "## Warnings", ""] + ([f"- {w}" for w in s["warnings"]] or ["- None"])
        md += ["", "## Records", "", "| ID | Name | Category | Score | Level |", "|---|---|---|---|---|"]
        md += [f"| {r['id']} | {r['name']} | {r['category']} | {r['correct']}/{r['total']} ({r['percent']}%) | {r['level']} |" for r in results]
    else:
        md.append("No records.")
    path.write_text("\n".join(md) + "\n", encoding="utf-8")
    return path


def export_text(results, out_dir=EXPORT_DIR):
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"audit_{_stamp()}.txt"
    path.write_text(render_summary(compute_summary(results)) + "\n\n" + results_table(results) + "\n", encoding="utf-8")
    return path


def export_csv(results, out_dir=EXPORT_DIR):
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"results_{_stamp()}.csv"
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(results)
    return path


def export_chart(results, out_dir=EXPORT_DIR):
    """Optional bar chart of average score by category (needs matplotlib)."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return None
    s = compute_summary(results)
    if not s["count"]:
        return None
    out_dir.mkdir(parents=True, exist_ok=True)
    cats = list(s["by_category"])
    plt.figure(figsize=(6, 4))
    plt.bar(cats, [s["by_category"][c]["avg"] for c in cats], color="#2a7de1")
    plt.ylim(0, 100)
    plt.ylabel("Average score (%)")
    plt.title("Cyber Safety Quiz - average by category")
    path = out_dir / f"chart_{_stamp()}.png"
    plt.savefig(path, dpi=120, bbox_inches="tight")
    plt.close()
    return path
