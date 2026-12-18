"""Gabe: the cart push gave no equation to show what to add."""
import os
import unittest

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                  PYGAME_HIDE_SUPPORT_PROMPT='1')
import pygame as pg

from lantern import site_art
from lantern.art import font
from lantern.play import Painter, Scene, overlay
from lantern.piles import TOP_LEVEL

BASE = dict(bag=[], splits=[1, 1, 2], crossed=True, boardwalk=dict(step=3, rails=[[0, 2], [1, 3]]))
RAILS = dict(rails=[[0, 2], [1, 3]])
PLACES = [('mill', dict(step=s)) for s in range(7)] + [
    ('boardwalk', RAILS | dict(step=1)), ('boardwalk', RAILS | dict(step=1, laid=True)),
    ('boardwalk', RAILS | dict(step=2)),
    ('homes', dict(stages=[1, 1])), ('homes', dict(stages=[1, 1], target=1)),
    ('homes', dict(stages=[2, 2])), ('homes', dict(stages=[2, 2], target=1))] + [
    ('ferry', dict(step=s)) for s in range(4)]


class EverySumShows(unittest.TestCase):
    def test_every_problem_shows_its_sum_before_anything_is_picked(self):
        pg.init()
        screen = pg.display.set_mode((800, 600))
        painter = Painter()
        shown = []
        real = site_art.text

        def spy(s, string, *args, **kw):
            shown.append(str(string))
            return real(s, string, *args, **kw)

        for site, data in PLACES:
            for level in (0, TOP_LEVEL):
                with self.subTest(site=site, data=data, level=level):
                    g = Scene()
                    g.restore(BASE | dict(site=site, skill=dict(level=level), mill=dict(step=7),
                                          homes=dict(stages=[3, 3])) | {site: data})
                    m = g.sites[site]
                    self.assertTrue(m.job)
                    self.assertGreaterEqual(len(m.job.rack), 5)
                    self.assertGreaterEqual(m.unit, 8)
                    self.assertNotIn(m.job.need-m.job.start, m.job.rack)  # never a one-pile answer
                    shown.clear()
                    site_art.text = spy
                    try:
                        painter.draw(screen, g)
                        overlay(screen, g)
                    finally:
                        site_art.text = real
                    sums = [w for w in shown if w.endswith(f'=  {m.job.need}')]
                    self.assertTrue(sums, shown)
                    goal = shown[shown.index(sums[0])-1-int(bool(m.job.start))]
                    self.assertLess(font(15).size(goal)[0], 280, goal)


    def test_measuring_marks_stay_on_screen_and_readable(self):
        from lantern.mill import HOIST, WINCH, hoist_rect
        for level in range(TOP_LEVEL+1):
            for variant in range(3):
                g = Scene()
                g.restore(BASE | dict(site='mill', variant=variant, skill=dict(level=level),
                                      mill=dict(step=WINCH)))
                m = g.mill
                with self.subTest(level=level, variant=variant):
                    self.assertGreaterEqual(m.space_rect(m.job.start-1).x, 0)
                    self.assertLess(m.space_rect(m.job.need).right, 770)  # the first one too many
                    need = m.job_at(HOIST).need
                    self.assertGreaterEqual(hoist_rect(0, need).h, 8)
                    self.assertGreaterEqual(hoist_rect(need-1, need).y, 60)


    def test_no_problem_repeats_the_one_before(self):
        """Gabe got 2 + ? + ? = 16 three times running at the mill."""
        from importlib import import_module
        for site in ('mill', 'ferry'):
            grows = import_module(f'lantern.{site}').GROWS
            for level in range(TOP_LEVEL+1):
                for variant in range(3):
                    g = Scene()
                    g.restore(BASE | dict(site=site, variant=variant, skill=dict(level=level),
                                          mill=dict(step=7), homes=dict(stages=[3, 3])))
                    m = g.sites[site]
                    sums = [(m.job_at(k).start, m.job_at(k).need)
                            for k in sorted(grows, key=lambda k: grows[k][1])]
                    with self.subTest(site=site, level=level, variant=variant):
                        self.assertFalse([a for a, b in zip(sums, sums[1:]) if a == b], sums)


if __name__ == '__main__':
    unittest.main()
