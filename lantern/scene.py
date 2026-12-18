"""Fixed-room traversal and puzzle state. All times in milliseconds."""
from collections import deque
from pathlib import Path
import json
import math
import os
import random
from systems.crafting import compute
from .kingdom import Court
from .mill import Mill
from .boardwalk import Boardwalk
from .homes import Homes
from .ferry import Ferry
from .caverns import Caverns
from .piles import Skill
from .site import VARIANTS, whole

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets' / 'lantern'
PARTS = ('Deck', 'Rope', 'Posts')
TARGETS = (3, 5, 4)
STONES = ({(7, 10): 1, (10, 10): 2},
          {(5, 9): 1, (8, 9): 2, (5, 12): 3, (8, 12): 4}, {}, {})
TIMES = ((300, 375, 450), (300, 350, 400, 450, 500), (300, 400))
MAX_DAMAGE = 2
DIRECTIONS = ((1, 0), (0, 1), (0, -1), (-1, 0))
STEP = 158


def feet(cell):
    return cell[0] * 32 + 16, cell[1] * 32 + 30


def near(cell):
    x, y = cell
    return (11 <= x <= 13 and y in (10, 11)) or (5 <= x <= 8 and y == 8)


def walkable(cell, complete):
    x, y = cell
    if not (1 <= x <= 23 and 8 <= y <= 14):
        return False
    if 12 <= x <= 21 and y in (10, 11):
        return complete or x <= 13 or x >= 20
    return x <= 11 or x >= 22


