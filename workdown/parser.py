"""Reference parser for Workdown 0.2 (see README.md).

Pure functions, standard library only. `parse(text, sent=None)` returns a list
of sessions. Nothing is dropped and nothing is guessed: a line with more than
one reading is kept as written, flagged, and given a suggested fix.
"""
from __future__ import annotations

import datetime as dt
import re
from dataclasses import asdict, dataclass, field

LB = 0.45359237
MAX_SETS = 10

# ── data ─────────────────────────────────────────────────────────────────────


@dataclass
class Set:
    weight_kg: float | None = None
    reps: int | None = None
    distance_m: float | None = None
    time_s: float | None = None
    cal: float | None = None
    failure: bool = False
    reps_max: int | None = None        # 8-12: reps 8, reps_max 12
    distance_max_m: float | None = None
    time_max_s: float | None = None

    @property
    def is_range(self) -> bool:
        return any(v is not None for v in (self.reps_max, self.distance_max_m, self.time_max_s))


@dataclass
class Side:
    sets: list = field(default_factory=list)
    effort: str = ""


@dataclass
class Line:
    n: int
    text: str
    kind: str                    # exercise | heading | block | result | flag
    name: str = ""
    label: str = ""
    status: str = ""             # log | plan | done (exercises only)
    target: Side | None = None
    actual: Side | None = None
    note: str = ""
    flag: str = ""
    suggestion: str = ""
    block: str = ""


@dataclass
class Session:
    date: dt.date | None = None
    name: str = ""
    lines: list = field(default_factory=list)

    @property
    def flags(self) -> list:
        return [ln for ln in self.lines if ln.kind == "flag"]

    def to_dict(self) -> dict:
        return {"date": self.date.isoformat() if self.date else None, "name": self.name,
                "lines": [asdict(ln) for ln in self.lines]}


class Flag(ValueError):
    def __init__(self, why: str, suggestion: str = ""):
        super().__init__(why)
        self.suggestion = suggestion


# ── dates ────────────────────────────────────────────────────────────────────

MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
WEEKDAY = r"(?:mon|tue|wed|thu|fri|sat|sun)[a-z]*\.?,?\s+"
DATE_RE = re.compile(
    rf"^(?:{WEEKDAY})?"
    r"(?:(?P<y>\d{4})[-/](?P<m>\d{1,2})[-/](?P<d>\d{1,2})"
    r"|(?P<d2>\d{1,2})\.(?P<m2>\d{1,2})\.(?P<y2>\d{4})?"
    r"|(?P<d3>\d{1,2})\s+(?P<mon>[a-z]{3})[a-z]*\.?(?:\s+(?P<y3>\d{4}))?)"
    r"(?:\s*[-–]\s*(?P<rest>.*))?$", re.I)


def split_date(s: str, sent: dt.date) -> tuple[dt.date, str] | None:
    m = DATE_RE.match(s.strip())
    if not m:
        return None
    try:
        if m["y"]:
            d = dt.date(int(m["y"]), int(m["m"]), int(m["d"]))
        elif m["d2"]:
            d = _recent(int(m["y2"]) if m["y2"] else None, int(m["m2"]), int(m["d2"]), sent)
        else:
            if m["mon"].lower() not in MONTHS:
                return None
            d = _recent(int(m["y3"]) if m["y3"] else None,
                        MONTHS.index(m["mon"].lower()) + 1, int(m["d3"]), sent)
    except ValueError:
        return None
    return d, (m["rest"] or "").strip()


def _recent(y: int | None, mo: int, d: int, sent: dt.date) -> dt.date:
    if y:
        return dt.date(y, mo, d)
    cand = dt.date(sent.year, mo, d)
    return cand if cand <= sent else dt.date(sent.year - 1, mo, d)


# ── tokens ───────────────────────────────────────────────────────────────────

