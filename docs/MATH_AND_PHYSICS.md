# Math and physics guide

This guide uses **pixels** for screen distances and **seconds** for time.
Screen coordinates start at the upper-left: x increases to the right and y
increases downward. Consequently, a jump begins with a negative vertical
velocity, while gravity is positive.

## Constant acceleration

For constant acceleration `a` over time `t`:

```text
v(t) = v0 + a*t
s(t) = s0 + v0*t + 0.5*a*t^2
```

In the game, vertical velocity is measured in pixels/second, acceleration in
pixels/second^2, and time in seconds. Each term in the position equation is
therefore measured in pixels.

### Worked projectile jump

Take `y0 = 100 px`, `v0 = -10 px/s`, and `g = 20 px/s^2`.

- At `t = 0.5 s`, `y = 100 - 5 + 2.5 = 97.5 px`.
- The player is `2.5 px` above its launch point because screen y decreases
  while the player rises.
- At `t = 1 s`, `y = 100 - 10 + 10 = 100 px`, so the player returns to its
  launch height.

At the apex the vertical velocity is zero:

```text
0 = v0 + g*t_apex
t_apex = -v0/g
```

Substituting this time into the position equation gives the positive jump
height:

```text
h = v0^2/(2*g)
```

Solving `y(t) = y0` for the non-zero root gives the same-height flight time:

```text
T = -2*v0/g
```

These last three formulas require a normal upward jump (`v0 < 0`) and
downward-positive gravity (`g > 0`). They do not describe an arbitrary
platform landing at a different height.

## Fixed simulation timestep

Rendering can happen at irregular intervals. `FixedStepAccumulator` collects
the render-frame durations and reports how many fixed physics updates are due.
The caller applies the same `dt` to every update, so gravity and motion do not
scale with the display frame rate.

The configured default is `1/120 s` per physics update. A 60 Hz render frame
therefore normally produces two physics updates; a slower frame can produce
more. No elapsed time is silently discarded by the accumulator.

The cube jump impulse is `-780 px/s` with gravity `1800 px/s^2`. This gives a
maximum rise of `169 px` and a same-height flight of about `0.87 s`. A jump
pressed up to `0.15 s` before landing is buffered, so the player does not need
frame-perfect timing. The course test simulates candidate launch positions
against the actual collision geometry and requires at least 40 safe integer
launch positions for every cube obstacle. A route-level test also steps a
deterministic sequence of jumps through all nine obstacles to the ship portal.

## Longer levels and smooth difficulty

The continuous course treats each mechanic section as one level. Its section
length is derived from a target duration and the maximum speed reached in that
section:

```text
section_length = section_end_speed * target_duration
```

Distances use pixels and speeds use pixels/second, so the result is in pixels.
The nine targets are `10.5, 11, 11.5, 12, 12.5, 13, 13.5, 14, and 16 seconds`.
Since the player starts each section below its ending speed, its actual
fixed-step travel time is at least the target. A unit test simulates the speed
curve and confirms every section lasts at least 10 seconds.

Speed rises continuously between sections using the smoothstep curve:

```text
h(u) = 3u^2 - 2u^3
v(u) = v_start + (v_end - v_start)*h(u)
```

Here `u` is the current section's progress from 0 to 1, and `h(u)` has zero
slope at both ends. The default world speed rises from `210 px/s` to
`300 px/s` over the full run, with section end speeds increasing by `10 px/s`.
The fixed simulation step applies this speed to every mode, including ship,
ball, and the final function. The progress percentages stay the same; the
physical route expands to about `30,000 px` so the longer times are real.

Hurdles are deterministic rather than random. Their count and size increase
through the later sections: 9 cube obstacles, 6 ship gates, 8 ball blocks,
7 UFO obstacles, 7 inverted obstacles, 6 mirrored obstacles, 8 x2 hazards,
10 dual-path hazards, and 11 final patterns. Route tests exercise the denser
hazards with fixed-step input schedules.

## Reference math functions

All mode helpers are pure functions and do not depend on Pygame.

### Sine path

```text
y(x) = center_y + A*sin(2*pi*f*x + phase)
```

`A` and `center_y` use the same distance units. `f` is cycles per x-unit, so
`2*pi*f*x` is an angle in radians. A larger frequency produces more cycles
over the same distance. The reference ship equation also displays angular
frequency as `omega`; when using angular frequency directly, use
`sin(omega*x + phase)` instead of multiplying by `2*pi*f`.

### Ship controls and sine guide

The ship section uses classic hold-to-rise controls, as selected for this
prototype: holding Space/Up/W, the left mouse button, or touch applies an
upward acceleration; releasing applies downward gravity. In screen coordinates:

```text
a_y = -a_thrust   while held
a_y = +g_ship     while released
v = v0 + a_y*dt
y = y0 + v0*dt + 0.5*a_y*dt^2
```

Acceleration is in pixels/second^2, velocity in pixels/second, and `dt` in
seconds. The fixed simulation timestep makes both controls frame-rate
independent. Default ship values are `a_thrust = 1800 px/s^2` and
`g_ship = 900 px/s^2`.

