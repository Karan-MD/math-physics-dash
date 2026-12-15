import unittest

import pygame
from game.config import GameConfig
from game.renderer import (
    BALL_BACKGROUND,
    FINAL_BACKGROUND,
    PINK,
    SHIP_BACKGROUND,
    UFO_BACKGROUND,
    GameRenderer,
)
from game.session import GameMode, GameSession


class RendererTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.font.init()

    @classmethod
    def tearDownClass(cls) -> None:
        pygame.font.quit()

    def test_reference_hud_draws_to_portrait_surface(self) -> None:
        config = GameConfig()
        surface = pygame.Surface((config.logical_width_px, config.logical_height_px))

        GameRenderer(config).draw(surface, GameSession(config))

        self.assertEqual(surface.get_at((70, 40))[:3], PINK)

    def test_ship_section_renders_its_dark_purple_palette(self) -> None:
        config = GameConfig()
        session = GameSession(config)
        session.start_ship_section()
        surface = pygame.Surface((config.logical_width_px, config.logical_height_px))

        GameRenderer(config).draw(surface, session)

        self.assertEqual(surface.get_at((0, 0))[:3], SHIP_BACKGROUND)

    def test_ball_section_renders_its_teal_palette(self) -> None:
        config = GameConfig()
        session = GameSession(config)
        session.start_ball_section()
        surface = pygame.Surface((config.logical_width_px, config.logical_height_px))

        GameRenderer(config).draw(surface, session)

        self.assertEqual(session.mode, GameMode.BALL)
        self.assertEqual(surface.get_at((0, 0))[:3], BALL_BACKGROUND)

    def test_ufo_section_renders_its_warm_palette(self) -> None:
        config = GameConfig()
        session = GameSession(config)
        session.start_ufo_section()
        surface = pygame.Surface((config.logical_width_px, config.logical_height_px))

        GameRenderer(config).draw(surface, session)

        self.assertEqual(session.mode, GameMode.UFO)
        self.assertEqual(surface.get_at((0, 0))[:3], UFO_BACKGROUND)

    def test_transform_sections_render_on_their_reference_palettes(self) -> None:
        config = GameConfig()
        surface = pygame.Surface((config.logical_width_px, config.logical_height_px))
        palettes = (
            (GameMode.INVERTED, SHIP_BACKGROUND),
            (GameMode.MIRROR, UFO_BACKGROUND),
            (GameMode.X2, BALL_BACKGROUND),
            (GameMode.DUAL, SHIP_BACKGROUND),
        )

        for mode, expected_background in palettes:
            with self.subTest(mode=mode):
                session = GameSession(config)
                session.start_transform_section(mode)
                GameRenderer(config).draw(surface, session)
                self.assertEqual(session.mode, mode)
                self.assertEqual(surface.get_at((0, 0))[:3], expected_background)

    def test_inverted_portal_rotates_playfield_but_keeps_hud_upright(self) -> None:
        config = GameConfig()
        session = GameSession(config)
        session.start_transform_section(GameMode.INVERTED)
        surface = pygame.Surface((config.logical_width_px, config.logical_height_px))
        renderer = GameRenderer(config)

        renderer.draw(surface, session)
        beginning = pygame.image.tobytes(surface, "RGB")
        for _ in range(round(
            config.gravity_portal_rotation_duration_s
            / config.physics.fixed_timestep_s
        )):
            session.update(config.physics.fixed_timestep_s)
        renderer.draw(surface, session)

        self.assertNotEqual(pygame.image.tobytes(surface, "RGB"), beginning)
        self.assertEqual(surface.get_at((70, 40))[:3], PINK)

    def test_final_function_section_renders_its_green_palette(self) -> None:
        config = GameConfig()
        session = GameSession(config)
        session.start_transform_section(GameMode.FINAL)
        surface = pygame.Surface((config.logical_width_px, config.logical_height_px))

        GameRenderer(config).draw(surface, session)

        self.assertEqual(session.mode, GameMode.FINAL)
        self.assertEqual(surface.get_at((0, 0))[:3], FINAL_BACKGROUND)
