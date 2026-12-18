"""The five World 1 bugs found by the engine review (docs/Worlds-2-4-Logic-Design.md)."""
import json
import os
from pathlib import Path
import tempfile
import unittest

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                  PYGAME_HIDE_SUPPORT_PROMPT='1')
import pygame as pg

from lantern.mill import CHANNEL, MISS
from lantern.mill_art import pointers
from lantern.play import PROMPT, Painter, Scene, click, keydown, overlay

CROSSED = dict(bag=[], splits=[1, 1, 2], crossed=True, flag=1)


class EngineReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        cls.screen = pg.display.set_mode((800, 600))
        cls.painter = Painter()

    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.path = Path(root.name)/'lantern.json'
        self.g = self.fresh(dict(CROSSED, skill=dict(level=2)))
        click(self.g, PROMPT.center)

    def fresh(self, data):
        g = Scene(self.path)
        g.restore(data)
        return g

    def reload(self):
        return self.fresh(json.loads(self.path.read_text()))

    def tick(self, g, ms):
        for _ in range(ms//20):
            g.update(20)

    def draw(self, g, frames=1):
        for _ in range(frames):
            self.painter.draw(self.screen, g)
            overlay(self.screen, g)

    def short(self, g):
        """Piles that fall short of the five-board channel."""
        rack = g.mill.job.rack
        return next([i, j] for i in range(len(rack)) for j in range(len(rack))
                    if i < j and rack[i]+rack[j] < g.mill.job.need)

    def test_loading_or_drawing_never_fixes_a_later_level(self):
        """Restarting at the mill locked the ferry's hull at level 0."""
        for site in self.g.sites.values():
            self.assertEqual(getattr(site, 'levels', {}), {}, site.name)
        before = json.dumps(self.g.mill.record(), sort_keys=True)
        self.draw(self.g, 5)
        self.assertEqual(json.dumps(self.g.mill.record(), sort_keys=True), before)
        older = self.fresh(dict(CROSSED, site='mill', ferry=dict(levels=dict(hull=0))))
        self.assertEqual(older.ferry.levels, {})  # an older save's early lock is dropped

    def test_a_reload_never_counts_the_same_miss_twice(self):
        m = self.g.mill
        for i in self.short(self.g):
            m.toggle(self.g, i)
        keydown(self.g, pg.K_SPACE)
        self.tick(self.g, 9000)
        g = self.reload()
        keydown(g, pg.K_SPACE)
        self.tick(g, 9000)
        self.assertEqual(g.mill.tries[list(MISS).index(CHANNEL)], 1)
        self.assertEqual(sum(g.skill.misses.values()), 1)

    def test_the_answer_is_fixed_once_the_button_is_pressed(self):
        m = self.g.mill
        wrong = self.short(self.g)
        for i in wrong:
            m.toggle(self.g, i)
        keydown(self.g, pg.K_SPACE)
        self.assertTrue(m.working)
        for k in range(pg.K_1, pg.K_9+1):  # changing the piles on the way does nothing
            keydown(self.g, k)
        click(self.g, m.rack_rect(len(m.job.rack)-1).center)
        self.assertEqual(m.placed, wrong)
        self.tick(self.g, 9000)
        self.assertEqual((m.step, m.tries[list(MISS).index(CHANNEL)]), (CHANNEL, 1))

    def test_hints_only_point_at_piles_that_can_work(self):
        m = self.g.mill
        rack, need = m.job.rack, m.job.need
        for i in self.short(self.g):
            m.toggle(self.g, i)
        keydown(self.g, pg.K_SPACE)
        self.tick(self.g, 9000)
        rects, words = pointers(m)
        short = need-m.total
        for i, r in enumerate(m.rack_rect(i) for i in range(len(rack))):
            if r in rects and words == 'Add one of these':
                self.assertIn(i, m.helpful())
                self.assertLessEqual(rack[i], short)
        if not m.helpful():
            self.assertEqual(words, 'Swap one of these')

    def test_a_save_cannot_skip_unfinished_places(self):
        with self.assertRaises(ValueError):
            Scene().restore(dict(CROSSED, site='ferry'))


if __name__ == '__main__':
    unittest.main()
