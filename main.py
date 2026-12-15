"""Launch the playable portrait game."""

import asyncio

import pygame
from game.config import GameConfig
from game.input import GameAction, action_from_event
from game.physics import FixedStepAccumulator
from game.renderer import BACKGROUND, GameRenderer
from game.session import GameMode, GameSession


async def run() -> None:
    pygame.init()
    config = GameConfig()
    display = pygame.display.set_mode(
        (config.initial_window_width_px, config.initial_window_height_px),
        pygame.RESIZABLE,
    )
    pygame.display.set_caption("Geometry Dash: Math & Physics")

    canvas = pygame.Surface((config.logical_width_px, config.logical_height_px))
    clock = pygame.time.Clock()
    fixed_steps = FixedStepAccumulator(config.physics.fixed_timestep_s)
    session = GameSession(config)
    renderer = GameRenderer(config)

    try:
        running = True
        while running:
            frame_dt_s = clock.tick(config.frames_per_second) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.VIDEORESIZE:
                    display = pygame.display.set_mode(event.size, pygame.RESIZABLE)
                    continue
                action = action_from_event(event)
                if action == GameAction.QUIT:
                    running = False
                elif action == GameAction.START_SHIP:
                    session.start_ship_section()
                elif action == GameAction.START_BALL:
                    session.start_ball_section()
                elif action == GameAction.START_UFO:
                    session.start_ufo_section()
                elif action == GameAction.START_INVERTED:
                    session.start_transform_section(GameMode.INVERTED)
                elif action == GameAction.START_MIRROR:
                    session.start_transform_section(GameMode.MIRROR)
                elif action == GameAction.START_X2:
                    session.start_transform_section(GameMode.X2)
                elif action == GameAction.START_DUAL:
                    session.start_transform_section(GameMode.DUAL)
                elif action == GameAction.START_FINAL:
                    session.start_transform_section(GameMode.FINAL)
                elif action == GameAction.START_OR_JUMP:
                    session.start_or_jump()
                    if session.mode == GameMode.SHIP:
                        session.set_ship_thrust(True)
                elif action == GameAction.THRUST_RELEASE:
                    session.set_ship_thrust(False)
                elif action == GameAction.PAUSE:
                    session.toggle_pause()
                elif action == GameAction.RESTART:
                    session.restart()

            if not running:
                break

            for _ in range(fixed_steps.consume(frame_dt_s)):
                session.update(fixed_steps.fixed_dt_s)

            renderer.draw(canvas, session)
            _present_canvas(display, canvas)
            pygame.display.flip()
            await asyncio.sleep(0)
    finally:
        pygame.quit()


def _present_canvas(display: pygame.Surface, canvas: pygame.Surface) -> None:
    display.fill(BACKGROUND)
    scale = min(
        display.get_width() / canvas.get_width(),
        display.get_height() / canvas.get_height(),
    )
    scaled_size = (
        max(1, round(canvas.get_width() * scale)),
        max(1, round(canvas.get_height() * scale)),
    )
    scaled = pygame.transform.smoothscale(canvas, scaled_size)
    destination = (
        (display.get_width() - scaled_size[0]) // 2,
        (display.get_height() - scaled_size[1]) // 2,
    )
    display.blit(scaled, destination)


if __name__ == "__main__":
    asyncio.run(run())