The displayed sine function defines the center of the safe corridor and the
openings in its hand-authored gates:

```text
y_c(x) = c + A*sin(2*pi*f*(x - x_portal))
c = 340 px, A = 36 px, f = 1/680 cycles/px
```

Here `x_portal` is distance in pixels from the ship portal. The equivalent
angular frequency is `omega = 2*pi/680 rad/px`. The ship's actual y-position
is controlled by thrust and gravity; it is not forced onto the centerline.
This keeps the control responsive while the sine equation determines the
visible route and gate openings. Progress maps the cube section to 0–18% and
the ship section to 18–28%.

The ship portal starts a 1.5-second familiarization period. During this safe
lead-in, collisions are disabled and the ship is kept inside a forgiving band;
at its end, the player is returned to the sine guide with zero vertical speed.
The first gate is 460 px after the portal. With the player width included, it
reaches the player about 2.06 seconds after entry, leaving roughly 0.56 seconds
after the practice period before contact.

### Square wave and absolute sine

```text
square(theta) = sign(sin(theta))
ufo(theta) = abs(sin(theta))
```

The square-wave helper returns `+1` at a zero crossing as a deterministic
convention; immediately on either side, the sign follows `sin(theta)`. This
mathematical discontinuity is useful for showing a square wave but is not
itself a physical velocity.

### Ball gravity switching

The ball uses a two-state gravity direction. `d = +1` points toward the floor
and `d = -1` points toward the ceiling:

```text
a_y = d*g_ball
v = v0 + a_y*dt
y = y0 + v0*dt + 0.5*a_y*dt^2
```

`g_ball` is `1200 px/s^2`, and `dt` is the fixed simulation step in seconds.
Because screen y increases downward, positive acceleration pulls toward the
floor and negative acceleration pulls toward the ceiling. A Space press,
mouse click, or tap changes `d` to `-d` and reverses the current vertical
velocity (`v_y = -v_y`). That immediate velocity reversal is an intentional
arcade control, not a continuous force; gravity then accelerates the player in
the new direction. The resulting gravity signal is a piecewise-constant,
input-controlled square wave rather than an automatic clock-driven oscillator.
The player stops at the playfield ceiling or floor.

The hand-authored route alternates eight floor and ceiling blocks. Each is
`68 px` wide and `62 px` tall; their centers are spaced `280 px` apart. Ball
progress maps from 28% to 37%, with the section now lasting at least
`11.5 seconds`. The direct practice key is `3`. Its 1.5-second safe lead-in
ends before the first hazard reaches the player's leading edge.

The absolute-sine value stays between 0 and 1. In the UFO section it is used
only as a visual guide; player motion remains controlled by separate input.

### UFO hopping and absolute-sine guide

The guide repeats an upward arch above the floor:

```text
y_guide(x) = c - A*|sin(2*pi*f*(x - x_ufo))|
c = 426 px, A = 72 px, f = 1/700 cycles/px
```

`x_ufo` is the world coordinate of the UFO portal. The guide's center and
amplitude are in pixels; frequency is cycles per pixel. The renderer evaluates
the pure `absolute_sine` helper to draw this curve, but it does not force the
player onto it.

Instead, a Space press, click, or tap while grounded applies an upward hop
impulse. The player then follows constant-acceleration motion:

```text
v0 = -560 px/s
g_ufo = 1200 px/s^2
y(t) = y0 + v0*t + 0.5*g_ufo*t^2
```

Screen y grows downward, so the negative impulse lifts the UFO and positive
gravity brings it back to the floor. The maximum rise is about `131 px`. The
same-height flight lasts about `0.93 s`; during the UFO section's
`240–250 px/s` speed ramp, unobstructed horizontal travel is about
`223–233 px`. Input is accepted only while grounded, keeping each hop distinct
rather than allowing repeated midair boosts.

The UFO portal covers 37–46%. M6 split the earlier, longer UFO segment so the
upside-down portal at 46% remains a distinct mechanic. Seven deterministic
spike/block hazards fit in this section. Its protected 1.5-second introduction
ends before the first hazard reaches the player.

### Upside-down gravity portal

The upside-down section covers 46–55%. It changes the sign of gravity, not the
direction of world scrolling:

```text
d = -1
a_y = d*g_ufo = -1200 px/s^2
v = v0 + a_y*dt
y = y0 + v0*dt + 0.5*a_y*dt^2
```

Screen y still increases downward, so negative acceleration pulls the player
toward the ceiling. At the ceiling, a tap gives an impulse of `+560 px/s`,
launching the player downward, away from the surface. The hop is otherwise
the same constant-acceleration model as the UFO's floor hop. Spikes and blocks
are attached to the ceiling and use inverted triangle/AABB collision shapes.
The section starts with a 1.5-second protected introduction. Over the first
0.6 seconds, the rendered playfield turns 180 degrees toward its inverted
layout; the title, progress, attempt counter, and equation remain upright.
Physics and collision already use the ceiling layout during this visual turn,
but collisions are protected until the full introduction ends. This is a
configurable visual transition, not an additional force or a change to the
horizontal mirror mechanic.

### Triangle wave and doubled frequency

