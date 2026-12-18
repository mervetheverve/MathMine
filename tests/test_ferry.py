"""Mend the ferry and reach the caves with real input. Never use a live save."""
import json
import os
from itertools import combinations
from pathlib import Path
import tempfile
import unittest

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                  PYGAME_HIDE_SUPPORT_PROMPT='1')
import pygame as pg

from lantern.art import font
from lantern.ferry import (ACTIONS, CAVES, CRADLE, DOCK, DONE, HAUL, HULL, LINE, MISS, RUDDER,
                           patch_rect, peg_point, pull_rect, ring_point)
from lantern.ferry_art import alert, pointers
from lantern.piles import TOP_LEVEL
from lantern.play import Painter, Scene, click, keydown, overlay
from lantern.site import ACTION, RETURN
from lantern.site_art import ALERT
from solve import answers, solve

HOME = dict(bag=[], splits=[1, 1, 2], crossed=True, mill=dict(step=7), site='ferry',
            boardwalk=dict(step=3, rails=[[0, 2], [1, 3]]),
            homes=dict(stages=[3, 3]))


class FerryTests(unittest.TestCase):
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
        self.g.restore(dict(HOME))

    @property
    def m(self):
        return self.g.ferry

    def tick(self, ms):
        for _ in range(ms//20):
            self.g.update(20)

    def draw(self):
        self.painter.draw(self.screen, self.g)
        overlay(self.screen, self.g)

    def act(self):
        keydown(self.g, pg.K_SPACE)
        self.tick(8000)
        self.draw()

    def jump(self, step, level=0):
        self.g.reset()
        self.g.restore(dict(HOME, skill=dict(level=level), ferry=dict(step=step)))

    def until(self, phase):
        for _ in range(500):
            self.g.update(20)
            if self.m.phase == phase:
                return
        self.fail(phase)

    def test_the_homes_lead_to_the_ferry_and_back(self):
        self.g.restore(dict(HOME, site='homes'))
        click(self.g, ACTION.center)
        self.tick(4000)
        self.assertEqual(self.g.mode, 'ferry')
        self.assertEqual(Scene(self.path).mode, 'ferry')
        click(self.g, RETURN.center)
        self.assertEqual(self.g.mode, 'homes')

    def test_whole_trip_by_keyboard(self):
        for step in range(DONE):
            self.assertEqual(self.m.step, step)
            self.assertTrue(self.m.job)  # every step is a problem
            solve(self.g)
            self.act()
        self.assertEqual((self.m.step, self.m.tries), (DONE, [0]*4))
        self.assertEqual(round(self.m.boat[0]), CAVES)
        self.act()
        self.assertEqual(self.g.mode, 'caverns')  # World 2 starts at the cave mouth

    def test_whole_trip_by_mouse(self):
        for step in range(DONE):
            for i in answers(self.m.job)[0]:
                click(self.g, self.m.rack_rect(i).center)
            click(self.g, ACTION.center)
            self.tick(8000)
            self.assertEqual(self.m.step, step+1)

    def test_the_boat_goes_as_far_as_it_is_pulled(self):
        self.jump(HAUL)
        for piles, far in (((7, 2), .9), ((7, 4), 1)):  # too many stops at the rocks
            for n in piles:
                keydown(self.g, pg.K_0+n)
            keydown(self.g, pg.K_SPACE)
            self.until('drift')
            self.tick(1500)
            self.assertAlmostEqual(self.m.trip, far, delta=.02)
            self.draw()
            self.tick(2000)
            self.assertEqual((self.m.boat[0], self.m.step, self.m.phase), (DOCK, HAUL, 'roam'))
            self.m.clear()
        self.assertEqual(self.m.tries, [0, 0, 0, 2])

    def test_the_hero_rides_along(self):
        self.jump(HAUL)
        self.assertEqual(self.m.pos, self.m.spot)
        for direction in range(4):
            self.g.update(400, direction)
            self.assertEqual(self.m.pos, self.m.spot)
        solve(self.g)
        keydown(self.g, pg.K_SPACE)
        self.until('haul')
        self.tick(2000)
        self.assertTrue(DOCK < self.m.boat[0] < CAVES)
        self.assertEqual(self.m.pos, self.m.spot)

    def test_resume_at_every_step_and_mid_animation(self):
        self.assertEqual(self.m.boat, CRADLE)
        for step in range(DONE):
            solve(self.g)
            self.assertEqual(Scene(self.path).ferry.placed, self.m.placed)
            keydown(self.g, pg.K_SPACE)
            while self.m.step == step:
                self.g.update(20)
            self.draw()
            again = Scene(self.path)
            self.assertEqual((again.mode, again.ferry.step), ('ferry', step+1))
            self.painter.draw(self.screen, again)
            overlay(self.screen, again)
            self.tick(6000)

    def test_every_wrong_try_is_explained_and_fits(self):
        for step in MISS:
            for level in (0, TOP_LEVEL):
                for size in range(1, 5):
                    for piles in combinations(range(4), size):
                        self.jump(step, level)
                        if piles in answers(self.m.job):
                            continue
                        for i in piles:
                            self.m.toggle(self.g, i)
                        self.m.work(self.g)
                        self.assertEqual((self.m.step, self.m.phase), (step, MISS[step]))
                        self.draw()
                        self.assertTrue(alert(self.m))
                        self.assertLess(font(23).size(alert(self.m))[0], ALERT[2]-30)

    def test_piles_and_places_can_be_clicked(self):
        for step, place in ((HULL, patch_rect), (RUDDER, peg_point), (LINE, ring_point),
                            (HAUL, pull_rect)):
            self.jump(step)
            rects, words = pointers(self.m)
            self.assertEqual(len(rects), len(self.m.job.rack))
            click(self.g, rects[0].center)
            self.assertEqual(self.m.placed, [0])
            at = place(self.m.job.start, self.m.job.need)
            at = at if isinstance(at, tuple) else at.center
            click(self.g, at)
            self.assertEqual(self.m.placed, [])
            click(self.g, at)
            self.assertTrue(self.m.nudged)
            self.assertIsNone(self.m.destination)

    def test_labels_fit(self):
        for label in ACTIONS:
            self.assertLess(font(24).size(label)[0], ACTION.w-14, label)

    def test_reduced_motion_draws_the_end(self):
        self.jump(DONE)
        self.g.reduced = True
        self.tick(400)
        self.draw()
        self.assertEqual(pointers(self.m), ([], ''))

    def test_bad_save_is_refused_and_older_saves_start_at_the_hull(self):
        for bad in ([], dict(step=9), dict(placed=[8]), dict(tries=[1]), dict(levels=dict(hull=9))):
            self.path.write_text(json.dumps(dict(HOME, ferry=bad)), encoding='utf-8')
            self.assertTrue(Scene(self.path).save_error)
        older = Scene()
        older.restore(dict(HOME, site='homes'))
        self.assertEqual(older.ferry.step, HULL)


if __name__ == '__main__':
    unittest.main()
