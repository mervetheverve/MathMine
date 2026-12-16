"""F2 and F3: lay the channel, mend the wheel and winch the raft ashore.

State and clock only. Every quantity is a pile of real parts. Picking parts is
free exploration. Only opening the sluice or fastening the paddles tests them.
"""
from math import hypot
import pygame as pg

(CHANNEL, PADDLES, TOWLINE, SLUICE, WINCH, UNLASH, CRANK, DONE) = range(8)
NEED = {CHANNEL: 5, PADDLES: 8}
RACKS = {CHANNEL: (2, 4, 3, 1), PADDLES: (5, 4, 3, 4)}
# Where the hero stands to work on each step.
SPOTS = ((128, 424), (470, 424), (565, 424), (128, 424), (655, 424), (600, 492), (690, 424),
         (690, 424))
# What the beetle lands on when the child is stuck.
CAUSES = ((280, 150), (405, 190), (560, 390), (146, 140), (650, 310), (600, 460), (735, 300),
          (735, 300))
ACTIONS = ('Open the sluice', 'Fasten paddles', 'Reset the rope', 'Open the sluice',
           'Pull the winch', 'Untie the raft', 'Make a crank', 'To the bridge')
GOALS = ("Water can't reach the wheel. Fill 5 gaps.", 'The wheel has no paddles! Fill 8 slots.',
         'The rope fell off the winch.', 'The wheel is ready for water.',
         'The wheel is turning! Bring in the raft.', 'The boards are here! Step onto the raft.',
         'The mill can make things now.', 'You got the boards and a pump crank!')
TIMES = dict(spill=1900, loose=1100, flow=2400, seat=800, reseat=500, start=1200, tow=3800,
             unlash=900, lathe=1500)
# The phase and sound that follow each finished step.
RESULTS = (('flow', 'wood'), ('seat', 'wood'), ('reseat', 'wood'), ('start', 'chime'),
           ('tow', 'select'), ('unlash', 'wood'), ('lathe', 'wood'))
RETURN = pg.Rect(14, 14, 114, 44)
MILL_PAUSE = pg.Rect(745, 12, 46, 44)
ACTION = pg.Rect(556, 547, 226, 42)
TROUGH = pg.Rect(160, 148, 230, 36)
GATE = pg.Rect(128, 118, 34, 162)
HOTSPOTS = (GATE, pg.Rect(318, 180, 174, 174), pg.Rect(535, 225, 100, 200), GATE,
            pg.Rect(625, 290, 50, 75), pg.Rect(535, 440, 130, 90), pg.Rect(680, 160, 120, 190),
            pg.Rect(0, 0, 0, 0))
SPEED = .235
HINT_AFTER = 6000


def rack_rect(step, i):
    """Parts lie side by side, so a pile's width is its quantity."""
    left = 14 + sum(n*15+18 for n in RACKS[step][:i])
    return pg.Rect(left, 290, RACKS[step][i]*15+10, 46)


