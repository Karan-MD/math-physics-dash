"""Typed configuration values shared by the game logic."""

import math
from dataclasses import dataclass, field
from typing import Literal

from game.math_engine import WaveComponent, WaveSegment


@dataclass(frozen=True)
class ObstaclePattern:
    """A hand-authored final-section obstacle relative to its section start."""

    offset_px: float
    width_px: float
    height_px: float
    kind: Literal["spike", "block"]
    count: int = 1

    def __post_init__(self) -> None:
        if not all(
            math.isfinite(value)
            for value in (self.offset_px, self.width_px, self.height_px)
        ):
            raise ValueError("final obstacle values must be finite")
        if self.offset_px < 0.0 or self.width_px <= 0.0 or self.height_px <= 0.0:
            raise ValueError("final obstacle offsets and dimensions must be positive")
        if self.kind not in ("spike", "block"):
            raise ValueError("final obstacle kind must be 'spike' or 'block'")
        if self.count <= 0 or self.count > self.width_px:
            raise ValueError("final obstacle count must be positive and fit its width")


@dataclass(frozen=True)
class PhysicsConfig:
    """Vertical-motion parameters in pixels and seconds.

    Positive screen-space acceleration points downward. A normal jump therefore
    uses a negative initial vertical velocity and positive gravity.
    """

    gravity_px_s2: float
    jump_velocity_px_s: float
    fixed_timestep_s: float = 1.0 / 120.0

    def __post_init__(self) -> None:
        if not all(
            math.isfinite(value)
            for value in (
                self.gravity_px_s2,
                self.jump_velocity_px_s,
                self.fixed_timestep_s,
            )
        ):
            raise ValueError("physics configuration values must be finite")
        if self.gravity_px_s2 <= 0.0:
            raise ValueError("gravity_px_s2 must be positive")
        if self.jump_velocity_px_s >= 0.0:
            raise ValueError("jump_velocity_px_s must be negative")
        if self.fixed_timestep_s <= 0.0:
            raise ValueError("fixed_timestep_s must be positive")


