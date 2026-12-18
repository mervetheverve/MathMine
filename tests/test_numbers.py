"""Every set of numbers must be playable from the mill to the caves."""
import os
from pathlib import Path
import tempfile
import unittest

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                  PYGAME_HIDE_SUPPORT_PROMPT='1')
import pygame as pg

from lantern.boardwalk import (BUNDLES, PUSHES, RAILS, STEPS, WALKWAY, bundle_rect,
                               pushes_for)
from lantern.ferry import JOBS as FERRY, MISS as FERRY_MISS
from lantern.homes import FULL, roof_rows, LADDERS, ROOFS, STANDING, STOCK, SUPPORTS
from lantern.mill import JOBS, MISS
from lantern.piles import TOP_LEVEL, Skill, harder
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
        jobs = [j for three in (*JOBS.values(), *FERRY.values(), STEPS, PUSHES, WALKWAY, *ROOFS, *LADDERS)
                for j in three]
        self.assertEqual(len(jobs), 18*VARIANTS)
        for job in jobs:
            with self.subTest(job=job):
                self.assertTrue(answers(job))
                self.assertGreater(len(answers(job)[0]), 1)  # always an addition
                self.assertLess(len(answers(job)[0]), 3)     # and never only three piles
        for row in BUNDLES:
            self.assertEqual((sum(row), len(set(row))), (20, 4))
            self.assertLess(bundle_rect(3, BUNDLES.index(row)).right, 430)
        for row in STANDING:
            self.assertEqual(sum(FULL)-sum(row)+2, STOCK)

    def play(self, variant, level=0):
        g = Scene()
        g.restore(dict(variant=variant, skill=dict(level=level), bag=[], splits=[1, 1, 2], crossed=True, site='mill'))
        problems, self.seen = 0, []
        for _ in range(60):
            m = g.sites[g.mode]
            if g.mode == 'ferry' and m.step == m.last:
                break
            if m.job:
                solve(g)
                problems += 1
                self.seen.append(m.job)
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
        for variant, level in ((v, n) for v in range(VARIANTS) for n in (0, TOP_LEVEL)):
            with self.subTest(variant=variant, level=level):
                g, problems = self.play(variant, level)
                self.assertEqual(g.skill.level, TOP_LEVEL)
                self.assertGreater(sum(j.need > 10 for j in self.seen), 6)
                self.assertEqual((g.homes.step, g.ferry.step), (g.homes.last, g.ferry.last))
                self.assertEqual(problems, 22)
                self.assertEqual((sum(g.mill.tries), g.boardwalk.tries, g.homes.tries,
                                  sum(g.ferry.tries)), (0, 0, [0, 0], 0))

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
            for site, steps in ((g.mill, MISS), (g.boardwalk, (1, 2)),
                                (g.ferry, FERRY_MISS)):
                for site.step in steps:
                    self.assertLess(site.rack_rect(3).right, 430)
            for g.homes.target in (0, 1):
                for stage in (1, 2):
                    g.homes.stages = [stage, stage]
                    self.assertLess(g.homes.rack_rect(3).right, 560)

    def test_harder_problems_are_fair(self):
        for level in range(1, TOP_LEVEL+1):
            for variant in range(VARIANTS):
                for order in range(15):
                    for job in (JOBS[0][0], STEPS[0]):
                        for most in (16, 12):
                            new = harder(job, level, order, variant, most)
                            with self.subTest(new=new, level=level):
                                # Always two piles to join, as at level 0 (the audit's P0).
                                self.assertEqual(len(answers(new)[0]), 2)
                                self.assertGreaterEqual(new.need-new.start, 9)
                                self.assertEqual((len(set(new.rack)), bool(new.start)),
                                                 (4, bool(job.start)))
                                self.assertTrue(all(1 <= n <= 9 for n in new.rack))
                                self.assertLessEqual(new.need, most)
                                if not job.start:
                                    self.assertEqual(new.need > 10, level > 1)
                                    self.assertGreaterEqual(new.need, job.need)  # never easier
        for need in range(9, 17):
            self.assertEqual(sum(roof_rows(need)), need)
            for variant in range(VARIANTS):
                self.assertEqual(len(answers(pushes_for(need, variant))[0]), 2)

    def test_misses_stay_with_their_problem(self):
        """Two misses on one house, then the other house right first time, keeps the level."""
        skill = Skill()
        skill.level = 2
        skill.slip('pip')
        skill.slip('pip')
        skill.solved('treehouse')
        self.assertEqual(skill.level, 2)
        skill.solved('pip')
        self.assertEqual(skill.level, 1)

    def test_sums_grow_when_right_and_shrink_when_stuck(self):
        skill = Skill()
        for level in (0, 1, 1, 2, 2, 3, 3, 3):
            skill.solved()
            self.assertEqual(skill.level, level)
        skill.slip()
        skill.solved()
        self.assertEqual(skill.level, 3)  # one slip is fine
        skill.slip()
        skill.slip()
        skill.solved()
        self.assertEqual((skill.level, skill.slips, skill.streak), (2, 0, 0))
        skill.ease()
        self.assertEqual(skill.level, 1)

    def test_a_problem_never_changes_while_it_is_open(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)/'lantern.json'
            g = Scene(path)
            g.restore(dict(bag=[], splits=[1, 1, 2], crossed=True, site='mill',
                           skill=dict(level=2), mill=dict(step=4)))
            job = g.mill.job
            self.assertGreater(job.need, 10)
            g.mill.toggle(g, 0)
            g.skill.level = 0
            self.assertEqual(g.mill.job, job)
            g.save()
            again = Scene(path)
            self.assertEqual((again.mill.job, again.mill.placed), (job, [0]))

    def test_bad_levels_are_refused(self):
        base = dict(bag=[], splits=[1, 1, 2], crossed=True)
        for bad in (dict(skill=dict(level=9)), dict(skill=[]), dict(variant=3),
                    dict(mill=dict(levels=dict(rope=7))), dict(homes=dict(levels=[]))):
            with self.assertRaises(ValueError):
                Scene().restore(base | bad)


if __name__ == '__main__':
    unittest.main()
