"""Reference parser for Workdown 0.1 (see SPEC.md).

Pure functions, standard library only. `parse(text, sent=None)` returns a
Session; nothing is ever dropped: a line the parser cannot read is kept as a
flagged comment.
"""
from __future__ import annotations

import datetime as dt
import re
from dataclasses import asdict, dataclass, field

# ── data ─────────────────────────────────────────────────────────────────────


@dataclass
class Set:
    load_kg: float | None = None
    implements: int = 1          # 2x24kg: two implements of 24 kg
    bodyweight: bool = False     # BW or BW+n (n in load_kg)
    reps: int | None = None
    distance_m: float | None = None
    time_s: float | None = None
    cal: float | None = None
    repeats: int = 1             # RUN 1km x8: eight repeats
    warmup: bool = False
    failure: bool = False
    drop: bool = False


@dataclass
class Entry:
    name: str
    tags: list = field(default_factory=list)
    type: str = ""               # strength | carry | cardio
    sets: list = field(default_factory=list)
    target: list = field(default_factory=list)
    result: str = ""
    rest_s: float | None = None
    each: bool = False
    markers: list = field(default_factory=list)
    comment: str = ""
    line: int = 0

    @property
    def key(self) -> tuple:
        return (norm_name(self.name), tuple(sorted(t.lower() for t in self.tags)), self.type)


@dataclass
class Group:
    label: str
    kind: str                    # superset | rounds | emom | amrap | for_time | group
    n: int | None = None
    entries: list = field(default_factory=list)
    result: str = ""
    line: int = 0


@dataclass
class Note:
    text: str
    line: int
    flag: str = ""               # why the parser could not read it; empty for a comment


@dataclass
class Session:
    date: dt.date | None = None
    name: str = ""
    items: list = field(default_factory=list)

    @property
    def flags(self) -> list:
        return [i for i in self.items if isinstance(i, Note) and i.flag]

    def to_dict(self) -> dict:
        def conv(x):
            if isinstance(x, (Entry, Group, Note)):
                d = asdict(x)
                d["kind_of_item"] = type(x).__name__.lower()
                return d
            return x
        return {"date": self.date.isoformat() if self.date else None, "name": self.name,
                "items": [conv(i) for i in self.items]}


def norm_name(name: str) -> str:
    return re.sub(r"\s+", " ", name).strip().upper()


# ── dates ────────────────────────────────────────────────────────────────────

DATE_RES = [
    (re.compile(r"^(\d{4})[/-](\d{1,2})[/-](\d{1,2})$"), "ymd"),
    (re.compile(r"^(\d{1,2})\.(\d{1,2})\.(\d{4})$"), "dmy"),
    (re.compile(r"^(\d{1,2})\.(\d{1,2})\.$"), "dm"),
]


def parse_date(s: str, sent: dt.date) -> dt.date | None:
    s = s.strip()
    for rx, kind in DATE_RES:
        m = rx.match(s)
        if not m:
            continue
        try:
            if kind == "ymd":
                return dt.date(int(m[1]), int(m[2]), int(m[3]))
            if kind == "dmy":
                return dt.date(int(m[3]), int(m[2]), int(m[1]))
            d = dt.date(sent.year, int(m[2]), int(m[1]))
            return d if d <= sent else dt.date(sent.year - 1, int(m[2]), int(m[1]))
        except ValueError:
            return None
    return None


# ── numbers ──────────────────────────────────────────────────────────────────

NUM = r"\d+(?:[.,]\d+)?"
TIME_RE = re.compile(rf"^(?:(\d+):(\d{{2}})(?::(\d{{2}}))?|({NUM})(s|sec|min))$", re.I)
LOAD_RE = re.compile(rf"^({NUM})\s*(kg|lb|lbs)$", re.I)
BW_RE = re.compile(rf"^BW(?:\+({NUM})(kg|lb|lbs)?)?$", re.I)
DIST_RE = re.compile(rf"^({NUM})(m|km)$", re.I)
CAL_RE = re.compile(rf"^({NUM})cal$", re.I)
REPS_RE = re.compile(r"^(\d+)([FD]*)$")
BARE_RE = re.compile(rf"^{NUM}$")
LB = 0.45359237


def _f(s: str) -> float:
    return float(s.replace(",", "."))


def parse_time(s: str) -> float | None:
    m = TIME_RE.match(s)
    if not m:
        return None
    if m[1] is not None:
        h, mm, ss = (0, int(m[1]), int(m[2])) if m[3] is None else (int(m[1]), int(m[2]), int(m[3]))
        return h * 3600 + mm * 60 + ss
    v = _f(m[4])
    return v * 60 if m[5].lower() == "min" else v


