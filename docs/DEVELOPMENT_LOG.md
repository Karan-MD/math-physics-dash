# Development log

## Milestones

- [x] M0 — Inspect the reference and document the visual/mechanics
  specification, including uncertainties.
- [x] M1 — Create the separate project skeleton and pure math engine; test
  projectile equations and physics independently of Pygame.
- [x] M2 — Portrait Pygame window, reference HUD, responsive cube, and first
  deterministic obstacle course.
- [x] M3 — Ship sine-wave mode and portal transition.
- [x] M4 — Ball gravity-switch / square-wave mode.
- [x] M5 — UFO mode.
- [x] M6 — Upside-down and mirror transforms, x2 frequency portal, and dual
  paths.
- [x] M7 — Green piecewise-function ending and continuous progress.
- [ ] M8 — Difficulty, collision, polish, sound, and performance.
- [ ] M9 — Packaging, README, manual checklist, and final test pass.

## M0 — Reference inspection

- Inspected representative frames from the opening through the final frame of
  `VID_20261214_032954_892.mp4`.
- Added `REFERENCE_SPEC.md` and `TODO.md`.
- Recorded an additional gravity-inversion section at approximately 46–55%,
  separate from the mirror portal at approximately 55–64%.
- Observed HUD progress near 87% at the final sampled frame; full completion
  is not shown.
- No gameplay code or assets were added. The existing root-level prototype
  was left untouched.

## M1 — Pure math and projectile physics

- Added the separate `reference_game/` Python project, with pure mode
  mathematics in `game/math_engine.py` and vertical motion/fixed-step logic in
  `game/physics.py`.
- Documented screen-coordinate signs, units, formulas, and worked jump
  calculations in `docs/MATH_AND_PHYSICS.md`.
- Added standard-library unit tests for projectile equations, apex/flight
  calculations, mode math helpers, and fixed-step behavior.
- Validation: 16 unit tests passed; Pylance reported no diagnostics for the
  changed Python modules and tests.
- No Pygame loop or rendering was added; that begins in M2.

## M2 — Portrait cube section

- Added the Pygame application loop, responsive portrait scaling, reference
  title/HUD/equation/label, attempt count, and start/pause/retry states.
- Added a deterministic eight-obstacle cube course covering the configured
  0–18% route segment, with tested jump-envelope spacing.
- Added Pygame input mapping, AABB/triangle collision, session rules, and a
  separate renderer.
- Added `pygame-ce` to the separate project's dependencies via `uv`.
- Validation: 30 unit tests passed; Pylance reported no diagnostics for the
  game modules. `uv run python -c "import pygame; print(pygame.version.ver)"`
  reported pygame-ce 2.5.8.
- Launched `uv run --no-sync python main.py` and observed the portrait window
  with the requested HUD elements. The captured frame was in a crashed state
  near 6% progress; later collision simulations showed the nearby first block
  had only five safe integer launch positions with the original jump settings.
  Manual start/jump/pause/retry checks remain pending.
- The existing root-level prototype was not edited.

## M3 — Ship sine-wave section

- Added a data-configured cube-to-ship portal at 18% and a ship section ending
  at 28%, with deterministic gates positioned along the sine guide.
- Added fixed-step hold-to-rise/release-to-fall ship acceleration for
  keyboard, left mouse, and touch input. The displayed sine curve sets the
  corridor center and gate openings; thrust controls the ship's actual
  vertical position.
- Added the dark-purple ship palette, ship silhouette, sine corridor, equation,
  and mechanic label while retaining the shared portrait HUD.
- Documented the controls, units, acceleration equations, and distinction
  between the sine guide and the input-controlled ship in
  `docs/MATH_AND_PHYSICS.md`.
- Validation: 35 unit tests passed; workspace Pylance diagnostics were empty.
  A headless smoke test initialized the app, rendered one frame, and exited
  cleanly. Manual keyboard/mouse/touch playtesting remains unchecked because
  the VS Code window was actively in use during the UI check.

## M2 playability adjustment — cube obstacle reachability

- The user's repeated playtests exposed a real fairness issue. With the
  original `-600 px/s` jump impulse, a fixed-step simulation found only five
  integer launch positions for the first block and no safe launch for the
  later 66 px block.
- Increased the cube jump impulse to `-780 px/s` (about 169 px rise) and added
  a 0.15-second jump-input buffer for presses made just before landing.
- Added a regression test that simulates all eight obstacles using the actual
  collision geometry and requires at least 40 safe integer launch positions
  per obstacle. A second route-level test verifies a timed sequence clears all
  eight and reaches the ship portal.
