"""The shared invariant gate from docs/Worlds-2-4-Logic-Design.md section 5, for World 2 so far.

Every (variant, level) pair is checked before art is commissioned for a world.
"""
import os
import unittest

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                  PYGAME_HIDE_SUPPORT_PROMPT='1')
import pygame as pg

from lantern.art import font
from lantern.caverns import GATE, MOOR
from lantern.caverns_art import alert, goal
from lantern.piles import TOP_LEVEL
from lantern.play import Painter, Scene, keydown, overlay
from lantern.site import ACTION, RETURN, VARIANTS
from lantern.site_art import ALERT

WORLD1 = dict(bag=[], splits=[1, 1, 2], crossed=True, mill=dict(step=7),
              boardwalk=dict(step=3, rails=[[0, 2], [1, 3]]), homes=dict(stages=[3, 3]),
              ferry=dict(step=4))


def caves(variant, level, step, **more):
    g = Scene()
    g.restore(dict(WORLD1, site='caverns', variant=variant, skill=dict(level=TOP_LEVEL),
                   skills=dict(sub=dict(level=level)), caverns=dict(step=step, **more)))
    return g


def every():
    for variant in range(VARIANTS):
        for level in range(TOP_LEVEL+1):
            for step in (GATE, MOOR):
                yield variant, level, step


class WorldInvariants(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        cls.screen = pg.display.set_mode((800, 600))
        cls.painter = Painter()

    def test_no_problem_is_answered_by_its_own_numbers(self):
        """The answer is never a number already on screen, so it can't be copied."""
        for variant, level, step in every():
            sub = caves(variant, level, step).caverns.sub
            shown = (sub.start, sub.left) if sub.ask == 'take' else (sub.start, sub.take)
            self.assertNotIn(sub.answer, shown, (variant, level, step))
            self.assertGreater(sub.answer, 0)

    def test_difficulty_never_drops(self):
        for variant in range(VARIANTS):
            for step in (GATE, MOOR):
                starts = [caves(variant, level, step).caverns.sub.start
                          for level in range(TOP_LEVEL+1)]
                self.assertEqual(starts[0], min(starts))
                self.assertTrue(all(s > 10 for s in starts[1:]))

    def test_subtraction_skill_is_its_own(self):
        g = caves(0, 0, GATE)
        self.assertEqual(g.skills['add'].level, TOP_LEVEL)
        self.assertEqual(g.skills['sub'].level, 0)

    def test_countable_and_in_bounds_with_every_selection(self):
        for variant, level, step in every():
            g = caves(variant, level, step)
            m = g.caverns
            sub = m.sub
            for n in range(m.most+1):
                r = m.number_rect(n)
                self.assertGreaterEqual(min(r.w, r.h), 12)
                self.assertGreaterEqual(r.h, font(14).get_height()+2)
                self.assertFalse(r.colliderect(ACTION) or r.colliderect(RETURN))
            wrong = sub.answer+1 if sub.answer < m.most else sub.answer-1
            for pick in (None, 0, 1, sub.answer, m.most, wrong):
                with self.subTest(variant=variant, level=level, step=step, pick=pick):
                    g = caves(variant, level, step, choice=pick)
                    if pick == wrong:  # tested: the banner is up
                        keydown(g, pg.K_SPACE)
                        for _ in range(100):
                            g.update(20)
                        self.assertTrue(alert(g.caverns))
                        self.assertLess(font(23).size(alert(g.caverns))[0], ALERT[2]-24)
                    self.painter.draw(self.screen, g)
                    overlay(self.screen, g)
                    words = font(15).size(goal(g.caverns))[0]
                    goal_box = pg.Rect(196-words//2, 556, words, 20)
                    shown = '?' if g.caverns.choice is None else str(g.caverns.choice)
                    eq = font(22).size(f'{sub.start}  −  {sub.take}  =  {shown}')[0]
                    eq_box = pg.Rect(440-eq//2, 552, eq, 26)
                    self.assertGreaterEqual(goal_box.left, 20)
                    self.assertFalse(goal_box.colliderect(eq_box))
                    self.assertFalse(eq_box.colliderect(ACTION))

    def test_restart_before_and_after_test(self):
        for variant, level, step in every():
            g = caves(variant, level, step)
            keydown(g, pg.K_1)
            g.save()  # no path: nothing written, nothing raised
            again = caves(variant, level, step, **{k: v for k, v in g.caverns.record().items()
                                                   if k != 'step'})
            self.assertEqual(again.caverns.sub, g.caverns.sub)
            self.assertEqual(again.caverns.choice, 1)


if __name__ == '__main__':
    unittest.main()
