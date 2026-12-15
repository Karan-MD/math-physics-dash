"""Translate Pygame events into small, testable game actions."""

from enum import Enum

import pygame


class GameAction(str, Enum):
    QUIT = "quit"
    START_OR_JUMP = "start_or_jump"
    START_SHIP = "start_ship"
    START_BALL = "start_ball"
    START_UFO = "start_ufo"
    START_INVERTED = "start_inverted"
    START_MIRROR = "start_mirror"
    START_X2 = "start_x2"
    START_DUAL = "start_dual"
    START_FINAL = "start_final"
    THRUST_RELEASE = "thrust_release"
    PAUSE = "pause"
    RESTART = "restart"


def action_from_event(event: pygame.event.Event) -> GameAction | None:
    if event.type == pygame.QUIT:
        return GameAction.QUIT
    if event.type == pygame.KEYDOWN:
        if event.key in (pygame.K_2, pygame.K_KP2):
            return GameAction.START_SHIP
        if event.key in (pygame.K_3, pygame.K_KP3):
            return GameAction.START_BALL
        if event.key in (pygame.K_4, pygame.K_KP4):
            return GameAction.START_UFO
        if event.key in (pygame.K_5, pygame.K_KP5):
            return GameAction.START_INVERTED
        if event.key in (pygame.K_6, pygame.K_KP6):
            return GameAction.START_MIRROR
        if event.key in (pygame.K_7, pygame.K_KP7):
            return GameAction.START_X2
        if event.key in (pygame.K_8, pygame.K_KP8):
            return GameAction.START_DUAL
        if event.key in (pygame.K_9, pygame.K_KP9):
            return GameAction.START_FINAL
        if event.key in (pygame.K_ESCAPE, pygame.K_p):
            return GameAction.PAUSE
        if event.key == pygame.K_r:
            return GameAction.RESTART
        if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w, pygame.K_RETURN):
            return GameAction.START_OR_JUMP
    if event.type == pygame.KEYUP and event.key in (
        pygame.K_SPACE,
        pygame.K_UP,
        pygame.K_w,
        pygame.K_RETURN,
    ):
        return GameAction.THRUST_RELEASE
    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
        return GameAction.START_OR_JUMP
    if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
        return GameAction.THRUST_RELEASE
    if event.type == pygame.FINGERDOWN:
        return GameAction.START_OR_JUMP
    if event.type == pygame.FINGERUP:
        return GameAction.THRUST_RELEASE
    return None
