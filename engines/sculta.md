# Optional Sculta geometry

Use the native [Sculta v0.4.7](https://github.com/wrong-nebula/sculta/releases/tag/v0.4.7)
CLI for hard surfaces, cutaways or drilled parts. The project does not bundle
the GPL-3.0-or-later executable. Use a verified native release or build from
the v0.4.7 source directory with Rust and Cargo.

```sh
cargo build --locked --release -j 2 -p sculta-cli
export SCULTA="$PWD/target/release/sculta"
```

From the lesson-motion root, with SCULTA set or sculta on PATH, run

```sh
python3 engines/sculta.py engines/sculta_plate.sculta out/sculta/plate.glb
python3 -m unittest discover -s tests -p test_sculta.py
```

The adapter passes trusted authored text on stdin, disables file imports and
requests strict manifold checks on the scene. Use the adjacent isometric PNG
to check the shape before animating the Y-up GLB. The example has a central
bore and four smaller through holes. Sculta reports a watertight mesh with
328 vertices, 672 faces and genus 5. Treat dimensions as metres by default.

Set SCULTA explicitly to enable the native integration test. The npm wrapper
in v0.4.7 rejects the native `--no-fs` option.

## Local timing check

On Linux x86-64 the locked release build took 122 seconds after dependency
fetching with Rust 1.85.1 and two jobs. For each v0.4.7 CLI below, one warmup
preceded seven fresh processes. Each received the example on stdin with
`eval --strict --out plate.glb --render plate.png --view iso`. Median wall
times include process startup and output writes.

| Invocation | Median |
| --- | ---: |
| Local release build | 12.0 ms |
| Published Linux musl binary | 12.7 ms |
| Direct Node invocation of npm CLI | 213.5 ms |
| Offline npx with local package | 521.6 ms |

All four produced byte-identical 512 px previews. GLB bytes varied across
builds. These figures cover one small model on a shared machine. They do
not measure animation speed or a long-running WASM process.

## Animate the result

Use `python render.py plate_demo --silent` after exporting the part.
The Three.js viewer reads out/sculta/plate.glb, recentres it without
changing its proportions and moves the camera. For another trusted GLB,
change the name in [the scene recipe](../lessons/plate_demo.json).
A GLB already includes geometry, so rendering one does not require Rust.
Use a consistent orientation and verify cut-throughs in the rotated view.
The camera normalises the displayed size. Compare objects within a single
model when relative size matters. Sculta timings exclude Three.js and
video encoding. Keep secrets, uploads and private meshes out of the repo.
