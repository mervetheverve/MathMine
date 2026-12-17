"""Every set of numbers must be playable from the mill to both homes."""
import os
from pathlib import Path
import tempfile
import unittest

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                  PYGAME_HIDE_SUPPORT_PROMPT='1')
import pygame as pg

from lantern.boardwalk import BUNDLES, RAILS, STEPS, WALKWAY, bundle_rect
from lantern.homes import FULL, LADDERS, ROOFS, STANDING, STOCK, SUPPORTS
from lantern.mill import NEED, RACKS
from lantern.piles import Job
from lantern.play import Painter, Scene, activate, keydown, overlay
from lantern.site import VARIANTS
from solve import answers, solve


class NumbersTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        cls.screen = pg.display.set_mode((800, 600))
        cls.painter = Painter()

    def test_every_problem_is_fair(self):
        jobs = [Job(NEED[s], rack, 'x') for s in NEED for rack in RACKS[s]]
        jobs += STEPS+WALKWAY
        jobs += [j for house in ROOFS+LADDERS for j in house]
        self.assertEqual(len(jobs), 10*VARIANTS)
        for job in jobs:
            with self.subTest(job=job):
                self.assertTrue(answers(job))
                self.assertGreater(len(answers(job)[0]), 1)  # always an addition
                self.assertLess(len(answers(job)[0]), 3)     # and never only three piles
        for row in BUNDLES:
            self.assertEqual((sum(row), len(set(row))), (20, 4))
            self.assertLess(bundle_rect(3, BUNDLES.index(row)).right, 430)
        for row in STANDING:
            self.assertEqual(sum(FULL)-sum(row), STOCK)

    def play(self, variant):
        g = Scene()
        g.restore(dict(variant=variant, bag=[], splits=[1, 1, 2], crossed=True, site='mill'))
        problems = 0
        for _ in range(60):
            m = g.sites[g.mode]
            if g.mode == 'homes' and m.step == m.last:
                break
            if m.job:
                solve(g)
                problems += 1
            elif g.mode == 'boardwalk' and m.step == RAILS:
                row = BUNDLES[variant]
                mate = row.index(10-row[0])
                for i in (0, mate, *(i for i in (1, 2, 3) if i != mate)):
                    keydown(g, pg.K_0+row[i])
                problems += 2
            elif g.mode == 'homes' and m.stage == SUPPORTS:
                keydown(g, pg.K_0+m.missing)
                problems += 1
            self.painter.draw(self.screen, g)
            overlay(self.screen, g)
            keydown(g, pg.K_SPACE)
            for _ in range(450):
                g.update(20)
        return g, problems

    def test_all_numbers_play_to_the_end(self):
        for variant in range(VARIANTS):
            with self.subTest(variant=variant):
                g, problems = self.play(variant)
                self.assertEqual(g.homes.step, g.homes.last)
                self.assertEqual(problems, 14)
                self.assertEqual((sum(g.mill.tries), g.boardwalk.tries, g.homes.tries),
                                 (0, 0, [0, 0]))

    def test_replay_changes_the_numbers_and_saves_them(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)/'lantern.json'
            g = Scene(path)
            for _ in range(10):
                before = g.variant
                g.enter('confirm')
                activate(g, 1)
                self.assertNotEqual(g.variant, before)
                self.assertEqual({s.variant for s in g.sites.values()}, {g.variant})
                self.assertEqual(Scene(path).variant, g.variant)

    def test_chosen_rack_stays_on_screen(self):
        for variant in range(VARIANTS):
            g = Scene()
            g.use_numbers(variant)
            for site, steps in ((g.mill, NEED), (g.boardwalk, (1, 2))):
                for site.step in steps:
                    self.assertLess(site.rack_rect(3).right, 430)
            for g.homes.target in (0, 1):
                for stage in (1, 2):
                    g.homes.stages = [stage, stage]
                    self.assertLess(g.homes.rack_rect(3).right, 560)


if __name__ == '__main__':
    unittest.main()
