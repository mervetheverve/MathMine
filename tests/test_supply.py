"""There is always a reachable way to solve every open slot."""
import random
import unittest

from test_attempts import ClassicCase
from systems.difficulty import (AdaptiveDifficulty, TIER_DEFS_MULT)
from systems.crafting import compute
from systems.supply import find_pair, plan_restock, reachable
from player.inventory import InventoryItem
from systems.blueprint import Slot
from world.biomes import BIOME_ORDER


class Supply(ClassicCase):
    def assert_solvable(self, game, why):
        stones = [*game.player.inventory.items, *game.blocks_group]
        tiles = reachable(game.tilemap, (game.player.grid_col, game.player.grid_row))
        self.assertTrue(all(b.tile in tiles for b in game.blocks_group), why)
        self.assertEqual(len({b.tile for b in game.blocks_group}),
                         len(game.blocks_group), why)
        for slot in game.current_blueprint.slots:
            if not slot.filled:
                self.assertTrue(find_pair(stones, game.operation, slot.target), why)

    def test_pairs_always_make_their_target(self):
        for op in '+-*/':
            for tier in range(1, 6):
                d = AdaptiveDifficulty()
                d.current_tier = tier
                for seed in range(100):
                    random.seed(seed)
                    target = d.generate_target(op)
                    pair = d.generate_pair_for_target(target, op)
                    self.assertEqual(compute(*pair, op), target, (op, tier, seed))
                    if op == '*':
                        self.assertLessEqual(target, TIER_DEFS_MULT[tier]['target'][1])

    def test_only_missing_stones_are_added(self):
        d = AdaptiveDifficulty()
        field = [InventoryItem(v) for v in (3, 4, 5, 3, 4, 5)]
        remove, add = plan_restock([], field, [Slot('Post', 5)], '+', d)
        self.assertEqual(remove, [])
        self.assertTrue(find_pair(field + [InventoryItem(v) for v, _ in add], '+', 5))
        self.assertLessEqual(len(add), 2)
        # One 1 is not enough for 2. The same stone cannot be used twice.
        _, add = plan_restock([InventoryItem(1)], field, [Slot('Post', 2)], '+', d)
        self.assertEqual([v for v, _ in add], [1])

    def test_seeded_play_and_reload_stays_solvable(self):
        for biome in BIOME_ORDER:
            for tier in range(1, 6):
                for seed in range(100):
                    why = f'{biome} tier {tier} seed {seed}'
                    random.seed(seed)
                    game = self.game
                    game._start(type(game.progress)())
                    game.progress.worlds[biome].difficulty.current_tier = tier
                    game.load_biome(biome)
                    self.assert_solvable(game, why)
                    pair = game._solution()
                    for stone in pair:
                        if stone in game.blocks_group:
                            stone.kill()
                            game.player.inventory.add(stone.value, stone.tier, stone.uid)
                    items = [next(i for i in game.player.inventory.items if i.uid == s.uid)
                             for s in pair]
                    left = {b.uid for b in game.blocks_group}
                    game._build_part(items, 'test')
                    self.assertTrue(left <= {b.uid for b in game.blocks_group}, why)
                    self.assert_solvable(game, why)
                    game._start(type(game.progress).deserialize(game.progress.serialize()))
                    self.assertEqual(game.current_biome, biome)
                    self.assert_solvable(game, why + ' after reload')

    def test_full_bag_can_swap_and_drops_land_on_floor(self):
        game = self.game
        game.new_game()
        game.load_biome('stacklands')
        for _ in range(8):
            game.player.inventory.add(9)
        game.player.set_grid_pos(2, 2)  # a corner, walls on two sides
        game._restock()
        self.assert_solvable(game, 'full bag')
        before = {b.uid for b in game.blocks_group}
        for left in range(7, -1, -1):
            game._drop_block(0)
            self.assertEqual(game.player.inventory.count(), left)
        tiles = reachable(game.tilemap, (2, 2)) - {(2, 2)}
        self.assertTrue(all(b.tile in tiles for b in game.blocks_group))
        self.assertEqual(len(game.blocks_group), len(before) + 8)


if __name__ == '__main__':
    unittest.main()
