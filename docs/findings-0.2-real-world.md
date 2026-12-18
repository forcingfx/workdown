# What real-world sessions do to the 0.2 parser

**The same ten unchanged files, run through the 0.2 parser: lines read wrongly without a flag fell from 14 to 5.** The files are in [`examples/real-world/`](../examples/real-world/); they were written before 0.2 and were not edited for it. Rerun with:

```
python3 -m workdown examples/real-world/*.wd --sent 2026-12-22
```

| Outcome | Lines |
|---|---|
| Headings read as headings | 15 |
| Exercises read as the writer meant | 15 |
| Exercises read correctly, but as a log where the writer meant a plan | 6 |
| Read wrongly, without a flag | 5 |
| Flagged, kept as written | 38 |
| **All non-blank lines** | **79** |

The spec's own examples, all 27 lines, parse with no flags.

## The five wrong reads

- **Lines holding several efforts:** `Compromised run: 1km run / 1000m ski / 1km run` and `Tempo: 2km WU, 5km @ 4:05/km, 2km CD` read the first distance and keep the rest as a note.
- **Summary lines:** `Total 9 km` becomes an exercise called TOTAL; `Time: 4:32 Rx` becomes an exercise called TIME.
- **An exercise with no numbers:** `Pull-ups`, under a CrossFit rep scheme, becomes a heading and the session's name.

## Plans written without `=`

**Six lines from the coach template (07) and the weekly routine (09) are plans,** but 0.2 reads a line without `=` as a log. They were written before the rule existed; a plan written for 0.2 ends each line in `=`.

## Why 38 lines are flagged

| Habit | Lines | Example |
|---|---|---|
| `x` with spaces, or three numbers joined by `x` | 10 | `ohp 40 x 8 x 3`, `Comp bench 100 x 5,5,4` |
| Headings and notes that hold numbers | 8 | `Week 3 / Day 2`, `WOD 18/12 "Fran"`, `felt slow ... on set 3` |
| CrossFit rep schemes and reps before the name | 6 | `21-15-9`, `10 KB swings 24kg`, `5-5-5-5-5` |
| Rep or time ranges | 4 | `3x8-12`, `60-90 min` |
| Per side | 3 | `3x20s/side`, `3x3/leg`, `1+1 x 5` |
| Two implements | 2 | `2x22kg`, `2x32kg` |
| Reps mixed with time or calories | 2 | `32.5s x 10, 9, 8`, `10 cal x 5` |
| Other | 3 | `180x1`, `185 lbs??`, `6 x 1km` with no name |

**11 flags come with a suggested fix, and 10 of those are right.** The parser offers a fix only when the fixed line itself reads cleanly. The wrong one: `Wall balls 4 x 25 (6kg)` is offered as `Wall balls 4 25`, which reads 4 kg for 25 reps; the writer meant 4 sets of 25 at 6 kg.

## Open questions for 0.3

1. **Ranges:** `3x8-12` is common in plans and in no way ambiguous; it could become rule 9.
2. **Notes that hold data:** a note containing a distance or a time (`1km run / 1000m ski`) could be flagged instead of kept quietly.
3. **Rep schemes:** `21-15-9` shared by the lines below it is the CrossFit standard; whether Workdown covers it is a scope decision.
4. **Two implements and per side:** `2x24kg` and `/side` appear in 5 of the 79 lines.
