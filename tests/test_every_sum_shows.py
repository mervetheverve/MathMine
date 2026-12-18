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

BASE = dict(bag=[], splits=[1, 1, 2], crossed=True)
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
                    self.assertEqual(len(m.job.rack), 6)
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


if __name__ == '__main__':
    unittest.main()