def _load(s: str) -> tuple[float, bool] | None:
    """(kg, bodyweight) for a load token, or None."""
    m = LOAD_RE.match(s)
    if m:
        v = _f(m[1])
        return (v * LB if m[2].lower().startswith("lb") else v), False
    m = BW_RE.match(s)
    if m:
        add = _f(m[1]) if m[1] else 0.0
        if m[2] and m[2].lower().startswith("lb"):
            add *= LB
        return add, True
    return None


class ParseError(ValueError):
    pass


def parse_chunk(chunk: str) -> list[Set]:
    """One x-joined chunk: '47.5x5x5', 'w20x5', '2x24kgx200m', '1kmx8', 'x8', '9F'."""
    warm = False
    if re.match(r"^w(?=\d|BW)", chunk, re.I):
        warm, chunk = True, chunk[1:]
    parts = chunk.split("x")
    s = Set(warmup=warm)
    loose: list[str] = []          # unitless numbers, positional
    reps_seen = False
    i = 0
    while i < len(parts):
        p = parts[i].strip()
        if p == "":
            if i == 0:             # 'x8': no load
                i += 1
                continue
            raise ParseError(f"empty part in {chunk!r}")
        # implement count: bare number before a load ('2x24kg')
        if BARE_RE.match(p) and i + 1 < len(parts) and _load(parts[i + 1].strip()) and not _load(p):
            if s.load_kg is None and not loose:
                s.implements = int(_f(p))
                i += 1
                continue
        ld = _load(p)
        if ld:
            s.load_kg, s.bodyweight = ld
        elif DIST_RE.match(p):
            m = DIST_RE.match(p)
            s.distance_m = _f(m[1]) * (1000 if m[2].lower() == "km" else 1)
        elif CAL_RE.match(p):
            s.cal = _f(CAL_RE.match(p)[1])
        elif parse_time(p) is not None:
            s.time_s = parse_time(p)
        elif REPS_RE.match(p) or BARE_RE.match(p):
            loose.append(p)
        else:
            raise ParseError(f"cannot read {p!r} in {chunk!r}")
        i += 1
    sets = 1
    has_measure = s.distance_m is not None or s.time_s is not None or s.cal is not None
    if has_measure:
        # numbers after a distance/time are repeats
        if s.load_kg is None and not s.bodyweight and len(loose) == 1:
            s.repeats = int(_f(loose[0]))
        elif s.load_kg is not None and len(loose) == 1:
            s.repeats = int(_f(loose[0]))
        elif loose:
            raise ParseError(f"extra numbers {loose} in {chunk!r}")
        return [s]
    if s.load_kg is None and not s.bodyweight:
        # fully positional: weight, reps, sets; a lone number is reps
        if chunk.startswith("x") or len(loose) == 1:
            if len(loose) == 1:
                _reps(s, loose[0])
            elif len(loose) == 2:
                _reps(s, loose[0]); sets = int(loose[1])
            else:
                raise ParseError(f"cannot place {loose} in {chunk!r}")
        elif len(loose) in (2, 3):
            s.load_kg = _f(loose[0])
            _reps(s, loose[1])
            if len(loose) == 3:
                sets = int(loose[2])
        else:
            raise ParseError(f"cannot place {loose} in {chunk!r}")
    else:
        if len(loose) >= 1:
            _reps(s, loose[0])
        if len(loose) == 2:
            sets = int(loose[1])
        if len(loose) > 2:
            raise ParseError(f"too many numbers in {chunk!r}")
    return [Set(**asdict(s)) for _ in range(sets)]


def _reps(s: Set, tok: str) -> None:
    m = REPS_RE.match(tok)
    if not m:
        raise ParseError(f"reps {tok!r} not a whole number")
    s.reps = int(m[1])
    s.failure = "F" in m[2]
    s.drop = "D" in m[2]


# ── lines ────────────────────────────────────────────────────────────────────

GROUP_RE = re.compile(
    r"^(SUPERSET|(\d+)\s+ROUNDS|EMOM\s+(\d+)|AMRAP\s+(\d+)|FOR\s+TIME)\s*:$", re.I)
MARKERS = ("✓", "✗", "PR!")
# where the numbers start: a digit, w+digit, BW, x+digit, or a [tag]
NUM_START = re.compile(r"(?<!\S)(?=\d|w\d|wBW|BW\b|BW\+|x\d|\[)", re.I)


def split_name(s: str) -> tuple[str, list, str]:
    m = NUM_START.search(s)
    if not m:
        return s.strip(), [], ""
    name, rest = s[:m.start()].strip(), s[m.start():].strip()
    tags = []
    while rest.startswith("["):
        end = rest.find("]")
        if end < 0:
            break
        tags.append(rest[1:end].strip())
        rest = rest[end + 1:].strip()
    return name, tags, rest


