"""Pygame drawing for the implemented route sections."""

import math
from fractions import Fraction

import pygame

from game.collision import Triangle
from game.config import GameConfig
from game.entities import Obstacle, ObstacleKind
from game.level import BallHazardSide
from game.math_engine import (
    WaveComponent,
    absolute_sine,
    dual_sine_y,
    frequency_after_portal,
    piecewise_wave_y,
    projectile_y,
    same_height_flight_time,
    sine_wave_y,
    triangle_wave,
)
from game.session import GameMode, GameSession, SessionStatus

BACKGROUND = (250, 251, 247)
INK = (35, 38, 45)
MUTED = (119, 124, 132)
GRID = (235, 238, 233)
PINK = (235, 42, 91)
YELLOW = (255, 213, 54)
CYAN = (61, 211, 226)
GREEN = (83, 207, 135)
WHITE = (255, 255, 255)
SHIP_BACKGROUND = (39, 27, 62)
SHIP_GRID = (66, 51, 91)
SHIP_INK = (247, 241, 255)
SHIP_MUTED = (196, 181, 216)
SHIP_PATH = (91, 225, 247)
SHIP_BARRIER = (171, 142, 207)
BALL_BACKGROUND = (25, 47, 51)
BALL_GRID = (43, 72, 76)
BALL_INK = (232, 250, 247)
BALL_MUTED = (156, 193, 188)
BALL_ACCENT = (96, 237, 196)
BALL_HAZARD = (255, 151, 84)
UFO_BACKGROUND = (49, 37, 25)
UFO_GRID = (75, 58, 43)
UFO_INK = (253, 241, 222)
UFO_MUTED = (214, 190, 154)
UFO_PATH = (255, 207, 88)
UFO_HAZARD = (244, 110, 73)
FINAL_BACKGROUND = (18, 45, 37)
FINAL_GRID = (33, 75, 58)
FINAL_INK = (227, 250, 232)
FINAL_MUTED = (158, 197, 174)
FINAL_PATH = (92, 238, 145)


