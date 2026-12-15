import math
import unittest

from game.math_engine import (
    absolute_sine,
    dual_sine_y,
    frequency_after_portal,
    maximum_jump_height,
    mirrored_coordinate,
    piecewise_wave_y,
    position_after_constant_acceleration,
    projectile_y,
    same_height_flight_time,
    sine_wave_y,
    square_wave,
    time_to_apex,
    transform_function,
    triangle_wave,
    velocity_after_constant_acceleration,
    WaveComponent,
    WaveSegment,
)


class ConstantAccelerationTests(unittest.TestCase):
    def test_constant_acceleration_equations(self) -> None:
        self.assertEqual(
            position_after_constant_acceleration(10.0, 3.0, 2.0, 4.0),
            38.0,
        )
        self.assertEqual(velocity_after_constant_acceleration(3.0, 2.0, 4.0), 11.0)

    def test_projectile_jump_uses_downward_positive_screen_coordinates(self) -> None:
        self.assertEqual(projectile_y(100.0, -10.0, 20.0, 0.5), 97.5)

    def test_jump_apex_height_and_same_height_flight_time(self) -> None:
        initial_velocity = -10.0
        gravity = 20.0
        apex_time = time_to_apex(initial_velocity, gravity)

        self.assertEqual(apex_time, 0.5)
        self.assertEqual(maximum_jump_height(initial_velocity, gravity), 2.5)
        self.assertEqual(same_height_flight_time(initial_velocity, gravity), 1.0)
        self.assertAlmostEqual(projectile_y(100.0, initial_velocity, gravity, apex_time), 97.5)
        self.assertAlmostEqual(projectile_y(100.0, initial_velocity, gravity, 1.0), 100.0)

    def test_jump_summary_rejects_non_jump_parameters(self) -> None:
        with self.assertRaises(ValueError):
            time_to_apex(10.0, 20.0)
        with self.assertRaises(ValueError):
            maximum_jump_height(-10.0, 0.0)
        with self.assertRaises(ValueError):
            same_height_flight_time(-10.0, -20.0)

    def test_constant_acceleration_rejects_non_finite_inputs(self) -> None:
        with self.assertRaises(ValueError):
            position_after_constant_acceleration(0.0, 0.0, 1.0, math.nan)


class ModeMathTests(unittest.TestCase):
    def test_sine_wave_uses_cycles_per_unit_and_phase(self) -> None:
        self.assertAlmostEqual(sine_wave_y(0.25, 10.0, 2.0, 1.0), 12.0)
        self.assertAlmostEqual(
            sine_wave_y(0.0, 10.0, 2.0, 1.0, phase_rad=math.pi / 2),
            12.0,
        )

    def test_square_wave_zero_crossing_convention_is_positive(self) -> None:
        self.assertEqual(square_wave(0.0), 1.0)
        self.assertEqual(square_wave(math.pi), 1.0)
        self.assertEqual(square_wave(3.0 * math.pi / 2.0), -1.0)

    def test_absolute_sine_and_triangle_wave(self) -> None:
        self.assertEqual(absolute_sine(0.0), 0.0)
        self.assertAlmostEqual(absolute_sine(math.pi / 2.0), 1.0)
        self.assertAlmostEqual(triangle_wave(0.0), 0.0)
        self.assertAlmostEqual(triangle_wave(math.pi / 2.0), 1.0)
        self.assertAlmostEqual(triangle_wave(3.0 * math.pi / 2.0), -1.0)

    def test_frequency_transform_and_horizontal_mirror(self) -> None:
        self.assertEqual(frequency_after_portal(0.25, 2.0), 0.5)
        self.assertEqual(mirrored_coordinate(4.0), -4.0)
        self.assertEqual(mirrored_coordinate(4.0, center_x=10.0), 16.0)
        self.assertAlmostEqual(
            transform_function(math.sin, math.pi / 4.0, input_scale=2.0),
            1.0,
        )
        self.assertAlmostEqual(
            transform_function(lambda x: x, 3.0, input_scale=-1.0),
            -3.0,
        )

    def test_dual_paths_are_opposites_about_the_center(self) -> None:
        upper, lower = dual_sine_y(0.25, 10.0, 2.0, 1.0)
        self.assertAlmostEqual(upper, 12.0)
        self.assertAlmostEqual(lower, 8.0)
        self.assertAlmostEqual((upper + lower) / 2.0, 10.0)

    def test_piecewise_wave_joins_components_at_the_center(self) -> None:
        pieces = (
            WaveSegment(0.0, 1.0 / 3.0, WaveComponent.SINE),
            WaveSegment(1.0 / 3.0, 2.0 / 3.0, WaveComponent.ABSOLUTE_SINE),
            WaveSegment(2.0 / 3.0, 1.0, WaveComponent.TRIANGLE),
        )
        evaluate = lambda x: piecewise_wave_y(x, 24.0, 10.0, 5.0, 1.0 / 8.0, pieces)

        self.assertAlmostEqual(evaluate(0.0), 10.0)
        self.assertAlmostEqual(evaluate(2.0), 15.0)
        self.assertAlmostEqual(evaluate(8.0), 10.0)
        self.assertAlmostEqual(evaluate(10.0), 15.0)
        self.assertAlmostEqual(evaluate(16.0), 10.0)
        self.assertAlmostEqual(evaluate(18.0), 15.0)
        self.assertAlmostEqual(evaluate(24.0), 10.0)

    def test_piecewise_wave_rejects_gaps_and_discontinuous_cycle_counts(self) -> None:
        with self.assertRaises(ValueError):
            piecewise_wave_y(
                1.0,
                2.0,
                0.0,
                1.0,
                1.0,
                (WaveSegment(0.0, 0.5, WaveComponent.SINE),),
            )
        with self.assertRaises(ValueError):
            piecewise_wave_y(
                1.0,
                3.0,
                0.0,
                1.0,
                0.5,
                (WaveSegment(0.0, 1.0, WaveComponent.SINE),),
            )

    def test_frequency_transform_rejects_invalid_values(self) -> None:
        with self.assertRaises(ValueError):
            frequency_after_portal(-1.0, 2.0)
        with self.assertRaises(ValueError):
            frequency_after_portal(1.0, 0.0)
        with self.assertRaises(ValueError):
            frequency_after_portal(math.nan, 2.0)


if __name__ == "__main__":
    unittest.main()
