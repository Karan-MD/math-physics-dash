"""Deterministic vertical physics independent of rendering and input."""

import math
from dataclasses import dataclass

from game.math_engine import (
    position_after_constant_acceleration,
    velocity_after_constant_acceleration,
)


@dataclass(frozen=True)
class VerticalState:
    """Player vertical state in screen pixels and pixels per second."""

    y_px: float
    velocity_y_px_s: float


def step_vertical(
    state: VerticalState,
    acceleration_y_px_s2: float,
    dt_s: float,
) -> VerticalState:
    """Advance vertical state exactly over dt for constant acceleration."""
    return VerticalState(
        y_px=position_after_constant_acceleration(
            state.y_px, state.velocity_y_px_s, acceleration_y_px_s2, dt_s
        ),
        velocity_y_px_s=velocity_after_constant_acceleration(
            state.velocity_y_px_s, acceleration_y_px_s2, dt_s
        ),
    )


class FixedStepAccumulator:
    """Convert variable render-frame durations into fixed simulation steps."""

    def __init__(self, fixed_dt_s: float) -> None:
        if not math.isfinite(fixed_dt_s) or fixed_dt_s <= 0.0:
            raise ValueError("fixed_dt_s must be finite and positive")
        self.fixed_dt_s = fixed_dt_s
        self._remainder_s = 0.0

    @property
    def remainder_s(self) -> float:
        """Unconsumed frame time, always less than one fixed step."""
        return self._remainder_s

    def consume(self, frame_dt_s: float) -> int:
        """Return the number of fixed updates due for a render-frame duration."""
        if not math.isfinite(frame_dt_s) or frame_dt_s < 0.0:
            raise ValueError("frame_dt_s must be finite and non-negative")

        self._remainder_s += frame_dt_s
        tolerance = self.fixed_dt_s * 1e-12
        steps = int((self._remainder_s + tolerance) / self.fixed_dt_s)
        self._remainder_s -= steps * self.fixed_dt_s
        if abs(self._remainder_s) <= tolerance:
            self._remainder_s = 0.0
        return steps