class GameRenderer:
    def __init__(self, config: GameConfig) -> None:
        self.config = config
        self.small_font = pygame.font.SysFont("arial", 13)
        self.body_font = pygame.font.SysFont("arial", 17)
        self.label_font = pygame.font.SysFont("arial", 13, bold=True)
        self.title_font = pygame.font.SysFont("arial", 24, bold=True)
        self.equation_font = pygame.font.SysFont("timesnewroman", 24, italic=True)

    def draw(self, surface: pygame.Surface, session: GameSession) -> None:
        backgrounds = {
            GameMode.CUBE: BACKGROUND,
            GameMode.SHIP: SHIP_BACKGROUND,
            GameMode.BALL: BALL_BACKGROUND,
            GameMode.UFO: UFO_BACKGROUND,
            GameMode.INVERTED: SHIP_BACKGROUND,
            GameMode.MIRROR: UFO_BACKGROUND,
            GameMode.X2: BALL_BACKGROUND,
            GameMode.DUAL: SHIP_BACKGROUND,
            GameMode.FINAL: FINAL_BACKGROUND,
        }
        background = backgrounds[session.mode]
        surface.fill(background)
        if session.mode == GameMode.INVERTED:
            world_surface = pygame.Surface(surface.get_size())
            world_surface.fill(background)
            self._draw_grid(world_surface, session.camera_x_px, session.mode)
            self._draw_playfield(world_surface, session)
            rotation_angle = 180.0 * (
                1.0 - session.gravity_portal_rotation_progress
            )
            field_rect = pygame.Rect(
                0,
                round(self.config.playfield_top_y_px),
                self.config.logical_width_px,
                round(self.config.ground_y_px + 18 - self.config.playfield_top_y_px),
            )
            field_surface = world_surface.subsurface(field_rect).copy()
            rotated_field = pygame.transform.rotate(field_surface, rotation_angle)
            surface.set_clip(field_rect)
            surface.blit(
                rotated_field,
                rotated_field.get_rect(center=field_rect.center),
            )
            surface.set_clip(None)
        else:
            self._draw_grid(surface, session.camera_x_px, session.mode)
            self._draw_playfield(surface, session)
        self._draw_header(surface, session)
        self._draw_equation(surface, session)
        if session.mode == GameMode.FINAL:
            self._draw_final_function_card(surface, session)
        self._draw_status(surface, session)

    def _draw_grid(
        self,
        surface: pygame.Surface,
        camera_x_px: float,
        mode: GameMode,
    ) -> None:
        grid_colors = {
            GameMode.CUBE: GRID,
            GameMode.SHIP: SHIP_GRID,
            GameMode.BALL: BALL_GRID,
            GameMode.UFO: UFO_GRID,
            GameMode.INVERTED: SHIP_GRID,
            GameMode.MIRROR: UFO_GRID,
            GameMode.X2: BALL_GRID,
            GameMode.DUAL: SHIP_GRID,
            GameMode.FINAL: FINAL_GRID,
        }
        grid_color = grid_colors[mode]
        spacing = 32
        field_top = int(self.config.playfield_top_y_px)
        field_bottom = int(self.config.ground_y_px + 18)
        offset = int(camera_x_px * 0.18) % spacing
        for x in range(-offset, self.config.logical_width_px, spacing):
            pygame.draw.line(surface, grid_color, (x, field_top), (x, field_bottom), 1)
        for y in range(field_top, field_bottom, spacing):
            pygame.draw.line(
                surface,
                grid_color,
                (24, y),
                (self.config.logical_width_px - 24, y),
                1,
            )

        center = (self.config.logical_width_px // 2, 330)
        for rect in (
            pygame.Rect(center[0] - 70, center[1] - 23, 140, 46),
            pygame.Rect(center[0] - 48, center[1] - 64, 96, 128),
            pygame.Rect(center[0] - 56, center[1] - 56, 112, 112),
        ):
            pygame.draw.ellipse(surface, grid_color, rect, 1)
        pygame.draw.circle(surface, grid_color, center, 5)

    def _draw_header(self, surface: pygame.Surface, session: GameSession) -> None:
        ink = self._mode_color(
            session.mode, INK, SHIP_INK, BALL_INK, UFO_INK, FINAL_INK
        )
        muted = self._mode_color(
            session.mode, MUTED, SHIP_MUTED, BALL_MUTED, UFO_MUTED, FINAL_MUTED
        )
        width = self.config.logical_width_px
        banner = pygame.Rect(60, 34, width - 120, 44)
        pygame.draw.rect(surface, PINK, banner, border_radius=8)
        self._center_text(surface, "GEOMETRY DASH", self.title_font, WHITE, banner.center)
        self._center_text(
            surface,
            (
                "THIS LEVEL IS ONE FUNCTION"
                if session.mode == GameMode.FINAL
                else "but it's math"
            ),
            self.small_font,
            ink,
            (width // 2, 91),
        )

        bar = pygame.Rect(100, 112, width - 200, 11)
        pygame.draw.rect(surface, INK, bar, 1, border_radius=6)
        inner_width = max(0, int((bar.width - 4) * session.progress))
        fill = pygame.Rect(bar.x + 2, bar.y + 2, inner_width, bar.height - 4)
        if fill.width > 0:
            pygame.draw.rect(surface, GREEN, fill, border_radius=4)
        percent = int(session.progress * 100)
        self._center_text(
            surface,
            f"{percent}%",
            self.small_font,
            ink,
            (bar.right + 30, bar.centery),
        )
        self._center_text(
            surface,
            f"ATTEMPT {session.attempt}",
            self.small_font,
            muted,
            (width // 2, 151),
        )
        if session.ship_familiarization_active:
            self._center_text(
                surface,
                "SHIP PRACTICE: HOLD TO RISE · RELEASE TO FALL",
                self.small_font,
                muted,
                (width // 2, 205),
            )
        elif session.ball_familiarization_active:
            self._center_text(
                surface,
                "BALL PRACTICE: SPACE / CLICK TO FLIP GRAVITY",
                self.small_font,
                muted,
                (width // 2, 205),
            )
        elif session.ufo_familiarization_active:
            self._center_text(
                surface,
                "UFO PRACTICE: PRESS / CLICK TO HOP",
                self.small_font,
                muted,
                (width // 2, 205),
            )
        elif session.transform_familiarization_active:
            hint = (
                "DUAL PRACTICE: SPACE / CLICK TO SWITCH PATH"
                if session.mode == GameMode.DUAL
                else (
                    "FINAL: JUMP OVER THE GREEN-PATH HURDLES"
                    if session.mode == GameMode.FINAL
                    else "PORTAL PRACTICE: TRY THE NEW MOVEMENT"
                )
            )
            self._center_text(
                surface,
                hint,
                self.small_font,
                muted,
                (width // 2, 205),
            )

    def _draw_playfield(self, surface: pygame.Surface, session: GameSession) -> None:
        if session.mode == GameMode.INVERTED:
            self._draw_inverted_playfield(surface, session)
            return
        if session.mode == GameMode.MIRROR:
            self._draw_mirror_playfield(surface, session)
            return
        if session.mode == GameMode.X2:
            self._draw_x2_playfield(surface, session)
            return
        if session.mode == GameMode.DUAL:
            self._draw_dual_playfield(surface, session)
            return
        if session.mode == GameMode.FINAL:
            self._draw_final_playfield(surface, session)
            return
        if session.mode == GameMode.UFO:
            self._draw_ufo_playfield(surface, session)
            return
        if session.mode == GameMode.BALL:
            self._draw_ball_playfield(surface, session)
            return
        if session.mode == GameMode.SHIP:
            self._draw_ship_playfield(surface, session)
            return

        camera_x = session.camera_x_px
        floor_y = int(self.config.ground_y_px)
        left, right = 24, self.config.logical_width_px - 24
        pygame.draw.line(surface, INK, (left, floor_y), (right, floor_y), 2)
        pygame.draw.line(surface, GRID, (left, floor_y + 7), (right, floor_y + 7), 2)
        self._draw_projectile_guide(surface, session)

        for obstacle in session.course.obstacles:
            x = obstacle.x_px - camera_x
            if x + obstacle.width_px < left or x > right:
                continue
            if obstacle.kind == ObstacleKind.BLOCK:
                self._draw_block(surface, x, floor_y - obstacle.height_px, obstacle.width_px, obstacle.height_px)
            else:
                self._draw_spikes(surface, x, floor_y, obstacle.width_px, obstacle.height_px, obstacle.count)

        self._draw_cube_player(surface, session, CYAN, INK)

    def _draw_ball_playfield(self, surface: pygame.Surface, session: GameSession) -> None:
        config = self.config
        camera_x = session.camera_x_px
        left, right = 24, config.logical_width_px - 24
        ceiling = round(config.playfield_top_y_px)
        floor = round(config.ground_y_px)
        pygame.draw.line(surface, BALL_INK, (left, ceiling), (right, ceiling), 2)
        pygame.draw.line(surface, BALL_INK, (left, floor), (right, floor), 2)

        for hazard in session.course.ball_hazards:
            x = round(hazard.x_px - camera_x)
            if x + hazard.width_px < left or x > right:
                continue
            y = (
                config.ground_y_px - hazard.height_px
                if hazard.side == BallHazardSide.FLOOR
                else config.playfield_top_y_px
            )
            rect = pygame.Rect(
                x,
                round(y),
                round(hazard.width_px),
                round(hazard.height_px),
            )
            pygame.draw.rect(surface, BALL_HAZARD, rect, border_radius=5)
            pygame.draw.rect(surface, BALL_INK, rect, 2, border_radius=5)

        player_x = round(config.player_screen_x_px)
        player_y = round(session.player.vertical.y_px)
        size = round(session.player.size_px)
        center = (player_x + size // 2, player_y + size // 2)
        pygame.draw.circle(surface, BALL_ACCENT, center, size // 2)
        pygame.draw.circle(surface, BALL_INK, center, size // 2, 2)
        gravity_text = (
            "GRAVITY DOWN"
            if session.ball_gravity_direction > 0
            else "GRAVITY UP"
        )
        image = self.small_font.render(gravity_text, True, BALL_INK)
        surface.blit(image, image.get_rect(topright=(right, ceiling + 16)))

    def _draw_ufo_playfield(self, surface: pygame.Surface, session: GameSession) -> None:
        config = self.config
        ufo_start = session.course.ufo_start_x_px
        if ufo_start is None:
            return

        camera_x = session.camera_x_px
        left, right = 24, config.logical_width_px - 24
        floor_y = round(config.ground_y_px)
        guide_points: list[tuple[int, int]] = []
        guide_center_y = config.ground_y_px - config.player_size_px / 2.0
        for index in range(65):
            screen_x = left + (right - left) * index / 64
            world_x = camera_x + screen_x
            local_x = max(0.0, world_x - ufo_start)
            guide_y = guide_center_y - config.ufo_guide_amplitude_px * absolute_sine(
                2.0
                * math.pi
                * config.ufo_guide_frequency_cycles_per_px
                * local_x
            )
            guide_points.append((round(screen_x), round(guide_y)))
        pygame.draw.lines(surface, UFO_PATH, False, guide_points, 2)
        pygame.draw.line(surface, UFO_INK, (left, floor_y), (right, floor_y), 2)

        for obstacle in session.course.ufo_obstacles:
            x = round(obstacle.x_px - camera_x)
            if x + obstacle.width_px < left or x > right:
                continue
            if obstacle.kind == ObstacleKind.BLOCK:
                rect = pygame.Rect(
                    x,
                    round(config.ground_y_px - obstacle.height_px),
                    round(obstacle.width_px),
                    round(obstacle.height_px),
                )
                pygame.draw.rect(surface, UFO_HAZARD, rect, border_radius=4)
                pygame.draw.rect(surface, UFO_INK, rect, 2, border_radius=4)
            else:
                spike_width = obstacle.width_px / obstacle.count
                for spike_index in range(obstacle.count):
                    spike_left = round(x + spike_index * spike_width)
                    spike_right = round(x + (spike_index + 1) * spike_width)
                    points: Triangle = (
                        (spike_left, floor_y),
                        (
                            (spike_left + spike_right) // 2,
                            round(floor_y - obstacle.height_px),
                        ),
                        (spike_right, floor_y),
                    )
                    pygame.draw.polygon(surface, UFO_HAZARD, points)
                    pygame.draw.polygon(surface, UFO_INK, points, 2)

        player_x = round(config.player_screen_x_px)
        player_y = round(session.player.vertical.y_px)
        size = round(session.player.size_px)
        body = pygame.Rect(player_x, player_y + size // 2, size, size // 2)
        dome = pygame.Rect(
            player_x + size // 4,
            player_y + size // 6,
            size // 2,
            size // 2,
        )
        pygame.draw.ellipse(surface, UFO_PATH, body)
        pygame.draw.ellipse(surface, UFO_INK, body, 2)
        pygame.draw.ellipse(surface, UFO_INK, dome)
        pygame.draw.ellipse(surface, UFO_PATH, dome.inflate(-4, -4))

    def _draw_inverted_playfield(
        self,
        surface: pygame.Surface,
        session: GameSession,
    ) -> None:
        config = self.config
        camera_x = session.camera_x_px
        left, right = 24, config.logical_width_px - 24
        ceiling = round(config.playfield_top_y_px)
        floor = round(config.ground_y_px)
        pygame.draw.line(surface, SHIP_INK, (left, ceiling), (right, ceiling), 2)
        pygame.draw.line(surface, SHIP_INK, (left, floor), (right, floor), 2)

        guide_points = []
        guide_center = config.playfield_top_y_px + config.player_size_px / 2.0
        for index in range(65):
            screen_x = left + (right - left) * index / 64
            local_x = max(0.0, camera_x + screen_x - config.ufo_section_end_x_px)
            guide_y = guide_center + config.ufo_guide_amplitude_px * absolute_sine(
                2.0
                * math.pi
                * config.ufo_guide_frequency_cycles_per_px
                * local_x
            )
            guide_points.append((round(screen_x), round(guide_y)))
        pygame.draw.lines(surface, SHIP_PATH, False, guide_points, 2)
        self._draw_obstacle_set(
            surface,
            session.course.inverted_obstacles,
            camera_x,
            ceiling,
            inverted=True,
            fill=SHIP_BARRIER,
            outline=SHIP_INK,
        )
        self._draw_transformed_player(surface, session, SHIP_PATH, SHIP_INK)

    def _draw_mirror_playfield(
        self,
        surface: pygame.Surface,
        session: GameSession,
    ) -> None:
        config = self.config
        camera_x = session.camera_x_px
        left, right = 24, config.logical_width_px - 24
        floor = round(config.ground_y_px)
        pygame.draw.line(surface, UFO_INK, (left, floor), (right, floor), 2)
        self._draw_obstacle_set(
            surface,
            session.course.mirror_obstacles,
            camera_x,
            floor,
            inverted=False,
            fill=UFO_HAZARD,
            outline=UFO_INK,
        )
        self._center_text(
            surface,
            "OBSTACLE ORDER REFLECTED · WORLD STILL SCROLLS FORWARD",
            self.small_font,
            UFO_MUTED,
            (self.config.logical_width_px // 2, round(config.playfield_top_y_px + 20)),
        )
        self._draw_transformed_player(surface, session, UFO_PATH, UFO_INK)

    def _draw_x2_playfield(
        self,
        surface: pygame.Surface,
        session: GameSession,
    ) -> None:
        config = self.config
        x2_start = session.course.x2_start_x_px
        if x2_start is None:
            return
        camera_x = session.camera_x_px
        left, right = 24, config.logical_width_px - 24
        ceiling = round(config.playfield_top_y_px)
        floor = round(config.ground_y_px)
        pygame.draw.line(surface, BALL_INK, (left, ceiling), (right, ceiling), 2)
        pygame.draw.line(surface, BALL_INK, (left, floor), (right, floor), 2)

        frequency = frequency_after_portal(
            config.ufo_guide_frequency_cycles_per_px,
            2.0,
        )
        guide_points = []
        center_y = (config.playfield_top_y_px + config.ground_y_px) / 2.0
        for index in range(65):
            screen_x = left + (right - left) * index / 64
            local_x = max(0.0, camera_x + screen_x - x2_start)
            guide_y = center_y - config.ufo_guide_amplitude_px * triangle_wave(
                2.0 * math.pi * frequency * local_x
            )
            guide_points.append((round(screen_x), round(guide_y)))
        pygame.draw.lines(surface, BALL_ACCENT, False, guide_points, 2)

        for hazard in session.course.x2_hazards:
            x = round(hazard.x_px - camera_x)
            if x + hazard.width_px < left or x > right:
                continue
            y = (
                config.ground_y_px - hazard.height_px
                if hazard.side == BallHazardSide.FLOOR
                else config.playfield_top_y_px
            )
            rect = pygame.Rect(
                x,
                round(y),
                round(hazard.width_px),
                round(hazard.height_px),
            )
            pygame.draw.rect(surface, BALL_HAZARD, rect, border_radius=4)
            pygame.draw.rect(surface, BALL_INK, rect, 2, border_radius=4)
        self._draw_transformed_player(surface, session, BALL_ACCENT, BALL_INK)

    def _draw_dual_playfield(
        self,
        surface: pygame.Surface,
        session: GameSession,
    ) -> None:
        config = self.config
        dual_start = session.course.dual_start_x_px
        if dual_start is None:
            return
        camera_x = session.camera_x_px
        left, right = 24, config.logical_width_px - 24
        paths: tuple[list[tuple[int, int]], list[tuple[int, int]]] = ([], [])
        for index in range(65):
            screen_x = left + (right - left) * index / 64
            local_x = max(0.0, camera_x + screen_x - dual_start)
            y_values = dual_sine_y(
                local_x,
                config.dual_path_center_y_px,
                config.dual_path_amplitude_px,
                config.dual_path_frequency_cycles_per_px,
            )
            paths[0].append((round(screen_x), round(y_values[0])))
            paths[1].append((round(screen_x), round(y_values[1])))
        pygame.draw.lines(surface, SHIP_MUTED, False, paths[1 - session.dual_lane], 2)
        pygame.draw.lines(surface, SHIP_PATH, False, paths[session.dual_lane], 3)

        for hazard in session.course.dual_hazards:
            x = round(hazard.x_px - camera_x)
            if x < left - hazard.width_px or x > right:
                continue
            local_x = max(0.0, hazard.x_px - dual_start)
            hazard_y = dual_sine_y(
                local_x,
                config.dual_path_center_y_px,
                config.dual_path_amplitude_px,
                config.dual_path_frequency_cycles_per_px,
            )[hazard.lane_index]
            color = SHIP_PATH if hazard.lane_index == session.dual_lane else SHIP_MUTED
            pygame.draw.circle(
                surface,
                color,
                (x + round(hazard.width_px / 2.0), round(hazard_y)),
                11,
            )
            pygame.draw.circle(
                surface,
                SHIP_INK,
                (x + round(hazard.width_px / 2.0), round(hazard_y)),
                11,
                2,
            )
        self._draw_transformed_player(surface, session, YELLOW, SHIP_INK)

    def _draw_obstacle_set(
        self,
        surface: pygame.Surface,
        obstacles: tuple[Obstacle, ...],
        camera_x: float,
        surface_y: int,
        *,
        inverted: bool,
        fill: tuple[int, int, int],
        outline: tuple[int, int, int],
    ) -> None:
        left_bound, right_bound = 24, self.config.logical_width_px - 24
        for obstacle in obstacles:
            x = round(obstacle.x_px - camera_x)
            if x + obstacle.width_px < left_bound or x > right_bound:
                continue
            if obstacle.kind == ObstacleKind.BLOCK:
                y = surface_y if inverted else surface_y - obstacle.height_px
                rect = pygame.Rect(
                    x,
                    round(y),
                    round(obstacle.width_px),
                    round(obstacle.height_px),
                )
                pygame.draw.rect(surface, fill, rect, border_radius=4)
                pygame.draw.rect(surface, outline, rect, 2, border_radius=4)
                continue
            spike_width = obstacle.width_px / obstacle.count
            for index in range(obstacle.count):
                spike_left = round(x + index * spike_width)
                spike_right = round(x + (index + 1) * spike_width)
                tip_y = (
                    surface_y + obstacle.height_px
                    if inverted
                    else surface_y - obstacle.height_px
                )
                points: Triangle = (
                    (spike_left, surface_y),
                    ((spike_left + spike_right) // 2, round(tip_y)),
                    (spike_right, surface_y),
                )
                pygame.draw.polygon(surface, fill, points)
                pygame.draw.polygon(surface, outline, points, 2)

    def _draw_transformed_player(
        self,
        surface: pygame.Surface,
        session: GameSession,
        fill: tuple[int, int, int],
        outline: tuple[int, int, int],
    ) -> None:
        x = round(self.config.player_screen_x_px)
        y = round(session.player.vertical.y_px)
        size = round(session.player.size_px)
        rect = pygame.Rect(x, y, size, size)
        pygame.draw.rect(surface, fill, rect, border_radius=5)
        pygame.draw.rect(surface, outline, rect, 2, border_radius=5)
        pygame.draw.circle(surface, outline, (x + size // 3, y + size // 3), 2)
        pygame.draw.circle(surface, outline, (x + 2 * size // 3, y + size // 3), 2)

    def _draw_ship_playfield(self, surface: pygame.Surface, session: GameSession) -> None:
        config = self.config
        camera_x = session.camera_x_px
        ship_start = session.course.ship_start_x_px
        if ship_start is None:
            return

        left, right = 24, config.logical_width_px - 24
        upper_points: list[tuple[int, int]] = []
        lower_points: list[tuple[int, int]] = []
        center_points: list[tuple[int, int]] = []
        for index in range(65):
            screen_x = left + (right - left) * index / 64
            world_x = camera_x + screen_x
            local_x = max(0.0, world_x - ship_start)
            center_y = sine_wave_y(
                local_x,
                config.ship_center_y_px,
                config.ship_amplitude_px,
                config.ship_frequency_cycles_per_px,
            )
            half_height = config.ship_corridor_half_height_px
            upper_points.append((round(screen_x), round(center_y - half_height)))
            lower_points.append((round(screen_x), round(center_y + half_height)))
            center_points.append((round(screen_x), round(center_y)))

        pygame.draw.lines(surface, SHIP_BARRIER, False, upper_points, 2)
        pygame.draw.lines(surface, SHIP_BARRIER, False, lower_points, 2)
        pygame.draw.lines(surface, SHIP_PATH, False, center_points, 1)

        for gate in session.course.ship_gates:
            gate_x = round(gate.x_px - camera_x)
            gap_top = gate.gap_center_y_px - gate.gap_height_px / 2.0
            gap_bottom = gate.gap_center_y_px + gate.gap_height_px / 2.0
            top_height = max(0.0, gap_top - config.ship_corridor_top_y_px)
            if top_height > 0.0:
                pygame.draw.rect(
                    surface,
                    SHIP_BARRIER,
                    pygame.Rect(
                        gate_x,
                        round(config.ship_corridor_top_y_px),
                        round(gate.width_px),
                        round(top_height),
                    ),
                    border_radius=4,
                )
            bottom_top = max(config.ship_corridor_top_y_px, gap_bottom)
            bottom_height = max(
                0.0,
                config.ship_corridor_bottom_y_px - bottom_top,
            )
            if bottom_height > 0.0:
                pygame.draw.rect(
                    surface,
                    SHIP_BARRIER,
                    pygame.Rect(
                        gate_x,
                        round(bottom_top),
                        round(gate.width_px),
                        round(bottom_height),
                    ),
                    border_radius=4,
                )

        player_x = round(config.player_screen_x_px)
        player_y = round(session.player.vertical.y_px)
        size = round(session.player.size_px)
        ship_points = (
            (player_x + size, player_y + size // 2),
            (player_x + 4, player_y + 3),
            (player_x + 10, player_y + size // 2),
            (player_x + 4, player_y + size - 3),
        )
        if session.ship_thrust_active:
            pygame.draw.polygon(
                surface,
                YELLOW,
                (
                    (player_x + 4, player_y + 8),
                    (player_x - 7, player_y + size // 2),
                    (player_x + 4, player_y + size - 8),
                ),
            )
        pygame.draw.polygon(surface, SHIP_PATH, ship_points)
        pygame.draw.polygon(surface, SHIP_INK, ship_points, 2)

    def _draw_projectile_guide(
        self,
        surface: pygame.Surface,
        session: GameSession,
    ) -> None:
        config = self.config
        flight_time = same_height_flight_time(
            config.physics.jump_velocity_px_s,
            config.physics.gravity_px_s2,
        )
        points = []
        samples = 32
        for index in range(samples + 1):
            time_s = flight_time * index / samples
            x = config.player_screen_x_px + session.world_speed_px_s * time_s
            y = projectile_y(
                config.ground_y_px - config.player_size_px,
                config.physics.jump_velocity_px_s,
                config.physics.gravity_px_s2,
                time_s,
            )
            points.append((int(x), int(y + config.player_size_px / 2)))
        pygame.draw.lines(surface, (205, 209, 205), False, points, 2)

    def _draw_block(
        self,
        surface: pygame.Surface,
        x: float,
        y: float,
        width: float,
        height: float,
    ) -> None:
        rect = pygame.Rect(round(x), round(y), round(width), round(height))
        pygame.draw.rect(surface, INK, rect, 2)
        for grid_x in range(rect.left + 12, rect.right, 18):
            pygame.draw.line(surface, GRID, (grid_x, rect.top + 2), (grid_x, rect.bottom - 2), 1)
        for grid_y in range(rect.top + 14, rect.bottom, 18):
            pygame.draw.line(surface, GRID, (rect.left + 2, grid_y), (rect.right - 2, grid_y), 1)

    def _draw_spikes(
        self,
        surface: pygame.Surface,
        x: float,
        floor_y: int,
        width: float,
        height: float,
        count: int,
    ) -> None:
        spike_width = width / count
        for index in range(count):
            left = round(x + index * spike_width)
            right = round(x + (index + 1) * spike_width)
            points: Triangle = (
                (left, floor_y),
                ((left + right) // 2, round(floor_y - height)),
                (right, floor_y),
            )
            pygame.draw.polygon(surface, INK, points, 2)

    def _draw_final_playfield(self, surface: pygame.Surface, session: GameSession) -> None:
        final_start = session.course.final_start_x_px
        if final_start is None:
            return

        left = 24
        right = self.config.logical_width_px - 24
        floor_y = int(self.config.ground_y_px)
        camera_x = session.camera_x_px
        pygame.draw.line(surface, FINAL_INK, (left, floor_y), (right, floor_y), 2)

        points: list[tuple[int, int]] = []
        for screen_x in range(left, right + 1, 3):
            world_x = camera_x + screen_x
            path_y = piecewise_wave_y(
                world_x - final_start,
                session.course.length_px - final_start,
                self.config.final_function_center_y_px,
                self.config.final_function_amplitude_px,
                self.config.final_function_frequency_cycles_per_px,
                self.config.final_function_pieces,
            )
            points.append((screen_x, round(path_y)))
        if len(points) > 1:
            pygame.draw.lines(surface, FINAL_PATH, False, points, 3)

        for obstacle in session.course.final_obstacles:
            x = obstacle.x_px - camera_x
            if x + obstacle.width_px < left or x > right:
                continue
            surface_y = round(
                piecewise_wave_y(
                    obstacle.x_px + obstacle.width_px / 2.0 - final_start,
                    session.course.length_px - final_start,
                    self.config.final_function_center_y_px,
                    self.config.final_function_amplitude_px,
                    self.config.final_function_frequency_cycles_per_px,
                    self.config.final_function_pieces,
                )
            )
            self._draw_obstacle_set(
                surface,
                (obstacle,),
                camera_x,
                surface_y,
                inverted=False,
                fill=(31, 112, 67),
                outline=FINAL_INK,
            )

        self._draw_cube_player(surface, session, YELLOW, FINAL_INK)

    def _draw_cube_player(
        self,
        surface: pygame.Surface,
        session: GameSession,
        fill: tuple[int, int, int],
        outline: tuple[int, int, int],
    ) -> None:
        size = round(session.player.size_px)
        sprite = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.rect(sprite, fill, (0, 0, size, size), border_radius=3)
        pygame.draw.rect(sprite, outline, (0, 0, size, size), 2, border_radius=3)
        eye_y = round(size * 0.32)
        pygame.draw.circle(sprite, outline, (round(size * 0.3), eye_y), 2)
        pygame.draw.circle(sprite, outline, (round(size * 0.7), eye_y), 2)
        pygame.draw.line(
            sprite,
            outline,
            (round(size * 0.28), round(size * 0.72)),
            (round(size * 0.72), round(size * 0.72)),
            2,
        )
        rotated = pygame.transform.rotate(sprite, -session.player.rotation_degrees)
        player_center = (
            round(self.config.player_screen_x_px + size / 2.0),
            round(session.player.vertical.y_px + size / 2.0),
        )
        surface.blit(rotated, rotated.get_rect(center=player_center))

    def _draw_final_function_card(
        self,
        surface: pygame.Surface,
        session: GameSession,
    ) -> None:
        final_start = session.course.final_start_x_px
        if final_start is None:
            return

        card = pygame.Rect(28, 610, self.config.logical_width_px - 56, 142)
        pygame.draw.rect(surface, (13, 35, 29), card, border_radius=8)
        pygame.draw.rect(surface, FINAL_GRID, card, 1, border_radius=8)
        card_font = pygame.font.SysFont("arial", 11)
        line_y = card.y + 13
        section_length = session.course.length_px - final_start
        parameters = (
            f"u=(x-x0)/L   L={section_length:.0f}px   "
            f"c={self.config.final_function_center_y_px:.0f}px   "
            f"A={self.config.final_function_amplitude_px:.0f}px"
        )
        self._center_text(
            surface,
            parameters,
            card_font,
            FINAL_INK,
            (card.centerx, line_y),
        )

        wave_labels = {
            WaveComponent.SINE: "sin(theta_i)",
            WaveComponent.ABSOLUTE_SINE: "|sin(theta_i)|",
            WaveComponent.TRIANGLE: "tri(theta_i)",
        }
        for index, segment in enumerate(self.config.final_function_pieces):
            start_fraction = self._format_fraction(segment.start_fraction)
            end_fraction = self._format_fraction(segment.end_fraction)
            end_operator = "<=" if index == len(self.config.final_function_pieces) - 1 else "<"
            output_scale = (
                f"{segment.output_scale:g}*"
                if segment.output_scale != 1.0
                else ""
            )
            row = (
                f"c + A*{output_scale}{wave_labels[segment.component]}   "
                f"m_i={segment.frequency_multiplier:g}   "
                f"{start_fraction} <= u {end_operator} {end_fraction}"
            )
            self._center_text(
                surface,
                row,
                card_font,
                FINAL_MUTED,
                (card.centerx, line_y + 25 + index * 19),
            )

        frequency = self.config.final_function_frequency_cycles_per_px
        frequency_label = (
            f"theta_i=2*pi*f*m_i*(x-x_i)   x_i=x0+a_i*L   "
            f"f={frequency:.5f} cycles/px"
        )
        formula_font = pygame.font.SysFont("arial", 9)
        self._center_text(
            surface,
            frequency_label,
            formula_font,
            FINAL_MUTED,
            (card.centerx, card.bottom - 13),
        )

    def _draw_equation(self, surface: pygame.Surface, session: GameSession) -> None:
        width = self.config.logical_width_px
        line_y = self.config.ground_y_px + 34
        mode = session.mode
        ink = self._mode_color(mode, INK, SHIP_INK, BALL_INK, UFO_INK, FINAL_INK)
        muted = self._mode_color(
            mode, MUTED, SHIP_MUTED, BALL_MUTED, UFO_MUTED, FINAL_MUTED
        )
        divider = self._mode_color(
            mode, GRID, SHIP_GRID, BALL_GRID, UFO_GRID, FINAL_GRID
        )
        pygame.draw.line(surface, divider, (34, round(line_y)), (width - 34, round(line_y)), 1)
        equation_font = self.equation_font
        if mode == GameMode.SHIP:
            wavelength = 1.0 / self.config.ship_frequency_cycles_per_px
            equation = "y(x) = c + A sin(ωx)"
            explanation = (
                f"c={self.config.ship_center_y_px:.0f}px  ·  "
                f"A={self.config.ship_amplitude_px:.0f}px  ·  "
                f"ω=2π/{wavelength:.0f} px⁻¹"
            )
            label_text = "SHIP = SINE WAVE"
        elif mode == GameMode.BALL:
            equation = "gᵧ = d · g₀"
            explanation = "d = +1 floor  ·  −1 ceiling  ·  press to flip"
            label_text = "BALL = SQUARE WAVE"
        elif mode == GameMode.UFO:
            equation = "y(x) = c − A|sin(2πfx)|"
            explanation = (
                f"A={self.config.ufo_guide_amplitude_px:.0f}px  ·  "
                f"f=1/{1 / self.config.ufo_guide_frequency_cycles_per_px:.0f} px⁻¹"
            )
            label_text = "UFO = |SIN|"
        elif mode == GameMode.INVERTED:
            equation = "gᵧ = −g₀"
            explanation = "gravity points up  ·  tap to hop down from the ceiling"
            label_text = "GRAVITY PORTAL = UPSIDE DOWN"
        elif mode == GameMode.MIRROR:
            equation = "fₘ(x) = f(2c − x)"
            explanation = "obstacle order is reflected  ·  world scroll stays forward"
            label_text = "MIRROR PORTAL = BACKWARDS"
        elif mode == GameMode.X2:
            equation = "f₂(x) = f(2x)"
            explanation = "frequency multiplier = 2  ·  wavelength is halved"
            label_text = "X2 PORTAL = DOUBLE FREQUENCY"
        elif mode == GameMode.DUAL:
            equation = "y₁,₂(x) = c ± A sin(2πfx)"
            explanation = "one player switches lanes  ·  only the active lane collides"
            label_text = "DUAL PORTAL: + AND −"
        elif mode == GameMode.FINAL:
            component_labels = {
                WaveComponent.SINE: "sin",
                WaveComponent.ABSOLUTE_SINE: "|sin|",
                WaveComponent.TRIANGLE: "tri",
            }
            components = ", ".join(
                dict.fromkeys(
                    component_labels[segment.component]
                    for segment in self.config.final_function_pieces
                )
            )
            equation = f"F(x) = piecewise {{{components}}}"
            explanation = (
                f"c={self.config.final_function_center_y_px:.0f}px  ·  "
                f"A={self.config.final_function_amplitude_px:.0f}px  ·  "
                f"f={self.config.final_function_frequency_cycles_per_px:.5f} cycles/px"
            )
            label_text = "ONE CONTINUOUS PIECEWISE FUNCTION"
            equation_font = pygame.font.SysFont("timesnewroman", 18, italic=True)
        else:
            equation = "y(t) = y₀ + v₀t + ½gt²"
            explanation = "screen y ↓   ·   v₀ < 0   ·   g > 0"
            label_text = "JUMP = PARABOLA"
        self._center_text(
            surface,
            equation,
            equation_font,
            ink,
            (width // 2, round(line_y + 31)),
        )
        self._center_text(
            surface,
            explanation,
            self.small_font,
            muted,
            (width // 2, round(line_y + 56)),
        )
        label = pygame.Rect(
            42 if mode == GameMode.FINAL else 88,
            round(line_y + 88),
            width - (84 if mode == GameMode.FINAL else 176),
            30,
        )
        pygame.draw.rect(surface, YELLOW, label, border_radius=5)
        label_font = self.label_font
        if label_font.size(label_text)[0] > label.width - 16:
            label_font = pygame.font.SysFont("arial", 12, bold=True)
        self._center_text(
            surface,
            label_text,
            label_font,
            INK,
            label.center,
        )

    def _draw_status(self, surface: pygame.Surface, session: GameSession) -> None:
        messages = {
            SessionStatus.READY: (
                "READY",
                "SPACE: PLAY  ·  2–9: PRACTICE SHIP / BALL / PORTAL SECTIONS",
            ),
            SessionStatus.PAUSED: ("PAUSED", "P OR ESC TO RESUME"),
            SessionStatus.DEAD: ("CRASHED", "R OR SPACE TO RETRY"),
            SessionStatus.COMPLETE: (
                f"{session.mode.value.upper()} SECTION COMPLETE",
                "R OR SPACE TO REPLAY",
            ),
        }
        if session.status == SessionStatus.PLAYING:
            return

        title, hint = messages[session.status]
        width = self.config.logical_width_px
        panel = pygame.Rect(40, 300, width - 80, 110)
        veil = pygame.Surface(panel.size, pygame.SRCALPHA)
        veil.fill((250, 251, 247, 225))
        surface.blit(veil, panel.topleft)
        ink = self._mode_color(
            session.mode, INK, SHIP_INK, BALL_INK, UFO_INK, FINAL_INK
        )
        muted = self._mode_color(
            session.mode, MUTED, SHIP_MUTED, BALL_MUTED, UFO_MUTED, FINAL_MUTED
        )
        pygame.draw.rect(surface, PINK, panel, 2, border_radius=10)
        self._center_text(surface, title, self.body_font, ink, (width // 2, 336))
        self._center_text(surface, hint, self.small_font, muted, (width // 2, 372))

    @staticmethod
    def _format_fraction(value: float) -> str:
        fraction = Fraction(value).limit_denominator(12)
        if math.isclose(float(fraction), value, rel_tol=0.0, abs_tol=1e-9):
            return str(fraction)
        return f"{value:.2f}"

    @staticmethod
    def _center_text(
        surface: pygame.Surface,
        value: str,
        font: pygame.font.Font,
        color: tuple[int, int, int],
        center: tuple[int, int],
    ) -> None:
        image = font.render(value, True, color)
        surface.blit(image, image.get_rect(center=center))

    @staticmethod
    def _mode_color(
        mode: GameMode,
        cube_color: tuple[int, int, int],
        ship_color: tuple[int, int, int],
        ball_color: tuple[int, int, int],
        ufo_color: tuple[int, int, int],
        final_color: tuple[int, int, int],
    ) -> tuple[int, int, int]:
        if mode == GameMode.FINAL:
            return final_color
        if mode == GameMode.SHIP:
            return ship_color
        if mode in (GameMode.BALL, GameMode.X2):
            return ball_color
        if mode in (GameMode.UFO, GameMode.MIRROR):
            return ufo_color
        if mode in (GameMode.INVERTED, GameMode.DUAL):
            return ship_color
        return cube_color
