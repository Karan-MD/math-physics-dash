# Reference uncertainties and TODOs

- [ ] Confirm the exact piecewise-function symbols and interval endpoints from
  a clearer frame; the final card is small and several entries are ambiguous.
- [ ] Confirm whether the game should visibly reach 100%: the video ends with
  the HUD near 87%, while the function card appears to end at 100%.
- [ ] Confirm where the requested attempt counter belongs; it was not visible
  in the representative video frames.
- [x] Set the prototype ship controls to hold-to-rise/release-to-fall after
  user confirmation; the video itself does not make input semantics clear.
- [x] Define the UFO control as a grounded input-triggered hop; exact reference
  controls and collision behavior remain visually uncertain.
- [x] Implement the mirror as reflected obstacle centers in reverse order,
  keeping world scroll and gravity unchanged. Verify against a clearer
  reference frame if one becomes available.
- [x] Implement the upside-down segment as a separate gravity inversion and
  portal, distinct from horizontal mirroring.
- [ ] Confirm whether dual mode in the reference uses one switchable player or
  two synchronized players. The current playable interpretation uses one
  player who switches paths; only the selected lane collides.
- [ ] Confirm the equation parameters and units. The opening displays
  `v₀ = 8, g = 16` with blocks/beats; the implementation will use documented
  pixels and seconds internally unless a different mapping is requested.
- [ ] Confirm exact palettes, playfield dimensions, and whether the faint
  atomic motif should persist in every section.
- [ ] Compare the provisional 0.6-second 180-degree gravity-portal turn with
  an uninterrupted reference capture. Sampled frames show the play surface
  moved to the ceiling with the HUD upright, but do not establish the exact
  transition animation or duration. Keep this distinct from the separately
  labeled mirror section.
- [ ] Confirm the exact function driving the green final section. The current
  implementation uses sine, absolute-sine, and triangle-wave thirds as a
  provisional interpretation; the reference card is not fully legible.
