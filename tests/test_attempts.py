"""Wrong answers never crash, cost anything or leave a child without help."""
import os
from pathlib import Path
import tempfile
import unittest

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

import pygame as pg
from main import Game, GameState


def key(k):
    return pg.event.Event(pg.KEYDOWN, key=k, unicode='')


class ClassicCase(unittest.TestCase):
    """A Classic game in a temporary folder, never a family save."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'classic.json'
        self.game = self.make()

    def make(self):
        return Game(str(self.path))

    def enter(self, biome='stacklands', target=3, stones=()):
        game = self.game
        game.new_game()
        game.load_biome(biome)
        game.current_blueprint.slots[0].target = target
        for value in stones:
            game.player.inventory.add(value)
        self.open()
        return game

    def open(self):
        self.game.near_station = True
        self.game._handle_playing_event(key(pg.K_SPACE))

    def attempt(self, *ids, game=None):
        game = game or self.game
        game.crafting_ui.reset()
        game.crafting_ui.selected_op = game.operation
        game._draw()
        for i in ids:
            game._handle_crafting_event(pg.event.Event(
                pg.MOUSEBUTTONDOWN, button=1, pos=game.crafting_ui.slot_rects[i].center))
        game._handle_crafting_event(key(pg.K_RETURN))
        game._draw()

    def finish_feedback(self):
        for _ in range(200):
            self.game._update()


class Attempts(ClassicCase):
    def test_misses_never_cost_anything(self):
        for charge in (0, 2, 10, 50):
            for stones in ((1, 5), (1, 5, 4, 4, 9, 9, 7, 8)):
                with self.subTest(charge=charge, stones=stones):
                    game = self.enter(stones=stones)
                    game.portal_system.charge = charge
                    last = len(stones) - 1
                    for ids in ((0, 1), (0, 1), (1, 0), (0, last), (0, 1, last)[:len(stones)]) * 2:
                        self.attempt(*ids)
                        self.finish_feedback()
                    self.assertEqual(game.state, GameState.CRAFTING)
                    self.assertEqual(game.current_biome, 'stacklands')
                    self.assertEqual(game.portal_system.charge, charge)
                    self.assertEqual([i.value for i in game.player.inventory.items],
                                     list(stones))

    def test_help_grows_and_the_example_works(self):
        game = self.enter(stones=(1, 5, 4, 7, 2))
        bp = game.current_blueprint
        for slot in bp.slots[1:]:
            slot.target = 99
        self.attempt(0, 1)
        self.assertEqual(bp.advice, 'That makes 6. It is 3 too many.')
        self.attempt(1, 0)
        self.assertEqual(bp.misses, 1)  # the same equation the other way round
        self.attempt(0, 2)
        self.assertIn('swap the other', bp.advice)
        self.attempt(0, 3)
        self.assertIn('Try 1 + 2 to make 3.', bp.advice)
        self.assertEqual(game.difficulty.confidence[1]['total_incorrect'], 3)
        station, = game.stations_group
        self.assertEqual(game.hint_stone.rect.x // 32, station.rect.x // 32 + 1)
        self.assertEqual(game.hint_stone.rect.y // 32, station.rect.y // 32)
        game._handle_crafting_event(key(pg.K_ESCAPE))
        self.open()
        self.assertEqual(bp.misses, 3)
        self.assertIn('Try 1 + 2 to make 3.', bp.advice)
        self.attempt(0, 4)
        self.assertEqual([s.filled for s in bp.slots[:2]], [True, False])
        self.assertEqual((bp.misses, bp.tried, bp.advice), (0, [], ''))
        self.assertEqual([i.value for i in game.player.inventory.items], [5, 4, 7])
        self.assertTrue(game.progress.history[-1]['assisted'])
        self.assertEqual(game.difficulty.confidence[1]['correct_streak'], 0)

    def test_guided_example_names_the_stone_to_collect(self):
        game = self.enter(target=9, stones=(1, 1))
        for block in list(game.blocks_group):
            block.kill()
        game._restock()
        for _ in range(3):
            game.current_blueprint.miss(object())
        self.attempt(0, 1)
        self.assertIn('Collect ', game.current_blueprint.advice)

    def test_a_result_for_a_later_part_is_named(self):
        game = self.enter(stones=(1, 5))
        later = game.current_blueprint.slots[2]
        later.target = 6
        game.current_blueprint.slots[1].target = 99
        self.attempt(0, 1)
        self.assertIn(f'6 fits the {later.label} later', game.current_blueprint.advice)
        self.assertFalse(later.filled)

    def test_impossible_picks_are_explained_without_a_miss(self):
        cases = (('crumble_caves', (2, 5), (0, 1), "can't take 5 away from 2"),
                 ('dividing_desert', (7, 2), (0, 1), 'leaves 1 over'),
                 ('dividing_desert', (7, 0), (0, 1), '0 groups'),
                 ('stacklands', (1, 5), (0,), 'two stones'),
                 ('stacklands', (1, 5), (), 'two stones'))
        for biome, stones, ids, words in cases:
            with self.subTest(biome=biome, ids=ids, stones=stones):
                game = self.enter(biome, 3, stones)
                self.attempt(*ids)
                self.assertIn(words, game.current_blueprint.advice)
                self.assertEqual(game.current_blueprint.misses, 0)
                self.assertEqual(game.player.inventory.count(), 2)

    def test_equal_stones_use_only_the_chosen_two(self):
        game = self.enter(target=2, stones=(1, 1, 1))
        first = game.player.inventory.items[0]
        self.attempt(1, 2)
        self.assertEqual(game.player.inventory.items, [first])

    def test_support_clears_for_a_new_player(self):
        game = self.enter(stones=(1, 5))
        self.attempt(0, 1)
        game.new_game()
        game.load_biome('stacklands')
        self.assertEqual(game.current_blueprint.misses, 0)


if __name__ == '__main__':
    unittest.main()
