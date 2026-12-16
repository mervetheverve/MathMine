"""Worlds open one at a time, and only by finishing the one before."""
import unittest

import pygame as pg
from test_attempts import ClassicCase, key
from main import GameState
from systems.blueprint import BIOME_TEMPLATES
from systems.difficulty import AdaptiveDifficulty
from systems.progress import Progress
from world.biomes import BIOME_ORDER


class Progression(ClassicCase):
    def solve(self):
        game = self.game
        items = []
        for stone in game._solution():
            if stone in game.blocks_group:
                stone.kill()
                game.player.inventory.add(stone.value, stone.tier, stone.uid)
            items.append(next(i for i in game.player.inventory.items if i.uid == stone.uid))
        game._build_part(items, '+'.join(str(i.value) for i in items))

    def finish(self, biome):
        self.game.load_biome(biome)
        for n in range(1, 100):
            self.solve()
            if self.game.world.done:
                return n
        self.fail(f'{biome} never finished')

    def test_worlds_open_in_order_by_playing_them(self):
        game = self.game
        game.new_game()
        for i, biome in enumerate(BIOME_ORDER):
            self.assertEqual(game.progress.unlocked, BIOME_ORDER[:i + 1])
            self.finish(biome)
            for _ in range(20):  # replaying opens nothing more
                self.solve()
            self.assertEqual(game.progress.unlocked, BIOME_ORDER[:i + 2])
        self.assertEqual(game.state, GameState.FEEDBACK)
        game._draw()

    def test_replaying_addition_never_skips_subtraction(self):
        game = self.game
        game.new_game()
        self.finish('stacklands')
        for _ in range(3):
            game._travel('hub')
            game._travel('stacklands')
            for _ in range(20):
                self.solve()
        self.assertEqual(game.progress.unlocked, ['stacklands', 'crumble_caves'])
        self.assertGreater(game.difficulty.current_tier, 1)  # kept between visits

    def test_a_full_portal_still_needs_a_finished_build(self):
        progress = Progress()
        progress.worlds['stacklands'].portal.charge = 100
        self.assertFalse(progress.finish_world('stacklands'))
        progress.completed = [BIOME_TEMPLATES['crumble_caves'][0]['id']]
        self.assertFalse(progress.finish_world('stacklands'))
        progress.completed = [BIOME_TEMPLATES['stacklands'][0]['id']]
        self.assertTrue(progress.finish_world('stacklands'))
        self.assertFalse(progress.finish_world('stacklands'))

    def test_access_already_earned_is_kept(self):
        progress = Progress.deserialize({'version': 2, 'unlocked_biomes': BIOME_ORDER[:3]})
        self.assertEqual(progress.unlocked, BIOME_ORDER[:3])

    def test_portals_wait_for_space(self):
        game = self.game
        game.new_game()
        portal, locked = game.hub_portals[:2]
        for door, expected in ((locked, 'hub'), (portal, 'stacklands')):
            game.player.set_grid_pos(door.rect.centerx // 32, door.rect.centery // 32)
            game._update()
            game._draw()
            self.assertEqual(game.current_biome, 'hub')
            game._handle_playing_event(key(pg.K_SPACE))
            self.assertEqual(game.current_biome, expected)
        door = game.portal_entity
        game.player.set_grid_pos(door.rect.centerx // 32, door.rect.centery // 32)
        game._update()
        self.assertEqual(game.current_biome, 'stacklands')
        game._handle_playing_event(key(pg.K_SPACE))
        self.assertEqual(game.current_biome, 'hub')

    def test_a_part_keeps_the_tier_it_was_issued_at(self):
        game = self.game
        game.new_game()
        game.load_biome('stacklands')
        game.difficulty.current_tier = 5
        self.solve()
        self.assertEqual((game.score, game.portal_system.charge), (10, 2))

    def test_one_repeated_or_assisted_fact_does_not_raise_the_tier(self):
        for assisted, facts in ((False, ['1+2'] * 9), (True, ['1+2', '1+3', '2+2'] * 3)):
            d = AdaptiveDifficulty()
            for fact in facts:
                d.record_correct(fact, assisted)
            self.assertEqual(d.current_tier, 1)


if __name__ == '__main__':
    unittest.main()
