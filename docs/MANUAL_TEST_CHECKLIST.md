# Manual test checklist

Unchecked UI items remain pending and must not be reported as passed until
they are manually verified.

## M1 — pure math and physics

- [x] Run `python -m unittest discover -s tests -v` from `reference_game/`
  (16 tests passed).
- [x] Unit tests verify the worked jump reaches its apex after 0.5 seconds and
  returns to its starting height after 1 second.
- [x] Unit tests verify different render-frame partitions produce the same
  count of fixed physics steps.

## M2 — first playable window

- [x] Launch the portrait window and verify title, subtitle, progress bar,
  percentage, attempt counter, playfield, equation, and yellow label fit. The
  captured visual was at a crashed state near 6%; follow-up simulation found
  the first block's original timing window was only five integer start points.
- [x] Automated fixed-step collision simulation verifies each cube obstacle
  has at least 40 integer launch positions that clear it.
- [x] Automated route-level test clears all nine cube obstacles and reaches
  the ship portal with a feasible sequence of jumps.
- [x] Unit test verifies a jump pressed just before landing is buffered.
- [ ] Jump with keyboard, mouse, and pointer/touch input.
- [ ] Pause, resume, retry, and close without a stuck input state.
- [ ] Check the first deterministic obstacle route at multiple window sizes.

## M3–M7 — automated mode and transition checks

- [x] Unit tests verify the ship portal at 18%, route progress to 28%, and
  deterministic gate placement along the sine function.
- [x] Unit tests verify thrust/release acceleration, ship gate and corridor
  collisions, input-release mapping, and ship rendering.
- [x] Unit tests verify direct ship start at 18%, a 1.5-second safe lead-in,
  and at least 0.5 seconds between practice ending and first gate contact.
- [x] Unit tests verify the ball portal at 28%, progress to 37%, direct start,
  timed practice lead-in, gravity switching, and floor/ceiling collisions.
- [x] A deterministic toggle-schedule simulation clears all eight ball
  hazards and completes the section.
- [x] Unit tests verify the UFO portal at 37%, its 46% boundary, direct start,
  grounded hop input, practice lead-in, and hazard collisions.
- [x] A deterministic hop schedule clears the seven UFO obstacles and reaches
  the gravity portal.
- [x] Unit tests verify the 46%, 55%, 64%, and 73% portal boundaries and their
  progress mapping.
- [x] Unit tests verify the 82% final-function boundary, its path at component
  joins, deterministic hurdle collision, a jump schedule through every final
  hurdle, and completion at 100%.
- [x] Unit tests verify airborne cube rotation advances with fixed physics
  steps and settles on landing.
- [x] Inverted-gravity tests verify ceiling starts, downward hop impulses, and
  ceiling-attached hazard collision geometry.
- [x] Mirror tests verify reflected obstacle ordering while world x continues
  to increase.
- [x] x2 tests cover doubled-frequency guide setup and floor/ceiling hazards.
- [x] Dual tests cover both symmetric paths, lane switching, and collisions
  only on the active lane.
- [x] Deterministic input schedules clear the inverted, mirror, x2, and dual
  sections.
- [x] Fixed-step timing tests verify every section meets its 10-second
  minimum, target durations increase, and scroll speed rises smoothly from
  210 to 300 px/s.
- [x] Deterministic route tests clear the expanded hazards, including all 11
  final-section patterns.
- [x] Headless rendering covers every new mode.
- [ ] Manually verify all newly implemented mechanics in the interactive game.
- [ ] Press `2` from READY and verify the ship practice instructions and
  familiarization period before playing through the ship section.
- [ ] Press `3` from READY and verify ball practice instructions, tap/click
  gravity switching, and the alternating floor/ceiling hazards.
- [ ] Press `4` from READY and verify the UFO practice hint, tap-to-hop
  control, absolute-sine guide, and alternating hazards.
- [ ] Press `5`, `6`, `7`, and `8` from READY and verify each portal's direct
  practice start and familiarization hint.
- [ ] Press `9` from READY and verify the green final section starts at 82%.
- [ ] In key `9` practice, jump over the single, double, and triple spikes and
  blocks that follow the green contour; verify landing and retry remain usable.
- [ ] Hold and release keyboard input, left click, and touch during the ship
  section; verify rise/fall response and the 18% portal transition.
- [ ] Pass through each ship gate within its sine-guided opening and verify
  ceiling, floor, and gate collisions.
- [ ] Verify each portal changes the mode, equation, mechanic label, and
  movement rule at its configured progress.
- [ ] Verify upside-down gravity and horizontal mirror behavior are distinct.
- [ ] Enter the inverted portal and verify the playfield turns 180 degrees
  while the HUD stays upright; confirm movement and collisions align after
  the protected transition.
- [ ] Verify the x2 frequency and dual-path symmetry visually and numerically.
- [ ] Verify the final function card, green path, and player position agree;
  observe progress reach 100%.
- [ ] Play a full run and confirm each section feels at least 10 seconds long,
  speed rises smoothly, and the larger/denser hurdles remain fair by hand.

## M8–M9 — balance and release checks (pending)

- [ ] Retry each section and confirm obstacles remain reachable at the current
  speed and jump envelope.
- [ ] Complete the full run and verify progress reaches 100%.
- [ ] Check frame-rate stability, audio, packaging, and documented run steps.
