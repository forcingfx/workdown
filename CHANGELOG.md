# Changelog

## 0.2 (draft)

- Nine rules, built for typing on a phone's number keyboard; the README is the whole specification.
- The first number is the weight; numbers after it are reps per set; `5x5` is sets times reps.
- `/` changes the weight; `x` in front of a number marks reps.
- `=` separates plan from result: no `=` is a log, a trailing `=` is a plan.
- A range (`3x8-12`, `60-90'`) is a plan; a range in a log is flagged.
- A note that holds a distance or a time is flagged: one effort per line.
- Words after the numbers are a note; tags, `//` comments, `BW`, `w` and the fixed header are gone.
- The parser never guesses: it flags lines with two readings and suggests a fix that reads cleanly.

## 0.1 (draft)

- Units decide meaning; unitless numbers read as weight, reps, sets.
- Open exercise names with no mapping; type (strength, carry, cardio) comes from the notation.
- Tags in square brackets are part of an exercise's identity.
- Targets (`@`), results (`=`), rest (`rest 1:00`, also `r1:00`).
- Groupings: `SUPERSET:`, `N ROUNDS:`, `EMOM N:`, `AMRAP N:`, `FOR TIME:`.
- Forgiveness rules, including four date formats.
