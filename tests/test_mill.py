"""Play the mill with real input. Never use a live save."""
from itertools import combinations
import json
import os
from pathlib import Path
import tempfile
import unittest

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                  PYGAME_HIDE_SUPPORT_PROMPT='1')
import pygame as pg

from lantern.mill import (ACTIONS, CHANNEL, CRANK, DONE, HOIST, MISS, PADDLES, SLUICE,
                          TOWLINE, WINCH, gauge_rect, hoist_rect, slot_point)
from lantern.piles import chip_rect
from solve import answers, solve
from lantern.mill_art import alert, pointers
from lantern.site_art import ALERT
from lantern.site import ACTION, HINT_AFTER, RETURN, SITE_PAUSE
from lantern.play import PROMPT, Painter, Scene, activate, click, keydown, overlay

CROSSED = dict(bag=[], splits=[1, 1, 2], crossed=True, flag=1)


class MillTests(unittest.TestCase):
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
        self.g.restore(dict(CROSSED))
        click(self.g, PROMPT.center)
        self.assertEqual(self.g.mode, 'mill')

    @property
    def m(self):
        return self.g.mill

    def tick(self, ms):
        for _ in range(ms//20):
            self.g.update(20)

    def draw(self):
        self.painter.draw(self.screen, self.g)
        overlay(self.screen, self.g)

    def act(self):
        """Press Space, walk there, and watch the result."""
        keydown(self.g, pg.K_SPACE)
        self.tick(9000)
        self.draw()

    def put(self, *numbers):
        for n in numbers:
            keydown(self.g, pg.K_0+n)

    def jump(self, step):
        self.g.reset()
        self.g.restore(dict(CROSSED, site='mill', mill=dict(step=step)))

    def test_whole_job_by_keyboard(self):
        self.put(3, 2)
        self.act()
        self.assertEqual(self.m.step, PADDLES)
        self.put(4, 4)
        self.act()
        for step in range(TOWLINE, DONE):
            self.assertEqual(self.m.step, step)
            solve(self.g)
            self.act()
        self.assertEqual((self.m.step, self.m.tries), (DONE, [0]*7))
        self.act()
        self.assertEqual(self.g.mode, 'boardwalk')

    def test_whole_job_by_mouse(self):
        while self.m.step < DONE:
            before = self.m.step
            if self.m.job:
                for i in answers(self.m.job)[0]:
                    click(self.g, self.m.rack_rect(i).center)
            click(self.g, ACTION.center)
            self.tick(9000)
            self.assertEqual(self.m.step, before+1)

    def test_every_set_that_fits_works(self):
        for step in MISS:
            for size in range(1, 5):
                for piles in combinations(range(4), size):
                    with self.subTest(step=step, piles=piles):
                        self.jump(step)
                        for i in piles:
                            self.m.toggle(self.g, i)
                        fits = piles in answers(self.m.job)
                        self.m.work(self.g)
                        self.assertEqual(self.m.step > step, fits)

    def test_a_miss_costs_nothing_and_counts_once(self):
        self.put(3, 1)
        for _ in range(2):
            self.act()
        self.assertEqual((self.m.step, self.m.groups, self.m.tries), (CHANNEL, [3, 1], [1, 0, 0, 0, 0, 0, 0]))
        self.assertTrue(self.m.tested)
        keydown(self.g, pg.K_BACKSPACE)
        self.assertEqual(self.m.groups, [3])
        self.assertFalse(self.m.tested)
        self.put(2)
        self.act()
        self.assertEqual((self.m.step, self.m.tries), (PADDLES, [1, 0, 0, 0, 0, 0, 0]))

    def test_a_wrong_try_says_so_in_big_letters(self):
        """Gabe opened the sluice on 4 + 3 and could not tell why nothing turned."""
        self.put(4, 3)
        self.assertEqual(alert(self.m), '')  # never before a test
        self.act()
        self.assertEqual(alert(self.m), '2 boards too long! Water misses the wheel.')
        self.put(4)
        self.assertEqual(alert(self.m), '')
        self.put(2)
        keydown(self.g, pg.K_SPACE)
        while self.m.phase != 'flow' or self.m.age < 1300:
            self.g.update(20)
        self.assertIn('no paddles', alert(self.m))
        self.draw()

    def test_every_alert_fits(self):
        from lantern.art import font
        for step in MISS:
            for size in range(1, 5):
                for piles in combinations(range(4), size):
                    self.jump(step)
                    if piles in answers(self.m.job):
                        continue
                    for i in piles:
                        self.m.toggle(self.g, i)
                    self.m.work(self.g)
                    self.draw()
                    self.assertTrue(alert(self.m))
                    self.assertLess(font(23).size(alert(self.m))[0], ALERT[2]-30)

    def test_something_always_shows_what_to_click(self):
        """Gabe reached the paddles and could not tell they were there to click."""
        for step in range(DONE+1):
            self.jump(step)
            self.draw()
            rects, words = pointers(self.m)
            self.assertEqual(bool(rects), step in MISS)
            for r in rects:  # every outlined pile really can be clicked
                placed = len(self.m.placed)
                click(self.g, r.center)
                self.assertEqual(len(self.m.placed), placed+1)
            self.draw()
        self.jump(CHANNEL)
        self.put(4, 3)
        self.assertEqual(pointers(self.m), ([], ''))  # the child decides when it is enough
        self.act()
        self.assertEqual(pointers(self.m)[0], [self.m.rack_rect(1), self.m.rack_rect(2)])

    def test_parts_can_be_taken_back(self):
        self.jump(PADDLES)
        self.put(4, 4)
        first = self.m.placed[:1]
        self.assertEqual([self.m.job.rack[i] for i in self.m.placed], [4, 4])
        self.put(4)
        self.assertEqual(self.m.placed, first)
        self.put(next(n for n in range(1, 10) if n not in self.m.job.rack))
        self.assertEqual(self.m.placed, first)
        self.jump(CHANNEL)
        self.put(2)
        click(self.g, (183, 142))
        self.assertEqual(self.m.placed, [])

    def test_numbers_and_placed_parts_can_be_clicked_away(self):
        """Gabe clicked the numbers in the bottom bar and nothing happened."""
        for step, size in [(step, 4) for step in MISS]:
            for gone in range(size):
                self.jump(step)
                for i in range(size):
                    self.m.toggle(self.g, i)
                self.act()
                click(self.g, chip_rect(gone, self.m.job.start, len(self.m.groups)).center)
                self.assertNotIn(gone, self.m.placed)
                self.assertEqual(len(self.m.placed), size-1)
                self.assertEqual(self.m.phase, 'roam')
                self.draw()
        self.jump(PADDLES)
        self.put(5, 3)
        click(self.g, slot_point(6))
        self.assertEqual(self.m.groups, [5])
        click(self.g, slot_point(6))  # an empty slot shows the paddles again
        self.assertEqual(self.m.groups, [5])
        self.assertEqual(len(pointers(self.m)[0]), len(self.m.job.rack)-1)
        self.tick(4000)
        self.assertEqual(self.m.tries, [0]*7)  # and is never a test

    def test_bottom_bar_never_runs_into_the_button(self):
        for n in range(1, 7):
            self.assertLess(chip_rect(n-1, 1, n).right+60, ACTION.x)

    def test_nothing_chosen_shows_the_gap_without_a_miss(self):
        self.act()
        self.assertEqual((self.m.step, self.m.tries, self.m.phase), (CHANNEL, [0]*7, 'roam'))
        self.assertTrue(self.m.hinting)

    def test_beetle_hints_after_waiting_and_stops_on_input(self):
        self.tick(HINT_AFTER-100)
        self.assertFalse(self.m.hinting)
        self.tick(400)
        self.assertTrue(self.m.hinting)
        self.draw()
        keydown(self.g, pg.K_1)
        self.assertFalse(self.m.hinting)

    def test_resume_at_every_step_and_mid_animation(self):
        self.put(3)
        resumed = Scene(self.path)
        self.assertEqual((resumed.mode, resumed.mill.groups), ('mill', [3]))
        self.put(2)
        for step in range(DONE):
            solve(self.g)
            keydown(self.g, pg.K_SPACE)
            while self.m.phase == 'roam':
                self.g.update(20)
            # Closing the game now keeps the finished step.
            resumed = Scene(self.path)
            self.assertEqual((resumed.mode, resumed.mill.step), ('mill', step+1))
            self.assertEqual(resumed.mill.raft[0], 600 if step+1 >= CRANK else 150)
            self.tick(5000)

    def test_bad_or_older_save(self):
        self.assertEqual(Scene().mill.step, CHANNEL)
        for mill in ([], dict(step=99), dict(step=True), dict(placed=[7]), dict(placed=[1, 1]),
                     dict(step=DONE, placed=[0]), dict(tries=[1])):
            with self.subTest(mill=mill):
                text = json.dumps(dict(CROSSED, mill=mill))
                self.path.write_text(text, encoding='utf-8')
                g = Scene(self.path)
                g.save()
                self.assertTrue(g.save_error)
                self.assertEqual(self.path.read_text(encoding='utf-8'), text)
        self.path.write_text(json.dumps(dict(CROSSED, at_castle=True)), encoding='utf-8')
        g = Scene(self.path)  # a save from the old courtyard
        self.assertEqual((g.mode, g.crossed, g.mill.step), ('field', True, CHANNEL))

    def test_raft_is_out_of_reach_until_it_docks(self):
        for _ in range(100):
            self.g.update(20, 1)
        self.assertLessEqual(self.m.pos[1], 428)
        self.jump(WINCH)
        self.put(5, 3)
        keydown(self.g, pg.K_SPACE)
        self.tick(3500)
        self.assertEqual(self.m.phase, 'tow')
        self.assertTrue(0 < self.m.tow < 1)
        drum = self.m.drum
        self.tick(5000)
        self.assertGreater(self.m.drum, drum)
        stopped, angle = self.m.drum, self.m.angle
        self.tick(500)
        self.assertEqual(self.m.drum, stopped)  # the winch lets go, the wheel turns on
        self.assertGreater(self.m.angle, angle)
        self.assertEqual(self.m.ground(600, 480), (600, 480))

    def test_pause_and_reduced_motion(self):
        self.jump(WINCH)
        self.tick(500)
        click(self.g, SITE_PAUSE.center)
        self.assertEqual(self.g.mode, 'pause')
        self.draw()
        now = self.m.now
        self.tick(500)
        self.assertEqual(self.m.now, now)
        self.g.save()
        self.assertEqual(Scene(self.path).mode, 'mill')
        activate(self.g, 2)
        activate(self.g, 0)
        self.assertEqual(self.g.mode, 'mill')
        self.assertTrue(self.g.reduced)
        self.put(5, 3)
        self.act()
        self.assertEqual((self.m.step, self.m.phase), (CRANK, 'roam'))
        click(self.g, RETURN.center)
        self.assertEqual(self.g.mode, 'field')

    def test_labels_fit(self):
        from lantern.art import font
        for label in ACTIONS:
            self.assertLess(font(24).size(label)[0], ACTION.w-16, label)


    def test_pulling_too_far_floats_past_and_back(self):
        self.jump(WINCH)
        self.put(5, 4)
        keydown(self.g, pg.K_SPACE)
        while self.m.phase != 'drift':
            self.g.update(20)
        self.tick(1500)
        self.assertGreater(self.m.raft[0], 600)
        self.draw()
        self.tick(2000)
        self.assertEqual((self.m.raft[0], self.m.step), (150, WINCH))

    def test_older_save_with_two_counts(self):
        self.g.restore(dict(CROSSED, site='mill', mill=dict(step=WINCH, placed=[], tries=[2, 4])))
        self.assertEqual(self.m.tries, [2, 4, 0, 0, 0, 0, 0])

    def test_the_crank_lifts_the_house_parts(self):
        """Gabe could see no reason to turn the crank."""
        self.jump(HOIST)
        for piles, top in (((5, 2), 7/8), ((5, 4), 1.07)):
            self.put(*piles)
            keydown(self.g, pg.K_SPACE)
            while self.m.phase != 'drop':
                self.g.update(20)
            self.tick(1300)
            self.assertAlmostEqual(self.m.load, top, delta=.02)
            self.draw()
            self.tick(2000)
            self.assertEqual((self.m.load, self.m.step), (0, HOIST))
            self.put(*piles)
        self.put(5, 3)
        keydown(self.g, pg.K_SPACE)
        while self.m.phase != 'load':
            self.g.update(20)
        heights = []
        while self.m.phase == 'load':
            self.g.update(20)
            self.draw()
            heights.append(self.m.load)
        self.assertGreater(max(heights), .97)
        self.assertAlmostEqual(heights[-1], self.m.load)  # it stays on the cart
        self.assertEqual(self.m.step, DONE)

    def test_every_mill_step_is_a_problem(self):
        """Gabe: none of these are tied to doing math."""
        for step in range(DONE):
            self.jump(step)
            self.assertTrue(self.m.job, step)

    def test_older_saves_land_on_a_step_that_makes_sense(self):
        for old in (dict(step=5), dict(step=6, cut=True, placed=[0], tries=[0]*6), dict(step=7)):
            self.g.restore(dict(CROSSED, site='mill', mill=old))
            self.assertEqual(self.m.step, old['step'])
            self.draw()

    def test_distances_can_be_clicked(self):
        for step in (SLUICE, WINCH, HOIST):
            self.jump(step)
            first = self.m.job.start
            click(self.g, self.m.rack_rect(0).center)
            rect = {SLUICE: gauge_rect, HOIST: hoist_rect}.get(
                step, lambda i, _: self.m.space_rect(i))
            at = rect(first, self.m.job.need).center
            click(self.g, at)
            self.assertEqual(self.m.placed, [])
            click(self.g, at)
            self.assertTrue(self.m.nudged)


if __name__ == '__main__':
    unittest.main()
