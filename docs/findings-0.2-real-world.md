# What real-world sessions do to the 0.2 parser

**Ten sessions written before Workdown existed, run unchanged through the 0.2 parser: 3 of 79 lines are read wrongly without a flag, down from 14 under 0.1.** The files are in [`examples/real-world/`](../examples/real-world/). Rerun with:

```
python3 -m workdown examples/real-world/*.wd --sent 2026-12-22
```

| Outcome | Lines |
|---|---|
| Headings read as headings | 15 |
| Exercises read as the writer meant | 15 |
| Exercises read correctly, but as a log where the writer meant a plan | 4 |
| Read wrongly, without a flag | 3 |
| Flagged, kept as written | 42 |
| **All non-blank lines** | **79** |

Every example in the [README](../README.md) parses as documented, and every row of its flag table flags as documented.

## The three wrong reads

- **Summary lines:** `Total 9 km` becomes an exercise called TOTAL; `Time: 4:32 Rx` becomes an exercise called TIME.
- **An exercise with no numbers:** `Pull-ups`, under a CrossFit rep scheme, becomes a heading and the session's name.

## Plans written without `=`

**Four lines from the coach template (07) and the weekly routine (09) are plans,** but a line without `=` is a log. A plan written for Workdown ends each line in `=`. Lines with a range (`Row 3x8-12`) are flagged instead, because a range is always a plan, and come with the `=` added as a fix.

## Why 42 lines are flagged

| Reason | Lines | Example |
|---|---|---|
| `x` with spaces, three numbers joined by `x`, or more than 10 sets | 14 | `ohp 40 x 8 x 3`, `Comp bench 100 x 5,5,4`, `Deadlift 180x1` |
| A number with nothing to measure: headings and notes that hold numbers, a weight with no reps | 8 | `Week 3 / Day 2`, `felt slow ... on set 3`, `Thrusters 43kg` |
| Notation Workdown does not have | 6 | `21-15-9`, `3x20s/side`, `2x22kg`, `185 lbs??` |
| A note that holds a distance or time | 4 | `1km run / 1000m ski / 1km run`, `rest 2:00` |
| A range in a log | 4 | `Row 3x8-12`, `60-90 min` |
| No exercise name: reps or sets before the name | 4 | `10 KB swings 24kg`, `6 x 1km` |
| Reps mixed with time or calories | 2 | `32.5s x 10, 9, 8`, `10 cal x 5` |

**14 flags come with a suggested fix, and 13 of those are right.** The parser offers a fix only when the fixed line itself reads cleanly. The wrong one: `Wall balls 4 x 25 (6kg)` is offered as `Wall balls 4 25`, which reads 4 kg for 25 reps; the writer meant 4 sets of 25 at 6 kg.

## Open questions

1. **Rest:** `rest 2:00` and `rest 90s` are common in plans and are now flagged, because the note holds a time. A tenth rule could make `rest` a known word.
2. **Rep schemes:** `21-15-9` shared by the lines below it is the CrossFit standard; whether Workdown covers it is a scope decision.
3. **Two implements and per side:** `2x24kg` and `/side` appear in 5 of the 79 lines.
4. **Summary lines:** `Total 9 km` and `Time: 4:32` could be recognised by a known word, or left to the writer.