def parse_entry(text: str, line: int) -> Entry:
    body, _, comment = text.partition("//")
    name, tags, rest = split_name(body)
    if not name:
        raise ParseError("no exercise name")
    e = Entry(name=norm_name(name), tags=tags, comment=comment.strip(), line=line)
    if not rest:
        raise ParseError("no numbers")
    # result
    if "=" in rest:
        rest, _, res = rest.partition("=")
        e.result = res.strip()
    # markers
    for mk in MARKERS:
        if mk in rest:
            e.markers.append(mk)
            rest = rest.replace(mk, " ")
    # rest periods
    m = re.search(r"(?:\brest\s+|(?<!\S)r)(\d+:\d{2}|\d+(?:s|sec|min))\b", rest, re.I)
    if m:
        e.rest_s = parse_time(m[1])
        rest = rest[:m.start()] + rest[m.end():]
    # targets
    for t in re.findall(r"@\s*(\S+)", rest):
        e.target.append(t)
    rest = re.sub(r"@\s*\S+", " ", rest)
    if re.search(r"\beach\b", rest, re.I):
        e.each = True
        rest = re.sub(r"\beach\b", " ", rest, flags=re.I)
    # numbers
    rest = rest.replace("×", "x").replace("*", "x").replace("X", "x")
    rest = re.sub(r"\s*x\s*", "x", rest).strip()
    rest = re.sub(r"(\d)\s+(kg|lb|lbs)\b", r"\1\2", rest, flags=re.I)
    chunks = [c for c in re.split(r"[,\s]+", rest) if c]
    if not chunks:
        raise ParseError("no numbers")
    sets: list[Set] = []
    for c in chunks:
        if REPS_RE.match(c) and sets and sets[-1].reps is not None and "x" not in c:
            # '9,9,7' after '22x9': another set at the same load
            prev = sets[-1]
            ns = Set(load_kg=prev.load_kg, implements=prev.implements, bodyweight=prev.bodyweight)
            _reps(ns, c)
            sets.append(ns)
            continue
        sets.extend(parse_chunk(c))
    e.sets = sets
    e.type = infer_type(sets)
    return e


def infer_type(sets: list[Set]) -> str:
    work = [s for s in sets if not s.warmup] or sets
    if any(s.reps is not None for s in work):
        if any(s.distance_m is not None or s.time_s is not None for s in work):
            raise ParseError("reps mixed with distance or time")
        return "strength"
    if any(s.distance_m is not None for s in work) and any(
            s.load_kg is not None or s.bodyweight for s in work):
        return "carry"
    if any(s.distance_m is not None or s.time_s is not None or s.cal is not None for s in work):
        return "cardio"
    raise ParseError("no reps, distance, time or calories")


def parse_group(label: str, line: int) -> Group:
    m = GROUP_RE.match(label)
    head = m[1].upper()
    if head == "SUPERSET":
        return Group(label, "superset", None, line=line)
    if m[2]:
        return Group(label, "rounds", int(m[2]), line=line)
    if m[3]:
        return Group(label, "emom", int(m[3]), line=line)
    if m[4]:
        return Group(label, "amrap", int(m[4]), line=line)
    return Group(label, "for_time", None, line=line)


def parse(text: str, sent: dt.date | None = None) -> Session:
    sent = sent or dt.date.today()
    sess = Session()
    group: Group | None = None
    header_done = False
    for n, raw in enumerate(text.splitlines(), 1):
        if not raw.strip():
            continue
        stripped = raw.strip()
        indented = raw[:1] in (" ", "\t")
        if stripped.startswith("//"):
            sess.items.append(Note(stripped[2:].strip(), n))
            continue
        if not header_done:
            header_done = True
            h = _header(stripped, sent)
            if h:
                sess.date, sess.name = h
                if sess.date is None:
                    sess.date = sent
                continue
            sess.date = sent
        if group and not indented:
            if stripped.startswith("="):
                group.result = stripped[1:].strip()
                group = None
                continue
            group = None
        if GROUP_RE.match(stripped):
            group = parse_group(stripped.rstrip(":").strip() + ":", n)
            sess.items.append(group)
            continue
        try:
            e = parse_entry(stripped, n)
        except ParseError as err:
            sess.items.append(Note(stripped, n, flag=str(err)))
            continue
        (group.entries if group and indented else sess.items).append(e)
    return sess


def _header(s: str, sent: dt.date) -> tuple[dt.date | None, str] | None:
    """'2026/12/22 - UPPER', '22.12. - LOWER', '2026-12-22', or a bare name."""
    body = s.partition("//")[0].strip()
    left, dash, right = body.partition(" - ")
    d = parse_date(left, sent)
    if d:
        return d, norm_name(right) if dash else ""
    if parse_date(body, sent):
        return parse_date(body, sent), ""
    if not re.search(r"\d", body) and not body.endswith(":"):
        return None, norm_name(body)
    return None