class Scene:
    def __init__(self, path=None, sound=None):
        self.path = path
        self.demo = False
        self.sound = sound or (lambda cue: None)
        self.muted = self.reduced = self.save_error = False
        self.now = 0
        self.variant = 0
        self.skill = Skill()      # addition, World 1
        self.skills = dict(add=self.skill, sub=Skill())  # each operation starts easy
        self.reset()
        if path and path.exists():
            try:
                self.restore(json.loads(path.read_text(encoding='utf-8')))
            except (ValueError, TypeError, KeyError, OSError):
                self.reset()
                self.save_error = True
                self.path = None  # Never overwrite an unreadable checkpoint.

    @classmethod
    def preview(cls, sound=None):
        game = cls(sound=sound)
        game.demo = True
        game.restart_preview(complete=True)
        return game

    def restart_preview(self, complete):
        self.reset()
        self.restore(dict(bag=[], splits=[1,1,2], crossed=True, at_castle=True,
                          kingdom=dict(levels=[2,2,2],hatched=True) if complete else {},
                          reduced=self.reduced, muted=self.muted))

    def reset(self):
        self.court = Court()
        self.mill = Mill()
        self.boardwalk = Boardwalk()
        self.homes = Homes()
        self.ferry = Ferry()
        self.caverns = Caverns()
        self.sites = {s.name: s for s in (self.mill, self.boardwalk, self.homes,
                                           self.ferry, self.caverns)}
        self.use_numbers(self.variant)
        self.stage = 0
        self.cell = self.origin = (4, 10)
        self.facing = 0
        self.travel = self.steps = 0
        self.route = deque()
        self.interact = False
        self.bag, self.selected, self.splits = [], [], []
        self.mode = 'field'
        self.focus = 0
        self.wrong = False
        self.misses = 0
        self.pending_split = None
        self.last_loss = -10000
        self.flag = 0
        self.crossed = self.follow = False
        self.pickup = self.cheer = self.landed = -10000
        self.changed = self.now
        self.effects = []
        self.notice = ''
        self.notice_until = 0
        self.bug = (738, 368)
        self.history = deque()
        self.previous = 'field'

    def use_numbers(self, variant):
        self.variant = variant
        for site in self.sites.values():
            site.variant = variant
            site.skill = self.skills['sub' if site.name == 'caverns' else 'add']

    def new_numbers(self):
        """Pick a different set of numbers for a new game."""
        for skill in self.skills.values():
            skill.ease()
        self.use_numbers((self.variant+random.randrange(1, VARIANTS)) % VARIANTS)

    def restore(self, data):
        groups = data['splits']
        if not isinstance(groups, list) or len(groups) > 3:
            raise ValueError
        for value, allowed in zip(groups, ((1, 2), (1, 2, 3, 4), (2,))):
            if type(value) is not int or value not in allowed:
                raise ValueError
        self.stage = len(groups)
        self.splits = groups
        if self.stage in (1, 2):
            self.misses = max(0, min(MAX_DAMAGE + 1, int(data.get('misses', 0))))
            pending = data.get('pending_split')
            allowed = (1, 2, 3, 4) if self.stage == 1 else (2,)
            if self.damage and type(pending) is int and pending in allowed:
                self.pending_split = pending
        self.flag = int(data.get('flag', 0)) % 2
        self.muted = bool(data.get('muted'))
        self.reduced = bool(data.get('reduced'))
        self.crossed = self.stage == 3 and bool(data.get('crossed'))
        self.cell = self.origin = (22, 10) if self.crossed else (4, 10)
        self.follow = self.crossed
        if self.follow:
            self.bug = (668, 333)
        self.bag = list(dict.fromkeys(v for v in data['bag']
                                      if type(v) is int and v in STONES[self.stage].values()))
        if self.stage == 2:
            self.bag = [1, 2, 3]
            self.cell = self.origin = (11, 10)
        if self.repairing:
            self.cell = self.origin = (11, 10)
            self.mode = 'tray'
        if self.stage == 3 and data.get('choosing'):
            self.mode = 'flag'
        self.court.restore(data.get('kingdom', {}))
        if not whole(data.get('variant', 0), VARIANTS):
            raise ValueError
        self.use_numbers(data.get('variant', 0))
        self.skill.restore(data.get('skill', {}))  # older saves had only addition
        skills = data.get('skills', {})
        if not isinstance(skills, dict):
            raise ValueError
        self.skills['sub'].restore(skills.get('sub', {}))
        for name, site in self.sites.items():
            site.restore(data.get(name, {}))
        if self.crossed and data.get('site') in self.sites:
            if not self.reached(data['site']):  # a save must not skip unfinished places
                raise ValueError
            self.mode = data['site']
        elif self.demo and data.get('at_castle'):
            self.mode = 'kingdom'  # the courtyard is now only a demo

    def reached(self, site):
        """Every place before this one is finished, so the player could really be here."""
        order = ('mill', 'boardwalk', 'homes', 'ferry', 'caverns')
        return all(self.sites[s].step == self.sites[s].last for s in order[:order.index(site)])

    def save(self):
        if not self.path:
            return
        data = dict(splits=self.splits, bag=self.bag, flag=self.flag, crossed=self.crossed,
                    kingdom=self.court.record(),
                    site=self.place if self.place in self.sites else '',
                    variant=self.variant, skill=self.skill.record(),
                    skills=dict(sub=self.skills['sub'].record()), misses=self.misses, pending_split=self.pending_split,
                    muted=self.muted, reduced=self.reduced,
                    choosing=self.stage == 3 and (self.mode in ('build', 'flag')
                             or self.mode == 'pause' and self.previous in ('build', 'flag')))
        data.update((name, site.record()) for name, site in self.sites.items())
        try:
            self.path.parent.mkdir(exist_ok=True, parents=True)
            temp = self.path.with_suffix('.tmp')
            temp.write_text(json.dumps(data), encoding='utf-8')
            os.replace(temp, self.path)
            self.save_error = False
        except OSError:
            self.save_error = True

    def cue(self, name):
        if not self.muted:
            self.sound(name)

    def enter(self, mode):
        self.mode, self.changed, self.focus = mode, self.now, 0
        self.route.clear()
        self.interact = False
        self.notice = ''

    def say(self, message):
        self.notice, self.notice_until = message, self.now + 2300

    @property
    def place(self):
        """The scene on show, also while a menu covers it."""
        return self.previous if self.mode in ('pause','confirm') else self.mode

    @property
    def ground(self):
        return {k: v for k, v in STONES[self.stage].items() if v not in self.bag}

    @property
    def pos(self):
        if not self.travel:
            return feet(self.cell)
        t = self.travel / STEP
        return tuple(round(a + (b - a) * t) for a, b in zip(feet(self.origin), feet(self.cell)))

    @property
    def damage(self):
        return min(MAX_DAMAGE, max(0, self.misses - 1))

    @property
    def repairing(self):
        return self.pending_split is not None

    @property
    def choices(self):
        return [1, 2, 3] if self.repairing else self.bag

    @property
    def target(self):
        return TARGETS[self.stage - int(self.repairing)]

    @property
    def operands(self):
        if self.repairing:
            return [self.target - self.damage] + self.selected
        return ([2] if self.stage == 2 else []) + self.selected

    @property
    def shown(self):
        return self.stage - int(self.mode == 'build' or
                                (self.mode in ('pause', 'confirm') and self.previous == 'build'))

    def go(self, cell, interact=False):
        """Route clicks and taps around the water without crossing a locked gap."""
        if self.mode != 'field':
            return
        start = self.cell
        queue, paths = deque([start]), {start: []}
        while queue:
            point = queue.popleft()
            if point == cell:
                self.route = deque(paths[cell])
                self.interact = interact
                return
            for i, (dx, dy) in enumerate(DIRECTIONS):
                nxt = point[0] + dx, point[1] + dy
                if nxt not in paths and walkable(nxt, self.stage == 3):
                    queue.append(nxt)
                    paths[nxt] = paths[point] + [i]
        if self.stage < 3 and cell[0] >= 12:
            self.go((11, 10), True)

    def station(self):
        if self.travel or self.stage == 3 or self.mode != 'field':
            return
        if not near(self.cell):
            self.go((11, 10), True)
            return
        if len(self.bag) < 2:
            self.say('Pick up two stones first')
            return
        if self.cell[0] >= 12:
            self.go((11, 10), True)
            return
        if self.cell[0] == 11:
            self.facing = 0
        self.enter('tray')
        self.wrong = False
        self.selected = self.bag.copy() if self.stage == 0 else []
        if self.stage == 0:
            self.focus = len(self.bag)

    def select(self, index):
        if self.mode != 'tray':
            return
        if index == len(self.choices):
            self.submit()
            return
        self.focus = index
        value = self.choices[index]
        if value in self.selected:
            self.selected.remove(value)
        else:
            if len(self.operands) == 2:
                self.selected.pop()
            self.selected.append(value)
        self.wrong = False
        self.cue('select')
        if len(self.operands) == 2:
            self.focus = len(self.choices)

    def submit(self):
        if self.mode != 'tray' or len(self.operands) != 2 or self.wrong:
            return
        a, b = self.operands
        if compute(a, b, '+') != self.target:
            self.wrong = True
            self.focus = self.choices.index(b)
            old = self.damage
            if self.stage and not self.repairing:
                self.misses = min(MAX_DAMAGE + 1, self.misses + 1)
                self.save()
            if self.damage > old:
                self.last_loss = self.now
                self.cue('loose')
            else:
                self.cue('miss')
            return
        if self.damage and not self.repairing:
            # Bank the correct solution before asking how many pieces to replace.
            self.pending_split = a
            self.enter('tray')
            self.selected = []
            self.cue('correct')
            self.save()
            return
        if self.repairing:
            a = self.pending_split
            for i in range(self.damage):
                x,y = (608-64*i,352) if self.stage == 1 else (672-64*i,306)
                self.effects.append(('spark', self.now, x, y))
            self.cue('wood')
        self.pending_split = None
        self.misses = 0
        self.splits.append(a)
        self.stage += 1
        self.bag = [1, 2, 3] if self.stage == 2 else []
        self.enter('build')
        self.cue('select')
        self.save()

    def arrive(self):
        self.travel = 0
        self.steps += 1
        value = self.ground.get(self.cell)
        if value:
            self.bag.append(value)
            self.pickup = self.now
            self.effects.append(('spark', self.now, *feet(self.cell)))
            self.cue('pickup')
            self.save()
        if self.stage == 3 and self.cell[0] >= 13:
            self.follow = True
            if self.cell[0] >= 22 and not self.crossed:
                self.crossed = True
                self.cheer = self.now
                self.effects.append(('win', self.now, *feet(self.cell)))
                self.cue('blueprint_complete')
                self.save()

    def update(self, dt, direction=None):
        if self.mode in ('pause', 'confirm'):
            return
        if self.mode == 'kingdom':
            self.court.update(self,dt,direction)
            return
        if self.mode in self.sites:
            self.sites[self.mode].update(self,dt,direction)
            return
        elapsed = self.now - self.changed
        self.now += dt
        self.effects = [e for e in self.effects if self.now - e[1] < 900]
        if self.mode == 'build':
            for i, at in enumerate(TIMES[self.shown]):
                if elapsed < at <= elapsed + dt and not self.reduced:
                    x = 480 + 64*i if self.shown == 0 else 416 + 64*i if self.shown == 1 else 696
                    y = (352, 316, 316 + i*64)[self.shown]
                    self.effects.append(('puff', self.changed + at, x, y))
                    if i in (0, self.splits[-1]):
                        self.cue('wood')
            if elapsed + dt >= (100 if self.reduced else 750):
                self.enter('flag' if self.stage == 3 else 'field')
                self.landed = self.now
                self.cue('correct')
                if self.stage == 1:
                    self.say('Deck built!  Find two stones for 5')
                if self.stage == 2:
                    self.station()
            return
        if self.mode != 'field':
            return
        if direction is not None:
            self.route.clear()
            self.interact = False
        remaining = dt
        while remaining > 0:
            if not self.travel:
                move = direction if direction is not None else self.route.popleft() if self.route else None
                if move is None:
                    if self.interact:
                        self.interact = False
                        self.station()
                    break
                self.facing = move
                dx, dy = DIRECTIONS[move]
                dest = self.cell[0] + dx, self.cell[1] + dy
                if not walkable(dest, self.stage == 3):
                    break
                self.origin, self.cell = self.cell, dest
                self.cheer = -10000
            delta = min(remaining, STEP - self.travel)
            self.travel += delta
            remaining -= delta
            if self.travel >= STEP:
                self.arrive()
        if self.follow:
            x, y = self.pos
            self.history.append((self.now, x, y))
            while len(self.history) > 1 and self.history[1][0] <= self.now - 180:
                self.history.popleft()
            _, tx, ty = self.history[0]
            if abs(tx - x) < 45:
                tx = x + (50 if self.facing == 3 else -50)
            t = 1 if self.reduced else 1 - math.exp(-dt / 110)
            self.bug = tuple(a + (b - a) * t for a, b in zip(self.bug, (max(32, min(768, tx)), ty - 42)))

