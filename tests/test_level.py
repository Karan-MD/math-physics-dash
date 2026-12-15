import unittest

from game.collision import AABB
from game.config import GameConfig
from game.entities import Player
from game.level import (
    CUBE_OBSTACLES,
    BallHazardSide,
    ObstacleKind,
    cube_course,
    reference_course,
)
from game.math_engine import maximum_jump_height, same_height_flight_time
from game.physics import VerticalState
from game.session import GameSession


class CubeCourseTests(unittest.TestCase):
    def test_course_is_hand_authored_and_repeatable(self) -> None:
        first = cube_course(2500.0)
        second = cube_course(2500.0)

        self.assertEqual(first, second)
        self.assertEqual(first.obstacles, CUBE_OBSTACLES)
        self.assertEqual(len(first.obstacles), 9)

    def test_course_obstacles_fit_the_configured_jump_envelope(self) -> None:
        config = GameConfig()
        jump_height = maximum_jump_height(
            config.physics.jump_velocity_px_s,
            config.physics.gravity_px_s2,
        )
        horizontal_jump_distance = config.section_end_speeds_px_s[0] * same_height_flight_time(
            config.physics.jump_velocity_px_s,
            config.physics.gravity_px_s2,
        )
        minimum_spacing = min(
            following.x_px - previous.x_px
            for previous, following in zip(CUBE_OBSTACLES, CUBE_OBSTACLES[1:])
        )

        for obstacle in CUBE_OBSTACLES:
            self.assertLess(obstacle.height_px, jump_height)
            self.assertLessEqual(
                obstacle.width_px + config.player_size_px,
                horizontal_jump_distance,
            )
        self.assertGreaterEqual(minimum_spacing, 245.0)

    def test_every_cube_obstacle_has_a_wide_safe_jump_window(self) -> None:
        config = GameConfig()
        session = GameSession(config)
        floor_y = config.ground_y_px - config.player_size_px

        for obstacle in CUBE_OBSTACLES:
            safe_start_count = 0
            for start_x in range(int(obstacle.x_px - 260.0), int(obstacle.x_px)):
                player = Player(
                    world_x_px=float(start_x),
                    vertical=VerticalState(y_px=floor_y, velocity_y_px_s=0.0),
                    size_px=config.player_size_px,
                )
                player.jump(config)
                collided = False
                while player.world_x_px <= obstacle.x_px + obstacle.width_px:
                    player.update(
                        config,
                        config.physics.fixed_timestep_s,
                        config.section_end_speeds_px_s[0],
                    )
                    box = AABB(
                        player.world_x_px,
                        player.vertical.y_px,
                        player.size_px,
                        player.size_px,
                    )
                    if session._obstacle_collision(obstacle, box):
                        collided = True
                        break
                if not collided:
                    safe_start_count += 1

            self.assertGreaterEqual(
                safe_start_count,
                40,
                f"obstacle at x={obstacle.x_px} has too narrow a jump window",
            )

    def test_course_rejects_length_before_final_obstacle(self) -> None:
        with self.assertRaises(ValueError):
            cube_course(CUBE_OBSTACLES[-1].x_px)


