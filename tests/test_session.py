import unittest

from game.physics import VerticalState
from game.entities import ObstacleKind
from game.level import BallHazardSide
from game.session import GameMode, GameSession, SessionStatus


class GameSessionTests(unittest.TestCase):
    def test_start_jump_pause_and_resume(self) -> None:
        session = GameSession()
        initial_y = session.player.vertical.y_px

        session.start_or_jump()
        self.assertEqual(session.status, SessionStatus.PLAYING)
        self.assertFalse(session.player.grounded)
        session.update(session.config.physics.fixed_timestep_s)
        self.assertGreater(session.player.world_x_px, session.config.player_screen_x_px)
        self.assertLess(session.player.vertical.y_px, initial_y)

        session.toggle_pause()
        paused_position = session.player.world_x_px
        session.update(0.5)
        self.assertEqual(session.status, SessionStatus.PAUSED)
        self.assertEqual(session.player.world_x_px, paused_position)
        session.toggle_pause()
        self.assertEqual(session.status, SessionStatus.PLAYING)

    def test_jump_pressed_just_before_landing_is_buffered(self) -> None:
        session = GameSession()
        session.status = SessionStatus.PLAYING
        session.player.world_x_px = 500.0
        session.player.grounded = False
        floor_y = session.config.ground_y_px - session.player.size_px
        session.player.vertical = VerticalState(
            y_px=floor_y - 0.5,
            velocity_y_px_s=120.0,
        )

        session.start_or_jump()
        session.update(session.config.physics.fixed_timestep_s)

        self.assertFalse(session.player.grounded)
        self.assertLess(session.player.vertical.velocity_y_px_s, 0.0)

    def test_cube_rotates_while_airborne_and_settles_on_landing(self) -> None:
        session = GameSession()
        session.status = SessionStatus.PLAYING
        session.player.world_x_px = 500.0
        session.start_or_jump()
        session.update(session.config.physics.fixed_timestep_s)

        self.assertGreater(session.player.rotation_degrees, 0.0)
        while not session.player.grounded:
            session.update(session.config.physics.fixed_timestep_s)

        self.assertEqual(session.player.rotation_degrees % 90.0, 0.0)

    def test_restart_increments_attempt_and_resets_progress(self) -> None:
        session = GameSession()
        session.start_or_jump()
        for _ in range(60):
            session.update(session.config.physics.fixed_timestep_s)
        self.assertGreater(session.progress, 0.0)

        session.restart()
        self.assertEqual(session.attempt, 2)
        self.assertEqual(session.progress, 0.0)
        self.assertEqual(session.status, SessionStatus.PLAYING)

    def test_first_spike_collision_sets_dead_state(self) -> None:
        session = GameSession()
        session.status = SessionStatus.PLAYING
        session.player.world_x_px = 340.0
        session.update(session.config.physics.fixed_timestep_s)

        self.assertEqual(session.status, SessionStatus.DEAD)

    def test_route_progress_reaches_100_percent_at_the_course_end(self) -> None:
        session = GameSession()
        session.status = SessionStatus.PLAYING
        session.player.world_x_px = session.course.length_px
        session.update(session.config.physics.fixed_timestep_s)

        self.assertEqual(session.status, SessionStatus.COMPLETE)
        self.assertEqual(session.mode, GameMode.FINAL)
        self.assertAlmostEqual(session.progress, 1.0)

    def test_jump_clears_the_first_hand_authored_spike(self) -> None:
        session = GameSession()
        session.status = SessionStatus.PLAYING
        session.player.world_x_px = 320.0
        self.assertTrue(session.player.jump(session.config))

        for _ in range(80):
            session.update(session.config.physics.fixed_timestep_s)
            self.assertNotEqual(session.status, SessionStatus.DEAD)

    def test_tuned_jump_schedule_clears_the_full_cube_section(self) -> None:
        session = GameSession()
        launch_targets = tuple(
            obstacle.x_px - 80.0 for obstacle in session.course.obstacles
        )
        next_jump = 0
        session.start_or_jump()

        for _ in range(3000):
            if session.status != SessionStatus.PLAYING:
                break
            if (
                next_jump < len(launch_targets)
                and session.player.grounded
                and session.player.world_x_px >= launch_targets[next_jump]
            ):
                session.start_or_jump()
                next_jump += 1
            session.update(session.config.physics.fixed_timestep_s)
            if session.mode == GameMode.SHIP:
                break

        self.assertEqual(next_jump, len(launch_targets))
        self.assertEqual(session.mode, GameMode.SHIP)
        self.assertEqual(session.status, SessionStatus.PLAYING)

    def test_ship_portal_changes_mode_and_maps_progress_to_18_percent(self) -> None:
        session = GameSession()
        ship_start = session.course.ship_start_x_px
        self.assertIsNotNone(ship_start)
        assert ship_start is not None
        session.status = SessionStatus.PLAYING
        session.player.world_x_px = ship_start - 0.1

        session.update(session.config.physics.fixed_timestep_s)

        self.assertEqual(session.mode, GameMode.SHIP)
        self.assertGreaterEqual(session.progress, session.config.cube_progress_end)
        self.assertLess(session.progress, session.config.cube_progress_end + 0.001)
        self.assertFalse(session.player.grounded)
        self.assertAlmostEqual(
            session.player.vertical.y_px,
            session.config.ship_center_y_px,
            delta=1.0,
        )

    def test_ship_section_can_start_directly_with_safe_practice_time(self) -> None:
        session = GameSession()
        session.start_ship_section()

        self.assertEqual(session.status, SessionStatus.PLAYING)
        self.assertEqual(session.mode, GameMode.SHIP)
        self.assertAlmostEqual(session.progress, session.config.cube_progress_end)
        self.assertTrue(session.ship_familiarization_active)

        for _ in range(round(
            session.config.ship_familiarization_s
            / session.config.physics.fixed_timestep_s
        )):
            session.update(session.config.physics.fixed_timestep_s)
            self.assertEqual(session.status, SessionStatus.PLAYING)

        self.assertFalse(session.ship_familiarization_active)
        safe_top = session.config.ship_corridor_top_y_px + session.player.size_px
        safe_bottom = (
            session.config.ship_corridor_bottom_y_px - 2.0 * session.player.size_px
        )
        self.assertGreaterEqual(session.player.vertical.y_px, safe_top)
        self.assertLessEqual(session.player.vertical.y_px, safe_bottom)
        gate = session.course.ship_gates[0]
        time_to_gate_s = (
            gate.x_px - session.player.world_x_px - session.player.size_px
        ) / session.config.section_end_speeds_px_s[1]
        self.assertGreaterEqual(time_to_gate_s, 0.5)

    def test_ship_thrust_and_release_apply_opposite_accelerations(self) -> None:
        session = GameSession()
        session.status = SessionStatus.PLAYING
        ship_start = session.course.ship_start_x_px
        assert ship_start is not None
        session.player.world_x_px = ship_start + 10.0
        session.player.vertical = VerticalState(
            y_px=session.config.ship_center_y_px,
            velocity_y_px_s=0.0,
        )
        dt_s = session.config.physics.fixed_timestep_s

        session.set_ship_thrust(True)
        session.update(dt_s)
        rising_velocity = session.player.vertical.velocity_y_px_s
        self.assertLess(rising_velocity, 0.0)

        session.set_ship_thrust(False)
        session.update(dt_s)
        self.assertGreater(
            session.player.vertical.velocity_y_px_s,
            rising_velocity,
        )

    def test_ship_gate_collision_and_corridor_bounds_are_hazards(self) -> None:
        session = GameSession()
        session.status = SessionStatus.PLAYING
        gate = session.course.ship_gates[0]
        session.player.world_x_px = gate.x_px
        gap_bottom = gate.gap_center_y_px + gate.gap_height_px / 2.0
        session.player.vertical = VerticalState(
            y_px=gap_bottom + 4.0,
            velocity_y_px_s=0.0,
        )
        session.update(session.config.physics.fixed_timestep_s)
        self.assertEqual(session.status, SessionStatus.DEAD)

        session.restart()
        ship_start = session.course.ship_start_x_px
        assert ship_start is not None
        session.player.world_x_px = ship_start + 10.0
        session.player.vertical = VerticalState(
            y_px=session.config.ship_corridor_top_y_px - 2.0,
            velocity_y_px_s=0.0,
        )
        session.update(session.config.physics.fixed_timestep_s)
        self.assertEqual(session.status, SessionStatus.DEAD)

    def test_ball_portal_enters_mode_at_28_percent_with_practice_time(self) -> None:
        session = GameSession()
        ball_start = session.course.ball_start_x_px
        assert ball_start is not None
        session.status = SessionStatus.PLAYING
        session.player.world_x_px = ball_start - 0.1

        session.update(session.config.physics.fixed_timestep_s)

        self.assertEqual(session.mode, GameMode.BALL)
        self.assertAlmostEqual(session.progress, session.config.ship_progress_end, delta=0.001)
        self.assertTrue(session.ball_familiarization_active)
        self.assertEqual(session.ball_gravity_direction, 1)
        self.assertEqual(
            session.player.vertical.y_px,
            session.config.ground_y_px - session.player.size_px,
        )

    def test_ball_section_starts_directly_and_taps_flip_gravity(self) -> None:
        session = GameSession()
        session.start_ball_section()

        self.assertEqual(session.status, SessionStatus.PLAYING)
        self.assertEqual(session.mode, GameMode.BALL)
        self.assertAlmostEqual(session.progress, session.config.ship_progress_end)
        self.assertTrue(session.ball_familiarization_active)
        self.assertEqual(session.ball_gravity_direction, 1)

        session.start_or_jump()
        self.assertEqual(session.ball_gravity_direction, -1)
        session.start_or_jump()
        self.assertEqual(session.ball_gravity_direction, 1)

    def test_ball_practice_lead_in_precedes_first_hazard(self) -> None:
        session = GameSession()
        session.start_ball_section()
        first_hazard = session.course.ball_hazards[0]
        steps = round(
            session.config.ball_familiarization_s
            / session.config.physics.fixed_timestep_s
        )

        for _ in range(steps):
            session.update(session.config.physics.fixed_timestep_s)
            self.assertEqual(session.status, SessionStatus.PLAYING)

        self.assertFalse(session.ball_familiarization_active)
        time_to_hazard_s = (
            first_hazard.x_px
            - session.player.world_x_px
            - session.player.size_px
        ) / session.config.section_end_speeds_px_s[2]
        self.assertGreaterEqual(time_to_hazard_s, 0.6)

    def test_ball_gravity_changes_acceleration_direction(self) -> None:
        session = GameSession()
        session.start_ball_section()
        session._ball_familiarization_remaining_s = 0.0
        session.player.vertical = VerticalState(y_px=320.0, velocity_y_px_s=0.0)
        session.player.grounded = False
        dt_s = session.config.physics.fixed_timestep_s

        session.update(dt_s)
        self.assertGreater(session.player.vertical.velocity_y_px_s, 0.0)

        session.toggle_ball_gravity()
        session.update(dt_s * 2.0)
        self.assertLess(session.player.vertical.velocity_y_px_s, 0.0)

    def test_ball_toggle_reverses_vertical_velocity_immediately(self) -> None:
        session = GameSession()
        session.start_ball_section()
        session.player.vertical = VerticalState(y_px=320.0, velocity_y_px_s=240.0)
        session.player.grounded = False

        session.toggle_ball_gravity()

        self.assertEqual(session.ball_gravity_direction, -1)
        self.assertEqual(session.player.vertical.velocity_y_px_s, -240.0)

    def test_ball_floor_and_ceiling_hazards_are_collidable(self) -> None:
        config = GameSession().config
        for side, y_px, direction in (
            ("floor", config.ground_y_px - config.player_size_px, 1),
            ("ceiling", config.playfield_top_y_px, -1),
        ):
            with self.subTest(side=side):
                session = GameSession(config)
                session.start_ball_section()
                session._ball_familiarization_remaining_s = 0.0
                hazard = next(
                    item
                    for item in session.course.ball_hazards
                    if item.side.value == side
                )
                session.player.world_x_px = hazard.x_px
                session.player.vertical = VerticalState(y_px=y_px, velocity_y_px_s=0.0)
                session._ball_gravity_direction = direction

                session.update(config.physics.fixed_timestep_s)

                self.assertEqual(session.status, SessionStatus.DEAD)

    def test_ball_route_can_be_cleared_with_a_deterministic_toggle_schedule(self) -> None:
        session = GameSession()
        session.start_ball_section()
        hazards = session.course.ball_hazards
        session.toggle_ball_gravity()
        next_hazard_to_clear = 0
        last_hazard_index = len(hazards) - 1
        for _ in range(1500):
            if session.status != SessionStatus.PLAYING:
                break
            if (
                next_hazard_to_clear < last_hazard_index
                and session.player.world_x_px
                >= hazards[next_hazard_to_clear].x_px
                + hazards[next_hazard_to_clear].width_px
            ):
                session.toggle_ball_gravity()
                next_hazard_to_clear += 1
            session.update(session.config.physics.fixed_timestep_s)
            if session.mode == GameMode.UFO:
                break

        self.assertEqual(next_hazard_to_clear, last_hazard_index)
        self.assertEqual(session.status, SessionStatus.PLAYING)
        self.assertAlmostEqual(
            session.progress,
            session.config.ball_progress_end,
            delta=0.001,
        )

    def test_ufo_portal_enters_at_37_percent_with_practice_time(self) -> None:
        session = GameSession()
        ufo_start = session.course.ufo_start_x_px
        assert ufo_start is not None
        session.status = SessionStatus.PLAYING
        session.player.world_x_px = ufo_start - 0.1

        session.update(session.config.physics.fixed_timestep_s)

        self.assertEqual(session.mode, GameMode.UFO)
        self.assertAlmostEqual(
            session.progress,
            session.config.ball_progress_end,
            delta=0.001,
        )
        self.assertTrue(session.ufo_familiarization_active)
        self.assertTrue(session.player.grounded)

    def test_ufo_can_start_directly_and_hops_only_from_the_floor(self) -> None:
        session = GameSession()
        session.start_ufo_section()

        self.assertEqual(session.mode, GameMode.UFO)
        self.assertAlmostEqual(session.progress, session.config.ball_progress_end)
        self.assertTrue(session.ufo_familiarization_active)
        self.assertTrue(session.player.grounded)

        session.start_or_jump()
        self.assertLess(session.player.vertical.velocity_y_px_s, 0.0)
        self.assertFalse(session.player.grounded)
        velocity = session.player.vertical.velocity_y_px_s

        session.start_or_jump()
        self.assertEqual(session.player.vertical.velocity_y_px_s, velocity)

    def test_ufo_practice_lead_in_precedes_first_obstacle(self) -> None:
        session = GameSession()
        session.start_ufo_section()
        first_obstacle = session.course.ufo_obstacles[0]
        steps = round(
            session.config.ufo_familiarization_s
            / session.config.physics.fixed_timestep_s
        )

        for _ in range(steps):
            session.update(session.config.physics.fixed_timestep_s)
            self.assertEqual(session.status, SessionStatus.PLAYING)

        self.assertFalse(session.ufo_familiarization_active)
        time_to_obstacle_s = (
            first_obstacle.x_px
            - session.player.world_x_px
            - session.player.size_px
        ) / session.config.section_end_speeds_px_s[3]
        self.assertGreaterEqual(time_to_obstacle_s, 0.7)

    def test_ufo_obstacles_collide(self) -> None:
        session = GameSession()
        session.start_ufo_section()
        session._ufo_familiarization_remaining_s = 0.0
        obstacle = session.course.ufo_obstacles[0]
        session.player.world_x_px = obstacle.x_px + 10.0
        session.player.vertical = VerticalState(
            y_px=session.config.ground_y_px - session.player.size_px,
            velocity_y_px_s=0.0,
        )
        session.player.grounded = True

        session.update(session.config.physics.fixed_timestep_s)

        self.assertEqual(session.status, SessionStatus.DEAD)

    def test_ufo_route_can_be_cleared_with_a_deterministic_hop_schedule(self) -> None:
        session = GameSession()
        session.start_ufo_section()
        next_obstacle = 0
        launch_margin_px = 100.0

        for _ in range(1800):
            if session.status != SessionStatus.PLAYING:
                break
            if (
                next_obstacle < len(session.course.ufo_obstacles)
                and session.player.grounded
                and session.player.world_x_px
                >= session.course.ufo_obstacles[next_obstacle].x_px
                - launch_margin_px
            ):
                session.start_or_jump()
                next_obstacle += 1
            session.update(session.config.physics.fixed_timestep_s)
            if session.mode == GameMode.INVERTED:
                break

        self.assertEqual(next_obstacle, len(session.course.ufo_obstacles))
        self.assertEqual(session.mode, GameMode.INVERTED)
        self.assertEqual(session.status, SessionStatus.PLAYING)
        self.assertAlmostEqual(
            session.progress,
            session.config.ufo_progress_end,
            delta=0.001,
        )

    def test_portal_boundaries_map_to_reference_progress_points(self) -> None:
        session = GameSession()
        boundaries = (
            (session.course.inverted_start_x_px, GameMode.INVERTED, 0.46),
            (session.course.mirror_start_x_px, GameMode.MIRROR, 0.55),
            (session.course.x2_start_x_px, GameMode.X2, 0.64),
            (session.course.dual_start_x_px, GameMode.DUAL, 0.73),
            (session.course.final_start_x_px, GameMode.FINAL, 0.82),
        )

        for world_x, mode, progress in boundaries:
            with self.subTest(mode=mode):
                assert world_x is not None
                session.player.world_x_px = world_x
                self.assertEqual(session.mode, mode)
                self.assertAlmostEqual(session.progress, progress)

    def test_inverted_section_reverses_gravity_and_hops_from_ceiling(self) -> None:
        session = GameSession()
        session.start_transform_section(GameMode.INVERTED)

        self.assertEqual(session.mode, GameMode.INVERTED)
        self.assertTrue(session.player.grounded)
        self.assertEqual(
            session.player.vertical.y_px,
            session.config.playfield_top_y_px,
        )
        session.start_or_jump()
        self.assertGreater(session.player.vertical.velocity_y_px_s, 0.0)

        session.update(session.config.physics.fixed_timestep_s)

        self.assertGreater(
            session.player.vertical.y_px,
            session.config.playfield_top_y_px,
        )

    def test_inverted_portal_rotation_advances_with_fixed_physics_steps(self) -> None:
        session = GameSession()
        session.start_transform_section(GameMode.INVERTED)
        dt_s = session.config.physics.fixed_timestep_s
        duration_s = session.config.gravity_portal_rotation_duration_s

        self.assertAlmostEqual(session.gravity_portal_rotation_progress, 0.0)
        for _ in range(round(duration_s / (2.0 * dt_s))):
            session.update(dt_s)
        self.assertAlmostEqual(session.gravity_portal_rotation_progress, 0.5)

        for _ in range(round(duration_s / (2.0 * dt_s))):
            session.update(dt_s)
        self.assertAlmostEqual(session.gravity_portal_rotation_progress, 1.0)

    def test_inverted_hazard_collision_uses_the_ceiling_surface(self) -> None:
        session = GameSession()
        session.start_transform_section(GameMode.INVERTED)
        session._transform_familiarization_remaining_s = 0.0
        block = next(
            obstacle
            for obstacle in session.course.inverted_obstacles
            if obstacle.kind == ObstacleKind.BLOCK
        )
        session.player.world_x_px = block.x_px
        session.player.vertical = VerticalState(
            y_px=session.config.playfield_top_y_px + 4.0,
            velocity_y_px_s=0.0,
        )
        session.player.grounded = False

        session.update(session.config.physics.fixed_timestep_s)

        self.assertEqual(session.status, SessionStatus.DEAD)

    def test_mirror_section_reverses_obstacle_order_without_reversing_scroll(self) -> None:
        session = GameSession()
        session.start_transform_section(GameMode.MIRROR)
        start_x = session.player.world_x_px
        session.update(session.config.physics.fixed_timestep_s)

        self.assertEqual(session.mode, GameMode.MIRROR)
        self.assertGreater(session.player.world_x_px, start_x)
        self.assertEqual(
            [item.kind.value for item in session.course.mirror_obstacles],
            ["spike"] * (len(session.config.mirror_hazard_offsets_px) - 1)
            + ["block"],
        )

    def test_x2_section_collides_with_floor_and_ceiling_hazards(self) -> None:
        for side in ("floor", "ceiling"):
            with self.subTest(side=side):
                session = GameSession()
                session.start_transform_section(GameMode.X2)
                hazard = next(
                    item
                    for item in session.course.x2_hazards
                    if item.side.value == side
                )
                session._transform_familiarization_remaining_s = 0.0
                session.player.world_x_px = hazard.x_px
                y_px = (
                    session.config.ground_y_px - session.player.size_px
                    if side == "floor"
                    else session.config.playfield_top_y_px
                )
                session.player.vertical = VerticalState(
                    y_px=y_px,
                    velocity_y_px_s=0.0,
                )
                session.player.grounded = side == "floor"
                session.update(session.config.physics.fixed_timestep_s)

                self.assertEqual(session.status, SessionStatus.DEAD)

    def test_dual_section_switches_lane_and_only_active_lane_collides(self) -> None:
        session = GameSession()
        session.start_transform_section(GameMode.DUAL)
        first_hazard = session.course.dual_hazards[0]
        self.assertEqual(first_hazard.lane_index, 0)
        session.player.world_x_px += 100.0
        session._position_dual_player()
        first_lane_y = session.player.vertical.y_px

        session.start_or_jump()
        self.assertEqual(session.dual_lane, 1)
        self.assertNotEqual(session.player.vertical.y_px, first_lane_y)

        session._transform_familiarization_remaining_s = 0.0
        session.player.world_x_px = first_hazard.x_px
        session.update(session.config.physics.fixed_timestep_s)
        self.assertEqual(session.status, SessionStatus.PLAYING)

        session.start_or_jump()
        session.update(session.config.physics.fixed_timestep_s)
        self.assertEqual(session.status, SessionStatus.DEAD)

    def test_final_function_hurdles_are_jumpable_and_route_completes(self) -> None:
        session = GameSession()
        session.start_transform_section(GameMode.FINAL)
        final_start = session.course.final_start_x_px
        assert final_start is not None
        section_length = session.course.length_px - final_start

        self.assertEqual(session.mode, GameMode.FINAL)
        self.assertAlmostEqual(
            session.progress,
            session.config.dual_progress_end,
            delta=0.001,
        )
        for segment in session.config.final_function_pieces:
            session.player.world_x_px = (
                final_start + section_length * segment.start_fraction
            )
            session._position_final_player()
            self.assertAlmostEqual(
                session.player.vertical.y_px,
                session.config.final_function_center_y_px
                - session.player.size_px / 2.0,
            )

        session.player.world_x_px = final_start
        session._position_final_player()
        dt_s = session.config.physics.fixed_timestep_s
        for obstacle in session.course.final_obstacles:
            jump_at_x = obstacle.x_px - 120.0
            while (
                session.player.world_x_px < jump_at_x
                and session.status == SessionStatus.PLAYING
            ):
                session.update(dt_s)

            self.assertEqual(session.status, SessionStatus.PLAYING)
            self.assertTrue(session.player.grounded)
            session.start_or_jump()
            self.assertLess(session.player.vertical.velocity_y_px_s, 0.0)
            while (
                session.player.world_x_px
                < obstacle.x_px + obstacle.width_px + session.player.size_px
                and session.status == SessionStatus.PLAYING
            ):
                session.update(dt_s)
            self.assertEqual(session.status, SessionStatus.PLAYING)

        while (
            session.player.world_x_px < session.course.length_px
            and session.status == SessionStatus.PLAYING
        ):
            session.update(dt_s)

        self.assertEqual(session.status, SessionStatus.COMPLETE)
        self.assertAlmostEqual(session.progress, 1.0)

    def test_final_obstacle_collision_uses_the_piecewise_ground_height(self) -> None:
        session = GameSession()
        session.start_transform_section(GameMode.FINAL)
        session._transform_familiarization_remaining_s = 0.0
        obstacle = next(
            item
            for item in session.course.final_obstacles
            if item.kind == ObstacleKind.BLOCK
        )
        dt_s = session.config.physics.fixed_timestep_s
        session.player.world_x_px = (
            obstacle.x_px
            - session.player.size_px / 2.0
            - session.world_speed_px_s * dt_s
        )
        surface_y = session._final_path_center_y(session.player.world_x_px)
        session.player.vertical = VerticalState(
            y_px=surface_y - session.player.size_px / 2.0,
            velocity_y_px_s=0.0,
        )
        session.player.grounded = True

        session.update(dt_s)

        self.assertEqual(session.status, SessionStatus.DEAD)

    def test_dual_portal_transitions_into_final_function_at_82_percent(self) -> None:
        session = GameSession()
        session.start_transform_section(GameMode.DUAL)
        final_start = session.course.final_start_x_px
        assert final_start is not None
        dt_s = session.config.physics.fixed_timestep_s
        session.player.world_x_px = final_start - session.world_speed_px_s * dt_s / 2.0
        session._position_dual_player()
        session._transform_familiarization_remaining_s = 0.0

        session.update(dt_s)

        self.assertEqual(session.status, SessionStatus.PLAYING)
        self.assertEqual(session.mode, GameMode.FINAL)
        self.assertAlmostEqual(
            session.progress,
            session.config.dual_progress_end,
            delta=0.001,
        )
    def test_transform_practice_lead_ins_precede_first_hazards(self) -> None:
        sections = (
            (GameMode.INVERTED, "inverted_obstacles", 4),
            (GameMode.MIRROR, "mirror_obstacles", 5),
            (GameMode.X2, "x2_hazards", 6),
            (GameMode.DUAL, "dual_hazards", 7),
        )
        for mode, hazard_attribute, section_index in sections:
            with self.subTest(mode=mode):
                session = GameSession()
                session.start_transform_section(mode)
                hazards = getattr(session.course, hazard_attribute)
                steps = round(
                    session.config.transform_familiarization_s
                    / session.config.physics.fixed_timestep_s
                )
                for _ in range(steps):
                    session.update(session.config.physics.fixed_timestep_s)
                    self.assertEqual(session.status, SessionStatus.PLAYING)
                first_hazard = hazards[0]
                time_to_hazard_s = (
                    first_hazard.x_px
                    - session.player.world_x_px
                    - session.player.size_px
                ) / session.config.section_end_speeds_px_s[section_index]
                self.assertGreaterEqual(time_to_hazard_s, 0.5)

    def test_m6_transform_routes_are_clearable_with_deterministic_inputs(self) -> None:
        dt_s = GameSession().config.physics.fixed_timestep_s

        for mode, hazard_attribute, next_mode in (
            (GameMode.INVERTED, "inverted_obstacles", GameMode.MIRROR),
            (GameMode.MIRROR, "mirror_obstacles", GameMode.X2),
            (GameMode.X2, "x2_hazards", GameMode.DUAL),
        ):
            with self.subTest(mode=mode):
                session = GameSession()
                session.start_transform_section(mode)
                hazards = getattr(session.course, hazard_attribute)
                for hazard in hazards:
                    launch_at = hazard.x_px - 120.0
                    while (
                        session.player.world_x_px < launch_at
                        and session.status == SessionStatus.PLAYING
                    ):
                        session.update(dt_s)
                    if session.status != SessionStatus.PLAYING:
                        break
                    if session.player.grounded and (
                        mode != GameMode.X2
                        or hazard.side == BallHazardSide.FLOOR
                    ):
                        session.start_or_jump()
                    while (
                        session.player.world_x_px
                        < hazard.x_px + hazard.width_px + session.player.size_px
                        and session.status == SessionStatus.PLAYING
                    ):
                        session.update(dt_s)
                next_start = {
                    GameMode.INVERTED: session.course.mirror_start_x_px,
                    GameMode.MIRROR: session.course.x2_start_x_px,
                    GameMode.X2: session.course.dual_start_x_px,
                }[mode]
                while (
                    next_start is not None
                    and session.player.world_x_px < next_start
                    and session.status == SessionStatus.PLAYING
                ):
                    session.update(dt_s)
                self.assertEqual(session.status, SessionStatus.PLAYING)
                self.assertEqual(session.mode, next_mode)

        session = GameSession()
        session.start_transform_section(GameMode.DUAL)
        for hazard in session.course.dual_hazards:
            while (
                session.player.world_x_px < hazard.x_px - 120.0
                and session.status == SessionStatus.PLAYING
            ):
                session.update(dt_s)
            if session.status != SessionStatus.PLAYING:
                break
            if session.dual_lane == hazard.lane_index:
                session.start_or_jump()
            while (
                session.player.world_x_px
                < hazard.x_px + hazard.width_px + session.player.size_px
                and session.status == SessionStatus.PLAYING
            ):
                session.update(dt_s)
        final_start = session.course.final_start_x_px
        assert final_start is not None
        while (
            session.player.world_x_px < final_start
            and session.status == SessionStatus.PLAYING
        ):
            session.update(dt_s)
        self.assertEqual(session.status, SessionStatus.PLAYING)
        self.assertEqual(session.mode, GameMode.FINAL)
        self.assertAlmostEqual(
            session.progress,
            session.config.dual_progress_end,
            delta=0.001,
        )
