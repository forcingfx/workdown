# Workdown

**A Markdown-like notation system for fitness and workouts.**

**Version 0.1, draft.**

**Workdown is plain text for writing down a training session, before as a target or after as a log.** It reads fine to a person without any software, and a parser turns it into sets that any training app can count. The same line works on paper, in a text message, in a calendar entry and in an email.

Three ideas carry the whole format:

- **Every number says what it measures.** A unit after a number (`kg`, `m`, `1:30`, `cal`) tells the parser what it is. Order on the line matters only for unitless weight, reps and sets.
- **Names are just names.** The parser keeps an exercise name as written and knows no list of exercises. The notation alone tells it what type of exercise a line is.
- **No line is ever thrown away.** The parser accepts what a tired person types on a phone and keeps anything it cannot read as a comment.

---

## A session

```
2026/12/22 - UPPER
BENCH     60x5x5
ROW       50x10x3
OVERHEAD  40x8x3
PULLDOWN  50x10x3
```

- **The first line is the header:** the date, a dash, the session name. Both halves are optional. A missing date is the day the text was sent; a missing session name stays empty.
- **Every other line is one exercise:** its name, then its numbers.
- **Blank lines are ignored.**

---

## Exercise names

**A name is everything before the first number on the line.** Any words work: `BENCH`, `LEG CURL`, `ZERCHER SQUAT`, `SANDBAG THING`. Names can hold spaces.

**The parser does no mapping.** It compares names after two clean-ups only: capitals are ignored and runs of spaces count as one. `leg curl` and `LEG  CURL` are the same name; `lat pull` and `PULLDOWN` are two different names. Software that prints Workdown prints names in capitals.

**A useful habit:** give the bare name to the version you train most, and add one word in front for any other version: `BARBELL ROW`, `INCLINE BENCH`, `LEG PRESS`.

---

## Exercise type

**The notation on a line says what type of exercise it is.** The parser reads the type from the units, never from the name.

| Type | The line carries | Examples |
|---|---|---|
| `strength` | Reps, with or without a load | `BENCH 60x5x5`, `PULL-UP BWx8x3`, `WALL BALL 6kg x100`, `BURPEE x8` |
| `carry` | A load moved over a distance | `SLED PUSH 152kg x50m`, `FARMERS 2x24kg x200m` |
| `cardio` | Distance, time, pace or calories, and no reps | `RUN 5km = 24:10`, `ROW 1000m @1:52`, `BIKE 20cal`, `RUN 40min @Z2` |

**An exercise is its name, its tags and its type together.** The same name can therefore mean two exercises in one session, and each keeps its own history:

```
ROW  50x10x3          // strength: here, the writer's seated row
ROW  500m = 1:45      // cardio: here, the writer's rowing machine
```

**The type describes how the line is measured, not the movement.** A burpee broad jump written as `BURPEE JUMP 80m` is `cardio`; written as `BURPEE JUMP x20` it is `strength`.

---

## Numbers and units

**A number with a unit is read by its unit, wherever it sits on the line.**

| Written | Measures | Examples |
|---|---|---|
| `kg`, `lb` | Load | `47.5kg`, `2x24kg` (one 24 kg weight in each hand) |
| `BW`, `BW+10` | Bodyweight, or bodyweight plus added load | `BWx10x3`, `BW+10x5x3` |
| `m`, `km` | Distance | `50m`, `1km` |
| `1:30`, `90s`, `12min` | Time | `= 3:58`, `rest 90s` |
| `cal` | Calories on a machine | `20cal` |

**Unitless numbers read in the classic order: weight, reps, sets.** `BENCH 60x5x5` is 60 kg for 5 sets of 5 reps; `BENCH 60x5` is one set of 5; `BURPEE x8` is 8 reps. A unitless weight is kilograms.

**Distance and time always need their unit.** `ROW 1000` is read as 1,000 reps, so a 1,000 m row on a rowing machine is written `ROW 1000m`.

**A count after a distance or time is repeats:** `RUN 1km x8` is eight 1 km runs.

**Reps that differ per set are listed with commas:** `OVERHEAD 40x8,8,6` is 22 kg for three sets of 9, 9 and 7 reps.

**Weight that changes between sets is listed in pairs:** `SQUAT 50x5, 55x5, 60x3`.

**One side at a time:** add `each`, as in `LUNGE 20kgx10x3 each`.

