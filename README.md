# News image — Friday 4 December 2026

One image summing up the world's news of Friday 4 December 2026: dated
stories across world regions, numbered cards with verification badges
(OFFICIAL / REPORTED / CLAIM), a UTC timeline, a pin map, one-line briefs,
and a DATE CHECK box listing prior-day stories left out.

## Run it

```sh
python3 main.py
```

`main.py` (Python standard library only) copies the committed `entry.png`
to `$MAKEFUN_OUTPUT_DIR/entry.png` (fallback `/output/entry.png`), validates
it, and always exits 0. The artwork itself is rendered at build time by
`gen_image.py` (Pillow) and committed as `entry.png` (1024×1024, ≤1 MiB).
