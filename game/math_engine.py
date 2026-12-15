"""Pure mathematical functions; this module does not import Pygame."""

import math
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum


class WaveComponent(str, Enum):
    SINE = "sine"
    ABSOLUTE_SINE = "absolute_sine"
    TRIANGLE = "triangle"


@dataclass(frozen=True)
class WaveSegment:
    """A normalized interval and wave type for a piecewise path."""

    start_fraction: float
    end_fraction: float
    component: WaveComponent
    frequency_multiplier: float = 1.0
    output_scale: float = 1.0

    def __post_init__(self) -> None:
        _require_finite(
            self.start_fraction,
            self.end_fraction,
            self.frequency_multiplier,
            self.output_scale,
        )
        if not 0.0 <= self.start_fraction < self.end_fraction <= 1.0:
            raise ValueError("wave segment bounds must be ordered within [0, 1]")
        if not isinstance(self.component, WaveComponent):
            raise ValueError("wave segment component must be a WaveComponent")
        if self.frequency_multiplier <= 0.0:
            raise ValueError("wave segment frequency multiplier must be positive")


def position_after_constant_acceleration(
    initial_position: float,
    initial_velocity: float,
    acceleration: float,
    time_s: float,
) -> float:
    """Return position after constant acceleration.

    The kinematic equation is s = s0 + v0*t + 1/2*a*t^2. The units must be
    consistent, such as pixels, pixels/second, pixels/second^2, and seconds.
    """
    _require_finite(initial_position, initial_velocity, acceleration, time_s)
    if time_s < 0:
        raise ValueError("time_s must be finite and non-negative")
    return initial_position + initial_velocity * time_s + 0.5 * acceleration * time_s**2


def velocity_after_constant_acceleration(
    initial_velocity: float,
    acceleration: float,
    time_s: float,
) -> float:
    """Return velocity after constant acceleration using v = v0 + a*t."""
    _require_finite(initial_velocity, acceleration, time_s)
    if time_s < 0:
        raise ValueError("time_s must be finite and non-negative")
    return initial_velocity + acceleration * time_s


def projectile_y(
    y0_px: float,
    initial_velocity_y_px_s: float,
    gravity_px_s2: float,
    time_s: float,
) -> float:
    """Return vertical screen position during a projectile jump.

    Screen y grows downward, so a jump starts with negative vertical velocity
    while gravity is positive.
    """
    return position_after_constant_acceleration(
        y0_px, initial_velocity_y_px_s, gravity_px_s2, time_s
    )


def time_to_apex(initial_velocity_y_px_s: float, gravity_px_s2: float) -> float:
    """Return seconds to the jump apex for a downward-positive screen axis."""
    _require_upward_jump(initial_velocity_y_px_s, gravity_px_s2)
    return -initial_velocity_y_px_s / gravity_px_s2


def maximum_jump_height(initial_velocity_y_px_s: float, gravity_px_s2: float) -> float:
    """Return upward jump height in pixels for a same-level projectile jump."""
    _require_upward_jump(initial_velocity_y_px_s, gravity_px_s2)
    return initial_velocity_y_px_s**2 / (2.0 * gravity_px_s2)


def same_height_flight_time(
    initial_velocity_y_px_s: float,
    gravity_px_s2: float,
) -> float:
    """Return seconds until a jump lands at its launch height."""
    _require_upward_jump(initial_velocity_y_px_s, gravity_px_s2)
    return -2.0 * initial_velocity_y_px_s / gravity_px_s2


def sine_wave_y(
    x: float,
    center_y: float,
    amplitude: float,
    frequency_cycles_per_x: float,
    phase_rad: float = 0.0,
) -> float:
    """Evaluate center + A*sin(2*pi*f*x + phase).

    Amplitude uses the same units as center_y. Frequency is cycles per unit of
    x, and phase is in radians.
    """
    _require_finite(x, center_y, amplitude, frequency_cycles_per_x, phase_rad)
    angle = 2.0 * math.pi * frequency_cycles_per_x * x + phase_rad
    return center_y + amplitude * math.sin(angle)


def square_wave(theta_rad: float) -> float:
    """Return sign(sin(theta)); define the value at zero as +1.

    The small tolerance handles floating-point representations of exact zero
    crossings (for example, sin(pi)).
    """
    _require_finite(theta_rad)
    value = math.sin(theta_rad)
    if math.isclose(value, 0.0, abs_tol=1e-12):
        return 1.0
    return 1.0 if value > 0.0 else -1.0


def absolute_sine(theta_rad: float) -> float:
    """Return |sin(theta)| as a normalized value in [0, 1]."""
    _require_finite(theta_rad)
    return abs(math.sin(theta_rad))


def triangle_wave(theta_rad: float) -> float:
    """Return a triangle wave in [-1, 1] using 2/pi * asin(sin(theta))."""
    _require_finite(theta_rad)
    return (2.0 / math.pi) * math.asin(math.sin(theta_rad))


