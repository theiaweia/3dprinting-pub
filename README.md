# 3dprinting-pub

3D-printing projects for a Bambu Lab X2D: parametric CAD in Python ([build123d](https://github.com/gumyr/build123d)), notes, and browser tools.

**Website:** https://theiaweia.github.io/3dprinting-pub/

## Projects

- [Desk fan](projects/desk-fan/)
- [Dyson rug clip (Gen5detect)](projects/dyson-rug-clip/)
- [Parametric Jar & Container Studio (Bambu Lab X2D)](projects/parametric-jar/)

## Running the CAD scripts

The scripts import `lib/common.py` (shared fits and helpers). With build123d installed:

```
PYTHONPATH=lib python projects/<name>/<script>.py
```

Each project's README has its measurements, print settings and revision history. Its `AGENTS.md` is the working handoff (decisions, status, risks).

## License

MIT (see `LICENSE`). The parametric jar page embeds Bambu Lab X2D profile data from Bambu Studio (AGPL-3.0) to write its starter .3mf.

This repository is generated automatically from a private working repo; changes made here are overwritten.