@dataclass(frozen=True)
class GameConfig:
    """Tunable settings for the implemented portion of the reference route."""

    logical_width_px: int = 432
    logical_height_px: int = 768
    initial_window_width_px: int = 405
    initial_window_height_px: int = 720
    frames_per_second: int = 60
    ground_y_px: float = 440.0
    playfield_top_y_px: float = 242.0
    player_screen_x_px: float = 92.0
    player_size_px: float = 28.0
    world_speed_px_s: float = 210.0
    cube_rotation_degrees_per_s: float = 540.0
    section_duration_targets_s: tuple[float, ...] = (
        10.5,
        11.0,
        11.5,
        12.0,
        12.5,
        13.0,
        13.5,
        14.0,
        16.0,
    )
    section_end_speeds_px_s: tuple[float, ...] = (
        220.0,
        230.0,
        240.0,
        250.0,
        260.0,
        270.0,
        280.0,
        290.0,
        300.0,
    )
    course_length_px: float = field(init=False)
    cube_section_end_x_px: float = field(init=False)
    ship_section_end_x_px: float = field(init=False)
    ball_section_end_x_px: float = field(init=False)
    ufo_section_end_x_px: float = field(init=False)
    inverted_section_end_x_px: float = field(init=False)
    mirror_section_end_x_px: float = field(init=False)
    x2_section_end_x_px: float = field(init=False)
    final_section_start_x_px: float = field(init=False)
    cube_progress_end: float = 0.18
    ship_progress_end: float = 0.28
    ball_progress_end: float = 0.37
    ufo_progress_end: float = 0.46
    inverted_progress_end: float = 0.55
    mirror_progress_end: float = 0.64
    x2_progress_end: float = 0.73
    dual_progress_end: float = 0.82
    section_progress_end: float = 1.0
    ship_center_y_px: float = 340.0
    ship_amplitude_px: float = 36.0
    ship_frequency_cycles_per_px: float = 1.0 / 680.0
    ship_gravity_px_s2: float = 900.0
    ship_thrust_acceleration_px_s2: float = 1800.0
    ship_corridor_top_y_px: float = 250.0
    ship_corridor_bottom_y_px: float = 430.0
    ship_corridor_half_height_px: float = 56.0
    ship_gate_offsets_px: tuple[float, ...] = (
        540.0,
        900.0,
        1260.0,
        1620.0,
        1980.0,
        2340.0,
    )
    ship_gate_width_px: float = 34.0
    ship_gate_gap_height_px: float = 118.0
    ship_familiarization_s: float = 1.5
    ball_gravity_px_s2: float = 1200.0
    ball_familiarization_s: float = 1.5
    ball_hazard_offsets_px: tuple[float, ...] = (
        560.0,
        840.0,
        1120.0,
        1400.0,
        1680.0,
        1960.0,
        2240.0,
        2520.0,
    )
    ball_hazard_width_px: float = 68.0
    ball_hazard_height_px: float = 62.0
    ufo_gravity_px_s2: float = 1200.0
    ufo_hop_velocity_px_s: float = -560.0
    ufo_guide_amplitude_px: float = 72.0
    ufo_guide_frequency_cycles_per_px: float = 1.0 / 700.0
    ufo_familiarization_s: float = 1.5
    ufo_hazard_offsets_px: tuple[float, ...] = (
        600.0,
        960.0,
        1320.0,
        1680.0,
        2040.0,
        2400.0,
        2760.0,
    )
    ufo_hazard_width_px: float = 56.0
    ufo_hazard_height_px: float = 52.0
    inverted_hazard_offsets_px: tuple[float, ...] = (
        560.0,
        960.0,
        1360.0,
        1760.0,
        2160.0,
        2560.0,
        2960.0,
    )
    mirror_hazard_offsets_px: tuple[float, ...] = (
        500.0,
        950.0,
        1400.0,
        1850.0,
        2300.0,
        2750.0,
    )
    x2_hazard_offsets_px: tuple[float, ...] = (
        600.0,
        1000.0,
        1400.0,
        1800.0,
        2200.0,
        2600.0,
        3000.0,
        3400.0,
    )
    transformed_hazard_width_px: float = 60.0
    transformed_hazard_height_px: float = 56.0
    x2_hazard_width_px: float = 54.0
    x2_hazard_height_px: float = 42.0
    dual_hazard_offsets_px: tuple[float, ...] = (
        620.0,
        970.0,
        1320.0,
        1670.0,
        2020.0,
        2370.0,
        2720.0,
        3070.0,
        3420.0,
        3770.0,
    )
    dual_hazard_width_px: float = 48.0
    dual_path_center_y_px: float = 340.0
    dual_path_amplitude_px: float = 60.0
    dual_path_frequency_cycles_per_px: float = 1.0 / 680.0
    gravity_portal_rotation_duration_s: float = 0.6
    final_function_center_y_px: float = 408.0
    final_function_amplitude_px: float = 18.0
    final_function_frequency_cycles_per_px: float = 1.0 / 1600.0
    final_function_pieces: tuple[WaveSegment, ...] = (
        WaveSegment(0.0, 1.0 / 3.0, WaveComponent.SINE),
        WaveSegment(1.0 / 3.0, 2.0 / 3.0, WaveComponent.ABSOLUTE_SINE),
        WaveSegment(2.0 / 3.0, 1.0, WaveComponent.TRIANGLE),
    )
    final_obstacle_patterns: tuple[ObstaclePattern, ...] = (
        ObstaclePattern(640.0, 42.0, 48.0, "spike"),
        ObstaclePattern(1020.0, 88.0, 48.0, "spike", count=2),
        ObstaclePattern(1400.0, 64.0, 60.0, "block"),
        ObstaclePattern(1780.0, 88.0, 50.0, "spike", count=2),
        ObstaclePattern(2160.0, 68.0, 66.0, "block"),
        ObstaclePattern(2540.0, 105.0, 48.0, "spike", count=3),
        ObstaclePattern(2920.0, 72.0, 66.0, "block"),
        ObstaclePattern(3300.0, 88.0, 52.0, "spike", count=2),
        ObstaclePattern(3680.0, 80.0, 70.0, "block"),
        ObstaclePattern(4060.0, 108.0, 52.0, "spike", count=3),
        ObstaclePattern(4440.0, 72.0, 62.0, "block"),
    )
    transform_familiarization_s: float = 1.5
    jump_buffer_s: float = 0.15
    physics: PhysicsConfig = PhysicsConfig(
        gravity_px_s2=1800.0,
        jump_velocity_px_s=-780.0,
    )

    def __post_init__(self) -> None:
        if (
            len(self.section_duration_targets_s) != 9
            or len(self.section_end_speeds_px_s) != 9
        ):
            raise ValueError("the route must define duration and speed for all nine sections")
        section_lengths_px = tuple(
            speed_px_s * duration_s
            for speed_px_s, duration_s in zip(
                self.section_end_speeds_px_s,
                self.section_duration_targets_s,
            )
        )
        section_ends_px: list[float] = []
        section_end_px = self.player_screen_x_px
        for section_length_px in section_lengths_px:
            section_end_px += section_length_px
            section_ends_px.append(section_end_px)
        for name, value in zip(
            (
                "cube_section_end_x_px",
                "ship_section_end_x_px",
                "ball_section_end_x_px",
                "ufo_section_end_x_px",
                "inverted_section_end_x_px",
                "mirror_section_end_x_px",
                "x2_section_end_x_px",
                "final_section_start_x_px",
                "course_length_px",
            ),
            section_ends_px,
        ):
            object.__setattr__(self, name, value)

        numeric_values = (
            self.ground_y_px,
            self.playfield_top_y_px,
            self.player_screen_x_px,
            self.player_size_px,
            self.world_speed_px_s,
            *self.section_duration_targets_s,
            *self.section_end_speeds_px_s,
            self.cube_rotation_degrees_per_s,
            self.course_length_px,
            self.cube_section_end_x_px,
            self.ship_section_end_x_px,
            self.ball_section_end_x_px,
            self.ufo_section_end_x_px,
            self.inverted_section_end_x_px,
            self.mirror_section_end_x_px,
            self.x2_section_end_x_px,
            self.final_section_start_x_px,
            self.cube_progress_end,
            self.ship_progress_end,
            self.ball_progress_end,
            self.ufo_progress_end,
            self.inverted_progress_end,
            self.mirror_progress_end,
            self.x2_progress_end,
            self.dual_progress_end,
            self.section_progress_end,
            self.ship_center_y_px,
            self.ship_amplitude_px,
            self.ship_frequency_cycles_per_px,
            self.ship_gravity_px_s2,
            self.ship_thrust_acceleration_px_s2,
            self.ship_corridor_top_y_px,
            self.ship_corridor_bottom_y_px,
            self.ship_corridor_half_height_px,
            self.ship_gate_width_px,
            self.ship_gate_gap_height_px,
            self.ship_familiarization_s,
            self.ball_gravity_px_s2,
            self.ball_familiarization_s,
            self.ball_hazard_width_px,
            self.ball_hazard_height_px,
            self.ufo_gravity_px_s2,
            self.ufo_hop_velocity_px_s,
            self.ufo_guide_amplitude_px,
            self.ufo_guide_frequency_cycles_per_px,
            self.ufo_familiarization_s,
            self.ufo_hazard_width_px,
            self.ufo_hazard_height_px,
            self.transformed_hazard_width_px,
            self.transformed_hazard_height_px,
            self.x2_hazard_width_px,
            self.x2_hazard_height_px,
            self.dual_hazard_width_px,
            self.dual_path_center_y_px,
            self.dual_path_amplitude_px,
            self.dual_path_frequency_cycles_per_px,
            self.gravity_portal_rotation_duration_s,
            self.final_function_center_y_px,
            self.final_function_amplitude_px,
            self.final_function_frequency_cycles_per_px,
            self.transform_familiarization_s,
            self.jump_buffer_s,
            *self.ship_gate_offsets_px,
            *self.ball_hazard_offsets_px,
            *self.ufo_hazard_offsets_px,
            *self.inverted_hazard_offsets_px,
            *self.mirror_hazard_offsets_px,
            *self.x2_hazard_offsets_px,
            *self.dual_hazard_offsets_px,
        )
        if not all(math.isfinite(value) for value in numeric_values):
            raise ValueError("game configuration values must be finite")
        if self.logical_width_px <= 0 or self.logical_height_px <= 0:
            raise ValueError("logical window dimensions must be positive")
        if self.initial_window_width_px <= 0 or self.initial_window_height_px <= 0:
            raise ValueError("initial window dimensions must be positive")
        if self.frames_per_second <= 0:
            raise ValueError("frames_per_second must be positive")
        if self.player_size_px <= 0.0 or self.world_speed_px_s <= 0.0:
            raise ValueError("player size and world speed must be positive")
        if any(duration_s < 10.0 for duration_s in self.section_duration_targets_s):
            raise ValueError("every section duration target must be at least 10 seconds")
        if any(duration_s <= 0.0 for duration_s in self.section_duration_targets_s):
            raise ValueError("section duration targets must be positive")
        if (
            self.section_end_speeds_px_s[0] <= self.world_speed_px_s
            or any(
                previous >= following
                for previous, following in zip(
                    self.section_end_speeds_px_s,
                    self.section_end_speeds_px_s[1:],
                )
            )
        ):
            raise ValueError("section speed targets must increase from the base speed")
        if self.cube_rotation_degrees_per_s <= 0.0:
            raise ValueError("cube rotation speed must be positive")
        if self.player_screen_x_px < 0.0:
            raise ValueError("player_screen_x_px must be non-negative")
        if not (
            self.cube_section_end_x_px
            < self.ship_section_end_x_px
            < self.ball_section_end_x_px
            < self.ufo_section_end_x_px
            < self.inverted_section_end_x_px
            < self.mirror_section_end_x_px
            < self.x2_section_end_x_px
            < self.final_section_start_x_px
            < self.course_length_px
        ):
            raise ValueError("course sections must have increasing world positions")
        if self.cube_section_end_x_px <= self.player_screen_x_px:
            raise ValueError(
                "cube section must extend beyond the player's start position"
            )
        if not (
            0.0
            < self.cube_progress_end
            < self.ship_progress_end
            < self.ball_progress_end
            < self.ufo_progress_end
            < self.inverted_progress_end
            < self.mirror_progress_end
            < self.x2_progress_end
            < self.dual_progress_end
            < self.section_progress_end
            <= 1.0
        ):
            raise ValueError("section progress boundaries must increase within (0, 1]")
        if self.ship_amplitude_px < 0.0 or self.ship_frequency_cycles_per_px <= 0.0:
            raise ValueError(
                "ship amplitude must be non-negative and frequency positive"
            )
        if self.ship_gravity_px_s2 <= 0.0 or self.ship_thrust_acceleration_px_s2 <= 0.0:
            raise ValueError("ship gravity and thrust acceleration must be positive")
        if not self.ship_corridor_top_y_px < self.ship_corridor_bottom_y_px:
            raise ValueError("ship corridor bounds must be ordered")
        if (
            self.ship_corridor_bottom_y_px - self.ship_corridor_top_y_px
            <= 3.0 * self.player_size_px
        ):
            raise ValueError("ship corridor must leave room for a safe practice band")
        if self.ship_corridor_half_height_px <= 0.0:
            raise ValueError("ship_corridor_half_height_px must be positive")
        if (
            self.ship_gate_width_px <= 0.0
            or self.ship_gate_gap_height_px <= self.player_size_px
        ):
            raise ValueError(
                "ship gates must be positive and leave room for the player"
            )
        if self.jump_buffer_s <= 0.0:
            raise ValueError("jump_buffer_s must be positive")
        if self.ship_familiarization_s <= 0.0:
            raise ValueError("ship_familiarization_s must be positive")
        if self.ball_gravity_px_s2 <= 0.0 or self.ball_familiarization_s <= 0.0:
            raise ValueError("ball gravity and familiarization time must be positive")
        if self.ball_hazard_width_px <= 0.0 or self.ball_hazard_height_px <= 0.0:
            raise ValueError("ball hazard dimensions must be positive")
        if not self.ship_gate_offsets_px or any(
            offset < 0.0 for offset in self.ship_gate_offsets_px
        ):
            raise ValueError("ship gate offsets must be non-empty and non-negative")
        if any(
            self.cube_section_end_x_px + offset + self.ship_gate_width_px
            >= self.ship_section_end_x_px
            for offset in self.ship_gate_offsets_px
        ):
            raise ValueError("ship gates must fit before the end of the ship section")
        if not self.ball_hazard_offsets_px or any(
            offset < 0.0 for offset in self.ball_hazard_offsets_px
        ):
            raise ValueError("ball hazard offsets must be non-empty and non-negative")
        if any(
            self.ship_section_end_x_px
            + offset
            + self.ball_hazard_width_px
            >= self.ball_section_end_x_px
            for offset in self.ball_hazard_offsets_px
        ):
            raise ValueError("ball hazards must fit before the end of the ball section")
        if (
            self.ufo_gravity_px_s2 <= 0.0
            or self.ufo_hop_velocity_px_s >= 0.0
            or self.ufo_guide_amplitude_px < 0.0
            or self.ufo_guide_frequency_cycles_per_px <= 0.0
            or self.ufo_familiarization_s <= 0.0
        ):
            raise ValueError("UFO physics, guide, and practice settings must be valid")
        if self.ufo_hazard_width_px <= 0.0 or self.ufo_hazard_height_px <= 0.0:
            raise ValueError("UFO hazard dimensions must be positive")
        if not self.ufo_hazard_offsets_px or any(
            offset < 0.0 for offset in self.ufo_hazard_offsets_px
        ):
            raise ValueError("UFO hazard offsets must be non-empty and non-negative")
        if any(
            self.ball_section_end_x_px
            + offset
            + self.ufo_hazard_width_px
            + self.player_size_px
            >= self.ufo_section_end_x_px
            for offset in self.ufo_hazard_offsets_px
        ):
            raise ValueError("UFO hazards must fit before the end of the UFO section")
        for offsets, section_start, section_end, hazard_width, name in (
            (
                self.inverted_hazard_offsets_px,
                self.ufo_section_end_x_px,
                self.inverted_section_end_x_px,
                self.transformed_hazard_width_px,
                "inverted",
            ),
            (
                self.mirror_hazard_offsets_px,
                self.inverted_section_end_x_px,
                self.mirror_section_end_x_px,
                self.transformed_hazard_width_px,
                "mirror",
            ),
            (
                self.x2_hazard_offsets_px,
                self.mirror_section_end_x_px,
                self.x2_section_end_x_px,
                self.x2_hazard_width_px,
                "x2",
            ),
            (
                self.dual_hazard_offsets_px,
                self.x2_section_end_x_px,
                self.final_section_start_x_px,
                self.dual_hazard_width_px,
                "dual",
            ),
        ):
            if not offsets or any(offset < 0.0 for offset in offsets):
                raise ValueError(
                    f"{name} hazard offsets must be non-empty and non-negative"
                )
            if any(
                section_start + offset + hazard_width + self.player_size_px
                >= section_end
                for offset in offsets
            ):
                raise ValueError(f"{name} hazards must fit within their section")
        if (
            self.transformed_hazard_width_px <= 0.0
            or self.transformed_hazard_height_px <= 0.0
            or self.x2_hazard_width_px <= 0.0
            or self.x2_hazard_height_px <= 0.0
            or self.dual_hazard_width_px <= 0.0
            or self.dual_path_amplitude_px <= 0.0
            or self.dual_path_frequency_cycles_per_px <= 0.0
            or self.gravity_portal_rotation_duration_s <= 0.0
            or self.transform_familiarization_s <= 0.0
        ):
            raise ValueError("transformation hazards and paths must be positive")
        if not (
            self.dual_path_center_y_px
            - self.dual_path_amplitude_px
            - self.player_size_px / 2.0
            >= self.playfield_top_y_px
            and self.dual_path_center_y_px
            + self.dual_path_amplitude_px
            + self.player_size_px / 2.0
            <= self.ground_y_px
        ):
            raise ValueError("dual paths must keep the player inside the playfield")
        if (
            self.final_function_amplitude_px <= 0.0
            or self.final_function_frequency_cycles_per_px <= 0.0
        ):
            raise ValueError("final function amplitude and frequency must be positive")
        if not self.final_function_pieces:
            raise ValueError("final function must define at least one piece")
        if not self.final_obstacle_patterns:
            raise ValueError("final section must define at least one obstacle")
        final_section_length_px = (
            self.course_length_px - self.final_section_start_x_px
        )
        if any(
            pattern.offset_px + pattern.width_px + self.player_size_px
            >= final_section_length_px
            for pattern in self.final_obstacle_patterns
        ):
            raise ValueError("final obstacles must fit within the final section")
        if (
            not math.isclose(self.final_function_pieces[0].start_fraction, 0.0)
            or not math.isclose(self.final_function_pieces[-1].end_fraction, 1.0)
            or any(
                not math.isclose(previous.end_fraction, following.start_fraction)
                for previous, following in zip(
                    self.final_function_pieces,
                    self.final_function_pieces[1:],
                )
            )
        ):
            raise ValueError("final function pieces must cover [0, 1] continuously")
        final_length_px = self.course_length_px - self.final_section_start_x_px
        if any(
            not math.isclose(
                self.final_function_frequency_cycles_per_px
                * final_length_px
                * (piece.end_fraction - piece.start_fraction)
                * piece.frequency_multiplier,
                round(
                    self.final_function_frequency_cycles_per_px
                    * final_length_px
                    * (piece.end_fraction - piece.start_fraction)
                    * piece.frequency_multiplier
                ),
                rel_tol=1e-9,
                abs_tol=1e-9,
            )
            for piece in self.final_function_pieces
        ):
            raise ValueError("each final function piece must contain whole cycles")
        if not (
            self.final_function_center_y_px
            - self.final_function_amplitude_px
            - self.player_size_px / 2.0
            >= self.playfield_top_y_px
            and self.final_function_center_y_px
            + self.final_function_amplitude_px
            + self.player_size_px / 2.0
            <= self.ground_y_px
        ):
            raise ValueError("final function must keep the player inside the playfield")
        if not self.playfield_top_y_px < self.ground_y_px < self.logical_height_px:
            raise ValueError(
                "ground must lie below the playfield top and inside the window"
            )

    @property
    def section_lengths_px(self) -> tuple[float, ...]:
        """Lengths based on each section's target duration and maximum speed."""
        return tuple(
            speed_px_s * duration_s
            for speed_px_s, duration_s in zip(
                self.section_end_speeds_px_s,
                self.section_duration_targets_s,
            )
        )

    def world_speed_at_progress(self, progress: float) -> float:
        """Smoothly increase scroll speed from section to section."""
        if not math.isfinite(progress):
            raise ValueError("progress must be finite")
        progress = min(1.0, max(0.0, progress))
        progress_ends = (
            self.cube_progress_end,
            self.ship_progress_end,
            self.ball_progress_end,
            self.ufo_progress_end,
            self.inverted_progress_end,
            self.mirror_progress_end,
            self.x2_progress_end,
            self.dual_progress_end,
            self.section_progress_end,
        )
        progress_starts = (0.0, *progress_ends[:-1])
        section_index = next(
            (
                index
                for index, progress_end in enumerate(progress_ends)
                if progress <= progress_end
            ),
            len(progress_ends) - 1,
        )
        progress_start = progress_starts[section_index]
        progress_end = progress_ends[section_index]
        section_progress = (progress - progress_start) / (
            progress_end - progress_start
        )
        eased_progress = section_progress**2 * (3.0 - 2.0 * section_progress)
        start_speed = (
            self.world_speed_px_s
            if section_index == 0
            else self.section_end_speeds_px_s[section_index - 1]
        )
        end_speed = self.section_end_speeds_px_s[section_index]
        return start_speed + (end_speed - start_speed) * eased_progress
