"""Hand-authored route data for the implemented reference sections."""

import math
from dataclasses import dataclass, replace
from enum import Enum

from game.config import GameConfig
from game.entities import Obstacle, ObstacleKind
from game.math_engine import mirrored_coordinate, sine_wave_y


@dataclass(frozen=True)
class Course:
    """World length and deterministic obstacle placements."""

    length_px: float
    obstacles: tuple[Obstacle, ...]
    ship_start_x_px: float | None = None
    ship_gates: tuple["ShipGate", ...] = ()
    ball_start_x_px: float | None = None
    ball_hazards: tuple["BallHazard", ...] = ()
    ufo_start_x_px: float | None = None
    ufo_obstacles: tuple[Obstacle, ...] = ()
    inverted_start_x_px: float | None = None
    inverted_obstacles: tuple[Obstacle, ...] = ()
    mirror_start_x_px: float | None = None
    mirror_obstacles: tuple[Obstacle, ...] = ()
    x2_start_x_px: float | None = None
    x2_hazards: tuple["BallHazard", ...] = ()
    dual_start_x_px: float | None = None
    dual_hazards: tuple["DualHazard", ...] = ()
    final_start_x_px: float | None = None
    final_obstacles: tuple[Obstacle, ...] = ()


class BallHazardSide(str, Enum):
    FLOOR = "floor"
    CEILING = "ceiling"


@dataclass(frozen=True)
class ShipGate:
    """A vertical gate whose opening follows the ship section's sine guide."""

    x_px: float
    width_px: float
    gap_center_y_px: float
    gap_height_px: float


@dataclass(frozen=True)
class BallHazard:
    """A fixed block attached to one side of the ball play corridor."""

    x_px: float
    width_px: float
    height_px: float
    side: BallHazardSide


@dataclass(frozen=True)
class DualHazard:
    """A hazard attached to one of the dual section's two selectable paths."""

    x_px: float
    width_px: float
    lane_index: int


CUBE_OBSTACLES = (
    Obstacle(350.0, 38.0, 42.0, ObstacleKind.SPIKE),
    Obstacle(595.0, 38.0, 42.0, ObstacleKind.SPIKE),
    Obstacle(840.0, 58.0, 62.0, ObstacleKind.BLOCK),
    Obstacle(1085.0, 76.0, 42.0, ObstacleKind.SPIKE, count=2),
    Obstacle(1330.0, 42.0, 46.0, ObstacleKind.SPIKE),
    Obstacle(1575.0, 62.0, 72.0, ObstacleKind.BLOCK),
    Obstacle(1820.0, 76.0, 42.0, ObstacleKind.SPIKE, count=2),
    Obstacle(2065.0, 42.0, 46.0, ObstacleKind.SPIKE),
    Obstacle(2310.0, 42.0, 46.0, ObstacleKind.SPIKE),
)


def cube_course(length_px: float) -> Course:
    """Return a fresh course value with a stable, hand-authored route."""
    if not math.isfinite(length_px) or length_px <= CUBE_OBSTACLES[-1].x_px:
        raise ValueError("course must extend beyond its final obstacle")
    return Course(length_px=length_px, obstacles=CUBE_OBSTACLES)


