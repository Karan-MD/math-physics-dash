# Math & Physics Dash

This is the separate reference recreation project. Its implementation and
dependencies are isolated under `reference_game/`; it does not depend on or
modify root-level game files.

## Pacing and difficulty

The continuous run has nine mechanic sections. Their minimum target durations
rise from **10.5 to 16 seconds**, and their lengths are derived from those
durations and each section's maximum speed. A smoothstep ramp raises world
speed from **210 to 300 px/s** without abrupt portal jumps. Every section is
fixed-step tested to last at least 10 seconds.

The route also has more deterministic hurdles and gradually larger obstacle
sizes. The green final section contains 11 hand-authored patterns that follow
the graph contour. At the inverted-gravity portal, only the playfield turns
180 degrees over a configurable 0.6 seconds; the HUD remains upright.
The final equation is still a provisional interpretation of the small
formula shown in the reference.

## Run the game

From this directory:

```powershell
uv run python main.py
```

For the browser build, the repository's GitHub Pages workflow compiles this
same Pygame project to WebAssembly and publishes it as a static site. The game
accepts keyboard, mouse, and touchscreen input.

## Play on another device

Open [Math & Physics Dash](https://karan-md.github.io/math-physics-dash/) in a
modern browser. The first launch needs an internet connection to download the
Pygbag/Python runtime.

Press **Space**, **Up**, **W**, **Enter**, or click/tap to start and jump.
Press **P** or **Esc** to pause/resume; press **R** to restart.
In the ship section, hold a movement key, the left mouse button, or touch to
rise; release to fall. Cube jumps are higher, and jump presses shortly before
landing are buffered to make obstacle timing more forgiving.
From the ready screen, press **2** to start directly in the ship section for
testing. It begins at 18% with a 1.5-second safe practice lead-in and on-screen
control instructions before the first gate.
In the ball section, press or click to flip gravity between floor and ceiling.
From the ready screen, press **3** to start directly in the ball section at
28%, with its own 1.5-second practice lead-in and eight alternating hurdles.
In the UFO section, press or click while on the ground to hop. From the ready
screen, press **4** to start directly at 37%, with a 1.5-second practice
lead-in and seven hurdles.
In the inverted section, gravity points toward the ceiling; press or click
while grounded there to hop downward. Press **5** to practice it directly.
Press **6** to practice the mirrored section (obstacles are reversed in order;
world scroll and gravity are not). Press **7** for the doubled-frequency
section. Press **8** for the dual-path section; Space/click/tap switches the
single player between the two paths. Press **9** to practice the green final
function section directly.

The current data-driven progress boundaries are cube 0–18%, ship 18–28%,
ball 28–37%, UFO 37–46%, inverted 46–55%, mirror 55–64%, x2 64–73%, and
dual 73–82%, and final function 82–100%. Transform sections have a 1.5-second
protected introduction.

| Section | Minimum target | End speed | Hurdles |
|---|---:|---:|---:|
| Cube | 10.5 s | 220 px/s | 9 |
| Ship | 11 s | 230 px/s | 6 gates |
| Ball | 11.5 s | 240 px/s | 8 |
| UFO | 12 s | 250 px/s | 7 |
| Inverted | 12.5 s | 260 px/s | 7 |
| Mirror | 13 s | 270 px/s | 6 |
| x2 | 13.5 s | 280 px/s | 8 |
| Dual | 14 s | 290 px/s | 10 |
| Final | 16 s | 300 px/s | 11 |

## Run the tests

From this directory:

```powershell
uv run python -m unittest discover -s tests -v
```

See `docs/REFERENCE_SPEC.md` for observations from the reference video,
`docs/TODO.md` for unresolved visual/mechanics questions, and
`docs/MATH_AND_PHYSICS.md` for the equations and units.
