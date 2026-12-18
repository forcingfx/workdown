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

## The eight rules

1. One exercise per line: the name, then the numbers.
2. The first number is the weight; every number after it is one set's reps.
3. `5x5` means 5 sets of 5.
4. `/` changes the weight: `squat 100 5 5/90 8 8`.
5. `x` in front of a number marks reps: `pullup x8 8 6` has no weight.
6. Distance, time and calories carry a short unit: `5k`, `400m`, `24:10`, `10'`, `10cal`.
7. Words after the numbers are a note. A line with no numbers, or one ending in `:`, is a heading.
8. `=` separates the plan from what you did: `bench 60 5x5 =` is a plan, `bench 60 5x5 = 5 5 5 5 4` is the plan and the result, and a line without `=` is a log.

## Built for a phone keyboard

After the exercise name, a whole line can be typed without leaving the number layer of the iPhone keyboard or Gboard: digits, space, `/`, `:`, `'`, `@` and `,` all sit there. Someone who only logs never types `=`; a plan arrives with the `=` already in place.

## It is not only for lifting

```
hyrox sim
run 8x1k 3:50
ski 1000m 3:58
sled push 152 50m
wall ball 6 100
```

## Read more

- [SPEC.md](SPEC.md): the full format, with plans and results, blocks (`emom 12:`, `3 rounds:`), extras and what a parser flags.
- [examples/](examples/): sessions written in Workdown, as `.wd` files.
- [docs/findings-0.2-real-world.md](docs/findings-0.2-real-world.md): ten real-world sessions run through the parser.

## Parser

A reference parser in Python, standard library only:

```
python3 -m workdown examples/*.wd
```

It never guesses: a line with two readings is flagged, kept as written, and given a suggested fix when the fix reads cleanly.

## Status

Version 0.2, draft. Open an issue with a session you could not write in Workdown.

## Files

Workdown files use the extension `.wd`.

## License

MIT, see [LICENSE](LICENSE).