def reference_course(config: GameConfig) -> Course:
    """Build the deterministic route through the final function section."""
    cube = cube_course(config.cube_section_end_x_px)
    gates = tuple(
        ShipGate(
            x_px=config.cube_section_end_x_px + offset,
            width_px=config.ship_gate_width_px,
            gap_center_y_px=sine_wave_y(
                offset,
                config.ship_center_y_px,
                config.ship_amplitude_px,
                config.ship_frequency_cycles_per_px,
            ),
            gap_height_px=config.ship_gate_gap_height_px,
        )
        for offset in config.ship_gate_offsets_px
    )
    ball_hazards = tuple(
        BallHazard(
            x_px=config.ship_section_end_x_px + offset,
            width_px=config.ball_hazard_width_px,
            height_px=config.ball_hazard_height_px,
            side=BallHazardSide.FLOOR if index % 2 == 0 else BallHazardSide.CEILING,
        )
        for index, offset in enumerate(config.ball_hazard_offsets_px)
    )
    ufo_obstacles = tuple(
        Obstacle(
            x_px=config.ball_section_end_x_px + offset,
            width_px=config.ufo_hazard_width_px,
            height_px=config.ufo_hazard_height_px,
            kind=ObstacleKind.SPIKE if index % 2 == 0 else ObstacleKind.BLOCK,
        )
        for index, offset in enumerate(config.ufo_hazard_offsets_px)
    )
    inverted_obstacles = tuple(
        Obstacle(
            x_px=config.ufo_section_end_x_px + offset,
            width_px=config.transformed_hazard_width_px,
            height_px=config.transformed_hazard_height_px,
            kind=ObstacleKind.SPIKE if index % 2 == 0 else ObstacleKind.BLOCK,
        )
        for index, offset in enumerate(config.inverted_hazard_offsets_px)
    )
    mirror_start = config.inverted_section_end_x_px
    mirror_center = (mirror_start + config.mirror_section_end_x_px) / 2.0
    mirror_source = tuple(
        Obstacle(
            x_px=mirror_start + offset,
            width_px=config.transformed_hazard_width_px,
            height_px=config.transformed_hazard_height_px,
            kind=ObstacleKind.BLOCK if index == 0 else ObstacleKind.SPIKE,
        )
        for index, offset in enumerate(config.mirror_hazard_offsets_px)
    )
    # Reflect obstacle centers only; the player's world coordinate still increases.
    mirror_obstacles = tuple(
        sorted(
            (
                replace(
                    obstacle,
                    x_px=mirrored_coordinate(
                        obstacle.x_px + obstacle.width_px / 2.0,
                        mirror_center,
                    )
                    - obstacle.width_px / 2.0,
                )
                for obstacle in mirror_source
            ),
            key=lambda obstacle: obstacle.x_px,
        )
    )
    x2_hazards = tuple(
        BallHazard(
            x_px=config.mirror_section_end_x_px + offset,
            width_px=config.x2_hazard_width_px,
            height_px=config.x2_hazard_height_px,
            side=BallHazardSide.FLOOR if index % 2 == 0 else BallHazardSide.CEILING,
        )
        for index, offset in enumerate(config.x2_hazard_offsets_px)
    )
    dual_hazards = tuple(
        DualHazard(
            x_px=config.x2_section_end_x_px + offset,
            width_px=config.dual_hazard_width_px,
            lane_index=index % 2,
        )
        for index, offset in enumerate(config.dual_hazard_offsets_px)
    )
    final_obstacles = tuple(
        Obstacle(
            x_px=config.final_section_start_x_px + pattern.offset_px,
            width_px=pattern.width_px,
            height_px=pattern.height_px,
            kind=ObstacleKind(pattern.kind),
            count=pattern.count,
        )
        for pattern in config.final_obstacle_patterns
    )
    return Course(
        length_px=config.course_length_px,
        obstacles=cube.obstacles,
        ship_start_x_px=config.cube_section_end_x_px,
        ship_gates=gates,
        ball_start_x_px=config.ship_section_end_x_px,
        ball_hazards=ball_hazards,
        ufo_start_x_px=config.ball_section_end_x_px,
        ufo_obstacles=ufo_obstacles,
        inverted_start_x_px=config.ufo_section_end_x_px,
        inverted_obstacles=inverted_obstacles,
        mirror_start_x_px=config.inverted_section_end_x_px,
        mirror_obstacles=mirror_obstacles,
        x2_start_x_px=config.mirror_section_end_x_px,
        x2_hazards=x2_hazards,
        dual_start_x_px=config.x2_section_end_x_px,
        dual_hazards=dual_hazards,
        final_start_x_px=config.final_section_start_x_px,
        final_obstacles=final_obstacles,
    )
