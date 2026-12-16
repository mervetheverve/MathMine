"""Exercise real input, saves and rendered frames without opening a family save."""
import os
from pathlib import Path
import tempfile
import unittest

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                  PYGAME_HIDE_SUPPORT_PROMPT='1')
import pygame as pg

from lantern.kingdom import (TREE, MILL, CASTLE, ACTION, RETURN, COURT_PAUSE,
                             answer_rect, label_rect)
from lantern.play import Scene, Painter, overlay, keydown, click, activate


class KingdomTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        cls.screen = pg.display.set_mode((800,600))
        cls.painter = Painter()

    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.path = Path(td.name)/'progress.json'
        self.game = Scene(self.path)
        self.game.restore(dict(bag=[],splits=[1,1,2],crossed=True,flag=1))
        self.game.court.enter(self.game)  # the campaign no longer leads here
        self.assertEqual(self.game.mode,'kingdom')

    def visit(self,site):
        click(self.game,label_rect(site).center)
        self.game.update(2300)
        self.assertEqual(self.game.court.site,site)
        self.assertEqual(self.game.court.phase,'puzzle')

    def solve(self):
        c = self.game.court
        q = c.task
        click(self.game,answer_rect(q.choices.index(q.answer)).center)
        self.assertEqual(c.phase,'reveal')
        self.game.update(2300)

    def test_castle_and_hatch_checkpoint(self):
        g = self.game
        keydown(g,pg.K_3)
        self.assertIsNone(g.court.destination)
        for site in (TREE,MILL,CASTLE):
            self.visit(site)
            self.solve()
            self.solve()
        self.assertEqual(g.court.phase,'egg')
        g = Scene(self.path)
        self.assertEqual(g.mode,'field')
        g.court.enter(g)
        self.assertTrue(g.court.complete)
        self.assertFalse(g.court.hatched)
        keydown(g,pg.K_SPACE)
        g.update(1000)
        self.assertEqual(g.court.phase,'egg')
        click(g,COURT_PAUSE.center)
        self.assertEqual(g.mode,'pause')
        keydown(g,pg.K_ESCAPE)
        click(g,(451,329))
        self.assertEqual(g.court.phase,'hatching')
        g.update(2750)
        self.assertEqual(g.court.phase,'festival')
        g.update(4900)
        click(g,RETURN.center)
        self.assertEqual(g.mode,'field')
        g = Scene(self.path)
        self.assertTrue(g.court.hatched)
        self.assertEqual(g.flag,1)
        g.court.enter(g)
        click(g,ACTION.center)
        g.update(1500)
        self.assertEqual(g.court.phase,'festival')

    def test_keyboard_mill_first_reduced_motion(self):
        g = self.game
        g.reduced = True
        for site in (MILL,TREE,CASTLE):
            keydown(g,pg.K_1+site)
            g.update(2000)
            for i in range(2):
                q = g.court.task
                keydown(g,pg.K_0+q.answer)
                g.update(200)
            self.assertEqual(g.court.levels[site],2)
        keydown(g,pg.K_RETURN)
        g.update(225)
        g.update(510)
        self.assertTrue(g.court.hatched)
        self.assertEqual(g.court.phase,'roam')

    def test_two_different_misses_undo_only_unfinished_stage(self):
        self.visit(MILL)
        self.solve()
        self.solve()
        self.visit(TREE)
        self.solve()
        c = self.game.court
        q = c.task
        first,second = [i for i,n in enumerate(q.choices) if n!=q.answer]
        for _ in range(2):
            click(self.game,answer_rect(first).center)
        self.assertEqual(c.levels,[1,2,0])
        self.assertEqual(c.misses[TREE],1)
        self.game = Scene(self.path)
        self.game.court.enter(self.game)
        self.visit(TREE)
        self.assertEqual(self.game.court.failed,first)  # the warning is back on show
        click(self.game,answer_rect(first).center)
        self.assertEqual(self.game.court.levels,[1,2,0])
        click(self.game,answer_rect(second).center)
        self.assertEqual(self.game.court.levels,[0,2,0])
        self.assertTrue(self.game.court.dropped)
        self.game.update(1200)
        self.solve()
        self.assertEqual(self.game.court.misses[TREE],0)
        self.assertEqual(self.game.court.levels,[1,2,0])

    def test_reopening_keeps_the_warning(self):
        self.visit(TREE)
        self.solve()
        c = self.game.court
        wrong = next(i for i,n in enumerate(c.task.choices) if n!=c.task.answer)
        c.answer(self.game,wrong)
        keydown(self.game,pg.K_ESCAPE)
        self.visit(TREE)
        self.assertEqual(c.failed,wrong)
        c.answer(self.game,wrong)
        self.assertEqual((c.levels[TREE],c.misses[TREE]),(1,1))

    def test_old_save_drops_a_miss_it_cannot_show(self):
        g = Scene()
        g.restore(dict(bag=[],splits=[1,1,2],crossed=True,
                       kingdom=dict(levels=[1,0,0],misses=[1,0,0])))
        self.assertEqual(g.court.misses,[0,0,0])

    def test_number_keys_pick_the_number_shown(self):
        self.visit(TREE)
        c = self.game.court
        self.assertEqual(c.task.choices,(3,4,5))
        keydown(self.game,pg.K_1)
        self.assertEqual((c.misses[TREE],c.phase),(0,'puzzle'))
        keydown(self.game,pg.K_4)
        self.assertEqual(c.levels[TREE],1)

    def test_keys_stop_on_release_and_locked_castle_says_so(self):
        g = self.game
        c = g.court
        x = c.pos[0]
        g.update(100,0)
        self.assertGreater(c.pos[0],x)
        self.assertTrue(c.walking)
        stopped = c.pos
        g.update(500)
        self.assertEqual(c.pos,stopped)
        self.assertFalse(c.walking)
        click(g,(400,200))
        self.assertIsNone(c.destination)
        self.assertGreater(c.locked_until,c.now)
        self.painter.draw(self.screen,g)
        overlay(self.screen,g)

    def test_demo_has_no_save_path(self):
        g = Scene.preview()
        self.assertIsNone(g.path)
        self.assertTrue(g.court.hatched)
        keydown(g,pg.K_ESCAPE)
        activate(g,3)
        self.assertEqual(g.court.levels,[0,0,0])
        keydown(g,pg.K_ESCAPE)
        activate(g,4)
        self.assertTrue(g.court.hatched)
        self.assertIsNone(g.path)

    def test_local_motion_and_pause(self):
        g = Scene.preview()
        def render():
            self.painter.draw(self.screen,g)
            overlay(self.screen,g)
            return self.screen.copy()
        g.update(1600)
        before = render()
        g.update(470)
        after = render()
        for rect in [(86,81,14,13),(152,124,12,11), (763,201,22,47),
                     (743,267,16,57),(720,351,15,41),
                     (269,88,30,20),(332,33,30,19),(463,33,30,19),(521,88,30,20)]:
            with self.subTest(rect=rect):
                self.assertNotEqual(pg.image.tobytes(before.subsurface(rect),'RGB'),
                                    pg.image.tobytes(after.subsurface(rect),'RGB'))
        click(g,COURT_PAUSE.center)
        paused = pg.image.tobytes(render(),'RGB')
        g.update(5000)
        self.assertEqual(paused,pg.image.tobytes(render(),'RGB'))
        activate(g,2)
        activate(g,0)
        g.update(3000)
        still = pg.image.tobytes(render(),'RGB')
        g.update(2000)
        self.assertEqual(still,pg.image.tobytes(render(),'RGB'))
