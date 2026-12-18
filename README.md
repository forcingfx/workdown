# Workdown

**A Markdown-like notation system for fitness and workouts.**

The fastest way to write down a workout, by hand or in a text message. A person reads it at a glance; a parser or an AI agent reads it without guessing.

```
upper
bench 60 5x5
row 50 11 11 8
pullup x8 8 6
run 5k 24:10
```

`bench 60 5x5` is 60 kg for 5 sets of 5. That session is 60 characters: it fits in a text message with room to spare.

**Version 0.2, draft.** This README is the whole specification.

---

## Built for a phone keyboard

After the exercise name, a whole line can be typed without leaving the number layer of the iPhone keyboard or Gboard: digits, space, `/`, `:`, `'`, `@`, `,` and `-` all sit there. Someone who only logs never types `=`; a plan arrives with the `=` already in place, and the athlete types only the numbers after it.

---

## The nine rules

**1. One exercise per line: the name, then the numbers.** Capitals do not matter. The name is everything before the first number, so it can be any words: `bench`, `leg curl`, `bench machine`. Workdown keeps no list of exercises and never maps one name to another.

**2. The first number is the weight; every number after it is one set's reps.** Weight is in kilograms unless it says `lb`.

| Written | Means |
|---|---|
| `bench 60 5 5 5 5 4` | 60 kg: sets of 5, 5, 5, 5 and 4 |
| `squat 225lb 5 5 5` | 225 lb: three sets of 5 |

**3. `5x5` means 5 sets of 5.** Sets come first, as in every gym programme.

| Written | Means |
|---|---|
| `bench 60 5x5` | 60 kg, 5 sets of 5 |
| `row 50 3x10 8` | 50 kg: 3 sets of 10, then one set of 8 |

**4. `/` changes the weight for the sets that follow.**

| Written | Means |
|---|---|
| `squat 100 5 5/90 8 8` | Two sets of 5 at 100 kg, then two sets of 8 at 90 kg |

**5. `x` in front of a number marks reps.** Starting with it means there is no weight; after a weight it reads "for".

| Written | Means |
|---|---|
| `pullup x8 8 6` | No weight: sets of 8, 8 and 6 |
| `burpee x10` | 10 burpees |
| `kb swing 24 x10` | 24 kg for 10 |

**6. Distance, time and calories carry a short unit.**

| Unit | Means |
|---|---|
| `5k`, `400m` | Distance in kilometres or metres |
| `24:10`, `1:02:30` | Time as minutes:seconds or hours:minutes:seconds |
| `10'`, `30"` | Minutes, seconds |
| `10cal` | Calories on a machine |

| Written | Means |
|---|---|
| `run 5k 24:10` | 5 km in 24 minutes 10 seconds |
| `run 6x1k 3:45` | 6 repeats of 1 km, 3:45 each |
| `row 500m 1:38` | 500 m in 1:38 |
| `plank 3x1'` | 3 sets of 1 minute |
| `sled push 152 4x25m` | 152 kg, 4 pushes of 25 m |

**7. Words after the numbers are a note. A line with no numbers, or one ending in `:`, is a heading.**

| Written | Means |
|---|---|
| `squat 140 3 3 2 slow out of the hole` | A log with a note |
| `upper` | A heading: the session's name |
| `3 rounds:` | A heading that starts a block |

**8. `=` separates the plan from what you did.** A line without `=` is a log of what you did. A line ending in `=` is a plan, waiting to be filled in. Numbers after `=` are what you did.

| Written | Means |
|---|---|
| `bench 60 5x5 =` | Plan |
| `bench 60 5x5 = 5 5 5 5 4` | Plan and result |
| `bench 60 5 5 5 5 4` | Log |

**9. A range is a plan.** What you did is one number, so a range only appears before `=`.

| Written | Means |
|---|---|
| `row 50 3x8-12 =` | 50 kg, 3 sets of 8 to 12 |
| `row 50 3x8-12 = 12 10 9` | The plan and the reps you did |
| `run 60-90' =` | Run for 60 to 90 minutes |

---

## Plans and results

**After `=`, the weight is the plan's weight.** Every number is reps; `/` changes the weight, as in rule 4.

