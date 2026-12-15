# Reference video specification

## Inspection basis

This specification is based on the user-provided, approximately 60-second
portrait video. Representative frames were inspected from the opening through
the end. Percentages below are read from the video HUD or its closing
piecewise-function card; they are reference estimates, not simulation timings.

The external account handle, watermark, video-player controls, and other
creator overlays are not game UI and must not be recreated.

## Overall composition

- One continuous run in a portrait, approximately 9:16 play area.
- A compact playfield occupies the middle of the screen. The player remains
  near the horizontal center while the environment scrolls past.
- A centered, rounded magenta banner reads **GEOMETRY DASH** in bold white
  capitals.
- A small subtitle sits immediately beneath the title. It reads **but it's
  math** for most of the run and changes to **THIS LEVEL IS ONE FUNCTION**
  near the green final section.
- A slim horizontal progress bar and numeric percentage sit below the title.
  The fill and track contrast with the current background.
- The main playfield has a thin floor or other visible boundaries, geometric
  obstacles, and a faint mathematical/atomic motif behind the action.
- A centered equation or transformation is shown below the playfield, often
  with a short explanatory line.
- A compact yellow label with bold black text names the active mechanic.
- The background and accent colors change by section. The reference alternates
  light and dark treatments; it is not one uniform neon palette.

No attempt counter was visible in the representative frames. The written
requirements request one, so it remains a product requirement pending
confirmation of its intended location and appearance.

## Observed route

| Approx. progress | Observed mechanic and screen text | Visual evidence |
| --- | --- | --- |
| 0–18% | Cube jump / projectile parabola. Label: **JUMP = PARABOLA**. Equation: `y = h + v₀t − ½gt²`; a small line shows `v₀ = 8, g = 16` with blocks/beats units. | Light background, dark outlined floor/platforms and spikes, square player. |
| 18–27% | Ship / sine wave. Label: **SHIP = SINE WAVE**. Equation: `y = A sin(ωx)`; the displayed parameters appear to be `A = 2.5, ω = π/6`. | Purple background, two smooth wave boundaries and a small ship following a glowing path. |
| 27–37% | Ball / square wave. Label: **BALL = SQUARE WAVE**. Equation: `y = A sgn(sin ωx)`; the line below reads `sgn(u) = ±1`. | Dark red/orange field, round player, alternating-height wave path, and floor spikes. |
| 37–46% | UFO / absolute sine. Label: **UFO = |SIN|**. Equation: `y = A |sin ωx|`; the displayed frequency appears to be `ω = π/3`. | Light field, black outlined path and hazards, UFO-shaped player. |
| 46–55% | Upside-down / gravity portal. Label: **GRAVITY PORTAL = UPSIDE DOWN**. Equation: `f(x) → −f(x)`; caption: `level 1, inverted`. | Blue field and inverted/ceiling-running geometry. This is a distinct section from the mirror portal. |
| 55–64% | Mirror portal. Label: **MIRROR PORTAL = BACKWARDS**. Equation: `f(x) → f(−x)`; caption: `level 1, played in reverse`. | Teal field, portal rings, and reversed/mirrored path behavior. |
| 64–73% | x2 frequency portal. Label: **X2 PORTAL = DOUBLE FREQUENCY**. Equations: `f(x) → f(2x)` and `y = A tri(2πx)`. | Blue/purple field, tight triangular wave, and hazards on both sides of the corridor. |
| 73–82% | Dual paths. Label appears as **DUAL PORTAL: f AND −f**. Equation: `y = ±f(x)`; caption: `two waves, one function`. | Magenta field, paired paths, top/bottom spikes, and central gear-like hazards. |
| 82–100% | Green final function section. Subtitle: **THIS LEVEL IS ONE FUNCTION**. A piecewise function card summarizes the route. | Dark green field, bright green path, and a larger piecewise equation beneath the playfield. |

The transition intervals are primarily transcribed from the small closing
piecewise card. The text is difficult to read at native video size; treat the
intervals and some symbols as provisional until checked against a clearer
frame.

## Motion, interaction, and obstacle observations

- The run is continuous: the HUD percentage advances while the player and
  obstacles remain in the same compact playfield.
- The cube section visibly demonstrates a curved jump over platforms/spikes.
- The ship follows a continuous sine-like path.
- The ball section depicts a square-wave-like path and a gravity-switch
  mechanic.
- The UFO section uses an absolute-sine-like path; whether the motion is
  autonomous or input-triggered is not clear from sampled frames.
- The upside-down portal shows vertical inversion; do not model it as the
  same transform as horizontal mirroring.
- The mirror portal is explicitly described as being played in reverse.
- The x2 section visibly increases wave frequency and keeps hazards close to
  both corridor boundaries.
- The dual section shows two simultaneous, opposite paths and central hazards.
- Obstacles are simple geometry (spikes, platforms, boundaries, and gear-like
  shapes), not copied game assets.
- Player and path use distinct shape/color cues per mechanic. The video does
  not establish exact pixel dimensions or a single shared collision shape.

## Implementation constraints derived from the reference

- Keep the title, subtitle, progress bar, percentage, compact playfield,
  equation, and yellow mechanic label in a stable portrait layout.
- Use a data-driven, continuous progress timeline, including the observed
  upside-down section.
- Keep mode equations and their displayed labels aligned with the actual
  active mode.
- Use deterministic hand-authored obstacles; do not randomize the reference
  route.
- Recreate the visual language with original drawing/code only. Do not include
  the video watermark or proprietary assets.
- Maintain the pre-existing prototype unchanged; the reference recreation
  belongs in its own project directory.

## Evidence notes

Representative HUD percentages inspected: approximately 4%, 21%, 35%, 41%,
49%, 55%, 64%, 68%, 74%, 86%, and 87%. The video reaches its final sampled
frame while the progress HUD reads about 87%; it does not visibly demonstrate
a 100% finish. The final function card nevertheless appears to show its last
domain ending at 100%.