- Validation: 38 unit tests passed; workspace Pylance diagnostics were empty.

## Ship section onboarding

- Added the `2` key shortcut to start directly in the ship section at 18% for
  testing.
- Added a 1.5-second protected familiarization period with visible control
  instructions, a safe vertical band, and a centered restart at its end.
- Moved the first ship gate to 460 px after the portal. At the configured
  210 px/s scroll speed, it reaches the player about 2.06 seconds after entry,
  leaving roughly 0.56 seconds after the practice period.
- Automated direct-start, safe-period, and gate-delay checks are included;
  manual UI verification remains pending.

## M4 — Ball gravity-switch section

- Extended the route with a ball portal at 28% and a section ending at 37%.
- Added a direct `3` start for testing, a 1.5-second practice lead-in, and
  click/Space gravity toggles between floor-directed and ceiling-directed
  acceleration. Gravity is now `1200 px/s^2`; each toggle also reverses
  vertical velocity for a faster, deliberately arcade-like flip.
- Added six deterministic hazards alternating between the floor and ceiling,
  plus the ball player drawing, gravity indicator, equation, and mechanic
  label. Increased hurdle size to `60 × 56 px`, tightened spacing to `280 px`,
  and extended the course to `6100 px` without changing the player ball size.
- Documented the signed-acceleration model, screen-coordinate direction, and
  practice timing in `docs/MATH_AND_PHYSICS.md`.
- Validation: 48 unit tests passed, including portal/progress, toggle physics,
  practice timing, deterministic hazards, both collision sides, and rendering.
  A deterministic toggle schedule also clears all six hazards. `compileall`,
  Pylance workspace diagnostics, and a headless direct-start render/exit smoke
  test passed. Manual interactive playtesting remains pending.

## M5 — UFO hopping section

- Added the UFO section after the ball portal at 37%, a direct `4` start, and
  a 1.5-second safe introduction. M6 later split its initially longer route
  at 46% to keep the reference's upside-down section separate.
- Added grounded, input-triggered hops with `v₀ = -560 px/s` and
  `g = 1200 px/s²`. The absolute-sine curve is a rendered guide only; it does
  not override the player's physics.
- Added deterministic alternating spike/block hazards, a UFO player drawing,
  warm palette, equation, and `UFO = |SIN|` mechanic label. The current
  37–46% segment contains three hazards.
- Documented the formula, units, hop envelope, and controls in
  `docs/MATH_AND_PHYSICS.md`.
- Validation: 55 unit tests passed, including transition/progress, grounded
  hop behavior, safe introduction, collision, and deterministic section
  traversal. `compileall`, Pylance workspace diagnostics, and a headless
  direct-start/hop smoke test passed. Manual interactive playtesting remains
  pending.

## M6 — Gravity, mirror, x2, and dual portals

- Extended the data-driven route through 82%, separating UFO (37–46%),
  inverted gravity (46–55%), mirror (55–64%), x2 (64–73%), and dual paths
  (73–82%). Each new portal has a 1.5-second protected introduction and a
  direct practice shortcut on keys `5`–`8`.
- Added ceiling-directed gravity and downward hops for the inverted section;
  ceiling-attached blocks and spikes use the mirrored collision geometry.
- Defined mirror mode as reflecting obstacle centers around the section
  midpoint. This reverses obstacle order but keeps world scrolling forward
  and does not change gravity.
- Added a triangle-wave guide whose frequency is multiplied by two and
  deterministic hazards on both corridor surfaces.
- Added paired `center ± A*sin(...)` paths. One player can switch instantly
  between paths; each hazard collides only on its tagged active lane. This
  playable choice is provisional because the video does not establish
  whether it uses one switchable player or two synchronized players.
- Documented the equations, units, collision behavior, timeline, and remaining
  visual uncertainties. Added direct-start, transition, mirror-order,
  inverted-collision, dual-lane, and deterministic route-clear tests.
- Validation: 65 unit tests passed; `compileall` and Pylance workspace
  diagnostics were clean. Headless rendering covers every new mode. Manual
  interactive playtesting remains pending.

## M7 — Green final function

- Extended the route from 82% to 100% and made the piecewise-function path
  drive the final player position through a pure math function.
- Added the green playfield, one-function subtitle, 82–100% progress, matching
  component equation card, and direct `9` practice start.
- Kept the final component sequence (sine, absolute sine, triangle) explicitly
  provisional because the reference formula is not fully legible.