NUM = r"\d+(?:\.\d+)?"
LOAD = re.compile(rf"^({NUM})(kg|lbs?)$", re.I)
DIST = re.compile(rf"^({NUM})(k|km|m)$", re.I)
TIME = re.compile(rf"^(?:(\d+):(\d{{2}})(?::(\d{{2}}))?|({NUM})(')|({NUM})(\"|s|sec|min))$", re.I)
CAL = re.compile(rf"^({NUM})cal$", re.I)
PLAIN = re.compile(rf"^{NUM}$")
REPS = re.compile(r"^(\d+)(f?)$", re.I)
SETS = re.compile(r"^(\d+)x(.+)$", re.I)
NUMERIC_START = re.compile(r"^(?:\d|\.\d|x\d|/\d|@|=)", re.I)
MD_PREFIX = re.compile(r"^\s*(?:#+|[-*+>]\s*\[[ xX]\]|[-*+>]|\d+[.)]|[A-Za-z]\d*[.)])\s+")


def load_kg(tok: str) -> float | None:
    m = LOAD.match(tok)
    if not m:
        return None
    v = float(m[1])
    return v * LB if m[2].lower().startswith("lb") else v


def time_s(tok: str) -> float | None:
    m = TIME.match(tok)
    if not m:
        return None
    if m[1] is not None:
        if m[3] is None:
            return int(m[1]) * 60 + int(m[2])
        return int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3])
    if m[4] is not None:
        return float(m[4]) * 60
    v = float(m[6])
    return v * 60 if m[7].lower() == "min" else v


def dist_m(tok: str) -> float | None:
    m = DIST.match(tok)
    if not m:
        return None
    return float(m[1]) * (1 if m[2].lower() == "m" else 1000)


RANGE = re.compile(rf"^({NUM})-({NUM})([^\d.].*)$")
REP_RANGE = re.compile(r"^(\d+)-(\d+)$")


def unit_set(tok: str) -> Set | None:
    """A distance, time or calorie token as one set; a range like 5-8k or 60-90' too."""
    m = RANGE.match(tok)
    if m:
        lo, hi = unit_set(m[1] + m[3]), unit_set(m[2] + m[3])
        if lo and hi:
            lo.distance_max_m, lo.time_max_s = hi.distance_m, hi.time_s
            return lo
    if dist_m(tok) is not None:
        return Set(distance_m=dist_m(tok))
    if time_s(tok) is not None:
        return Set(time_s=time_s(tok))
    m = CAL.match(tok)
    if m:
        return Set(cal=float(m[1]))
    return None


def normalise(s: str) -> str:
    s = s.replace("×", "x").replace("–", "-")
    s = re.sub(r"(\d)\s+(kg|lbs?|km|k|m|cal|min)\b", r"\1\2", s, flags=re.I)
    s = re.sub(r"(^|[^\d\s]\s+)x\s+(\d)", r"\1x\2", s, flags=re.I)
    s = re.sub(r"@\s*(?:rpe\s*)?", "@", s, flags=re.I)
    s = re.sub(r"(\d)/(\d)", r"\1 /\2", s)
    s = s.replace("=", " = ")
    return s


# ── a side of a line: the plan before =, the result after it ─────────────────


