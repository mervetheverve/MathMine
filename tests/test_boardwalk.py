"""Build the high boardwalk with real input. Never use a live save."""
from itertools import combinations
import json
import os
from pathlib import Path
import tempfile
import unittest

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                  PYGAME_HIDE_SUPPORT_PROMPT='1')
import pygame as pg

from lantern.boardwalk import (ACTIONS, BUNDLES, CART_START, DONE, FOOT, OFFSETS, PIP, PLOTS,
                               RAILS, ROPE, TOP, bundle_rect, path)
from lantern.mill import DONE as MILL_DONE
from lantern.play import Painter, Scene, click, keydown, overlay
from solve import answers, solve
from lantern.site import ACTION, HINT_AFTER, RETURN

BEFORE = dict(bag=[], splits=[1, 1, 2], crossed=True, mill=dict(step=MILL_DONE))


class BoardwalkTests(unittest.TestCase):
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
        self.g.restore(dict(BEFORE, site='mill'))
        keydown(self.g, pg.K_SPACE)  # walk on from the finished mill
        self.tick(6000)
        self.assertEqual(self.g.mode, 'boardwalk')

    @property
    def m(self):
        return self.g.boardwalk

    def tick(self, ms):
        for _ in range(ms//20):
            self.g.update(20)

    def act(self):
        keydown(self.g, pg.K_SPACE)
        self.tick(9000)
        self.painter.draw(self.screen, self.g)
        overlay(self.screen, self.g)

    def finish_step(self):
        step = self.m.step
        while self.m.step == step:
            solve(self.g)
            self.act()

    def put(self, *numbers):
        for n in numbers:
            keydown(self.g, pg.K_0+n)

    def test_whole_job_by_keyboard(self):
        self.put(6, 4, 7, 3)
        self.assertEqual(self.m.rail_groups, [[6, 4], [7, 3]])
        for step in (RAILS, PIP, ROPE):
            self.assertEqual(self.m.step, step)
            self.finish_step()
        self.assertEqual((self.m.step, self.m.tries), (DONE, 0))
        self.assertEqual(self.m.cart, PLOTS[1]-14)
        self.act()
        self.assertEqual(self.g.mode, 'homes')

    def test_whole_job_by_mouse(self):
        for n in (7, 3, 4, 6):
            click(self.g, bundle_rect(BUNDLES[0].index(n)).center)
        for step in (PIP, ROPE, DONE):
            while self.m.step < step:
                if self.m.job:
                    for i in answers(self.m.job)[0]:
                        click(self.g, self.m.rack_rect(i).center)
                click(self.g, ACTION.center)
                self.tick(9000)
            self.assertEqual(self.m.step, step)

    def test_only_equal_rails_hold(self):
        for pair in combinations(range(4), 2):
            with self.subTest(pair=pair):
                self.m.__init__()
                self.m.rails = [list(pair), [i for i in range(4) if i not in pair]]
                self.m.work(self.g)
                fits = sum(BUNDLES[0][i] for i in pair) == 10
                self.assertEqual(self.m.step, int(fits))
                self.assertEqual(self.m.tries, int(not fits))

    def test_a_miss_costs_nothing_and_is_easy_to_mend(self):
        self.put(6, 3, 7, 4)
        for _ in range(2):
            self.act()
        self.assertEqual((self.m.totals, self.m.tries, self.m.rails_tested), ([9, 11], 1, True))
        self.put(3, 4, 4, 3)  # take both off, then swap them
        self.assertEqual(self.m.totals, [10, 10])
        self.act()
        self.assertEqual((self.m.step, self.m.tries), (PIP, 1))

    def test_choosing_a_rail(self):
        middle = (FOOT[0]+TOP[0])//2
        click(self.g, (middle, path(middle)+OFFSETS[1]))
        self.put(7)
        self.assertEqual(self.m.rail_groups, [[], [7]])
        keydown(self.g, pg.K_TAB)
        self.put(6)
        self.assertEqual(self.m.rail_groups, [[6], [7]])
        keydown(self.g, pg.K_BACKSPACE)
        self.assertEqual(self.m.rail_groups, [[], [7]])

    def test_the_bank_is_too_high_until_the_ramp_stands(self):
        for _ in range(200):
            self.g.update(20, 0)
        self.assertEqual(self.m.pos, (470, 424))
        self.put(6, 4, 7, 3)
        self.act()
        for _ in range(200):
            self.g.update(20, 0)
        self.assertEqual(self.m.pos, (470, 424))  # rails alone cannot be climbed
        solve(self.g)
        keydown(self.g, pg.K_SPACE)
        while not self.m.laid:
            self.g.update(20)
        for _ in range(200):
            self.g.update(20, 2)  # holding Up climbs the ramp
        self.m.ground(0, 0)
        for _ in range(200):
            self.g.update(20, 0)
        self.assertEqual(self.m.pos, (760, TOP[1]))
        self.assertEqual(self.m.cart, CART_START)  # the cart waits below
        solve(self.g)
        self.act()
        self.assertEqual(self.m.step, ROPE)

    def test_letting_go_of_the_cart_is_safe(self):
        self.put(6, 4, 7, 3)
        self.act()
        solve(self.g)
        self.act()
        solve(self.g)
        keydown(self.g, pg.K_SPACE)
        self.tick(1600)
        self.assertTrue(CART_START < self.m.cart < PLOTS[0]-14)
        for _ in range(20):
            self.g.update(20, 3)
        left = self.m.cart
        self.tick(500)
        self.assertEqual(self.m.cart, left)
        self.act()
        self.assertEqual((self.m.step, self.m.cart), (ROPE, PLOTS[0]-14))

    def test_resume_at_every_step(self):
        self.put(6, 4)
        g = Scene(self.path)
        self.assertEqual((g.mode, g.boardwalk.rail_groups, g.boardwalk.active),
                         ('boardwalk', [[6, 4], []], 1))
        self.put(7, 3)
        for step in (RAILS, PIP, ROPE):
            while self.m.step == step:
                solve(self.g)
                if self.m.job:  # the piles in place are kept too
                    self.assertEqual(Scene(self.path).boardwalk.placed, self.m.placed)
                keydown(self.g, pg.K_SPACE)
                for _ in range(400):
                    self.g.update(20)
                    if self.m.phase != 'roam' or self.m.step > step:
                        break
            g = Scene(self.path)
            self.assertEqual((g.mode, g.boardwalk.step), ('boardwalk', step+1))
            self.assertEqual(g.boardwalk.cart, self.m.cart)
            self.assertEqual(g.boardwalk.pos[1], path(g.boardwalk.pos[0]))
            self.tick(3000)

    def test_bad_saves_are_kept_untouched(self):
        for walk in (dict(step=9), dict(rails=[[0]]), dict(rails=[[0], [0]]), dict(step=PIP),
                     dict(rails=[[0, 1, 2], []]), dict(rails=[[4], []]), dict(tries=-1)):
            with self.subTest(walk=walk):
                text = json.dumps(dict(BEFORE, boardwalk=walk))
                self.path.write_text(text, encoding='utf-8')
                g = Scene(self.path)
                g.save()
                self.assertTrue(g.save_error)
                self.assertEqual(self.path.read_text(encoding='utf-8'), text)

    def test_hint_and_way_back(self):
        self.tick(HINT_AFTER+100)
        self.assertTrue(self.m.hinting)
        self.put(6)
        self.assertFalse(self.m.hinting)
        click(self.g, RETURN.center)
        self.assertEqual(self.g.mode, 'mill')
        self.assertEqual(Scene(self.path).mode, 'mill')

    def test_labels_fit(self):
        from lantern.art import font
        for label in ACTIONS:
            self.assertLess(font(24).size(label)[0], ACTION.w-14, label)

    def test_numbers_and_laid_planks_can_be_clicked_away(self):
        from lantern.boardwalk import FOOT, OFFSETS, rail_chip, path
        for rail in (0, 1):
            for i in (0, 1):
                for by_number in (True, False):
                    self.m.step, self.m.phase = 0, 'roam'
                    self.m.rails = [[0, 3], [1, 2]]  # 6 + 3 and 7 + 4
                    self.act()
                    bundle = self.m.rails[rail][i]
                    x = FOOT[0]+(17 if not i else 34*8+17)
                    at = rail_chip(rail, i).center if by_number else (x, path(x)+OFFSETS[rail])
                    click(self.g, at)
                    self.assertNotIn(bundle, self.m.rails[rail])
                    self.assertEqual(sum(map(len, self.m.rails)), 3)
                    self.assertEqual(self.m.active, rail)  # the next bundle goes here
                    self.painter.draw(self.screen, self.g)
                    overlay(self.screen, self.g)

    def test_steps_and_walkway_need_the_missing_number(self):
        rails = dict(rails=[[0, 2], [1, 3]])
        for step in (PIP, ROPE):
            for size in range(1, 5):
                for piles in combinations(range(4), size):
                    with self.subTest(step=step, piles=piles):
                        self.g.reset()
                        self.g.restore(dict(BEFORE, site='boardwalk',
                                            boardwalk=dict(rails, step=step)))
                        for i in piles:
                            self.m.toggle(self.g, i)
                        fits = piles in answers(self.m.job)
                        self.m.work(self.g)
                        self.assertEqual((self.m.laid, self.m.tries), (fits, int(not fits)))
                        self.painter.draw(self.screen, self.g)
                        overlay(self.screen, self.g)
                        if fits:  # closing the game now keeps the boards
                            self.g.save()
                            self.assertTrue(Scene(self.path).boardwalk.laid)

    def test_the_cart_goes_as_far_as_it_is_pushed(self):
        self.put(6, 4, 7, 3)
        self.act()
        solve(self.g)
        self.act()
        self.assertTrue(self.m.laid and not self.m.pushed)
        for piles, top in (((4, 3), 408), ((7, 5), 510)):  # too many stops at the top
            self.put(*piles)
            keydown(self.g, pg.K_SPACE)
            while self.m.phase != 'slide':
                self.g.update(20)
            self.tick(1300)
            self.assertAlmostEqual(self.m.cart, top, delta=3)
            self.painter.draw(self.screen, self.g)
            self.tick(2000)
            self.assertEqual((self.m.cart, self.m.phase), (CART_START, 'roam'))
            self.put(*piles)
        self.put(7, 3)
        self.act()
        self.assertEqual((self.m.step, self.m.pushed, self.m.tries), (ROPE, False, 2))


if __name__ == '__main__':
    unittest.main()