class ReferenceCourseTests(unittest.TestCase):
    def test_ship_gates_are_deterministic_and_follow_the_sine_guide(self) -> None:
        config = GameConfig()
        first = reference_course(config)
        second = reference_course(config)

        self.assertEqual(first, second)
        self.assertEqual(first.ship_start_x_px, config.cube_section_end_x_px)
        self.assertEqual(len(first.ship_gates), len(config.ship_gate_offsets_px))
        for offset, gate in zip(config.ship_gate_offsets_px, first.ship_gates):
            self.assertEqual(gate.x_px, config.cube_section_end_x_px + offset)
            self.assertGreater(
                gate.gap_center_y_px,
                config.ship_center_y_px - config.ship_amplitude_px - 1.0,
            )
            self.assertLess(
                gate.gap_center_y_px,
                config.ship_center_y_px + config.ship_amplitude_px + 1.0,
            )

    def test_ball_hazards_are_deterministic_and_alternate_surfaces(self) -> None:
        config = GameConfig()
        first = reference_course(config)
        second = reference_course(config)

        self.assertEqual(first, second)
        self.assertEqual(first.ball_start_x_px, config.ship_section_end_x_px)
        self.assertEqual(
            [hazard.side for hazard in first.ball_hazards],
            [
                BallHazardSide.FLOOR if index % 2 == 0 else BallHazardSide.CEILING
                for index in range(len(config.ball_hazard_offsets_px))
            ],
        )
        for offset, hazard in zip(config.ball_hazard_offsets_px, first.ball_hazards):
            self.assertEqual(
                hazard.x_px,
                config.ship_section_end_x_px + offset,
            )

    def test_ufo_obstacles_are_deterministic_and_alternate_shapes(self) -> None:
        config = GameConfig()
        first = reference_course(config)
        second = reference_course(config)

        self.assertEqual(first, second)
        self.assertEqual(first.ufo_start_x_px, config.ball_section_end_x_px)
        self.assertEqual(len(first.ufo_obstacles), len(config.ufo_hazard_offsets_px))
        self.assertEqual(
            [obstacle.kind for obstacle in first.ufo_obstacles],
            [
                ObstacleKind.SPIKE if index % 2 == 0 else ObstacleKind.BLOCK
                for index in range(len(config.ufo_hazard_offsets_px))
            ],
        )
        for offset, obstacle in zip(config.ufo_hazard_offsets_px, first.ufo_obstacles):
            self.assertEqual(
                obstacle.x_px,
                config.ball_section_end_x_px + offset,
            )

    def test_transform_sections_are_deterministic_and_mirror_hazard_order(self) -> None:
        config = GameConfig()
        first = reference_course(config)
        second = reference_course(config)

        self.assertEqual(first, second)
        self.assertEqual(first.inverted_start_x_px, config.ufo_section_end_x_px)
        self.assertEqual(first.mirror_start_x_px, config.inverted_section_end_x_px)
        self.assertEqual(first.x2_start_x_px, config.mirror_section_end_x_px)
        self.assertEqual(first.dual_start_x_px, config.x2_section_end_x_px)
        self.assertEqual(
            [item.kind for item in first.mirror_obstacles],
            [ObstacleKind.SPIKE] * (len(config.mirror_hazard_offsets_px) - 1)
            + [ObstacleKind.BLOCK],
        )
        self.assertAlmostEqual(
            first.mirror_obstacles[0].x_px,
            config.mirror_section_end_x_px
            - config.mirror_hazard_offsets_px[-1]
            - config.transformed_hazard_width_px,
        )
        self.assertEqual(len(first.x2_hazards), len(config.x2_hazard_offsets_px))
        self.assertEqual(
            [hazard.lane_index for hazard in first.dual_hazards],
            [index % 2 for index in range(len(config.dual_hazard_offsets_px))],
        )
        self.assertEqual(len(first.final_obstacles), len(config.final_obstacle_patterns))
        self.assertEqual(
            [obstacle.kind for obstacle in first.final_obstacles],
            [
                ObstacleKind.SPIKE,
                ObstacleKind.SPIKE,
                ObstacleKind.BLOCK,
                ObstacleKind.SPIKE,
                ObstacleKind.BLOCK,
                ObstacleKind.SPIKE,
                ObstacleKind.BLOCK,
                ObstacleKind.SPIKE,
                ObstacleKind.BLOCK,
                ObstacleKind.SPIKE,
                ObstacleKind.BLOCK,
            ],
        )
        self.assertEqual(first.final_obstacles, second.final_obstacles)

    def test_section_lengths_guarantee_ten_seconds_and_speed_increases(self) -> None:
        config = GameConfig()
        observed_speeds = [
            config.world_speed_at_progress(step / 1000.0)
            for step in range(1001)
        ]

        self.assertEqual(len(config.section_lengths_px), 9)
        for length_px, speed_px_s, duration_s in zip(
            config.section_lengths_px,
            config.section_end_speeds_px_s,
            config.section_duration_targets_s,
        ):
            self.assertGreaterEqual(duration_s, 10.0)
            self.assertAlmostEqual(length_px / speed_px_s, duration_s)
        self.assertEqual(observed_speeds[0], config.world_speed_px_s)
        self.assertEqual(observed_speeds[-1], config.section_end_speeds_px_s[-1])
        progress_boundaries = (
            config.cube_progress_end,
            config.ship_progress_end,
            config.ball_progress_end,
            config.ufo_progress_end,
            config.inverted_progress_end,
            config.mirror_progress_end,
            config.x2_progress_end,
            config.dual_progress_end,
            config.section_progress_end,
        )
        for boundary, speed_px_s in zip(
            progress_boundaries,
            config.section_end_speeds_px_s,
        ):
            self.assertAlmostEqual(
                config.world_speed_at_progress(boundary),
                speed_px_s,
            )
        self.assertTrue(
            all(
                previous <= following
                for previous, following in zip(observed_speeds, observed_speeds[1:])
            )
        )

    def test_fixed_step_timing_keeps_every_section_at_least_ten_seconds(self) -> None:
        config = GameConfig()
        progress_ends = (
            config.cube_progress_end,
            config.ship_progress_end,
            config.ball_progress_end,
            config.ufo_progress_end,
            config.inverted_progress_end,
            config.mirror_progress_end,
            config.x2_progress_end,
            config.dual_progress_end,
            config.section_progress_end,
        )
        world_ends = (
            config.cube_section_end_x_px,
            config.ship_section_end_x_px,
            config.ball_section_end_x_px,
            config.ufo_section_end_x_px,
            config.inverted_section_end_x_px,
            config.mirror_section_end_x_px,
            config.x2_section_end_x_px,
            config.final_section_start_x_px,
            config.course_length_px,
        )
        world_start = config.player_screen_x_px
        progress_start = 0.0
        dt_s = config.physics.fixed_timestep_s

        for index, (world_end, progress_end) in enumerate(
            zip(world_ends, progress_ends)
        ):
            world_x = world_start
            elapsed_s = 0.0
            while world_x < world_end:
                progress = progress_start + (
                    (world_x - world_start) / (world_end - world_start)
                ) * (progress_end - progress_start)
                world_x += config.world_speed_at_progress(progress) * dt_s
                elapsed_s += dt_s

            self.assertGreaterEqual(
                elapsed_s,
                config.section_duration_targets_s[index],
            )
            self.assertGreaterEqual(elapsed_s, 10.0)
            world_start = world_end
            progress_start = progress_end