def parse_side(text: str, actual: bool, weight: float | None) -> tuple[Side, str, float | None]:
    """Returns (side, note, weight at the end). Raises Flag."""
    side = Side()
    no_weight = actual           # after =, numbers are reps at the plan's weight
    last: list = []              # sets made by the previous token, for a following time
    for m in re.finditer(r"[^\s,]+", text):
        tok = m.group()
        if not NUMERIC_START.match(tok):
            return side, text[m.start():].strip(), weight
        if tok.startswith("@"):
            v = tok[1:]
            if load_kg(v) is not None and not actual:
                weight = load_kg(v)
                for s in side.sets:
                    if s.weight_kg is None and (s.reps is not None or s.distance_m is not None):
                        s.weight_kg = weight
            else:
                side.effort = v
            continue
        if tok.startswith("/"):
            w = tok[1:]
            weight = load_kg(w) if load_kg(w) is not None else (float(w) if PLAIN.match(w) else None)
            if weight is None:
                raise Flag(f"cannot read the weight {tok!r}")
            no_weight = True
            last = []
            continue
        if re.match(r"^x\d", tok, re.I):
            no_weight = True
            tok = tok[1:]
            r = REPS.match(tok)
            if not r:
                raise Flag(f"cannot read {('x' + tok)!r}")
            side.sets.append(Set(weight_kg=weight, reps=int(r[1]), failure=bool(r[2])))
            last = []
            continue
        sm = SETS.match(tok)
        if sm:
            n, unit = int(sm[1]), sm[2]
            if "x" in unit.lower():
                a, b, c = tok.lower().split("x", 2)
                raise Flag("three numbers joined by x", f"{tok} -> {a} {c}x{b}")
            if n > MAX_SETS:
                raise Flag(f"{n} sets", f"{tok} -> {n} {unit}")
            r = REPS.match(unit)
            rr = REP_RANGE.match(unit)
            if rr:
                r = rr
                new = [Set(weight_kg=weight, reps=int(rr[1]), reps_max=int(rr[2])) for _ in range(n)]
            elif r:
                new = [Set(weight_kg=weight, reps=int(r[1]), failure=bool(r[2])) for _ in range(n)]
            else:
                u = unit_set(unit)
                if not u:
                    raise Flag(f"cannot read {tok!r}")
                new = [Set(weight_kg=weight, distance_m=u.distance_m, time_s=u.time_s, cal=u.cal)
                       for _ in range(n)]
            side.sets.extend(new)
            no_weight = True
            last = new if not r else []
            continue
        if load_kg(tok) is not None:
            weight = load_kg(tok)
            no_weight = True
            last = []
            continue
        if time_s(tok) is not None and last and all(s.time_s is None for s in last):
            for s in last:
                s.time_s = time_s(tok)
            last = []
            continue
        u = unit_set(tok)
        if u:
            u.weight_kg = weight if u.distance_m is not None else None
            side.sets.append(u)
            last = [u] if u.time_s is None else []
            no_weight = True
            continue
        if PLAIN.match(tok):
            if not no_weight and weight is None and not side.sets:
                weight = float(tok)
                no_weight = True
                continue
            r = REPS.match(tok)
            if not r:
                raise Flag(f"{tok} is not a whole number of reps")
            side.sets.append(Set(weight_kg=weight, reps=int(r[1])))
            last = []
            continue
        rr = REP_RANGE.match(tok)
        if rr:
            side.sets.append(Set(weight_kg=weight, reps=int(rr[1]), reps_max=int(rr[2])))
            no_weight = True
            last = []
            continue
        if REPS.match(tok):           # 7f
            r = REPS.match(tok)
            side.sets.append(Set(weight_kg=weight, reps=int(r[1]), failure=True))
            continue
        raise Flag(f"cannot read {tok!r}")
    return side, "", weight


# ── a line ───────────────────────────────────────────────────────────────────


def split_name(s: str) -> tuple[str, str]:
    for m in re.finditer(r"\S+", s):
        if NUMERIC_START.match(m.group()):
            return s[:m.start()].strip(), s[m.start():]
    return s.strip(), ""


