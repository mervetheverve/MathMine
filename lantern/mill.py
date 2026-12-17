"""F2 and F3: lay the channel, mend the wheel, tie the rope and pull the raft in.

State and clock only. Every quantity is a pile of real parts.
"""
from math import cos, hypot, pi, sin
import pygame as pg
from .piles import Job, Piles
from .site import whole

(CHANNEL, PADDLES, TOWLINE, SLUICE, WINCH, UNLASH, CRANK, DONE) = range(8)
NEED = {CHANNEL: 5, PADDLES: 8, TOWLINE: 7, WINCH: 9}
PARTS = {CHANNEL: 'board', PADDLES: 'paddle', TOWLINE: 'rope', WINCH: 'pull'}
RACKS = {CHANNEL: ((2, 4, 3, 1), (3, 4, 2, 3), (1, 3, 4, 2)),
         PADDLES: ((5, 4, 3, 4), (6, 3, 2, 5), (7, 2, 6, 1)),
         TOWLINE: ((5, 3, 2, 6), (4, 6, 3, 2), (5, 1, 6, 3)),
         WINCH: ((6, 4, 3, 2), (5, 3, 4, 2), (7, 4, 2, 3))}
# Where the hero stands to work on each step.
SPOTS = ((128, 424), (470, 424), (565, 424), (128, 424), (655, 424), (600, 492), (690, 424),
         (690, 424))
# What the beetle lands on when the child is stuck.
CAUSES = ((280, 150), (405, 190), (560, 390), (146, 140), (650, 310), (600, 460), (735, 300),
          (735, 300))
ACTIONS = ('Open the sluice', 'Fasten paddles', 'Tie the rope', 'Open the sluice',
           'Pull the winch', 'Untie the raft', 'Make a crank', 'To the landing')
GOALS = ('Click boards to fill all 5 gaps.', 'Click paddles to fill all 8 slots.',
         'The rope snapped! Fill all 7 gaps.', 'The wheel is ready. Let the water in!',
         'The landing is 9 spaces away. Make 9.', 'The boards are here! Untie the raft.',
         'Now make a crank for the pump.', 'You got the boards and a pump crank!')
TITLES = ('Bring water to the wheel', 'Give the wheel 8 paddles', 'Tie the raft to the winch',
          'Make the wheel turn', 'Pull the raft 9 spaces') + ('Bring the boards ashore',)*3
TIMES = dict(spill=1900, loose=1100, flow=3400, seat=800, snap=1100, reseat=500, start=1200,
             tow=3800, drift=3000, unlash=900, lathe=1500)
# The phase and sound that follow each finished step.
RESULTS = (('flow', 'wood'), ('seat', 'wood'), ('reseat', 'wood'), ('start', 'chime'),
           ('tow', 'select'), ('unlash', 'wood'), ('lathe', 'wood'))
SECTION = 46                        # length of one board in the channel, from x = 160
WHEEL, RADIUS = (405, 268), 84
GATE = pg.Rect(128, 118, 34, 162)
HOTSPOTS = (GATE, pg.Rect(318, 180, 174, 174), pg.Rect(535, 225, 100, 200), GATE,
            pg.Rect(625, 290, 50, 75), pg.Rect(535, 440, 130, 90), pg.Rect(680, 160, 120, 190),
            pg.Rect(0, 0, 0, 0))
LANDING = 150, 50  # where the raft starts, and the length of one pull
KNOTS = (705, 440), (606, 276)  # the snapped rope ran from the pulley to the winch


def slot_point(i, angle=0):
    """Where paddle i sits. Past 8 they lie in front of the wheel."""
    if i >= NEED[PADDLES]:
        return 350+(i-8)*26, 387
    a = angle-pi/2+i*pi/4
    return WHEEL[0]+RADIUS*cos(a), WHEEL[1]+RADIUS*sin(a)


def rope_point(i):
    """Middle of rope gap i. Past 7 the pieces lie on the grass."""
    if i >= NEED[TOWLINE]:
        return 350+(i-7)*26, 387
    (a, b), (c, d) = KNOTS
    p = (i+.5)/NEED[TOWLINE]
    return a+(c-a)*p, b+(d-b)*p


class Mill(Piles):
    name = 'mill'
    last = DONE
    spots, causes, times = SPOTS, CAUSES, TIMES
    proud = ('tow', 'unlash', 'lathe')
    misses = ('spill', 'loose', 'snap', 'drift')

    def __init__(self):
        super().__init__()
        self.tries = [0]*len(NEED)  # different wrong tries at each problem
        self.angle = self.drum = 0.0

    @property
    def job(self):
        if self.step in NEED:
            return Job(NEED[self.step], RACKS[self.step][self.variant], PARTS[self.step])

    def missed(self):
        self.tries[list(NEED).index(self.step)] += 1

    def record(self):
        return dict(step=self.step, placed=self.placed, tries=self.tries)

    def restore(self, data):
        super().restore(data)
        self.restore_piles(data)
        tries = data.get('tries', [0, 0])
        if not isinstance(tries, list) or len(tries) not in (2, len(NEED)) or not all(
                whole(n, 10**6) for n in tries):
            raise ValueError
        self.tries = tries+[0]*(len(NEED)-len(tries))  # older saves had two problems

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
        if self.phase == 'drift':  # goes as far as it was pulled, then floats back
            return min(12, self.total)/NEED[WINCH]*max(0, sin(pi*min(1, self.age/TIMES['drift'])))
        return float(self.step >= UNLASH)

    @property
    def raft(self):
        return 150+450*self.tow, 492

    def work(self, g):
        self.facing = 2
        if self.step == DONE:
            g.sites['boardwalk'].enter(g)
        elif not self.job or self.fits(g, self.misses[list(NEED).index(self.step)]):
            self.clear()
            self.finish(g, *RESULTS[self.step])

    def place_at(self, p):
        x, y = p
        if self.step == CHANNEL:
            i = int((x-160)//SECTION)
            return i if 140 <= y <= 192 and 0 <= i < max(5, self.total) else None
        if self.step == WINCH:
            i = int((x-LANDING[0])//LANDING[1])
            return i if 424 <= y <= 446 and 0 <= i < max(9, self.total) else None
        point = slot_point if self.step == PADDLES else rope_point
        for i in range(max(self.job.need, self.total)):
            a, b = point(i)
            if hypot(x-a, y-b) < (24 if i < 8 and self.step == PADDLES else 14):
                return i
        return None

    def choose_click(self, g, p):
        if super().choose_click(g, p):
            return True
        if not HOTSPOTS[self.step].collidepoint(p):
            return False
        if self.step in (PADDLES, TOWLINE):
            self.nudge()
        else:
            self.visit()
        return True

    def ground(self, x, y):
        """The raft is ground once it has docked."""
        if self.step >= UNLASH and self.phase != 'tow' and 548 <= x <= 652 and y > 428:
            return x, min(496, y)
        return super().ground(x, y)

    def animate(self, dt):
        self.angle += dt*.003*self.speed
        if self.phase in ('tow', 'drift'):
            self.drum += dt*.006
