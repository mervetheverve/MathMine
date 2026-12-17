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

from lantern.mill import (ACTIONS, CHANNEL, DONE, NEED, PADDLES, RACKS, TOWLINE, TROUGH, UNLASH,
                          WINCH, rack_rect)
from lantern.mill_art import alert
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
            self.act()
        self.assertEqual((self.m.step, self.m.tries), (DONE, [0, 0]))
        self.act()
        self.assertEqual(self.g.mode, 'boardwalk')

    def test_whole_job_by_mouse(self):
        for step in (CHANNEL, PADDLES):
            pair = next(p for p in combinations(range(len(RACKS[step])), 2)
                        if sum(RACKS[step][i] for i in p) == NEED[step])
            for i in pair:
                click(self.g, rack_rect(step, i).center)
            click(self.g, ACTION.center)
            self.tick(9000)
        while self.m.step < DONE:
            before = self.m.step
            click(self.g, ACTION.center)
            self.tick(9000)
            self.assertEqual(self.m.step, before+1)

    def test_every_set_that_fits_works(self):
        for step in (CHANNEL, PADDLES):
            for size in range(1, 5):
                for piles in combinations(range(len(RACKS[step])), size):
                    with self.subTest(step=step, piles=piles):
                        self.jump(step)
                        for i in piles:
                            self.m.toggle(self.g, i)
                        self.m.work(self.g)
                        fits = sum(RACKS[step][i] for i in piles) == NEED[step]
                        self.assertEqual(self.m.step, step+int(fits))

    def test_a_miss_costs_nothing_and_counts_once(self):
        self.put(3, 1)
        for _ in range(2):
            self.act()
        self.assertEqual((self.m.step, self.m.groups, self.m.tries), (CHANNEL, [3, 1], [1, 0]))
        self.assertTrue(self.m.tested)
        keydown(self.g, pg.K_BACKSPACE)
        self.assertEqual(self.m.groups, [3])
        self.assertFalse(self.m.tested)
        self.put(2)
        self.act()
        self.assertEqual((self.m.step, self.m.tries), (PADDLES, [1, 0]))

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
        for step in (CHANNEL, PADDLES):
            for size in range(1, 5):
                for piles in combinations(range(len(RACKS[step])), size):
                    if sum(RACKS[step][i] for i in piles) == NEED[step]:
                        continue
                    self.jump(step)
                    for i in piles:
                        self.m.toggle(self.g, i)
                    self.m.work(self.g)
                    self.draw()
                    self.assertTrue(alert(self.m))
                    self.assertLess(font(23).size(alert(self.m))[0], ALERT[2]-30)

    def test_parts_can_be_taken_back(self):
        self.jump(PADDLES)
        self.put(4, 4)
        self.assertEqual(self.m.placed, [1, 3])
        self.put(4)
        self.assertEqual(self.m.placed, [1])
        self.put(9)
        self.assertEqual(self.m.placed, [1])
        self.jump(CHANNEL)
        self.put(2)
        click(self.g, TROUGH.center)
        self.assertEqual(self.m.placed, [])

    def test_nothing_chosen_shows_the_gap_without_a_miss(self):
        self.act()
        self.assertEqual((self.m.step, self.m.tries, self.m.phase), (CHANNEL, [0, 0], 'roam'))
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
            if step == PADDLES:
                self.put(5, 3)
            keydown(self.g, pg.K_SPACE)
            while self.m.phase == 'roam':
                self.g.update(20)
            # Closing the game now keeps the finished step.
            resumed = Scene(self.path)
            self.assertEqual((resumed.mode, resumed.mill.step), ('mill', step+1))
            self.assertEqual(resumed.mill.raft[0], 600 if step+1 >= UNLASH else 150)
            self.tick(4000)

    def test_bad_or_older_save(self):
        self.assertEqual(Scene().mill.step, CHANNEL)
        for mill in ([], dict(step=99), dict(step=True), dict(placed=[7]), dict(placed=[1, 1]),
                     dict(step=TOWLINE, placed=[0]), dict(tries=[1])):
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
        self.act()
        self.assertEqual((self.m.step, self.m.phase), (UNLASH, 'roam'))
        click(self.g, RETURN.center)
        self.assertEqual(self.g.mode, 'field')

    def test_labels_fit(self):
        from lantern.art import font
        for label in ACTIONS:
            self.assertLess(font(24).size(label)[0], ACTION.w-16, label)


if __name__ == '__main__':
    unittest.main()
