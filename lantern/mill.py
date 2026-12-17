"""F2 and F3: lay the channel, mend the wheel and winch the raft ashore.

State and clock only. Every quantity is a pile of real parts. Picking parts is
free exploration. Only opening the sluice or fastening the paddles tests them.
"""
from math import cos, hypot, pi, sin
import pygame as pg
from .site import Site, whole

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
           'Pull the winch', 'Untie the raft', 'Make a crank', 'To the landing')
GOALS = ('Click boards to fill all 5 gaps.', 'Click paddles to fill all 8 slots.',
         'The rope fell off the winch. Put it back.', 'The wheel is ready. Let the water in!',
         'The wheel is turning! Pull in the raft.', 'The boards are here! Untie the raft.',
         'Now make a crank for the pump.', 'You got the boards and a pump crank!')
TITLES = ('Bring water to the wheel', 'Give the wheel 8 paddles', 'Put the rope back',
          'Make the wheel turn') + ('Bring the boards ashore',)*4
TIMES = dict(spill=1900, loose=1100, flow=3400, seat=800, reseat=500, start=1200, tow=3800,
             unlash=900, lathe=1500)
# The phase and sound that follow each finished step.
RESULTS = (('flow', 'wood'), ('seat', 'wood'), ('reseat', 'wood'), ('start', 'chime'),
           ('tow', 'select'), ('unlash', 'wood'), ('lathe', 'wood'))
SECTION = 46                        # length of one board in the channel, from x = 160
WHEEL, RADIUS = (405, 268), 84
GATE = pg.Rect(128, 118, 34, 162)
HOTSPOTS = (GATE, pg.Rect(318, 180, 174, 174), pg.Rect(535, 225, 100, 200), GATE,
            pg.Rect(625, 290, 50, 75), pg.Rect(535, 440, 130, 90), pg.Rect(680, 160, 120, 190),
            pg.Rect(0, 0, 0, 0))


def rack_rect(step, i):
    """Parts lie side by side, so a pile's width is its quantity."""
    left = 14 + sum(n*15+18 for n in RACKS[step][:i])
    return pg.Rect(left, 290, RACKS[step][i]*15+10, 46)


def chip_rect(i):
    """The chosen numbers in the bottom bar."""
    return pg.Rect(296+i*56, 551, 40, 30)


def slot_point(i, angle=0):
    """Where paddle i sits. Past 8 they lie in front of the wheel."""
    if i >= NEED[PADDLES]:
        return 350+(i-8)*26, 387
    a = angle-pi/2+i*pi/4
    return WHEEL[0]+RADIUS*cos(a), WHEEL[1]+RADIUS*sin(a)


class Mill(Site):
    name = 'mill'
    last = DONE
    spots, causes, times = SPOTS, CAUSES, TIMES
    proud = ('tow', 'unlash', 'lathe')

    def __init__(self):
        super().__init__()
        self.placed = []
        self.tries = [0, 0]  # different wrong tests at the channel and the wheel
        self.last_try = None
        self.angle = self.drum = 0.0

    def record(self):
        return dict(step=self.step, placed=self.placed, tries=self.tries)

    def restore(self, data):
        super().restore(data)
        placed, tries = data.get('placed', []), data.get('tries', [0, 0])
        piles = len(RACKS.get(self.step, ()))
        if not isinstance(placed, list) or not all(whole(n, piles) for n in placed):
            raise ValueError
        if not isinstance(tries, list) or len(tries) != 2 or not all(
                whole(n, 10**6) for n in tries) or len(set(placed)) != len(placed):
            raise ValueError
        self.placed, self.tries = placed.copy(), tries.copy()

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

    def work(self, g):
        self.facing = 2
        if self.need and not self.placed:
            self.ask_for_hint()
        elif self.need and self.total != self.need:
            if not self.tested:
                self.tries[self.step] += 1
                self.last_try = sorted(self.placed)
            self.begin('spill' if self.step == CHANNEL else 'loose')
            g.cue('miss')
            g.save()
        elif self.step == DONE:
            g.sites['boardwalk'].enter(g)
        else:
            self.placed, self.last_try = [], None
            self.finish(g, *RESULTS[self.step])

    def choose_key(self, g, k):
        if k == pg.K_BACKSPACE and self.placed:
            self.toggle(g, self.placed[-1])
        elif self.need and pg.K_1 <= k <= pg.K_9:
            # Keys name the number on a pile. Take a free one, else put one back.
            same = [i for i, n in enumerate(RACKS[self.step]) if n == k-pg.K_0]
            free = [i for i in same if i not in self.placed]
            if same:
                self.toggle(g, (free or same[::-1])[0])

    def part_at(self, p):
        """Number of the board or paddle place at p, or None."""
        if self.step == CHANNEL and 140 <= p[1] <= 192:
            i = int((p[0]-160)//SECTION)
            return i if 0 <= i < max(NEED[CHANNEL], self.total) else None
        if self.step == PADDLES:
            for i in range(max(NEED[PADDLES], self.total)):
                x, y = slot_point(i)
                if hypot(p[0]-x, p[1]-y) < (24 if i < 8 else 14):
                    return i
        return None

    def choose_click(self, g, p):
        for i, pile in enumerate(self.placed):
            if chip_rect(i).inflate(8, 10).collidepoint(p):
                self.toggle(g, pile)
                return True
        for i in range(len(RACKS.get(self.step, ()))):
            if rack_rect(self.step, i).inflate(8, 10).collidepoint(p):
                self.toggle(g, i)
                return True
        part = self.part_at(p)
        if part is not None:
            # A placed part goes back with its pile. An empty place shows what fits it.
            owners = [pile for pile in self.placed for _ in range(RACKS[self.step][pile])]
            if part < len(owners):
                self.toggle(g, owners[part])
            else:
                self.nudge()
        elif self.step == PADDLES and HOTSPOTS[PADDLES].collidepoint(p):
            self.nudge()
        elif HOTSPOTS[self.step].collidepoint(p):
            self.visit()
        else:
            return False
        return True

    def ground(self, x, y):
        """The raft is ground once it has docked."""
        if self.step >= UNLASH and self.phase != 'tow' and 548 <= x <= 652 and y > 428:
            return x, min(496, y)
        return super().ground(x, y)

    def animate(self, dt):
        self.angle += dt*.003*self.speed
        if self.phase == 'tow':
            self.drum += dt*.006