def parse_exercise(n: int, raw: str, body: str) -> Line:
    name, rest = split_name(body)
    label = ""
    name = name.rstrip(":").strip()
    if ": " in name:
        label, name = (x.strip() for x in name.rsplit(": ", 1))
    line = Line(n, raw, "exercise", name=name.lower(), label=label)
    if not name:
        raise Flag("no exercise name")
    if re.match(r"^\s*\d+,\d", rest):
        w = re.match(r"^\s*(\d+),(\d+)", rest)
        raise Flag("comma touches the weight", f"{w[1]},{w[2]} -> {w[1]}.{w[2]}")
    m = re.search(r"(\d+(?:\.\d+)?(?:kg|lbs?)?)\s*x\s*(\d+)\s*x\s*(\d+)\b", rest, re.I)
    if m:
        raise Flag("three numbers joined by x", f"{m[0]} -> {m[1]} {m[3]}x{m[2]}")
    m = re.search(r"(\d+(?:\.\d+)?)\s+x\s+(\d+)", rest, re.I)
    if m:
        first = re.match(r"^\s*\d+(?:\.\d+)?\s+x", rest, re.I)
        raise Flag("x with spaces on both sides",
                   f"{m[0]} -> {m[1]} {m[2]}" if first else f"{m[0]} -> {m[1]}x{m[2]}")
    plan, eq, done = (x.strip() for x in rest.partition("="))
    target, note, weight = parse_side(plan, False, None)
    if note and eq:
        raise Flag("a note before =")
    if not target.sets:
        if weight is not None:
            raise Flag("a weight with no reps, distance or time")
        raise Flag("no reps, distance, time or calories")
    _mixed(target, name, rest)
    _note_data(note)
    line.target, line.note = target, note
    if not eq and any(x.is_range for x in target.sets):
        head = body[:len(body) - len(note)].rstrip() if note else body.rstrip()
        raise Flag("a range in a log; a range is a plan",
                   f"{body} -> {head} =" + (f" {note}" if note else ""))
    if not eq:
        line.status = "log"
        line.actual, line.target = line.target, None
        return line
    actual, note2, _ = parse_side(done, True, weight)
    _note_data(note2)
    if any(x.is_range for x in actual.sets):
        raise Flag("a range after =; what you did is one number")
    line.note = note2
    if not actual.sets:
        line.status = "plan"
        return line
    for i, s in enumerate(actual.sets):       # a time per repeat inherits the repeat's distance
        if i < len(target.sets) and s.distance_m is None and s.reps is None:
            s.distance_m = target.sets[i].distance_m
            s.weight_kg = s.weight_kg if s.weight_kg is not None else target.sets[i].weight_kg
    _mixed(actual, name, rest)
    line.status, line.actual = "done", actual
    return line


def _suggest(body: str, f: Flag) -> str:
    """The whole line with the fix applied: f.suggestion is 'old -> new'."""
    if " -> " not in f.suggestion:
        return f.suggestion
    a, b = f.suggestion.split(" -> ", 1)
    if a not in body:
        return ""
    fixed = body.replace(a, b, 1)
    try:                                  # offer a fix only if the fix itself reads cleanly
        parse_exercise(0, fixed, fixed)
    except Flag:
        return ""
    return fixed


def _note_data(note: str) -> None:
    """A note that holds a distance or a time is probably a second effort."""
    for tok in re.findall(r"[^\s,/()]+", note):
        tok = tok.lstrip("@")
        if dist_m(tok) is not None or (time_s(tok) is not None and not PLAIN.match(tok)):
            raise Flag(f"the note holds {tok!r}; one effort per line")


def _mixed(side: Side, name: str, rest: str) -> None:
    reps = any(x.reps is not None for x in side.sets)
    other = any(x.time_s is not None or x.cal is not None or
                (x.distance_m is not None and x.weight_kg is None) for x in side.sets)
    if reps and other:
        raise Flag("reps mixed with distance, time or calories")


def parse(text: str, sent: dt.date | None = None) -> list[Session]:
    sent = sent or dt.date.today()
    sessions = [Session(date=sent)]
    dated = False
    block = ""
    for n, raw in enumerate(text.splitlines(), 1):
        if not raw.strip():
            block = ""
            continue
        body = MD_PREFIX.sub("", raw).replace("**", "").strip()
        body = normalise(body).strip()
        sess = sessions[-1]
        d = split_date(body, sent)
        if d:
            if sess.lines and dated:
                sess = Session()
                sessions.append(sess)
            sess.date, dated = d[0], True
            if d[1] and not sess.name:
                sess.name = d[1].lower()
            sess.lines.append(Line(n, raw, "heading", name=d[1].lower()))
            continue
        if body.startswith("="):
            sess.lines.append(Line(n, raw, "result", note=body[1:].strip(), block=block))
            block = ""
            continue
        if body.endswith(":"):
            block = body[:-1].strip().lower()
            sess.lines.append(Line(n, raw, "block", name=block))
            continue
        name, rest = split_name(body)
        if not rest:
            if not sess.name and not any(ln.kind == "exercise" for ln in sess.lines):
                sess.name = name.lower()
            sess.lines.append(Line(n, raw, "heading", name=name.lower()))
            continue
        try:
            ln = parse_exercise(n, raw, body)
            ln.block = block
        except Flag as f:
            ln = Line(n, raw, "flag", flag=str(f), suggestion=_suggest(body, f), block=block)
        sess.lines.append(ln)
    return sessions
