# Workdown

**A Markdown-like notation system for fitness and workouts.**

Plain text for training sessions that people can read and software can parse.

```
2026/12/22 - UPPER
BENCH     60x5x5
ROW       50x10x3
OVERHEAD  40x8x3
PULLDOWN  55x10x3
```

`BENCH 60x5x5` is 60 kg for 5 sets of 5 reps. Write it on paper, text it to yourself, paste it into a calendar entry: it reads the same everywhere, and a parser turns it into sets.

## Why

Every training app has its own logging screen, and every coach writes sessions their own way. A plain-text format lets a session move between paper, chat, notes and software without being retyped. It is to a workout log what Markdown is to a document.

## Three ideas

- **Every number says what it measures.** `kg`, `m`, `1:30`, `cal`: a unit tells the parser what a number is. Order matters only for unitless weight, reps and sets.
- **Names are just names.** Workdown has no list of exercises. `BENCH`, `LEG CURL` and `SANDBAG THING` are all valid, and the parser never maps one name to another.
- **No line is ever thrown away.** Spacing, capitals, `x` or `×`, `kg` or no `kg`: the parser accepts what a tired person types on a phone, and keeps anything it cannot read as a comment.

## It is not only for lifting

The notation decides the type of exercise: reps make it **strength**, a load over a distance makes it **carry**, and distance, time, pace or calories make it **cardio**.

```
2026-12-22 - HYROX SIM
RUN        1km x8 @3:50 rest 1:00
SLED PUSH  152kg x50m
ROW        1000m @1:52
WALL BALL  6kg x100
```

The same name can mean two exercises: `ROW 50x10x3` (strength) and `ROW 1000m` (cardio) keep separate histories.

## Read more

- [SPEC.md](SPEC.md): the full format, including tags, groupings (supersets, rounds, EMOM, AMRAP, for time), log markers and the forgiveness rules.
- [examples/](examples/): sessions written in Workdown, as `.wd` files.

## Status

Version 0.1, draft. The format is open for comment.

## Contributing

Open an issue with the session you could not write in Workdown. Real sessions that do not fit are the most useful input.

## Files

Workdown files use the extension `.wd`.

## License

MIT, see [LICENSE](LICENSE).

## Parser

A reference parser in Python (standard library only) reads `.wd` files:

```
python3 -m workdown examples/*.wd
```

[docs/findings-0.1-real-world.md](docs/findings-0.1-real-world.md) shows what ten real-world sessions do to it.