class Mill:
    def __init__(self):
        self.step = CHANNEL
        self.placed = []
        self.tries = [0, 0]  # different wrong tests at the channel and the wheel
        self.last_try = None
        self.phase = 'roam'
        self.now = self.began = 0
        self.pos = (90, 424)
        self.destination = None
        self.working = False  # act when the destination is reached
        self.walking = False
        self.facing = 0
        self.beetle = (60, 350)
        self.angle = self.drum = 0.0
        self.idle_since = 0

    def record(self):
        return dict(step=self.step, placed=self.placed, tries=self.tries)

    def restore(self, data):
        if not isinstance(data, dict):
            raise ValueError
        step, placed = data.get('step', 0), data.get('placed', [])
        tries = data.get('tries', [0, 0])
        if type(step) is not int or not CHANNEL <= step <= DONE:
            raise ValueError
        if not isinstance(placed, list) or not isinstance(tries, list) or len(tries) != 2 or any(
                type(n) is not int or n < 0 for n in [*placed, *tries]):
            raise ValueError
        if len(set(placed)) != len(placed) or any(n >= len(RACKS.get(step, ())) for n in placed):
            raise ValueError
        self.step, self.placed, self.tries = step, placed.copy(), tries.copy()

    @property
    def age(self):
        return self.now-self.began

    @property
    def need(self):
        return NEED.get(self.step, 0)

    @property
    def groups(self):
        """Sizes of the piles in use, in the order they were chosen."""
        return [RACKS[self.step][i] for i in self.placed] if self.need else []

    @property
    def total(self):
        return sum(self.groups)

    @property
    def tested(self):
        """These same parts were just tested and did not fit."""
        return bool(self.placed) and self.last_try == sorted(self.placed)

    @property
    def wet(self):
        """Water is in the channel."""
        return self.phase in ('spill', 'flow', 'start') or self.step >= WINCH

    @property
    def speed(self):
        """Wheel speed from 0 to 1."""
        if self.phase == 'start':
            return max(0, min(1, (self.age-600)/600))
        return float(self.step >= WINCH)

    @property
    def tow(self):
        """Raft travel from 0 (stuck) to 1 (docked)."""
        if self.phase == 'tow':
            return min(1, self.age/TIMES['tow'])
        return float(self.step >= UNLASH)

    @property
    def raft(self):
        return 150+450*self.tow, 492

    @property
    def hinting(self):
        return self.phase == 'roam' and self.step < DONE and self.now-self.idle_since > HINT_AFTER

    def stir(self):
        self.idle_since = self.now

    def enter(self, g):
        self.phase = 'roam'
        self.destination, self.working = None, False
        self.pos, self.facing = (90, 424), 0
        self.beetle = (60, 350)
        self.stir()
        g.enter('mill')
        g.save()

    def leave(self, g):
        g.enter('field')
        g.save()

    def begin(self, phase):
        self.phase, self.began = phase, self.now
        self.destination, self.working = None, False

    def toggle(self, g, i):
        """Put a pile in place or take it back. This is never a mistake."""
        if self.phase != 'roam' or not self.need:
            return
        if i in self.placed:
            self.placed.remove(i)
        else:
            self.placed.append(i)
        g.cue('select')
        g.save()

    def visit(self):
        """Walk to the current job and do it."""
        if self.phase == 'roam':
            self.destination, self.working = SPOTS[self.step], True

    def work(self, g):
        self.facing = 2
        if self.need and not self.placed:
            self.idle_since = self.now-HINT_AFTER-1  # the beetle shows the gap
        elif self.need and self.total != self.need:
            if not self.tested:
                self.tries[self.step] += 1
                self.last_try = sorted(self.placed)
            self.begin('spill' if self.step == CHANNEL else 'loose')
            g.cue('miss')
            g.save()
        elif self.step == DONE:
            self.leave(g)
        else:
            # The finished step is saved before its animation plays.
            phase, cue = RESULTS[self.step]
            self.step += 1
            self.placed, self.last_try = [], None
            self.begin(phase)
            g.cue(cue)
            g.save()

    def key(self, g, k):
        self.stir()
        if k == pg.K_ESCAPE:
            g.previous, g.mode, g.focus = 'mill', 'pause', 0
        elif self.phase != 'roam':
            return
        elif k in (pg.K_SPACE, pg.K_RETURN, pg.K_e):
            self.visit()
        elif k == pg.K_b:
            self.leave(g)
        elif k == pg.K_BACKSPACE and self.placed:
            self.toggle(g, self.placed[-1])
        elif self.need and pg.K_1 <= k <= pg.K_9:
            # Keys name the number on a pile. Take a free one, else put one back.
            same = [i for i, n in enumerate(RACKS[self.step]) if n == k-pg.K_0]
            free = [i for i in same if i not in self.placed]
            if same:
                self.toggle(g, (free or same[::-1])[0])

    def click(self, g, p):
        self.stir()
        if MILL_PAUSE.collidepoint(p):
            self.key(g, pg.K_ESCAPE)
        elif self.phase != 'roam':
            return
        elif RETURN.collidepoint(p):
            self.leave(g)
        else:
            for i in range(len(RACKS.get(self.step, ()))):
                if rack_rect(self.step, i).inflate(8, 10).collidepoint(p):
                    self.toggle(g, i)
                    return
            if self.step == CHANNEL and self.placed and TROUGH.collidepoint(p):
                self.toggle(g, self.placed[-1])
            elif ACTION.collidepoint(p) or HOTSPOTS[self.step].collidepoint(p):
                self.visit()
            elif p[1] < 538:
                self.destination, self.working = self.ground(*p), False

    def ground(self, x, y):
        """Closest place to stand. The raft is ground once it has docked."""
        if self.step >= UNLASH and self.phase != 'tow' and 548 <= x <= 652 and y > 428:
            return x, min(496, y)
        return max(40, min(755, x)), max(404, min(428, y))

    def update(self, g, dt, direction):
        self.now += dt
        self.angle += dt*.003*self.speed
        if self.phase == 'tow':
            self.drum += dt*.006
        self.walking = False
        if self.phase == 'roam':
            self.travel(g, dt, direction)
        elif self.age >= (150 if g.reduced else TIMES[self.phase]):
            if self.phase in ('tow', 'unlash', 'lathe'):
                g.cue('correct')
            self.phase = 'roam'
            self.stir()
        x, y = self.pos
        target = CAUSES[self.step] if self.hinting else (x-52, y-70)
        follow = 1 if g.reduced else 1-.003**(dt/1000)
        self.beetle = tuple(a+follow*(b-a) for a, b in zip(self.beetle, target))

    def travel(self, g, dt, direction):
        if direction is not None:
            dx, dy = ((1, 0), (0, 1), (0, -1), (-1, 0))[direction]
            self.stir()
            self.walking, self.facing = True, direction
            self.destination, self.working = None, False
            self.pos = self.ground(self.pos[0]+dx*SPEED*dt, self.pos[1]+dy*SPEED*dt)
        elif self.destination:
            self.stir()
            self.walking = True
            dx, dy = (b-a for a, b in zip(self.pos, self.destination))
            dist = hypot(dx, dy)
            if abs(dx) > 2:
                self.facing = 0 if dx > 0 else 3
            if dist <= SPEED*dt:
                self.pos, self.destination = self.destination, None
                if self.working:
                    self.working = False
                    self.work(g)
            else:
                self.pos = tuple(a+d*SPEED*dt/dist for a, d in zip(self.pos, (dx, dy)))
