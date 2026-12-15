import unittest

import pygame

from game.input import GameAction, action_from_event


class InputTests(unittest.TestCase):
    def test_keyboard_jump_pause_and_restart_actions(self) -> None:
        jump = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)
        ship_practice = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_2)
        ball_practice = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_3)
        ufo_practice = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_4)
        inverted_practice = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_5)
        mirror_practice = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_6)
        x2_practice = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_7)
        dual_practice = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_8)
        final_practice = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_9)
        pause = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_p)
        restart = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r)

        self.assertEqual(action_from_event(jump), GameAction.START_OR_JUMP)
        self.assertEqual(action_from_event(ship_practice), GameAction.START_SHIP)
        self.assertEqual(action_from_event(ball_practice), GameAction.START_BALL)
        self.assertEqual(action_from_event(ufo_practice), GameAction.START_UFO)
        self.assertEqual(action_from_event(inverted_practice), GameAction.START_INVERTED)
        self.assertEqual(action_from_event(mirror_practice), GameAction.START_MIRROR)
        self.assertEqual(action_from_event(x2_practice), GameAction.START_X2)
        self.assertEqual(action_from_event(dual_practice), GameAction.START_DUAL)
        self.assertEqual(action_from_event(final_practice), GameAction.START_FINAL)
        self.assertEqual(action_from_event(pause), GameAction.PAUSE)
        self.assertEqual(action_from_event(restart), GameAction.RESTART)

    def test_pointer_and_quit_actions(self) -> None:
        click = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(10, 10))
        release_click = pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=(10, 10))
        touch = pygame.event.Event(pygame.FINGERDOWN, x=0.5, y=0.5, finger_id=1, touch_id=1)
        release_touch = pygame.event.Event(
            pygame.FINGERUP,
            x=0.5,
            y=0.5,
            finger_id=1,
            touch_id=1,
        )
        release_key = pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE)
        quit_event = pygame.event.Event(pygame.QUIT)

        self.assertEqual(action_from_event(click), GameAction.START_OR_JUMP)
        self.assertEqual(action_from_event(release_click), GameAction.THRUST_RELEASE)
        self.assertEqual(action_from_event(touch), GameAction.START_OR_JUMP)
        self.assertEqual(action_from_event(release_touch), GameAction.THRUST_RELEASE)
        self.assertEqual(action_from_event(release_key), GameAction.THRUST_RELEASE)
        self.assertEqual(action_from_event(quit_event), GameAction.QUIT)
