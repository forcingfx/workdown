"""python -m workdown FILE.wd [...]: parse each file and show what it read.

--json prints the parsed sessions instead of the summary.
"""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

from .parser import Line, Side, parse


def show_side(side: Side) -> str:
    out = []
    for s in side.sets:
        b = []
        if s.weight_kg is not None:
            b.append(f"{s.weight_kg:g}kg")
        if s.reps is not None:
            b.append(f"{s.reps}" + (f"-{s.reps_max}" if s.reps_max else "") + "r" + ("F" if s.failure else ""))
        if s.distance_m is not None:
            b.append(f"{s.distance_m:g}" + (f"-{s.distance_max_m:g}" if s.distance_max_m else "") + "m")
        if s.time_s is not None:
            b.append(f"{s.time_s:g}" + (f"-{s.time_max_s:g}" if s.time_max_s else "") + "s")
        if s.cal is not None:
            b.append(f"{s.cal:g}cal")
        out.append(" ".join(b))
    txt = " | ".join(out)
    return txt + (f" @{side.effort}" if side.effort else "")


def show(ln: Line) -> str:
    where = f"L{ln.n:<3}"
    if ln.kind == "flag":
        sug = f"  try: {ln.suggestion}" if ln.suggestion else ""
        return f"  ??  {where} {ln.text.strip()!r} -> {ln.flag}{sug}"
    if ln.kind in ("heading", "block", "result"):
        return f"  --  {where} {ln.kind:<8} {ln.name or ln.note}"
    label = f"{ln.label}: " if ln.label else ""
    parts = []
    if ln.target:
        parts.append("plan " + show_side(ln.target))
    if ln.actual:
        parts.append(("did " if ln.status == "done" else "") + show_side(ln.actual))
    note = f"  // {ln.note}" if ln.note else ""
    return f"  ok  {where} {ln.status:<4} {label}{ln.name}: {' = '.join(parts)}{note}"


def main() -> None:
    ap = argparse.ArgumentParser(prog="workdown")
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--sent", type=dt.date.fromisoformat, default=dt.date.today())
    a = ap.parse_args()
    if a.json:
        print(json.dumps([[s.to_dict() for s in parse(p.read_text(encoding="utf-8"), a.sent)]
                          for p in a.files], indent=1))
        return
    ok = bad = 0
    for p in a.files:
        print(f"== {p}")
        for s in parse(p.read_text(encoding="utf-8"), a.sent):
            print(f"  session {s.date} {s.name!r}")
            for ln in s.lines:
                print(show(ln))
                ok += ln.kind == "exercise"
                bad += ln.kind == "flag"
        print()
    print(f"TOTAL {ok} exercise lines read, {bad} flagged")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