```text
triangle(theta) = (2/pi)*asin(sin(theta))
f_new = multiplier*f_old
```

The triangle wave ranges from -1 to 1. The x2 portal uses a dimensionless
multiplier of 2: it doubles cycles per x-unit without changing amplitude.
This section covers 64–73%; the guide uses `triangle(2*pi*f_new*x)` with
`f_new = 2*f_old`. The player's hop remains input-controlled. Hand-authored
blocks alternate between the floor and ceiling, so both sides of the corridor
are collision-relevant.

### Function transforms and mirroring

```text
transformed(x) = output_scale * f(input_scale*x)
mirror(x, center) = 2*center - x
```

`input_scale = 2` evaluates the source function twice as quickly along x.
`input_scale = -1` evaluates `f(-x)`, a horizontal reflection. The 55–64%
mirror section applies that reflection to the obstacle centers about the
section midpoint: `x_mirror = 2*center_x - x`. Hazard order is therefore
reversed, while the player and world continue moving right. This does not
reverse gravity or world scrolling; either would be a separate mechanic.

### Dual paths

```text
y1(x) = center_y + A*sin(theta)
y2(x) = center_y - A*sin(theta)
```

The paths are symmetric around `center_y`. In the 73–82% dual section, one
player follows the selected path, and Space/click/tap switches between them.
The selected lane is evaluated at the player's current world x; a switch is
instantaneous. Each hand-authored gear hazard is tagged to one lane. Collision
is checked against the selected lane only, so the inactive path is a
non-colliding guide. This is a simple, playable interpretation of the
reference's “two waves, one function”; whether the original uses one
switchable player or two synchronized players remains uncertain.

The dual path uses a center of `340 px`, amplitude `60 px`, and frequency
`1/680 cycles/px`. The path equation provides y-centers; the player is drawn
with its top edge offset by half its `28 px` size. Progress is data-driven:
cube 0–18%, ship 18–28%, ball 28–37%, UFO 37–46%, inverted 46–55%, mirror
55–64%, x2 64–73%, and dual 73–82%.

### Green final function

The final section covers progress 82–100%. Let `x0` be its world-space start,
`L` its length, and `u = (x - x0) / L` its normalized position. Each configured
piece has a normalized interval `[aᵢ, bᵢ]` and a wave component `wᵢ`. The
implemented path is

```text
xᵢ = x0 + aᵢL
F(x) = c + A·sᵢ·wᵢ(2πf·mᵢ·(x - xᵢ)), for aᵢ ≤ u < bᵢ
```

Here `c` and `A` are pixels, `f` is cycles per pixel, `mᵢ` is a unitless
frequency multiplier, and `sᵢ` is a unitless output scale. The included
components are `sin(θ)`, `|sin(θ)|`, and the triangle wave
`(2/π) asin(sin(θ))`. The last interval includes `u = 1`, so the route ends at
its final defined value. The configured pieces must cover `[0, 1]` contiguously
and each must contain a whole number of cycles; this makes all three current
wave shapes meet at the center `c` at their boundaries. `θ` is measured in
radians; multiplying cycles by `2π` converts the frequency-distance product
into an angle.

The default section is 4,800 px long, with `c = 408 px`, `A = 18 px`, and
`f = 1/1600 cycles/px`. The three equal pieces use sine, absolute sine, and
triangle waves, one cycle each. Since screen y increases downward, a positive
wave value moves the path down. The piecewise path is the ground contour for
the final player: while grounded, the player's top edge is `F(x) -
player_size/2`; while jumping, the same projectile equation is added to that
baseline. Thus the function changes the route the player runs along, while
gravity and jump input determine how the player clears each obstacle.

The final course contains 11 deterministic single/double/triple spike and
block patterns attached to this contour. Triple-spike patterns are up to
108 px wide; their collision geometry is checked against the actual jump
trajectory at the section's 290–300 px/s speed. A fixed-step route test clears
all 11 patterns. The first obstacle begins after the 1.5-second protected
introduction. The renderer's green path and obstacle placement read the same
configuration as `piecewise_wave_y`.

The exact final formula in the reference is difficult to read, so this
component sequence is a documented provisional interpretation rather than a
confirmed transcription. The larger amplitude was reduced so the player's
jump arc stays within the compact portrait playfield.

The direct-practice key `9` starts at `u = 0` (82%) and the continuous run
crosses from the dual section into the final section at the same progress
boundary. Progress reaches 100% at `x0 + L`.

## Collision geometry

Player and block bounds use an axis-aligned bounding box (AABB). Two boxes
collide only when their interiors overlap; touching edges alone do not count.
Spikes use a triangle against the player AABB. The separating-axis test checks
the rectangle's horizontal and vertical axes plus the normals of the triangle
edges, avoiding false hits from a spike's empty bounding-box corners.

## Code mapping

- `game/math_engine.py` contains the equations above.
- `game/physics.py` advances vertical state with a fixed `dt`.
- `game/config.py` defines physics parameters with explicit pixel/second units.
- `game/collision.py` contains pure AABB and triangle collision helpers.
- `tests/` checks the formulas, collision geometry, course, and fixed-step
  behavior.
