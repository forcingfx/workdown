# What real-world sessions do to the 0.1 parser

*This page records version 0.1, tagged `v0.1`. For the current version, see [findings-0.2-real-world.md](findings-0.2-real-world.md).*

**Ten sessions written the way people actually log them, run through the 0.1 reference parser: 6 of 74 lines came out fully right.** The files are in [`examples/real-world/`](../examples/real-world/). Rerun with:

```
python3 -m workdown examples/real-world/*.wd --sent 2026-12-22
```

| Outcome | Lines | What it means |
|---|---|---|
| Read correctly | 6 | Name and numbers as the writer meant |
| Numbers right, name polluted | 4 | `- BENCH`, `ODD: KB SWING`: Markdown bullets and labels end up in the name |
| Read wrongly, without a flag | 14 | The worst case: wrong data that looks fine |
| Flagged, kept as comments | 50 | Nothing lost, but nothing counted |

The spec's own four examples parse with no flags. The gap is between the spec and how people write.

## 1. Sets times reps is the convention, not weight times reps

**Most wrong reads come from one clash.** The spec reads unitless `AxB` as weight times reps. Gyms, coaches and apps write `3x8` as 3 sets of 8.

- `Squat: 140kg 3x3` was read as one set at 140 kg plus 3 reps at 3 kg.
- `Bench 5x5`, `Row 3x8-12`, `Lateral raises 10kg 3x15` and `Farmer carry 2x32kg 4x40m` all went the same way.
- `bench 60 5 5 5 5 5` became 60 reps, then five sets of 5 with no weight.
- `Deadlift 180x1` and `100 x 5,5,4` are weight first, so no single rule reads every line right.

**Decision needed:** keep weight first, switch to sets first with the load written apart (`140kg 3x3`), or read `AxB` as sets times reps only when a load with a unit sits elsewhere on the line, and flag every other two-part case.

## 2. Guessing is worse than flagging

**Fourteen lines were read wrongly without a flag.** A flagged line costs the writer a correction; a wrong line quietly moves their numbers. When a line has more than one reasonable reading, the parser should flag it.

- `felt slow out of the hole on set 3`, an indented note, became an exercise called FELT SLOW OUT OF THE HOLE ON SET with 3 reps.
- `RDL 3x8 @ RPE 7` lost its target, and 7 became a rep count.
- `Sled push 4x25m @ 152kg` became cardio, because the load sat behind `@`, which means target.

## 3. Documents have structure around the sessions

**People write sessions inside notes, so the lines around them need rules.**

- *Markdown:* headings (`# Push day`), bullets (`- Bench`), checkboxes (`- [ ] Dips`), bold (`**Notes:**`).
- *Labels in front of a name:* `A1.`, `B2.`, `C.`, `Strength:`, `Accessory:`, `WU:`, `CD:`, `odd:` and `even:`.
- *Headers that are not a date and a name:* `Week 3 / Day 2 – Heavy Squat`, `Block 2, Week 1, Day A`, `WOD 18/12 "Fran"`.
- *A date on the second line,* under a heading, or several dates in one file (a running log with two days).
- *Programmes, not sessions:* `Mon: Upper` with exercises indented beneath, and `Thu: Upper` repeating an earlier day.

## 4. Notation the spec does not cover

| Written | Meaning | Lines |
|---|---|---|
| `75%` | Percent of a one-rep max | 01, 07 |
| `@ RPE 7`, `(single, RPE 9)` | Effort, with a space or in brackets | 01, 07 |
| `3:45/km`, `@ 4:05/km` | Pace per kilometre | 03, 05 |
| `10'`, `10 min`, `8.2 km`, `10 cal`, `3k` | Units with a space, or short forms | 03, 05, 08, 10 |
| `3x10-12`, `60-90 min` | A range | 06, 07, 09 |
| `3x20s/side`, `3x3/leg`, `1+1` | Per side | 07, 10 |
| `tempo 31X1` | Tempo | 07 |
| `60 → 50 → 40 x 8/6/6` | Drop set chain | 06 |
| `5-5-5-5-5`, `21-15-9` | Rep scheme, sometimes shared by several exercises | 04 |
| `10 KB swings 24kg`, `15 GHD sit-ups` | Reps before the name | 04 |
| `32.5s` | A pair of 32.5 kg dumbbells; `s` collides with seconds | 06 |
| `(cable)`, `(6kg)`, `(eccentric only)` | A note or a load in brackets | 02, 03, 07 |
| `💪`, `??` | Emoji and stray punctuation | 06, 08 |

## 5. Lines that hold more than one exercise

- `Compromised run: 1km run / 1000m ski / 1km run`
- `Tempo: 2km WU, 5km @ 4:05/km, 2km CD`
- `Cable fly superset w/ pushdowns, 3 rounds 15 reps each`
- `21-15-9` followed by `Thrusters 43kg` and `Pull-ups`, where the scheme applies to both.

## Proposed changes for 0.2

1. **Decide `AxB`** (section 1), and flag any two-part line the rule cannot settle.
2. **Flag instead of guess:** a line with leftover words, two readings, or a number with no place is flagged, never read.
3. **Strip structure:** Markdown headings, bullets, checkboxes and bold; `A1.`-style and `Word:`-style labels become a label on the entry, not part of the name.
4. **Headers:** a date anywhere in the first lines, weekday prefixes (`Mon 15.12.`), month names (`17 Dec`), and a new session at every date line.
5. **Notation:** `%`, `RPE` with a space, pace `/km`, units after a space, ranges, `/side`, brackets as comments, emoji ignored.
6. **Scope:** decide whether multi-day programmes (`Mon: Upper`) and shared rep schemes (`21-15-9`) belong in Workdown or in a later version.