| Written | Means |
|---|---|
| `bench 60 5x5 = 5 5 5 5 4` | All at 60 kg |
| `bench 60 5x5 = 5 5/55 8 8` | Two sets at 60 kg, then two sets of 8 at 55 kg |
| `bench 60 5x5 = /55 5 5 5 5 5` | Every set at 55 kg |
| `bench 60 5x5 = 5x5` | As planned |
| `bench 60 5x5 = 5 5` | Two sets done |
| `bench 60 5x5 = skipped` | Not done; the word is a note |
| `run 6x1k 3:45 = 3:44 3:46 3:43 3:45 3:47 3:44` | The time of each repeat |

---

## Blocks

**A heading ending in `:` starts a block; a blank line ends it.** These headings have a meaning:

| Heading | Means |
|---|---|
| `superset:` | Alternate the exercises set by set |
| `3 rounds:` | Repeat the block 3 times |
| `emom 12:` | Start the block every minute for 12 minutes |
| `amrap 20:` | As many rounds as possible in 20 minutes |
| `for time:` | Once through, as fast as possible |

```
emom 12:
kb swing 24 x10
burpee x8

for time:
ski 1000m
run 1k
= 8:41
```

A line holding only `=` and a result closes the block above it with its result.

---

## Extras

**`@` adds effort or pace:** `squat 140 3x3 @8` (effort 8 out of 10), `run 6x1k @3:45`, `squat 4x6 @70%`. `@` with a weight sets the weight: `squat 3x5 @140kg`.

**A date heading dates the session:** `22.12.`, `22.12.2026`, `2026-12-22` or `22 Dec`. Without one, the session has the date it was written or sent. Each date heading starts a new session.

---

## What a parser accepts and what it flags

**A parser accepts the habits of notes apps,** and they change nothing: Markdown marks at the start of a line (`#`, `-`, `- [ ]`, `1.`, `A1.`), a colon after the name (`squat:`), a space before a unit (`8.2 km`, `140 kg`), `×` for `x`.

**A parser never guesses.** It keeps a doubtful line as written, flags it, and suggests a fix only when the fixed line reads cleanly. It flags:

| Line | Why | Suggested fix |
|---|---|---|
| `bench 100 x 5` | `x` with spaces could mean 100 kg for 5 or 100 sets of 5 | `bench 100 5` |
| `deadlift 180x1` | 180 sets: more than 10 sets is almost always a weight | `deadlift 180 1` |
| `ohp 40x8x3` | Three numbers joined by `x` have two readings | `ohp 40 3x8` |
| `row 50 3x8-12` | A range in a log; a range is a plan | `row 50 3x8-12 =` |
| `bench 60 5x5 = 5 5-6` | A range after `=`; what you did is one number | |
| `run 5k 24:10 then 1k cooldown` | The note holds a distance or time: one effort per line | |
| `bench 62,5 5 5` | A comma touches the weight: 62.5 kg, or 62 kg for 5? | `bench 62.5 5 5` |
| `db press 32.5s x10` | Reps mixed with time, distance or calories | |
| `thruster 43` | A weight with no reps says nothing about the work | |

---

## Examples

**A plan, sent the night before:**

```
upper
bench 60 5x5 =
row 50 3x8-12 =
ohp 40 8 8 8 =
pulldown 55 10 10 10 =
```

**The same plan, filled in at the gym:**

```
upper
bench 60 5x5 = 5x5
row 50 3x8-12 = 12 10 9
ohp 40 8 8 8 = 8 8 7
pulldown 55 10 10 10 = /50 10 10 10 machine was taken
```

**A Hyrox simulation, logged:**

```
22.12.
hyrox sim
run 8x1k 3:50
ski 1000m 3:58
sled push 152 50m
sled pull 103 50m
burpee jump 80m
row 1000m 3:52
farmer 48 200m
lunge 20 100m
wall ball 6 100
```

More in [examples/](examples/), as `.wd` files.

---

## Parser

A reference parser in Python, standard library only:

```
python3 -m workdown examples/*.wd
python3 -m workdown session.wd --json
```

The tests check that every example in this README parses as documented: `python3 -m unittest discover tests`.

[docs/findings-0.2-real-world.md](docs/findings-0.2-real-world.md) runs ten real-world sessions, written before Workdown existed, through it.

## Status

Version 0.2, draft. Open an issue with a session you could not write in Workdown.

## Files

Workdown files use the extension `.wd`.

## License

MIT, see [LICENSE](LICENSE).
