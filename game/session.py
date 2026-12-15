"""Game-session state and rules for the implemented route sections."""

from enum import Enum

from game.collision import AABB, aabb_intersects, triangle_intersects_aabb
from game.config import GameConfig
from game.entities import Obstacle, ObstacleKind, Player
from game.level import BallHazard, BallHazardSide, Course, reference_course
from game.math_engine import dual_sine_y, piecewise_wave_y, sine_wave_y
from game.physics import VerticalState, step_vertical


class SessionStatus(str, Enum):
    READY = "ready"
    PLAYING = "playing"
    PAUSED = "paused"
    DEAD = "dead"
    COMPLETE = "complete"


class GameMode(str, Enum):
    CUBE = "cube"
    SHIP = "ship"
    BALL = "ball"
    UFO = "ufo"
    INVERTED = "inverted"
    MIRROR = "mirror"
    X2 = "x2"
    DUAL = "dual"
    FINAL = "final"


class GameSession:
    def __init__(
        self,
        config: GameConfig | None = None,
        course: Course | None = None,
    ) -> None:
        self.config = config or GameConfig()
        self.course = course or reference_course(self.config)
        self.attempt = 1
        self.status = SessionStatus.READY
        self._ship_thrust_active = False
        self._ship_familiarization_remaining_s = 0.0
        self._ball_gravity_direction = 1
        self._ball_familiarization_remaining_s = 0.0
        self._ufo_familiarization_remaining_s = 0.0
        self._transform_familiarization_remaining_s = 0.0
        self._gravity_portal_rotation_remaining_s = 0.0
        self._dual_lane = 0
        self._jump_buffer_remaining_s = 0.0
        self.player = self._new_player()

    @property
    def mode(self) -> GameMode:
        final_start = self.course.final_start_x_px
        if final_start is not None and self.player.world_x_px >= final_start:
            return GameMode.FINAL
        dual_start = self.course.dual_start_x_px
        if dual_start is not None and self.player.world_x_px >= dual_start:
            return GameMode.DUAL
        x2_start = self.course.x2_start_x_px
        if x2_start is not None and self.player.world_x_px >= x2_start:
            return GameMode.X2
        mirror_start = self.course.mirror_start_x_px
        if mirror_start is not None and self.player.world_x_px >= mirror_start:
            return GameMode.MIRROR
        inverted_start = self.course.inverted_start_x_px
        if inverted_start is not None and self.player.world_x_px >= inverted_start:
            return GameMode.INVERTED
        ufo_start = self.course.ufo_start_x_px
        ufo_end = self.config.ufo_section_end_x_px
        if (
            ufo_start is not None
            and self.player.world_x_px >= ufo_start
            and self.player.world_x_px < ufo_end
        ):
            return GameMode.UFO
        ball_start = self.course.ball_start_x_px
        if ball_start is not None and self.player.world_x_px >= ball_start:
            return GameMode.BALL
        ship_start = self.course.ship_start_x_px
        if ship_start is not None and self.player.world_x_px >= ship_start:
            return GameMode.SHIP
        return GameMode.CUBE

    @property
    def ship_thrust_active(self) -> bool:
        return self._ship_thrust_active

    @property
    def ship_familiarization_active(self) -> bool:
        return self._ship_familiarization_remaining_s > 0.0

    @property
    def ship_familiarization_remaining_s(self) -> float:
        return self._ship_familiarization_remaining_s

    @property
    def ball_gravity_direction(self) -> int:
        return self._ball_gravity_direction

    @property
    def ball_familiarization_active(self) -> bool:
        return self._ball_familiarization_remaining_s > 0.0

    @property
    def ufo_familiarization_active(self) -> bool:
        return self._ufo_familiarization_remaining_s > 0.0

    @property
    def transform_familiarization_active(self) -> bool:
        return self._transform_familiarization_remaining_s > 0.0

    @property
    def gravity_portal_rotation_progress(self) -> float:
        return min(
            1.0,
            max(
                0.0,
                1.0
                - self._gravity_portal_rotation_remaining_s
                / self.config.gravity_portal_rotation_duration_s,
            ),
        )

    @property
    def dual_lane(self) -> int:
        return self._dual_lane

    @property
    def camera_x_px(self) -> float:
        return max(0.0, self.player.world_x_px - self.config.player_screen_x_px)

    @property
    def world_speed_px_s(self) -> float:
        return self.config.world_speed_at_progress(self.progress)

    @property
    def progress(self) -> float:
        boundaries = (
            (self.course.ship_start_x_px, self.config.cube_progress_end),
            (self.course.ball_start_x_px, self.config.ship_progress_end),
            (self.course.ufo_start_x_px, self.config.ball_progress_end),
            (self.course.inverted_start_x_px, self.config.ufo_progress_end),
            (self.course.mirror_start_x_px, self.config.inverted_progress_end),
            (self.course.x2_start_x_px, self.config.mirror_progress_end),
            (self.course.dual_start_x_px, self.config.x2_progress_end),
            (self.course.final_start_x_px, self.config.dual_progress_end),
            (self.course.length_px, self.config.section_progress_end),
        )
        start_x = self.config.player_screen_x_px
        start_progress = 0.0
        for end_x, end_progress in boundaries:
            if end_x is None:
                continue
            if self.player.world_x_px <= end_x:
                distance = end_x - start_x
                local_progress = min(
                    1.0,
                    max(0.0, (self.player.world_x_px - start_x) / distance),
                )
                return start_progress + local_progress * (
                    end_progress - start_progress
                )
            start_x = end_x
            start_progress = end_progress
        return self.config.section_progress_end

    def start_or_jump(self) -> None:
        if self.status == SessionStatus.READY:
            self.status = SessionStatus.PLAYING
            if self.mode in (GameMode.CUBE, GameMode.FINAL):
                self.player.jump(self.config)
            elif self.mode == GameMode.BALL:
                self.toggle_ball_gravity()
            elif self.mode == GameMode.DUAL:
                self._dual_lane = 1 - self._dual_lane
                self._position_dual_player()
            elif self.mode in (
                GameMode.UFO,
                GameMode.INVERTED,
                GameMode.MIRROR,
                GameMode.X2,
            ):
                self.player.ufo_hop(
                    self.config,
                    gravity_direction=-1 if self.mode == GameMode.INVERTED else 1,
                )
        elif self.status == SessionStatus.PLAYING:
            if self.mode in (GameMode.CUBE, GameMode.FINAL):
                if self.player.jump(self.config):
                    self._jump_buffer_remaining_s = 0.0
                else:
                    self._jump_buffer_remaining_s = self.config.jump_buffer_s
            elif self.mode == GameMode.BALL:
                self.toggle_ball_gravity()
            elif self.mode == GameMode.DUAL:
                self._dual_lane = 1 - self._dual_lane
                self._position_dual_player()
            elif self.mode in (
                GameMode.UFO,
                GameMode.INVERTED,
                GameMode.MIRROR,
                GameMode.X2,
            ):
                self.player.ufo_hop(
                    self.config,
                    gravity_direction=-1 if self.mode == GameMode.INVERTED else 1,
                )
        elif self.status in (SessionStatus.DEAD, SessionStatus.COMPLETE):
            self.restart()
            self.status = SessionStatus.PLAYING
            self.player.jump(self.config)
        elif self.status == SessionStatus.PAUSED:
            self.status = SessionStatus.PLAYING

    def set_ship_thrust(self, active: bool) -> None:
        self._ship_thrust_active = active

    def toggle_ball_gravity(self) -> None:
        if self.status == SessionStatus.PLAYING and self.mode == GameMode.BALL:
            self._ball_gravity_direction *= -1
            self.player.vertical = VerticalState(
                y_px=self.player.vertical.y_px,
                velocity_y_px_s=-self.player.vertical.velocity_y_px_s,
            )
            self.player.grounded = False

    def start_ship_section(self) -> None:
        ship_start = self.course.ship_start_x_px
        if ship_start is None:
            raise ValueError("the current course does not include a ship section")
        if self.status not in (
            SessionStatus.READY,
            SessionStatus.DEAD,
            SessionStatus.COMPLETE,
        ):
            return

        if self.status != SessionStatus.READY:
            self.attempt += 1
        self.player = self._new_player()
        self.player.world_x_px = ship_start
        self.player.vertical = VerticalState(
            y_px=self.config.ship_center_y_px,
            velocity_y_px_s=0.0,
        )
        self.player.grounded = False
        self._ship_thrust_active = False
        self._jump_buffer_remaining_s = 0.0
        self._ship_familiarization_remaining_s = self.config.ship_familiarization_s
        self._ball_familiarization_remaining_s = 0.0
        self._ufo_familiarization_remaining_s = 0.0
        self._transform_familiarization_remaining_s = 0.0
        self._ball_gravity_direction = 1
        self.status = SessionStatus.PLAYING

    def start_ball_section(self) -> None:
        ball_start = self.course.ball_start_x_px
        if ball_start is None:
            raise ValueError("the current course does not include a ball section")
        if self.status not in (
            SessionStatus.READY,
            SessionStatus.DEAD,
            SessionStatus.COMPLETE,
        ):
            return

        if self.status != SessionStatus.READY:
            self.attempt += 1
        self.player = self._new_player()
        self.player.world_x_px = ball_start
        self.player.vertical = VerticalState(
            y_px=self.config.ground_y_px - self.player.size_px,
            velocity_y_px_s=0.0,
        )
        self.player.grounded = True
        self._ship_thrust_active = False
        self._ship_familiarization_remaining_s = 0.0
        self._jump_buffer_remaining_s = 0.0
        self._ball_gravity_direction = 1
        self._ball_familiarization_remaining_s = self.config.ball_familiarization_s
        self._ufo_familiarization_remaining_s = 0.0
        self._transform_familiarization_remaining_s = 0.0
        self.status = SessionStatus.PLAYING

    def start_ufo_section(self) -> None:
        ufo_start = self.course.ufo_start_x_px
        if ufo_start is None:
            raise ValueError("the current course does not include a UFO section")
        if self.status not in (
            SessionStatus.READY,
            SessionStatus.DEAD,
            SessionStatus.COMPLETE,
        ):
            return

        if self.status != SessionStatus.READY:
            self.attempt += 1
        self.player = self._new_player()
        self.player.world_x_px = ufo_start
        self.player.vertical = VerticalState(
            y_px=self.config.ground_y_px - self.player.size_px,
            velocity_y_px_s=0.0,
        )
        self.player.grounded = True
        self._ship_thrust_active = False
        self._ship_familiarization_remaining_s = 0.0
        self._ball_gravity_direction = 1
        self._ball_familiarization_remaining_s = 0.0
        self._ufo_familiarization_remaining_s = self.config.ufo_familiarization_s
        self._jump_buffer_remaining_s = 0.0
        self._transform_familiarization_remaining_s = 0.0
        self._dual_lane = 0
        self.status = SessionStatus.PLAYING

    def start_transform_section(self, mode: GameMode) -> None:
        """Start a later portal section directly for practice and testing."""
        section_starts = {
            GameMode.INVERTED: self.course.inverted_start_x_px,
            GameMode.MIRROR: self.course.mirror_start_x_px,
            GameMode.X2: self.course.x2_start_x_px,
            GameMode.DUAL: self.course.dual_start_x_px,
            GameMode.FINAL: self.course.final_start_x_px,
        }
        start_x = section_starts.get(mode)
        if start_x is None:
            raise ValueError(f"the current course does not include a {mode.value} section")
        if self.status not in (
            SessionStatus.READY,
            SessionStatus.DEAD,
            SessionStatus.COMPLETE,
        ):
            return

        if self.status != SessionStatus.READY:
            self.attempt += 1
        self.player = self._new_player()
        self.player.world_x_px = start_x
        start_y = (
            self.config.playfield_top_y_px
            if mode == GameMode.INVERTED
            else self.config.ground_y_px - self.player.size_px
        )
        self.player.vertical = VerticalState(y_px=start_y, velocity_y_px_s=0.0)
        self.player.grounded = True
        self._dual_lane = 0
        self._ship_thrust_active = False
        self._ship_familiarization_remaining_s = 0.0
        self._ball_gravity_direction = 1
        self._ball_familiarization_remaining_s = 0.0
        self._ufo_familiarization_remaining_s = 0.0
        self._transform_familiarization_remaining_s = (
            self.config.transform_familiarization_s
        )
        self._gravity_portal_rotation_remaining_s = (
            self.config.gravity_portal_rotation_duration_s
            if mode == GameMode.INVERTED
            else 0.0
        )
        self._jump_buffer_remaining_s = 0.0
        if mode == GameMode.DUAL:
            self._position_dual_player()
        elif mode == GameMode.FINAL:
            self._position_final_player()
        self.status = SessionStatus.PLAYING

    def toggle_pause(self) -> None:
        if self.status == SessionStatus.PLAYING:
            self.status = SessionStatus.PAUSED
        elif self.status == SessionStatus.PAUSED:
            self.status = SessionStatus.PLAYING

    def restart(self) -> None:
        self.attempt += 1
        self._ship_thrust_active = False
        self._ship_familiarization_remaining_s = 0.0
        self._ball_gravity_direction = 1
        self._ball_familiarization_remaining_s = 0.0
        self._ufo_familiarization_remaining_s = 0.0
        self._transform_familiarization_remaining_s = 0.0
        self._gravity_portal_rotation_remaining_s = 0.0
        self._jump_buffer_remaining_s = 0.0
        self.player = self._new_player()
        self.status = SessionStatus.PLAYING

    def update(self, dt_s: float) -> None:
        if self.status != SessionStatus.PLAYING:
            return

        world_speed_px_s = self.world_speed_px_s
        if self.mode == GameMode.CUBE:
            if (
                self._jump_buffer_remaining_s > 0.0
                and self.player.grounded
                and self.player.jump(self.config)
            ):
                self._jump_buffer_remaining_s = 0.0
            previous_x = self.player.world_x_px
            self.player.update(self.config, dt_s, world_speed_px_s)
            if self._jump_buffer_remaining_s > 0.0:
                self._jump_buffer_remaining_s = max(
                    0.0,
                    self._jump_buffer_remaining_s - dt_s,
                )
                if self.player.grounded and self.player.jump(self.config):
                    self._jump_buffer_remaining_s = 0.0
            ship_start = self.course.ship_start_x_px
            if ship_start is not None and previous_x < ship_start <= self.player.world_x_px:
                self._enter_ship_section()
        elif self.mode == GameMode.SHIP:
            previous_x = self.player.world_x_px
            self.player.update_ship(
                self.config,
                dt_s,
                self._ship_thrust_active,
                world_speed_px_s,
            )
            self._advance_ship_familiarization(dt_s)
            ball_start = self.course.ball_start_x_px
            if ball_start is not None and previous_x < ball_start <= self.player.world_x_px:
                self._enter_ball_section()
        elif self.mode == GameMode.BALL:
            previous_x = self.player.world_x_px
            self.player.update_ball(
                self.config,
                dt_s,
                self._ball_gravity_direction,
                world_speed_px_s,
            )
            self._advance_ball_familiarization(dt_s)
            ufo_start = self.course.ufo_start_x_px
            if ufo_start is not None and previous_x < ufo_start <= self.player.world_x_px:
                self._enter_ufo_section()
        elif self.mode == GameMode.UFO:
            previous_x = self.player.world_x_px
            self.player.update_ufo(
                self.config,
                dt_s,
                world_speed_px_s=world_speed_px_s,
            )
            self._advance_ufo_familiarization(dt_s)
            inverted_start = self.course.inverted_start_x_px
            if (
                inverted_start is not None
                and previous_x < inverted_start <= self.player.world_x_px
            ):
                self._enter_inverted_section()
        elif self.mode == GameMode.FINAL:
            if (
                self._jump_buffer_remaining_s > 0.0
                and self.player.grounded
                and self.player.jump(self.config)
            ):
                self._jump_buffer_remaining_s = 0.0
            self.player.world_x_px += world_speed_px_s * dt_s
            self._update_final_player_vertical(dt_s)
            if self._jump_buffer_remaining_s > 0.0:
                self._jump_buffer_remaining_s = max(
                    0.0,
                    self._jump_buffer_remaining_s - dt_s,
                )
                if self.player.grounded and self.player.jump(self.config):
                    self._jump_buffer_remaining_s = 0.0
            self._advance_transform_familiarization(dt_s)
        else:
            current_mode = self.mode
            previous_x = self.player.world_x_px
            if current_mode == GameMode.DUAL:
                self.player.world_x_px += world_speed_px_s * dt_s
                self._position_dual_player()
            else:
                gravity_direction = -1 if current_mode == GameMode.INVERTED else 1
                self.player.update_ufo(
                    self.config,
                    dt_s,
                    gravity_direction=gravity_direction,
                    world_speed_px_s=world_speed_px_s,
                )
            self._advance_transform_familiarization(dt_s)
            if current_mode == GameMode.INVERTED:
                self._advance_gravity_portal_rotation(dt_s)
            next_start = {
                GameMode.INVERTED: self.course.mirror_start_x_px,
                GameMode.MIRROR: self.course.x2_start_x_px,
                GameMode.X2: self.course.dual_start_x_px,
                GameMode.DUAL: self.course.final_start_x_px,
            }.get(current_mode)
            if next_start is not None and previous_x < next_start <= self.player.world_x_px:
                next_mode = {
                    GameMode.INVERTED: GameMode.MIRROR,
                    GameMode.MIRROR: GameMode.X2,
                    GameMode.X2: GameMode.DUAL,
                    GameMode.DUAL: GameMode.FINAL,
                }[current_mode]
                self._enter_transform_section(next_mode)

        if self.player.world_x_px >= self.course.length_px:
            self.status = SessionStatus.COMPLETE
            return

        player_box = AABB(
            self.player.world_x_px,
            self.player.vertical.y_px,
            self.player.size_px,
            self.player.size_px,
        )
        if self.mode == GameMode.CUBE and any(
            self._obstacle_collision(obstacle, player_box)
            for obstacle in self.course.obstacles
        ):
            self.status = SessionStatus.DEAD
            return

        if (
            self.mode == GameMode.SHIP
            and not self.ship_familiarization_active
            and self._ship_collision(player_box)
        ):
            self.status = SessionStatus.DEAD
            return

        if (
            self.mode == GameMode.BALL
            and not self.ball_familiarization_active
            and self._ball_collision(player_box)
        ):
            self.status = SessionStatus.DEAD
            return

        if (
            self.mode == GameMode.UFO
            and not self.ufo_familiarization_active
            and any(
                self._obstacle_collision(obstacle, player_box)
                for obstacle in self.course.ufo_obstacles
            )
        ):
            self.status = SessionStatus.DEAD
            return

        if (
            self.mode == GameMode.INVERTED
            and not self.transform_familiarization_active
            and any(
                self._obstacle_collision(obstacle, player_box, inverted=True)
                for obstacle in self.course.inverted_obstacles
            )
        ):
            self.status = SessionStatus.DEAD
            return

        if (
            self.mode == GameMode.MIRROR
            and not self.transform_familiarization_active
            and any(
                self._obstacle_collision(obstacle, player_box)
                for obstacle in self.course.mirror_obstacles
            )
        ):
            self.status = SessionStatus.DEAD
            return

        if (
            self.mode == GameMode.X2
            and not self.transform_familiarization_active
            and self._ball_collision(player_box, self.course.x2_hazards)
        ):
            self.status = SessionStatus.DEAD
            return

        if (
            self.mode == GameMode.DUAL
            and not self.transform_familiarization_active
            and self._dual_collision(player_box)
        ):
            self.status = SessionStatus.DEAD
            return

        if (
            self.mode == GameMode.FINAL
            and not self.transform_familiarization_active
            and any(
                self._final_obstacle_collision(obstacle, player_box)
                for obstacle in self.course.final_obstacles
            )
        ):
            self.status = SessionStatus.DEAD

    def _advance_ship_familiarization(self, dt_s: float) -> None:
        if not self.ship_familiarization_active:
            return

        if self._ship_familiarization_remaining_s <= dt_s + 1e-12:
            self._ship_familiarization_remaining_s = 0.0
        else:
            self._ship_familiarization_remaining_s -= dt_s
        safe_top = self.config.ship_corridor_top_y_px + self.player.size_px
        safe_bottom = self.config.ship_corridor_bottom_y_px - 2.0 * self.player.size_px
        safe_y = min(
            safe_bottom,
            max(safe_top, self.player.vertical.y_px),
        )
        self.player.vertical = VerticalState(
            y_px=safe_y,
            velocity_y_px_s=self.player.vertical.velocity_y_px_s
            if safe_y == self.player.vertical.y_px
            else 0.0,
        )

        if not self.ship_familiarization_active:
            ship_start = self.course.ship_start_x_px
            if ship_start is not None:
                guide_y = sine_wave_y(
                    self.player.world_x_px - ship_start,
                    self.config.ship_center_y_px,
                    self.config.ship_amplitude_px,
                    self.config.ship_frequency_cycles_per_px,
                )
                self.player.vertical = VerticalState(
                    y_px=min(safe_bottom, max(safe_top, guide_y)),
                    velocity_y_px_s=0.0,
                )

    def _advance_ball_familiarization(self, dt_s: float) -> None:
        if not self.ball_familiarization_active:
            return
        if self._ball_familiarization_remaining_s <= dt_s + 1e-12:
            self._ball_familiarization_remaining_s = 0.0
        else:
            self._ball_familiarization_remaining_s -= dt_s

    def _advance_ufo_familiarization(self, dt_s: float) -> None:
        if not self.ufo_familiarization_active:
            return
        if self._ufo_familiarization_remaining_s <= dt_s + 1e-12:
            self._ufo_familiarization_remaining_s = 0.0
        else:
            self._ufo_familiarization_remaining_s -= dt_s

    def _advance_transform_familiarization(self, dt_s: float) -> None:
        if self._transform_familiarization_remaining_s <= 0.0:
            return
        self._transform_familiarization_remaining_s = max(
            0.0,
            self._transform_familiarization_remaining_s - dt_s,
        )

    def _advance_gravity_portal_rotation(self, dt_s: float) -> None:
        self._gravity_portal_rotation_remaining_s = max(
            0.0,
            self._gravity_portal_rotation_remaining_s - dt_s,
        )

    def _enter_ufo_section(self) -> None:
        self.player.vertical = VerticalState(
            y_px=self.config.ground_y_px - self.player.size_px,
            velocity_y_px_s=0.0,
        )
        self.player.grounded = True
        self._ship_thrust_active = False
        self._ball_gravity_direction = 1
        self._ball_familiarization_remaining_s = 0.0
        self._ufo_familiarization_remaining_s = self.config.ufo_familiarization_s
        self._transform_familiarization_remaining_s = 0.0
        self._jump_buffer_remaining_s = 0.0

    def _enter_inverted_section(self) -> None:
        self.player.vertical = VerticalState(
            y_px=self.config.playfield_top_y_px,
            velocity_y_px_s=0.0,
        )
        self.player.grounded = True
        self._transform_familiarization_remaining_s = (
            self.config.transform_familiarization_s
        )
        self._gravity_portal_rotation_remaining_s = (
            self.config.gravity_portal_rotation_duration_s
        )

    def _enter_transform_section(self, mode: GameMode) -> None:
        self.player.vertical = VerticalState(
            y_px=self.config.ground_y_px - self.player.size_px,
            velocity_y_px_s=0.0,
        )
        self.player.grounded = True
        self._transform_familiarization_remaining_s = (
            self.config.transform_familiarization_s
        )
        if mode == GameMode.DUAL:
            self._dual_lane = 0
            self._position_dual_player()
        elif mode == GameMode.FINAL:
            self._position_final_player()

    def _enter_ball_section(self) -> None:
        self.player.vertical = VerticalState(
            y_px=self.config.ground_y_px - self.player.size_px,
            velocity_y_px_s=0.0,
        )
        self.player.grounded = True
        self._ship_thrust_active = False
        self._ball_gravity_direction = 1
        self._ball_familiarization_remaining_s = self.config.ball_familiarization_s
        self._jump_buffer_remaining_s = 0.0

    def _ball_collision(
        self,
        player_box: AABB,
        hazards: tuple[BallHazard, ...] | None = None,
    ) -> bool:
        selected_hazards = self.course.ball_hazards if hazards is None else hazards
        for hazard in selected_hazards:
            hazard_top = (
                self.config.ground_y_px - hazard.height_px
                if hazard.side == BallHazardSide.FLOOR
                else self.config.playfield_top_y_px
            )
            if aabb_intersects(
                player_box,
                AABB(hazard.x_px, hazard_top, hazard.width_px, hazard.height_px),
            ):
                return True
        return False

    def _dual_collision(self, player_box: AABB) -> bool:
        return any(
            hazard.lane_index == self._dual_lane
            and player_box.left < hazard.x_px + hazard.width_px
            and hazard.x_px < player_box.right
            for hazard in self.course.dual_hazards
        )

    def _position_dual_player(self) -> None:
        dual_start = self.course.dual_start_x_px
        if dual_start is None:
            return
        lane_y = dual_sine_y(
            max(0.0, self.player.world_x_px - dual_start),
            self.config.dual_path_center_y_px,
            self.config.dual_path_amplitude_px,
            self.config.dual_path_frequency_cycles_per_px,
        )[self._dual_lane]
        self.player.vertical = VerticalState(
            y_px=lane_y - self.player.size_px / 2.0,
            velocity_y_px_s=0.0,
        )
        self.player.grounded = True

    def _position_final_player(self) -> None:
        self.player.vertical = VerticalState(
            y_px=self._final_path_center_y(self.player.world_x_px)
            - self.player.size_px / 2.0,
            velocity_y_px_s=0.0,
        )
        self.player.grounded = True

    def _update_final_player_vertical(self, dt_s: float) -> None:
        ground_top_y_px = (
            self._final_path_center_y(self.player.world_x_px)
            - self.player.size_px / 2.0
        )
        if self.player.grounded:
            self.player.vertical = VerticalState(ground_top_y_px, 0.0)
            return

        self.player.advance_cube_rotation(self.config, dt_s)
        self.player.vertical = step_vertical(
            self.player.vertical,
            self.config.physics.gravity_px_s2,
            dt_s,
        )
        if (
            self.player.vertical.velocity_y_px_s >= 0.0
            and self.player.vertical.y_px >= ground_top_y_px
        ):
            self.player.vertical = VerticalState(ground_top_y_px, 0.0)
            self.player.grounded = True
            self.player.settle_cube_rotation()

    def _final_path_center_y(self, world_x_px: float) -> float:
        final_start = self.course.final_start_x_px
        if final_start is None:
            raise ValueError("the current course does not include a final section")
        return piecewise_wave_y(
            world_x_px - final_start,
            self.course.length_px - final_start,
            self.config.final_function_center_y_px,
            self.config.final_function_amplitude_px,
            self.config.final_function_frequency_cycles_per_px,
            self.config.final_function_pieces,
        )

    def _final_obstacle_collision(
        self,
        obstacle: Obstacle,
        player_box: AABB,
    ) -> bool:
        surface_y_px = self._final_path_center_y(
            obstacle.x_px + obstacle.width_px / 2.0
        )
        return self._obstacle_collision(
            obstacle,
            player_box,
            surface_y_px=surface_y_px,
        )

    def _enter_ship_section(self) -> None:
        ship_start = self.course.ship_start_x_px
        if ship_start is None:
            return
        local_x = max(0.0, self.player.world_x_px - ship_start)
        ship_y = sine_wave_y(
            local_x,
            self.config.ship_center_y_px,
            self.config.ship_amplitude_px,
            self.config.ship_frequency_cycles_per_px,
        )
        self.player.vertical = VerticalState(y_px=ship_y, velocity_y_px_s=0.0)
        self.player.grounded = False
        self._ship_familiarization_remaining_s = self.config.ship_familiarization_s
        self._jump_buffer_remaining_s = 0.0

    def _ship_collision(self, player_box: AABB) -> bool:
        if (
            player_box.top < self.config.ship_corridor_top_y_px
            or player_box.bottom > self.config.ship_corridor_bottom_y_px
        ):
            return True

        for gate in self.course.ship_gates:
            if player_box.right <= gate.x_px or gate.x_px + gate.width_px <= player_box.left:
                continue
            gap_top = gate.gap_center_y_px - gate.gap_height_px / 2.0
            gap_bottom = gate.gap_center_y_px + gate.gap_height_px / 2.0
            top_height = max(0.0, gap_top - self.config.ship_corridor_top_y_px)
            if top_height > 0.0 and aabb_intersects(
                player_box,
                AABB(
                    gate.x_px,
                    self.config.ship_corridor_top_y_px,
                    gate.width_px,
                    top_height,
                ),
            ):
                return True
            bottom_top = max(self.config.ship_corridor_top_y_px, gap_bottom)
            bottom_height = max(
                0.0,
                self.config.ship_corridor_bottom_y_px - bottom_top,
            )
            if bottom_height > 0.0 and aabb_intersects(
                player_box,
                AABB(gate.x_px, bottom_top, gate.width_px, bottom_height),
            ):
                return True
        return False

    def _new_player(self) -> Player:
        return Player(
            world_x_px=self.config.player_screen_x_px,
            vertical=VerticalState(
                y_px=self.config.ground_y_px - self.config.player_size_px,
                velocity_y_px_s=0.0,
            ),
            size_px=self.config.player_size_px,
        )

    def _obstacle_collision(
        self,
        obstacle: Obstacle,
        player_box: AABB,
        *,
        inverted: bool = False,
        surface_y_px: float | None = None,
    ) -> bool:
        obstacle_surface_y_px = (
            self.config.ground_y_px
            if surface_y_px is None
            else surface_y_px
        )
        if obstacle.kind == ObstacleKind.BLOCK:
            block_top = (
                self.config.playfield_top_y_px
                if inverted
                else obstacle_surface_y_px - obstacle.height_px
            )
            block = AABB(
                left=obstacle.x_px,
                top=block_top,
                width=obstacle.width_px,
                height=obstacle.height_px,
            )
            return aabb_intersects(player_box, block)

        spike_width = obstacle.width_px / obstacle.count
        for index in range(obstacle.count):
            left = obstacle.x_px + index * spike_width
            if inverted:
                triangle = (
                    (left, self.config.playfield_top_y_px),
                    (
                        left + spike_width / 2.0,
                        self.config.playfield_top_y_px + obstacle.height_px,
                    ),
                    (left + spike_width, self.config.playfield_top_y_px),
                )
            else:
                triangle = (
                    (left, obstacle_surface_y_px),
                    (
                        left + spike_width / 2.0,
                        obstacle_surface_y_px - obstacle.height_px,
                    ),
                    (left + spike_width, obstacle_surface_y_px),
                )
            if triangle_intersects_aabb(triangle, player_box):
                return True
        return False
