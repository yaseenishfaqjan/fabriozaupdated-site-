"""
Fabrioza daily SEO pull. Writes one dated markdown report.

    python -I tools/seo-daily.py            # write today's report
    python -I tools/seo-daily.py --check    # setup status only, no report file

Reads nothing from the repo and writes no secrets. Every source degrades on
its own: a report is still produced for whatever IS connected, with the
missing ones listed as one-time setup actions rather than as failures. See
tools/seo_sources.py for why each source authenticates differently.
"""

import sys
import pathlib
import datetime as _dt

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import seo_sources as S  # noqa: E402

OUT_DIR = pathlib.Path("C:/Users/PCL/Documents/fabrioza-reports")


def table(rows):
    if not rows:
        return "_no rows returned_\n"
    cols = list(rows[0].keys())
    out = ["| " + " | ".join(cols) + " |",
           "|" + "|".join(["---"] * len(cols)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(r.get(c, "")) for c in cols) + " |")
    return "\n".join(out) + "\n"


def main():
    check_only = "--check" in sys.argv
    today = _dt.date.today().isoformat()

    results = []
    for name, fn in S.ALL:
        try:
            results.append(fn())
        except Exception as e:
            # A source that throws must not take the whole report with it.
            results.append(S.Result(name, False, note=f"crashed: {type(e).__name__}: {e}"))

    live = [r for r in results if r.ok]
    todo = [r for r in results if not r.ok]

    print(f"connected: {len(live)}/4")
    for r in results:
        print(f"  {'OK  ' if r.ok else 'WAIT'} {r.source:16} {r.note}")
        if r.action:
            print(f"       -> {r.action}")

    if check_only:
        return 0

    parts = [f"# Fabrioza SEO — {today}", "",
             f"Sources connected: **{len(live)} of 4**", ""]

    for r in live:
        parts += [f"## {r.source}", f"_{r.note}_", "", table(r.rows), ""]

    if todo:
        parts += ["## Not connected yet", "",
                  "These need a one-time action. Until then this report is "
                  "partial, and that is deliberate — a partial report beats "
                  "no report.", ""]
        for r in todo:
            parts.append(f"- **{r.source}** — {r.note}")
            if r.action:
                parts.append(f"  - {r.action}")
        parts.append("")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / f"fabrioza-seo-{today}.md"
    path.write_text("\n".join(parts), encoding="utf-8")
    print(f"\nreport: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
