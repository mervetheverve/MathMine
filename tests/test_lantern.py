"""SDL dummy regression tests. Never use a live save."""
import json
import os
from pathlib import Path
import tempfile
import unittest

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                  PYGAME_HIDE_SUPPORT_PROMPT='1')
import pygame as pg
from lantern.play import Painter, activate, click, escape, keydown, overlay, viewport
from lantern.scene import Scene, ROOT, TIMES, walkable
from main import Game, GameState


class CrossingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        cls.canvas = pg.display.set_mode((800,600))
        cls.art = Painter()

    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.path = Path(root.name)/'test.json'
        self.g = Scene(self.path)

    def draw(self):
        self.art.draw(self.canvas,self.g)
        overlay(self.canvas,self.g)

    def start(self):
        click(self.g,(400,350))
        self.g.update(1500)
        self.assertEqual(self.g.mode,'tray')
        self.assertEqual(self.g.bag,[1,2])
        keydown(self.g,pg.K_RETURN)
        self.assertEqual(self.g.stage,1)

    def test_routes_and_recovery(self):
        for pair in ((1,4),(2,3),(3,2),(4,1)):
            with self.subTest(pair=pair):
                g = self.g
                g.reset()
                self.start()
                g.update(760)
                for dest in [(5,9),(5,12),(8,12),(8,9),(11,10)]:
                    g.go(dest)
                    g.update(2700)
                g.station()
                self.assertEqual(len(g.bag),4)
                g.select(g.bag.index(1))
                g.select(g.bag.index(3))
                for _ in range(4):
                    g.submit()
                self.draw()
                self.assertEqual(g.stage,1)
                self.assertTrue(g.wrong)
                escape(g)
                g.station()
                for n in pair:
                    g.select(g.bag.index(n))
                g.submit()
                self.assertEqual(g.splits,[1,pair[0]])
                self.assertEqual(Scene(self.path).stage,2)
                g.update(750)
                g.select(1)
                g.submit()
                g.submit()
                self.assertEqual(Scene(self.path).mode,'flag')
                g.update(750)
                activate(g,1)
                g.go((22,10))
                g.update(2500)
                self.assertTrue(g.crossed)
                resumed = Scene(self.path)
                self.assertTrue(resumed.crossed)
                self.assertEqual(resumed.flag,1)
                self.assertEqual(resumed.splits,[1,pair[0],2])

    def test_keyboard_and_order(self):
        g = self.g
        for _ in range(7):
            keydown(g,pg.K_RIGHT)
            g.update(160)
        self.assertEqual(g.bag,[1,2])
        keydown(g,pg.K_SPACE)
        keydown(g,pg.K_RETURN)
        self.assertEqual(g.splits,[1])
        g.update(800)
        self.assertEqual(len(g.ground),4)

    def test_number_keys_pick_the_number_on_the_stone(self):
        g = self.g
        g.restore(dict(splits=[1],bag=[2,1,4,3]))
        g.cell = g.origin = (11,10)
        g.station()
        keydown(g,pg.K_1)
        keydown(g,pg.K_4)
        self.assertEqual(g.selected,[1,4])
        keydown(g,pg.K_RETURN)
        self.assertEqual(g.splits,[1,1])
        g.reset()
        g.restore(dict(splits=[1],bag=[3,4]))
        g.cell = g.origin = (11,10)
        g.station()
        keydown(g,pg.K_1)  # that stone is not in the bag
        self.assertEqual(g.selected,[])

    def test_leaving_a_repair_still_says_repair(self):
        from unittest.mock import patch
        g = self.g
        g.restore(dict(splits=[1],bag=[1,2,3,4],misses=2,pending_split=2))
        self.assertTrue(g.repairing)
        escape(g)
        g.update(5000)
        with patch('lantern.play.text') as text:
            self.draw()
        said = [str(c.args[1]) for c in text.call_args_list]
        self.assertIn('Space   •   Repair the deck',said)
        self.assertFalse([s for s in said if 'Build the rope' in s])

    def test_selected_button_outline_is_whole(self):
        from lantern.play import IVORY, button
        self.canvas.fill('black')
        r = pg.Rect(300,200,78,74)
        button(self.canvas,r,'4',True,True)
        ring = r.union(r.move(0,3)).inflate(4,4)
        for point in (ring.midtop,ring.midleft,(ring.centerx,ring.bottom-1),
                      (ring.right-1,ring.centery),(ring.x+3,ring.bottom-4),
                      (ring.right-4,ring.bottom-4)):
            self.assertEqual(self.canvas.get_at(point),pg.Color(IVORY),point)

    def test_save_during_motion_and_pause(self):
        self.start()
        g = self.g
        g.update(350)
        escape(g)
        self.draw()
        before = g.now
        g.update(500)
        self.assertEqual(g.now,before)
        g.save()
        self.assertEqual(Scene(self.path).splits,[1])
        escape(g)
        g.update(400)
        self.assertEqual(g.mode,'field')
        escape(g)
        self.assertEqual(activate(g,4),'classic')
        activate(g,3)
        self.draw()
        activate(g,0)
        self.assertEqual(g.stage,1)
        activate(g,3)
        activate(g,1)
        self.assertEqual(Scene(self.path).stage,0)

    def test_unreadable_checkpoint_is_preserved(self):
        self.path.write_text('not valid')
        g = Scene(self.path)
        g.save()
        self.assertTrue(g.save_error)
        self.assertEqual(self.path.read_text(),'not valid')

    def test_no_shortcut(self):
        for y in range(19):
            self.assertFalse(walkable((15,y),False))
            self.assertEqual(walkable((15,y),True),y in (10,11))
        self.g.go((22,10))
        self.g.update(3400)
        self.assertLess(self.g.cell[0],14)

    def test_clock_and_reduced_motion(self):
        for hz in (30,60,120):
            self.g.reset()
            self.start()
            steps = 0
            while self.g.mode == 'build':
                self.g.update(1000/hz)
                self.draw()
                steps += 1
                self.assertLess(steps,hz)
            self.assertLessEqual(steps*1000/hz,750+1000/hz+.01)
        self.g.reset()
        self.g.reduced = True
        self.start()
        self.g.update(100)
        self.assertEqual(self.g.mode,'field')

    def test_assets_and_geometry(self):
        self.assertEqual(len(self.art.hero),16)
        self.assertEqual(len(self.art.friend),8)
        for a,b in self.art.hero + self.art.friend:
            self.assertEqual(a.get_size(),b.get_size())
            self.assertGreater(a.get_width(),35)
            self.assertLessEqual(a.get_height(),96)
        spec = json.loads((ROOT/'docs/art-direction/crossing-spec.json').read_text(encoding='utf-8'))
        self.assertEqual([list(t) for t in TIMES],[p['place_ms'] for p in spec['parts']])
        for w,h in ((800,600),(1280,720),(1600,1200),(1920,1080),(640,480)):
            r = viewport((w,h))
            self.assertEqual(r.center,(w//2,h//2))
            self.assertEqual(3*r.w,4*r.h)
            self.assertLessEqual(r.w,w)
            self.assertLessEqual(r.h,h)

    def test_damage_repair_and_resume(self):
        for stage in (1,2):
            for reduced in (True,False):
                g = self.g
                g.reset()
                g.restore(dict(splits=[1,3][:stage],bag=[1,2,3,4],reduced=reduced))
                g.cell = g.origin = (11,10)
                g.station()
                if stage == 1:
                    g.select(0)
                g.select(1 if stage == 1 else 0)
                g.submit()
                g.submit()
                self.assertEqual((g.misses,g.damage),(1,0))
                escape(g)
                g.station()
                if stage == 1:
                    g.select(0)
                for v,loss in ((3,1),(2 if stage == 1 else 1,2),(3,2)):
                    g.select(g.choices.index(v))
                    g.submit()
                    g.update(200)
                    self.draw()
                    self.assertEqual(g.damage,loss)
                    self.assertEqual(Scene(self.path).damage,loss)
                g.select(g.choices.index(4 if stage == 1 else 2))
                g.submit()
                self.assertTrue(g.repairing)
                self.g = g = Scene(self.path)
                self.assertEqual(g.mode,'tray')
                self.assertEqual(g.operands,[g.target-2])
                g.select(0)
                g.submit()
                self.assertTrue(g.repairing)
                self.assertEqual(g.damage,2)
                self.draw()
                keydown(g,pg.K_2)
                keydown(g,pg.K_RETURN)
                self.assertEqual(g.stage,stage+1)
                self.assertEqual((g.misses,g.damage),(0,0))
                self.assertEqual(g.splits[-1],1 if stage == 1 else 2)
                g.update(780)
                self.assertEqual(g.mode,'tray' if stage == 1 else 'flag')

    def test_classic_loose_parts_do_not_duplicate_rewards(self):
        game = Game()
        game.save_manager.save_path = str(self.path)
        game.new_game()
        game.load_biome('stacklands')
        bp = game.current_blueprint
        bp.slots[0].target = 3
        bp.slots[1].target = 8
        for v in (1,2,1,2,4):
            game.player.inventory.add(v)
        game.near_station = True
        game._handle_playing_event(pg.event.Event(pg.KEYDOWN,key=pg.K_SPACE))
        def attempt(*ids):
            game._draw()
            for i in ids:
                rect = game.crafting_ui.slot_rects[i]
                game._handle_crafting_event(pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=rect.center))
            game._handle_crafting_event(pg.event.Event(pg.KEYDOWN,key=pg.K_RETURN))
        attempt(0,1)
        for _ in range(100):
            game._update()
        old = game.score,game.portal_system.charge
        attempt(0,1)
        attempt(1,2)
        self.assertTrue(bp.slots[0].filled)
        self.assertEqual(bp.misses,2)
        bp.slots[0].filled = False  # older versions loosened parts and saved them so
        game.save_game()
        game.continue_game()
        game.near_station = True
        game._handle_playing_event(pg.event.Event(pg.KEYDOWN,key=pg.K_SPACE))
        attempt(0,1)
        self.assertTrue(game.current_blueprint.slots[0].filled)
        self.assertEqual((game.score,game.portal_system.charge),old)

    def test_classic_unchanged_submit_is_one_miss(self):
        game = Game()
        game.save_manager.save_path = str(self.path)
        game.new_game()
        game.load_biome('stacklands')
        game.current_blueprint.slots[0].target = 3
        game.player.inventory.add(1)
        game.player.inventory.add(5)
        game.near_station = True
        game._handle_playing_event(pg.event.Event(pg.KEYDOWN,key=pg.K_SPACE))
        game._draw()
        for rect in game.crafting_ui.slot_rects[:2]:
            game._handle_crafting_event(pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=rect.center))
        for _ in range(3):
            game._handle_crafting_event(pg.event.Event(pg.KEYDOWN,key=pg.K_RETURN))
        for _ in range(155):
            game._update()
        self.assertEqual((game.current_biome,game.state),('stacklands',GameState.CRAFTING))
        self.assertEqual(game.current_blueprint.misses,1)


if __name__ == '__main__':
    unittest.main()
