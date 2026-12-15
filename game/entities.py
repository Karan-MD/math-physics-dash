"""Gameplay entities shared by the level, physics, and renderer."""

import math
from dataclasses import dataclass
from enum import Enum

from game.config import GameConfig
from game.physics import VerticalState, step_vertical


class ObstacleKind(str, Enum):
    SPIKE = "spike"
    BLOCK = "block"


@dataclass(frozen=True)
class Obstacle:
    """A deterministic obstacle in world coordinates."""

    x_px: float
    width_px: float
    height_px: float
    kind: ObstacleKind
    count: int = 1

    def __post_init__(self) -> None:
        if not all(
            math.isfinite(value) for value in (self.x_px, self.width_px, self.height_px)
        ):
            raise ValueError("obstacle dimensions and position must be finite")
        if self.x_px < 0.0 or self.width_px <= 0.0 or self.height_px <= 0.0:
            raise ValueError(
                "obstacle position must be non-negative and dimensions positive"
            )
        if self.count <= 0 or self.count > self.width_px:
            raise ValueError("obstacle count must be positive and fit within its width")


@dataclass
class Player:
    """Player position and vertical motion in world coordinates."""

    world_x_px: float
    vertical: VerticalState
    size_px: float
    grounded: bool = True
    rotation_degrees: float = 0.0

    def jump(self, config: GameConfig) -> bool:
        if not self.grounded:
            return False
        self.vertical = VerticalState(
            y_px=self.vertical.y_px,
            velocity_y_px_s=config.physics.jump_velocity_px_s,
        )
        self.grounded = False
        return True

    def update(
        self,
        config: GameConfig,
        dt_s: float,
        world_speed_px_s: float | None = None,
    ) -> None:
        self._advance_world_x(config, dt_s, world_speed_px_s)
        self.update_cube_vertical(config, dt_s)

    def update_cube_vertical(self, config: GameConfig, dt_s: float) -> None:
        if self.grounded:
            return

        self.advance_cube_rotation(config, dt_s)
        self.vertical = step_vertical(
            self.vertical,
            acceleration_y_px_s2=config.physics.gravity_px_s2,
            dt_s=dt_s,
        )
        floor_y = config.ground_y_px - self.size_px
        if self.vertical.y_px >= floor_y:
            self.vertical = VerticalState(y_px=floor_y, velocity_y_px_s=0.0)
            self.grounded = True
            self.settle_cube_rotation()

    def advance_cube_rotation(self, config: GameConfig, dt_s: float) -> None:
        if not self.grounded:
            self.rotation_degrees = (
                self.rotation_degrees
                + config.cube_rotation_degrees_per_s * dt_s
            ) % 360.0

    def settle_cube_rotation(self) -> None:
        self.rotation_degrees = round(self.rotation_degrees / 90.0) * 90.0 % 360.0

    def update_ship(
        self,
        config: GameConfig,
        dt_s: float,
        thrust_active: bool,
        world_speed_px_s: float | None = None,
    ) -> None:
        self._advance_world_x(config, dt_s, world_speed_px_s)
        acceleration = (
            -config.ship_thrust_acceleration_px_s2
            if thrust_active
            else config.ship_gravity_px_s2
        )
        self.vertical = step_vertical(self.vertical, acceleration, dt_s)
        self.grounded = False

    def update_ball(
        self,
        config: GameConfig,
        dt_s: float,
        gravity_direction: int,
        world_speed_px_s: float | None = None,
    ) -> None:
        """Move under gravity directed toward the floor (+1) or ceiling (-1)."""
        if gravity_direction not in (-1, 1):
            raise ValueError("gravity_direction must be -1 or +1")
        self._advance_world_x(config, dt_s, world_speed_px_s)
        self.vertical = step_vertical(
            self.vertical,
            acceleration_y_px_s2=gravity_direction * config.ball_gravity_px_s2,
            dt_s=dt_s,
        )
        floor_y = config.ground_y_px - self.size_px
        ceiling_y = config.playfield_top_y_px
        if self.vertical.y_px >= floor_y:
            self.vertical = VerticalState(y_px=floor_y, velocity_y_px_s=0.0)
            self.grounded = True
        elif self.vertical.y_px <= ceiling_y:
            self.vertical = VerticalState(y_px=ceiling_y, velocity_y_px_s=0.0)
            self.grounded = True
        else:
            self.grounded = False

    def ufo_hop(
        self,
        config: GameConfig,
        gravity_direction: int = 1,
    ) -> bool:
        """Hop away from the floor or ceiling under the selected gravity."""
        if gravity_direction not in (-1, 1):
            raise ValueError("gravity_direction must be -1 or +1")
        if not self.grounded:
            return False
        self.vertical = VerticalState(
            y_px=self.vertical.y_px,
            velocity_y_px_s=-gravity_direction * abs(config.ufo_hop_velocity_px_s),
        )
        self.grounded = False
        return True

    def update_ufo(
        self,
        config: GameConfig,
        dt_s: float,
        gravity_direction: int = 1,
        world_speed_px_s: float | None = None,
    ) -> None:
        """Advance a hop under gravity toward the floor (+1) or ceiling (-1)."""
        if gravity_direction not in (-1, 1):
            raise ValueError("gravity_direction must be -1 or +1")
        self._advance_world_x(config, dt_s, world_speed_px_s)
        if self.grounded:
            return
        self.vertical = step_vertical(
            self.vertical,
            acceleration_y_px_s2=gravity_direction * config.ufo_gravity_px_s2,
            dt_s=dt_s,
        )
        floor_y = config.ground_y_px - self.size_px
        ceiling_y = config.playfield_top_y_px
        if gravity_direction > 0 and self.vertical.y_px >= floor_y:
            self.vertical = VerticalState(y_px=floor_y, velocity_y_px_s=0.0)
            self.grounded = True
        elif gravity_direction < 0 and self.vertical.y_px <= ceiling_y:
            self.vertical = VerticalState(y_px=ceiling_y, velocity_y_px_s=0.0)
            self.grounded = True

    def _advance_world_x(
        self,
        config: GameConfig,
        dt_s: float,
        world_speed_px_s: float | None,
    ) -> None:
        speed_px_s = (
            config.world_speed_px_s
            if world_speed_px_s is None
            else world_speed_px_s
        )
        self.world_x_px += speed_px_s * dt_s
