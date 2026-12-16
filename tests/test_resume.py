"""Every child gets their own game back, as they left it."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import pygame as pg
from test_attempts import ClassicCase, key
import main
from main import GameState
from systems.profiles import Profiles
from systems.save import SaveManager
from ui.profile_ui import ProfilePicker

V2 = {'version': 2, 'score': 800, 'biome': 'crumble_caves', 'player': {'x': 482, 'y': 482},
      'inventory': [{'value': v, 'tier': 3} for v in (5, 13, 11, 9, 6, 19, 8, 12)],
      'difficulty': {'current_tier': 3, 'confidence': {'3': {'total_correct': 2}}},
      'portal': {'charge': 22.0},
      'completed_blueprints': ['wooden_house', 'cave_bridge'],
      'unlocked_biomes': ['stacklands', 'crumble_caves'],
      'blueprint_progress': {'id': 'mining_cart', 'name': 'Mining Cart', 'slots': [
          {'label': 'Wheel', 'target': 6, 'filled': True},
          {'label': 'Bed', 'target': 7, 'filled': False}]}}


def snapshot(game):
    game._remember_field()
    return game.progress.serialize()


class Resume(ClassicCase):
    def test_quitting_from_any_state_comes_back_the_same(self):
        for state in (GameState.PLAYING, GameState.PAUSED, GameState.CRAFTING,
                      GameState.FEEDBACK):
            with self.subTest(state=state):
                game = self.enter(stones=(1, 2, 7))
                if state == GameState.FEEDBACK:
                    self.attempt(0, 1)
                game.state = state
                with mock.patch('pygame.event.get', return_value=[pg.event.Event(pg.QUIT)]):
                    game._handle_events()
                again = self.make()
                again.continue_game()
                self.assertEqual(again.state, GameState.PLAYING)
                self.assertEqual(snapshot(again), snapshot(game))

    def test_a_retry_keeps_its_help_after_a_reload(self):
        self.enter(stones=(1, 5))
        self.attempt(0, 1)
        self.game.save_game()
        again = self.make()
        again.continue_game()
        self.assertEqual(again.current_blueprint.misses, 1)
        self.assertEqual(again.current_blueprint.tried, ['1+5'])

    def test_leaving_a_world_keeps_its_project(self):
        game = self.enter(stones=(1, 2, 7))
        self.attempt(0, 1)
        before = snapshot(game)['worlds']['stacklands']
        game._travel('hub')
        self.assertEqual(game.player.inventory.count(), 0)
        game._travel('stacklands')
        self.assertEqual(snapshot(game)['worlds']['stacklands'], before)

    def test_version_2_save_is_understood(self):
        self.path.write_text(json.dumps(V2))
        game = self.game
        game.continue_game()
        self.assertEqual((game.current_biome, game.score), ('crumble_caves', 800))
        self.assertEqual([i.value for i in game.player.inventory.items],
                         [5, 13, 11, 9, 6, 19, 8, 12])
        self.assertEqual((game.player.grid_col, game.player.grid_row), (15, 15))
        self.assertEqual(game.current_blueprint.get_next_target(), 7)
        self.assertEqual(game.difficulty.current_tier, 3)
        self.assertEqual(game.portal_system.charge, 22)
        self.assertTrue(game._solution())
        self.assertEqual(game.progress.worlds['stacklands'].difficulty.current_tier, 1)

    def test_damaged_save_falls_back_without_losing_anything(self):
        game = self.enter()
        game.save_game()
        game.progress.score = 70
        game.save_game()
        self.path.write_text('{"version": 3, "sc')
        game.continue_game()
        self.assertEqual(game.score, 0)
        self.assertIn('damaged', game.save_manager.notice)
        self.assertTrue(Path(f'{self.path}.damaged').exists())

    def test_hopeless_save_stays_on_the_title_screen(self):
        for text in ('nope', '[]', '{"version": 9}', '{"version": 3, "worlds": {"stacklands": 4}}'):
            with self.subTest(text=text):
                self.path.write_text(text)
                game = self.make()
                game.continue_game()
                self.assertEqual(game.state, GameState.TITLE)
                self.assertTrue(game.save_manager.notice)
                game._draw()
                self.assertEqual(self.path.read_text(), text)

    def test_failed_write_keeps_the_old_save_and_says_so(self):
        game = self.enter()
        game.save_game()
        old = self.path.read_text()
        with mock.patch('systems.save.os.replace', side_effect=OSError('disk')):
            self.assertFalse(game.save_game())
        self.assertIn('could not be saved', game.save_manager.notice)
        self.assertEqual(self.path.read_text(), old)
        game._draw()

    def test_new_game_asks_first_and_keeps_the_old_file(self):
        game = self.enter()
        game.save_game()
        game.state = GameState.TITLE
        for asked in (True, False):
            game._draw()
            game._handle_title_event(pg.event.Event(
                pg.MOUSEBUTTONDOWN, button=1, pos=game.menu_ui.button_rects['new_game'].center))
            self.assertEqual(game.state == GameState.TITLE, asked)
        self.assertEqual(len(list(self.path.parent.glob('*.old'))), 1)


class ProfileTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.saves = Path(folder.name)
        self.profiles = Profiles(self.saves)
        pg.init()

    def test_two_children_never_share_a_save(self):
        a, b = (self.profiles.create(p) for p in ('moon', 'star'))
        for profile, score in ((a, 10), (b, 20)):
            game = main.Game(str(profile.classic))
            game.new_game()
            game.progress.score = score
            game.save_game()
        for profile, score in ((a, 10), (b, 20)):
            game = main.Game(str(profile.classic))
            game.continue_game()
            self.assertEqual(game.score, score)
        self.assertNotEqual(a.lantern, b.lantern)
        self.assertEqual(self.profiles.free_pictures(), ['heart', 'leaf', 'fish', 'sun'])

    def test_old_saves_are_copied_once_and_left_alone(self):
        (self.saves / 'save.json').write_text(json.dumps(V2))
        (self.saves / 'lantern.json').write_text('{"splits": [1]}')
        for _ in range(2):
            self.profiles.import_old_saves()
        profile, = self.profiles.list()
        self.assertEqual(SaveManager(str(profile.classic)).load(), V2)
        self.assertEqual(profile.lantern.read_text(), '{"splits": [1]}')
        self.assertEqual(json.loads((self.saves / 'save.json').read_text()), V2)
        profile.classic.write_text('{}')
        self.profiles.import_old_saves()
        self.assertEqual(profile.classic.read_text(), '{}')

    def test_damaged_card_still_shows_the_player(self):
        profile = self.profiles.create('leaf', 'Sam')
        (profile.folder / 'profile.json').write_text('oops')
        self.assertEqual([p.folder for p in self.profiles.list()], [profile.folder])

    def test_picker_by_keyboard_and_mouse(self):
        screen = pg.display.set_mode((800, 600))
        picker = ProfilePicker(self.profiles)
        for letter in 'Sam':
            picker.handle_event(pg.event.Event(pg.KEYDOWN, key=ord(letter.lower()), unicode=letter))
        picker.handle_event(key(pg.K_RIGHT))
        picker.handle_event(key(pg.K_RETURN))
        self.assertEqual((picker.chosen.picture, picker.chosen.name), ('moon', 'Sam'))
        picker = ProfilePicker(self.profiles)
        picker.draw(screen)
        picker.handle_event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1,
                                           pos=picker.rects()[0].center))
        self.assertEqual(picker.chosen.name, 'Sam')

    def test_start_gives_both_games_the_chosen_profile(self):
        profile = self.profiles.create('fish')
        events = iter([[key(pg.K_RETURN)]])
        with mock.patch('pygame.event.get', side_effect=lambda: next(events)), \
                mock.patch('lantern.play.run', return_value='classic') as crossing, \
                mock.patch('main.Game') as classic:
            main.start(self.saves)
        crossing.assert_called_once_with(profile.lantern)
        classic.assert_called_once_with(str(profile.classic))


if __name__ == '__main__':
    unittest.main()
