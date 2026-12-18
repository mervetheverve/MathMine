"""Finish both homes with real input. Never use a live save."""
from itertools import combinations
import json
import os
from pathlib import Path
import tempfile
import unittest

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                  PYGAME_HIDE_SUPPORT_PROMPT='1')
import pygame as pg

from lantern.boardwalk import DONE as WALK_DONE
from lantern.homes import (ACTIONS, FAMILY, HOME, PIP, ROOF, ROPE, STOCK, SUPPORTS, WAITING,
                           house_rect, shingle_rect, support_rect)
from lantern.art import font
from solve import answers, solve
from lantern.homes_art import alert
from lantern.site_art import ALERT
from lantern.mill import DONE as MILL_DONE
from lantern.play import Painter, Scene, activate, click, keydown, overlay
from lantern.site import ACTION, HINT_AFTER, RETURN

BEFORE = dict(bag=[], splits=[1, 1, 2], crossed=True, mill=dict(step=MILL_DONE),
              boardwalk=dict(step=WALK_DONE, rails=[[0, 2], [1, 3]]))


class HomesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        cls.screen = pg.display.set_mode((800, 600))
        cls.painter = Painter()

    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.path = Path(root.name)/'lantern.json'
        self.g = Scene(self.path)
        self.g.restore(dict(BEFORE, site='boardwalk'))
        keydown(self.g, pg.K_SPACE)
        self.tick(2000)
        self.assertEqual(self.g.mode, 'homes')

    @property
    def m(self):
        return self.g.homes

    def tick(self, ms):
        for _ in range(ms//20):
            self.g.update(20)

    def draw(self):
        self.painter.draw(self.screen, self.g)
        overlay(self.screen, self.g)

    def act(self):
        keydown(self.g, pg.K_SPACE)
        self.tick(9000)
        self.draw()

    def test_either_house_can_come_first(self):
        for first in (PIP, ROPE):
            with self.subTest(first=first):
                self.m.__init__()
                if first == ROPE:
                    keydown(self.g, pg.K_TAB)
                for h in (first, 1-first):
                    self.assertEqual(self.m.target, h)
                    keydown(self.g, (pg.K_3, pg.K_4)[h])
                    for stage in (ROOF, FAMILY, HOME):
                        solve(self.g)
                        self.act()
                        self.assertEqual(self.m.stages[h], stage)
                self.assertEqual((self.m.step, self.m.stock, self.m.tries), (6, STOCK-7, [0, 0]))
        self.act()
        self.assertEqual(self.g.mode, 'ferry')

    def test_by_mouse(self):
        for h, need in ((ROPE, 4), (PIP, 3)):
            click(self.g, house_rect(h).center)
            if self.m.carry == 0 and self.m.destination:  # already the chosen house
                self.tick(3000)
            self.assertEqual(self.m.target, h)
            for i in range(need):
                click(self.g, support_rect(i).center)
            self.assertEqual(self.m.carry, need)
            for _ in range(3):
                if self.m.job:
                    for i in answers(self.m.job)[0]:
                        click(self.g, self.m.rack_rect(i).center)
                click(self.g, ACTION.center)
                self.tick(9000)
            self.assertEqual(self.m.stages[h], HOME)

    def test_only_the_missing_number_fits_and_misses_are_free(self):
        for h, need in ((PIP, 3), (ROPE, 4)):
            for n in range(1, STOCK+1):
                with self.subTest(h=h, n=n):
                    self.m.__init__()
                    self.m.select(self.g, h)
                    self.m.take(self.g, n)
                    for _ in range(2):
                        self.m.work(self.g)
                        self.draw()
                        self.tick(2000)
                        if n == need:
                            break
                        self.assertEqual(self.m.stock, STOCK)
                        self.assertIn(f'{abs(n-need)} support', alert(self.m))
                        self.assertLess(font(23).size(alert(self.m))[0], ALERT[2]-30)
                    self.assertEqual(self.m.stages[h], ROOF if n == need else SUPPORTS)
                    self.assertEqual(self.m.tries[h], int(n != need))

    def test_taking_and_returning_supports(self):
        keydown(self.g, pg.K_5)
        click(self.g, support_rect(3).center)  # the one clicked and those after it go back
        self.assertEqual(self.m.carry, 3)
        click(self.g, support_rect(5).center)  # up to the one clicked
        self.assertEqual(self.m.carry, 6)
        keydown(self.g, pg.K_BACKSPACE)
        self.assertEqual(self.m.carry, 5)
        click(self.g, support_rect(2).center)
        self.assertEqual(self.m.carry, 2)
        keydown(self.g, pg.K_3)
        self.act()
        self.assertEqual((self.m.stages, self.m.stock), ([ROOF, SUPPORTS], STOCK-3))

    def test_family_follows_and_waits_if_left(self):
        self.m.stages, self.m.step, self.m.laid = [FAMILY, SUPPORTS], 2, [True, False]
        keydown(self.g, pg.K_SPACE)
        while not self.m.leading:
            self.g.update(20)
        self.tick(300)
        self.draw()
        self.assertGreater(self.m.families[PIP], WAITING[PIP])
        self.g.update(20, 0)
        left = self.m.families[PIP]
        self.tick(500)
        self.assertEqual(self.m.families[PIP], left)
        self.act()
        self.assertEqual(self.m.stages, [HOME, SUPPORTS])
        self.assertEqual(self.m.target, ROPE)

    def test_resume_at_every_stage(self):
        for h, key in ((PIP, pg.K_3), (ROPE, pg.K_4)):
            keydown(self.g, key)
            for stage in (ROOF, FAMILY, HOME):
                solve(self.g)
                keydown(self.g, pg.K_SPACE)
                while self.m.phase == 'roam':
                    self.g.update(20)
                g = Scene(self.path)
                self.assertEqual((g.mode, g.homes.stages), ('homes', self.m.stages))
                if sum(g.homes.stages) < 6:  # always points at unfinished work
                    self.assertLess(g.homes.stage, HOME)
                self.painter.draw(self.screen, g)
                overlay(self.screen, g)
                self.tick(3000)

    def test_bad_saves_are_kept_untouched(self):
        for homes in ([], dict(stages=[4, 0]), dict(stages=[0]), dict(target=2),
                      dict(stages=[True, 0]), dict(tries=[0, -1])):
            with self.subTest(homes=homes):
                text = json.dumps(dict(BEFORE, homes=homes))
                self.path.write_text(text, encoding='utf-8')
                g = Scene(self.path)
                g.save()
                self.assertTrue(g.save_error)
                self.assertEqual(self.path.read_text(encoding='utf-8'), text)

    def test_hint_reduced_motion_and_way_back(self):
        self.tick(HINT_AFTER+100)
        self.assertTrue(self.m.hinting)
        keydown(self.g, pg.K_ESCAPE)
        self.draw()
        activate(self.g, 2)
        activate(self.g, 0)
        self.assertTrue(self.g.reduced)
        keydown(self.g, pg.K_3)
        self.act()
        self.assertEqual((self.m.stages[PIP], self.m.phase), (ROOF, 'roam'))
        click(self.g, RETURN.center)
        self.assertEqual(self.g.mode, 'boardwalk')

    def test_labels_fit(self):
        for label in (*ACTIONS, 'To the ferry'):
            self.assertLess(font(24).size(label)[0], ACTION.w-14, label)

    def test_the_carried_number_can_be_clicked_away(self):
        from lantern.homes import CHIP
        keydown(self.g, pg.K_5)
        self.act()
        click(self.g, CHIP.center)
        self.assertEqual((self.m.carry, self.m.phase), (0, 'roam'))

    def test_roofs_and_ladders_need_the_right_number(self):
        for h in (PIP, ROPE):
            for stage in (ROOF, FAMILY):
                for size in range(1, 5):
                    for piles in combinations(range(4), size):
                        with self.subTest(h=h, stage=stage, piles=piles):
                            self.m.__init__()
                            self.m.stages[h], self.m.step, self.m.target = stage, stage, h
                            for i in piles:
                                self.m.toggle(self.g, i)
                            fits = piles in answers(self.m.job)
                            self.m.work(self.g)
                            done = self.m.laid[h] or self.m.stages[h] > stage
                            self.assertEqual((done, self.m.tries[h]), (fits, int(not fits)))
                            self.draw()
                            self.assertEqual(Scene(self.path).homes.laid, self.m.laid)

    def test_changing_house_puts_the_piles_back(self):
        self.m.stages, self.m.step = [ROOF, ROOF], 2
        keydown(self.g, pg.K_4)
        self.assertEqual(self.m.total, 4)
        keydown(self.g, pg.K_TAB)
        self.assertEqual((self.m.target, self.m.placed), (ROPE, []))
        click(self.g, self.m.rack_rect(0).center)
        click(self.g, shingle_rect(ROPE, 0, self.m.job.need).center)  # a laid shingle comes off again
        self.assertEqual(self.m.placed, [])


if __name__ == '__main__':
    unittest.main()
