"""World 2's first two problems: the overflow gate and the mooring."""
import json
import os
from pathlib import Path
import tempfile
import unittest

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                  PYGAME_HIDE_SUPPORT_PROMPT='1')
import pygame as pg

from lantern.art import font
from lantern.caverns import DONE, GATE, MOOR, PROBLEMS, SHELF
from lantern.caverns_art import alert, shutters
from lantern.piles import TOP_LEVEL
from lantern.play import Painter, Scene, click, keydown, overlay
from lantern.site_art import ALERT
from lantern.takeaway import FACTS, crosses_ten

WORLD1 = dict(bag=[], splits=[1, 1, 2], crossed=True, mill=dict(step=7),
              boardwalk=dict(step=3, rails=[[0, 2], [1, 3]]), homes=dict(stages=[3, 3]),
              ferry=dict(step=4))


class CavernsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        cls.screen = pg.display.set_mode((800, 600))
        cls.painter = Painter()

    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.path = Path(root.name)/'lantern.json'
        self.g = self.load(dict(WORLD1, site='caverns'))

    def load(self, data):
        g = Scene(self.path)
        g.restore(data)
        return g

    @property
    def m(self):
        return self.g.caverns

    def tick(self, ms, g=None):
        for _ in range(ms//20):
            (g or self.g).update(20)

    def draw(self, g=None):
        self.painter.draw(self.screen, g or self.g)
        overlay(self.screen, g or self.g)

    def answer(self, n, g=None):
        g = g or self.g
        for digit in str(n):
            keydown(g, pg.K_0+int(digit))
        keydown(g, pg.K_SPACE)
        self.tick(5000, g)
        self.draw(g)

    def test_the_ferry_leads_into_the_caves(self):
        g = self.load(dict(WORLD1, site='ferry'))
        keydown(g, pg.K_SPACE)
        self.tick(3000, g)
        self.assertEqual(g.mode, 'caverns')

    def test_subtraction_starts_easy_after_hard_addition(self):
        g = self.load(dict(WORLD1, site='caverns', skill=dict(level=TOP_LEVEL)))
        self.assertEqual(g.caverns.sub, PROBLEMS[GATE][2][0])
        self.assertIs(g.caverns.skill, g.skills['sub'])

    def test_whole_route_and_the_hero_steps_onto_the_shelf(self):
        for variant in range(3):
            for level in range(TOP_LEVEL+1):
                g = self.load(dict(WORLD1, site='caverns', variant=variant,
                                   skills=dict(sub=dict(level=level))))
                for step in (GATE, MOOR):
                    with self.subTest(variant=variant, level=level, step=step):
                        self.assertEqual(g.caverns.step, step)
                        self.answer(g.caverns.sub.answer, g)
                self.assertEqual(g.caverns.step, DONE)
                self.tick(4000, g)
                self.assertGreater(g.caverns.pos[0], SHELF)

    def test_nothing_moves_until_the_button(self):
        keydown(self.g, pg.K_3)
        self.assertEqual((self.m.choice, shutters(self.m)), (3, 0))
        self.draw()

    def test_wrong_tries_say_why_and_count_once(self):
        sub = self.m.sub
        for n, phase in ((sub.take-2, 'flood'), (sub.take+2, 'dry')):
            self.answer(n)
            self.tick(-1)
            self.assertEqual(self.m.last_try, n)
            text = alert(self.m)
            self.assertIn('too many' if phase == 'flood' else 'too few', text)
            self.assertLess(font(23).size(text)[0], ALERT[2]-30)
            keydown(self.g, pg.K_BACKSPACE)
        self.assertEqual(self.m.tries['gate'], 2)
        self.assertEqual(sum(self.g.skills['sub'].misses.values()), 2)

    def test_a_reload_keeps_the_wrong_try(self):
        self.answer(self.m.sub.take-1)
        g = self.load(json.loads(self.path.read_text()))
        keydown(g, pg.K_SPACE)
        self.tick(5000, g)
        self.assertEqual(g.caverns.tries['gate'], 1)

    def test_too_long_or_short_walkway(self):
        g = self.load(dict(WORLD1, site='caverns', caverns=dict(step=MOOR)))
        left = g.caverns.sub.left
        for n, words in ((left+1, 'too long'), (left-1, 'too short')):
            self.answer(n, g)
            self.assertIn(words, alert(g.caverns))
            keydown(g, pg.K_BACKSPACE)
        self.assertEqual(g.caverns.step, MOOR)

    def test_two_digits_can_be_typed_and_numbers_clicked(self):
        g = self.load(dict(WORLD1, site='caverns', skills=dict(sub=dict(level=3))))
        keydown(g, pg.K_1)
        keydown(g, pg.K_2)
        self.assertEqual(g.caverns.choice, 12)
        click(g, g.caverns.number_rect(0).center)
        self.assertEqual(g.caverns.choice, 0)
        click(g, g.caverns.number_rect(0).center)
        self.assertIsNone(g.caverns.choice)
        for n in range(g.caverns.most+1):
            r = g.caverns.number_rect(n)
            self.assertGreaterEqual(min(r.w, r.h), 14)
            self.assertTrue(0 <= r.left and r.right <= 800)

    def test_harder_levels_cross_ten_and_never_repeat(self):
        for level, facts in FACTS.items():
            for start, take in facts:
                self.assertLessEqual(start, 16)
                self.assertGreater(start, 10)
                self.assertEqual(crosses_ten(start, take), level >= 2)
        for variant in range(3):
            for level in range(TOP_LEVEL+1):
                g = self.load(dict(WORLD1, site='caverns', variant=variant,
                                   skills=dict(sub=dict(level=level))))
                gate, moor = g.caverns.pick(GATE), g.caverns.pick(MOOR)
                self.assertNotEqual((gate.start, gate.left), (moor.start, moor.left))

    def test_loading_and_drawing_fix_no_level(self):
        self.draw()
        self.assertEqual(self.m.levels, {})
        self.answer(self.m.sub.answer)
        self.assertIn('gate', self.m.levels)
        self.assertNotIn('moor', self.m.levels)

    def test_bad_saves_are_refused(self):
        for bad in (dict(step=9), dict(choice=99), dict(levels=dict(gate=7)),
                    dict(tries=[1])):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                Scene().restore(dict(WORLD1, site='caverns', caverns=bad))
        with self.assertRaises(ValueError):  # the caves need the ferry
            Scene().restore(dict(WORLD1, site='caverns', ferry=dict(step=3)))

    def test_every_state_draws_with_reduced_motion(self):
        for step in (GATE, MOOR, DONE):
            g = self.load(dict(WORLD1, site='caverns', reduced=True, caverns=dict(step=step)))
            self.draw(g)
            if step < DONE:
                self.answer(g.caverns.sub.answer+1, g)


if __name__ == '__main__':
    unittest.main()