def piecewise_wave_y(
    x_px: float,
    section_length_px: float,
    center_y_px: float,
    amplitude_px: float,
    frequency_cycles_per_px: float,
    segments: tuple[WaveSegment, ...],
) -> float:
    """Evaluate a configurable piecewise wave in screen pixels.

    Each segment restarts its phase at zero and must contain a whole number
    of cycles. Sine, absolute-sine, and triangle segments then meet at
    ``center_y_px``. Frequency is cycles per pixel.
    """
    _require_finite(
        x_px,
        section_length_px,
        center_y_px,
        amplitude_px,
        frequency_cycles_per_px,
    )
    if section_length_px <= 0.0 or amplitude_px < 0.0:
        raise ValueError("piecewise path length must be positive and amplitude non-negative")
    if frequency_cycles_per_px <= 0.0:
        raise ValueError("piecewise path frequency must be positive")
    if not segments:
        raise ValueError("piecewise path must define at least one segment")
    if (
        not math.isclose(segments[0].start_fraction, 0.0)
        or not math.isclose(segments[-1].end_fraction, 1.0)
        or any(
            not math.isclose(previous.end_fraction, following.start_fraction)
            for previous, following in zip(segments, segments[1:])
        )
    ):
        raise ValueError("wave segments must cover [0, 1] without gaps or overlaps")

    clamped_x_px = min(section_length_px, max(0.0, x_px))
    fraction = clamped_x_px / section_length_px
    for index, segment in enumerate(segments):
        includes_end = index == len(segments) - 1
        if segment.start_fraction <= fraction < segment.end_fraction or (
            includes_end and fraction <= segment.end_fraction
        ):
            segment_start_x_px = section_length_px * segment.start_fraction
            segment_length_px = section_length_px * (
                segment.end_fraction - segment.start_fraction
            )
            cycle_count = (
                frequency_cycles_per_px
                * segment.frequency_multiplier
                * segment_length_px
            )
            if not math.isclose(
                cycle_count,
                round(cycle_count),
                rel_tol=1e-9,
                abs_tol=1e-9,
            ):
                raise ValueError("each wave segment must contain whole cycles")
            local_x_px = clamped_x_px - segment_start_x_px
            angle = (
                2.0
                * math.pi
                * frequency_cycles_per_px
                * segment.frequency_multiplier
                * local_x_px
            )
            if segment.component == WaveComponent.SINE:
                wave_value = math.sin(angle)
            elif segment.component == WaveComponent.ABSOLUTE_SINE:
                wave_value = abs(math.sin(angle))
            else:
                wave_value = triangle_wave(angle)
            return center_y_px + amplitude_px * segment.output_scale * wave_value

    raise ValueError("wave segments do not cover the requested path position")


def transform_function(
    function: Callable[[float], float],
    x: float,
    *,
    input_scale: float = 1.0,
    output_scale: float = 1.0,
) -> float:
    """Evaluate output_scale * f(input_scale * x).

    An input scale of -1 mirrors the function horizontally; a scale of 2
    doubles its frequency without changing its mathematical source function.
    """
    _require_finite(x, input_scale, output_scale)
    result = output_scale * function(input_scale * x)
    _require_finite(result)
    return result


def frequency_after_portal(frequency: float, multiplier: float) -> float:
    """Scale cycles-per-unit frequency by a dimensionless portal multiplier."""
    _require_finite(frequency, multiplier)
    if frequency < 0.0 or multiplier <= 0.0:
        raise ValueError("frequency must be non-negative and multiplier positive")
    return frequency * multiplier


def mirrored_coordinate(x: float, center_x: float = 0.0) -> float:
    """Reflect x around center_x; center_x=0 implements x -> -x."""
    _require_finite(x, center_x)
    return 2.0 * center_x - x


def dual_sine_y(
    x: float,
    center_y: float,
    amplitude: float,
    frequency_cycles_per_x: float,
    phase_rad: float = 0.0,
) -> tuple[float, float]:
    """Return the paired paths center +/- A*sin(2*pi*f*x + phase)."""
    _require_finite(x, center_y, amplitude, frequency_cycles_per_x, phase_rad)
    offset = amplitude * math.sin(
        2.0 * math.pi * frequency_cycles_per_x * x + phase_rad
    )
    return center_y + offset, center_y - offset


def _require_upward_jump(
    initial_velocity_y_px_s: float,
    gravity_px_s2: float,
) -> None:
    if not math.isfinite(initial_velocity_y_px_s) or initial_velocity_y_px_s >= 0.0:
        raise ValueError("initial vertical velocity must be finite and upward (negative)")
    if not math.isfinite(gravity_px_s2) or gravity_px_s2 <= 0.0:
        raise ValueError("gravity must be finite and point downward (positive)")


def _require_finite(*values: float) -> None:
    if not all(math.isfinite(value) for value in values):
        raise ValueError("math inputs must be finite")
