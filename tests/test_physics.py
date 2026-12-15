import unittest

from game.config import PhysicsConfig
from game.physics import FixedStepAccumulator, VerticalState, step_vertical


class VerticalPhysicsTests(unittest.TestCase):
    def test_config_exposes_pixel_and_second_parameters(self) -> None:
        config = PhysicsConfig(
            gravity_px_s2=20.0,
            jump_velocity_px_s=-10.0,
        )
        self.assertEqual(config.gravity_px_s2, 20.0)
        self.assertEqual(config.jump_velocity_px_s, -10.0)
        self.assertAlmostEqual(config.fixed_timestep_s, 1.0 / 120.0)

    def test_config_rejects_physics_outside_screen_coordinate_convention(self) -> None:
        with self.assertRaises(ValueError):
            PhysicsConfig(gravity_px_s2=0.0, jump_velocity_px_s=-10.0)
        with self.assertRaises(ValueError):
            PhysicsConfig(gravity_px_s2=20.0, jump_velocity_px_s=10.0)

    def test_fixed_steps_reproduce_projectile_position_and_velocity(self) -> None:
        state = VerticalState(y_px=100.0, velocity_y_px_s=-10.0)
        clock = FixedStepAccumulator(0.125)
        total_steps = 0

        for _ in range(8):
            steps = clock.consume(0.125)
            total_steps += steps
            for _ in range(steps):
                state = step_vertical(state, acceleration_y_px_s2=20.0, dt_s=0.125)

        self.assertEqual(total_steps, 8)
        self.assertAlmostEqual(state.y_px, 100.0)
        self.assertAlmostEqual(state.velocity_y_px_s, 10.0)
        self.assertEqual(clock.remainder_s, 0.0)

    def test_render_frame_partitioning_produces_same_fixed_step_count(self) -> None:
        fixed_dt = 1.0 / 120.0
        first = FixedStepAccumulator(fixed_dt)
        second = FixedStepAccumulator(fixed_dt)

        steps_from_sixtieths = sum(first.consume(1.0 / 60.0) for _ in range(60))
        steps_from_thirtieths = sum(second.consume(1.0 / 30.0) for _ in range(30))

        self.assertEqual(steps_from_sixtieths, 120)
        self.assertEqual(steps_from_thirtieths, 120)
        self.assertAlmostEqual(first.remainder_s, second.remainder_s)

    def test_fixed_step_clock_rejects_invalid_time(self) -> None:
        with self.assertRaises(ValueError):
            FixedStepAccumulator(0.0)
        with self.assertRaises(ValueError):
            FixedStepAccumulator(0.01).consume(-0.1)


if __name__ == "__main__":
    unittest.main()