---

## Targets, results and rest

| Written | Means | Example |
|---|---|---|
| `@` | Target: a pace, effort or heart-rate zone | `RUN 1km x8 @3:50`, `SQUAT 80x5x5 @RPE8`, `RUN 40min @Z2` |
| `=` | Result: the time or score you got | `ROW 1000m = 3:58` |
| `rest` | Rest after each set or repeat | `RUN 1km x8 @3:50 rest 1:00` |

**Rest is printed as the word `rest`.** The parser also accepts `r1:00` and `r90s`.

---

## Marking a log

| Marker | Means | Example |
|---|---|---|
| `w` before a weight | Warmup set, not counted | `BENCH w20x5, w40x3, 60x5x5` |
| `F` after a rep count | That set ended at failure | `OVERHEAD 40x8,8,6F` |
| `D` after a rep count | Drop set: weight lowered and the set continued | `LEG CURL 40x10,10,7D` |
| `✓` at the end | Every target rep done | `BENCH 60x5x5 ✓` |
| `✗` at the end | Some target reps missed | `OVERHEAD 40x8,8,6F ✗` |
| `PR!` at the end | Personal record | `SQUAT 60x5 PR!` |

**The markers are optional.** Software can work out progression from the numbers, so `✓` and `✗` are for the writer's own reading.

---

## Tags

**A word in square brackets says how this exercise was done differently.** It goes right after the name.

```
BENCH [machine]  40x10x3
SQUAT [hotel]    40x8x3
SQUAT [pause]    50x3x3
```

**A tag is part of the exercise.** `BENCH [machine]` is a different exercise from `BENCH`, with its own history, so a one-off on other equipment never moves the numbers of the lift you train. Several tags can follow one name, and their order does not matter.

---

## Groupings

**A line ending in a colon starts a group; the indented lines under it belong to it.**

```
SUPERSET:
  BENCH  60x5x5
  ROW    50x10x3

4 ROUNDS:
  WALL BALL  6kg x20
  ROW        250m

EMOM 12:
  BURPEE  x8

AMRAP 20:
  RUN    400m
  LUNGE  20kg x20m

FOR TIME:
  SKI  1000m
  RUN  1km
= 8:41
```

- **`SUPERSET:`** alternates the exercises set by set.
- **`N ROUNDS:`** repeats the block N times.
- **`EMOM N:`** does the block at the start of every minute for N minutes.
- **`AMRAP N:`** repeats the block as many times as possible in N minutes; the result is the rounds done, as `= 5 rounds + 12`.
- **`FOR TIME:`** does the block once as fast as possible; the result is the time.

---

## Comments

**Text after `//` is a comment** and runs to the end of the line. A line that starts with `//` is a comment on its own.

```
OVERHEAD 40x8,8,6F // left shoulder tight
// gym was packed, swapped the order
```

---

## Forgiveness

**The parser accepts what a person types, not only what this page prints.**

- **Spacing and capitals:** any number of spaces, any mix of upper and lower case.
- **The x:** `x`, `X`, `×` and `*` all work.
- **Kilograms:** `47.5kg`, `47.5 kg` and `47.5` are the same.
- **Set lists:** `9,9,7`, `9, 9, 7` and `9 9 7` are the same.
- **Dates:** `2026/12/22`, `2026-12-22`, `22.12.2026` and `22.12.` are the same day; a date without a year is the most recent such day up to when the text was sent. Single-digit days and months work in every form.
- **Lines it cannot read:** kept as a comment with a flag, never dropped.

---

## Examples

**A Lower session, as a target:**

```
2026/12/22 - LOWER
SQUAT     80x5x5
RDL       70x8x3
LEG CURL  40x10x3
```

**The same session, logged:**

```
19.12. - LOWER
SQUAT     w20x5, w50x5, 80x5x5 ✓
RDL       70x8,8,7 ✗
LEG CURL  40x10,10,9
ROW       10min // finisher
```

**A Hyrox race simulation:**

```
2026/12/22 - HYROX SIM
RUN          1km x8 @3:50 rest 1:00
SKI          1000m = 3:58
SLED PUSH    152kg x50m
SLED PULL    103kg x50m
BURPEE JUMP  80m
ROW          1000m @1:52
FARMERS      2x24kg x200m
LUNGE        20kg x100m
WALL BALL    6kg x100 // target 3 m
```