- Added math, progress, transition, direct-start, renderer, and key-mapping
  regression tests. Documented variables, units, interval behavior, and
  continuity in `docs/MATH_AND_PHYSICS.md`.
- Validation: 70 unit tests passed; `compileall` and workspace Pylance
  diagnostics were clean. A headless Pygame render/update smoke test reached
  final mode at 83.6% with no runtime error. Manual interactive playtesting
  remains pending.

## M8 — Core gameplay audit and finale hurdles

- Stage A audit found the separate `reference_game/` structure, pure math
  module, fixed-step physics, reference HUD, and existing deterministic
  sections are useful and were preserved. The reference route has nine
  continuous mechanic sections; it is not the seven-level root prototype.
- The main visual gap is that sections have different palettes but mostly
  static playfields; there is no speed ramp, audio, or full transition-effect
  system. The mirror reflects obstacle order rather than reversing world
  travel, and dual mode currently switches one player between paths.
- `math_engine.py`, `physics.py`, `collision.py`, `input.py`, and `main.py`
  remain useful as-is. The smallest fix for the confirmed final-section
  gameplay gap was to extend `config.py`, `level.py`, `session.py`,
  `renderer.py`, and their existing tests instead of rewriting the app.
- The final section previously auto-positioned the player on the function and
  had no obstacles or collision. It now uses the piecewise function as a
  moving ground contour, applies projectile jumping relative to that contour,
  and includes a hand-authored sequence of spikes and blocks with real
  collision detection.
- Added fixed-step airborne cube rotation and a quarter-turn landing settle.
- Backup snapshot: `reference_game-pre-overhaul-20261215` under the session
  files directory. No repository files were reverted or overwritten.
- Validation before the pacing pass: 74 unit tests passed; `compileall`,
  `git diff --check`, and
  targeted Pylance diagnostics for the changed renderer/session/tests passed.
  Headless final-section preview shows the contour and first spike ahead of
  the player at 84.8%, with the session still playing. Inverted-portal frames
  at 0%, 50%, and 100% rotation show the 180-degree playfield turn while the
  HUD stays upright; the session remains in PLAYING after the turn.
  Interactive playtesting and broader M8 balancing/polish remain pending.
- Video comparison: the 46–55% passage visibly moves gameplay to the ceiling
  while the HUD stays upright; the separately labeled mirror section follows.
  Sampled frames establish the destination but not the exact animation.
  Implemented a configurable 0.6-second 180-degree playfield turn as a
  provisional reconstruction; HUD, physics, and collision remain separate.

## M8 — Longer, faster, denser sections

- Treated the nine continuous mechanic sections as the requested levels.
  Their target durations increase from 10.5 seconds to 16 seconds; section
  lengths are derived from target duration times the section's ending speed.
  This ensures the actual fixed-step duration is never below the target.
- Added a smoothstep speed curve from 210 to 300 px/s with 10 px/s increases
  between section endpoints. World movement in every mode uses this value,
  while the existing progress percentages remain unchanged.
- Expanded deterministic obstacle counts: 9 cube obstacles, 6 ship gates,
  8 ball hurdles, 7 UFO hurdles, 7 inverted hurdles, 6 mirror hurdles,
  8 x2 hurdles, 10 dual hazards, and 11 final patterns. Later sections also
  use larger hurdle dimensions; ship gates have a narrower safe opening.
- Updated the final wave frequency to match the expanded 4,800 px final
  section, keeping one complete cycle per function component.
- Added fixed-step tests for the 10-second floor and monotonic speed curve;
  adjusted deterministic practice schedules and verified all mode routes
  remain clearable.
- Validation after the pacing pass: 76 unit tests passed, including a
  fixed-step simulation confirming all nine sections last at least 10 seconds
  and route-clear tests for every obstacle pattern. `compileall`, `git diff
  --check`, and targeted Pylance diagnostics for the changed game modules and
  tests passed. Interactive full-run balancing remains pending.

## Decisions and constraints

- The recreation will be developed under `reference_game/`, separate from
  the existing prototype.
- The user-provided video is the primary visual reference. Written percentage
  estimates and unclear fine print are recorded as provisional rather than
  silently treated as facts.
- All art will be original geometric drawing; the video watermark and
  creator overlays will not be recreated.
- Ship controls use the user's selected classic hold-to-rise/release-to-fall
  behavior; the reference video's exact input behavior remains unclear.
- Continue developing in separate milestones; interactive M8 balancing,
  polish, sound, and performance remain pending.
