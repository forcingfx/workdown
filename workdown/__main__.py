"""python -m workdown FILE.wd [...]: parse each file and report what it read.

--json prints the parsed sessions instead of the summary.
"""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

from .parser import Entry, Group, Note, parse


def summary(path: Path, sent: dt.date) -> tuple[str, int, int]:
    s = parse(path.read_text(encoding="utf-8"), sent)
    out = [f"== {path}  date={s.date}  name={s.name!r}"]
    ok = bad = 0

    def show(e: Entry, pad: str) -> None:
        tags = f" [{', '.join(e.tags)}]" if e.tags else ""
        work = [x for x in e.sets if not x.warmup]
        bits = []
        for x in work:
            b = []
            if x.bodyweight:
                b.append("BW" + (f"+{x.load_kg:g}" if x.load_kg else ""))
            elif x.load_kg is not None:
                b.append(f"{x.implements}x{x.load_kg:g}kg" if x.implements > 1 else f"{x.load_kg:g}kg")
            if x.reps is not None:
                b.append(f"{x.reps}r" + ("F" if x.failure else "") + ("D" if x.drop else ""))
            if x.distance_m is not None:
                b.append(f"{x.distance_m:g}m")
            if x.time_s is not None:
                b.append(f"{x.time_s:g}s")
            if x.cal is not None:
                b.append(f"{x.cal:g}cal")
            if x.repeats > 1:
                b.append(f"x{x.repeats}")
            bits.append(" ".join(b))
        extra = []
        if e.target:
            extra.append("@" + ",".join(e.target))
        if e.result:
            extra.append("=" + e.result)
        if e.rest_s:
            extra.append(f"rest {e.rest_s:g}s")
        out.append(f"{pad}ok  L{e.line:<3} {e.type:<8} {e.name}{tags}: {' | '.join(bits)} {' '.join(extra)}".rstrip())

    for it in s.items:
        if isinstance(it, Entry):
            show(it, "  "); ok += 1
        elif isinstance(it, Group):
            out.append(f"  ok  L{it.line:<3} group    {it.label} {('= ' + it.result) if it.result else ''}")
            for e in it.entries:
                show(e, "    "); ok += 1
        elif isinstance(it, Note) and it.flag:
            out.append(f"  ??  L{it.line:<3} {it.text!r}  -> {it.flag}"); bad += 1
    return "\n".join(out), ok, bad


def main() -> None:
    ap = argparse.ArgumentParser(prog="workdown")
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--sent", type=dt.date.fromisoformat, default=dt.date.today())
    a = ap.parse_args()
    if a.json:
        print(json.dumps([parse(p.read_text(encoding="utf-8"), a.sent).to_dict() for p in a.files],
                         indent=1, default=str))
        return
    tot_ok = tot_bad = 0
    for p in a.files:
        text, ok, bad = summary(p, a.sent)
        print(text, f"\n  -> {ok} read, {bad} flagged\n")
        tot_ok += ok; tot_bad += bad
    print(f"TOTAL {tot_ok} lines read, {tot_bad} flagged")
    sys.exit(1 if tot_bad else 0)


if __name__ == "__main__":
    main()
