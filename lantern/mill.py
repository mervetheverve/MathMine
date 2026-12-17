"""F2 and F3: lay the channel, mend the wheel, tie the rope and pull the raft in.

State and clock only. Every quantity is a pile of real parts.
"""
from math import cos, hypot, pi, sin
import pygame as pg
from .piles import Job, Piles
from .site import whole

(CHANNEL, PADDLES, TOWLINE, SLUICE, WINCH, UNLASH, CRANK, DONE) = range(8)
# One job for each set of numbers.
JOBS = {
    CHANNEL: (Job(5, (2, 4, 3, 1), 'board'), Job(5, (3, 4, 2, 3), 'board'),
              Job(5, (1, 3, 4, 2), 'board')),
    PADDLES: (Job(8, (5, 4, 3, 4), 'paddle'), Job(8, (6, 3, 2, 5), 'paddle'),
              Job(8, (7, 2, 6, 1), 'paddle')),
    TOWLINE: (Job(7, (5, 3, 2, 6), 'rope'), Job(7, (4, 6, 3, 2), 'rope'),
              Job(7, (5, 1, 6, 3), 'rope')),
    SLUICE: (Job(7, (4, 3, 2, 1), 'turn', 2), Job(7, (5, 4, 2, 1), 'turn', 1),
             Job(7, (3, 2, 1, 2), 'turn', 3)),
    WINCH: (Job(10, (5, 3, 2, 4), 'pull', 2), Job(10, (4, 6, 3, 2), 'pull', 3),
            Job(10, (6, 4, 3, 2), 'pull', 1))}
# The crank is cut on the lathe, then finished.
LATHE = ((Job(8, (5, 4, 3, 2), 'turn'), Job(8, (6, 3, 1, 2), 'turn'), Job(8, (7, 3, 4, 1), 'turn')),
         (Job(10, (5, 2, 3, 1), 'turn', 4), Job(10, (4, 3, 2, 1), 'turn', 5),
          Job(10, (6, 4, 3, 2), 'turn', 3)))
SLOTS = 8  # paddles on the wheel
# The channel and the wheel are fixed sizes. The rest grow with the player.
GROWS = {TOWLINE: ('rope', 0), SLUICE: ('gate', 1), WINCH: ('raft', 2)}
# What a wrong try looks like, in the order the tries are saved.
MISS = {CHANNEL: 'spill', PADDLES: 'loose', TOWLINE: 'snap', WINCH: 'drift', SLUICE: 'stick',
        CRANK: 'jam'}
# Where the hero stands to work on each step.
SPOTS = ((128, 424), (470, 424), (565, 424), (128, 424), (655, 424), (600, 492), (690, 424),
         (690, 424))
# What the beetle lands on when the child is stuck.
CAUSES = ((280, 150), (405, 190), (560, 390), (146, 140), (650, 310), (600, 460), (735, 300),
          (735, 300))
ACTIONS = ('Open the sluice', 'Fasten paddles', 'Tie the rope', 'Open the sluice',
           'Pull the winch', 'Untie the raft', 'Make a crank', 'To the landing')
GOALS = ('Click boards to fill all 5 gaps.', 'Click paddles to fill all 8 slots.',
         'The rope snapped! Fill all {} gaps.', '', '', 'The boards are here! Untie the raft.',
         'Turn the lathe {} times to cut a crank.', 'You got the boards and a pump crank!')
TITLES = ('Bring water to the wheel', 'Give the wheel 8 paddles', 'Tie the raft to the winch',
          'Turn the gate up to {}', 'Pull the raft to the landing',
          'Bring the boards ashore', 'Cut a crank for the pump', 'Bring the boards ashore')
TIMES = dict(spill=1900, loose=1100, flow=3400, seat=800, snap=1100, reseat=500, start=1200,
             stick=1500, tow=3800, drift=3000, jam=1200, unlash=900, lathe=1500)
# The phase and sound that follow each finished step.
RESULTS = (('flow', 'wood'), ('seat', 'wood'), ('reseat', 'wood'), ('start', 'chime'),
           ('tow', 'select'), ('unlash', 'wood'), ('lathe', 'wood'))
SECTION = 46                        # length of one board in the channel, from x = 160
WHEEL, RADIUS = (405, 268), 84
GATE = pg.Rect(128, 118, 34, 162)
HOTSPOTS = (GATE, pg.Rect(318, 180, 174, 174), pg.Rect(535, 225, 100, 200), GATE,
            pg.Rect(625, 290, 50, 75), pg.Rect(535, 440, 130, 90), pg.Rect(680, 160, 120, 190),
            pg.Rect(0, 0, 0, 0))
LANDING = 150, 600  # where the raft starts and where it lands
DIAL = 741, 262
KNOTS = (705, 440), (606, 276)  # the snapped rope ran from the pulley to the winch


def slot_point(i, angle=0):
    """Where paddle i sits. Past 8 they lie in front of the wheel."""
    if i >= SLOTS:
        return 350+(i-8)*26, 387
    a = angle-pi/2+i*pi/4
    return WHEEL[0]+RADIUS*cos(a), WHEEL[1]+RADIUS*sin(a)


def rope_point(i, need):
    """Middle of rope gap i. Extra pieces lie on the grass."""
    if i >= need:
        return 350+(i-need)*20, 387
    (a, b), (c, d) = KNOTS
    p = (i+.5)/need
    return a+(c-a)*p, b+(d-b)*p


def gauge_rect(i, need):
    """Marks beside the gate, counting up."""
    tall = min(13, 200/need)
    return pg.Rect(114, round(266-tall*i), 22, round(tall)-2)


def dial_point(i, need):
    """Turns of the lathe go around the dial. Extra ones lie on the grass."""
    if i >= need:
        return 350+(i-need)*20, 387
    a = 2*pi*(i+.5)/need-pi/2
    return DIAL[0]+46*cos(a), DIAL[1]+46*sin(a)


class Mill(Piles):
    name = 'mill'
    last = DONE
    spots, causes, times = SPOTS, CAUSES, TIMES
    proud = ('tow', 'unlash', 'lathe')
    misses = tuple(MISS.values())

    def __init__(self):
        super().__init__()
        self.tries = [0]*len(MISS)  # different wrong tries at each problem
        self.cut = False  # the lathe has made the first cut
        self.angle = self.drum = 0.0

    @property
    def job(self):
        if self.step == CRANK:
            return self.lathe(self.cut)
        if self.step in JOBS:
            job = JOBS[self.step][self.variant]
            return self.pick(GROWS[self.step][0], job, GROWS[self.step][1]) if (
                self.step in GROWS) else job

    def lathe(self, second):
        return self.pick(('cut', 'crank')[second], LATHE[second][self.variant], 3+second)

    def missed(self):
        super().missed()
        self.tries[list(MISS).index(self.step)] += 1

    def record(self):
        return dict(step=self.step, placed=self.placed, tries=self.tries,
                    cut=self.cut, levels=self.levels)

    def restore(self, data):
        super().restore(data)
        self.cut = data.get('cut') is True and self.step >= CRANK
        self.restore_levels(data)
        self.restore_piles(data)
        tries = data.get('tries', [0, 0])
        if not isinstance(tries, list) or len(tries) not in (2, 4, len(MISS)) or not all(
                whole(n, 10**6) for n in tries):
            raise ValueError
        self.tries = tries+[0]*(len(MISS)-len(tries))  # older saves had fewer problems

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
            job = self.job
            far = (self.total-job.start)/(job.need-job.start)
            return min(1.22, far)*max(0, sin(pi*min(1, self.age/TIMES['drift'])))
        return float(self.step >= UNLASH)

    @property
    def raft(self):
        return 150+450*self.tow, 492

    def work(self, g):
        self.facing = 2
        if self.step == DONE:
            g.sites['boardwalk'].enter(g)
        elif not self.job or self.fits(g, MISS[self.step]):
            self.clear()
            if self.step == CRANK and not self.cut:
                self.cut = True
                self.begin('lathe')
                g.cue('wood')
                g.save()
                return
            self.finish(g, *RESULTS[self.step])

    def space_rect(self, i):
        """Space i on the bank. The raft waits at the last one already passed."""
        start, need = self.job.start, self.job.need
        size = (LANDING[1]-LANDING[0])/(need-start)
        return pg.Rect(round(LANDING[0]+(i-start)*size)+2, 426, round(size)-4, 18)

    def place_at(self, p):
        x, y = p
        if self.step in (SLUICE, WINCH):
            need = self.job.need
            return next((i for i in range(self.job.start, max(need, self.total))
                         if (gauge_rect(i, need) if self.step == SLUICE else
                             self.space_rect(i)).collidepoint(p)), None)
        if self.step == CHANNEL:
            i = int((x-160)//SECTION)
            return i if 140 <= y <= 192 and 0 <= i < max(5, self.total) else None
        need = self.job.need

        def distance(i):
            a, b = (slot_point(i) if self.step == PADDLES else
                    (rope_point if self.step == TOWLINE else dial_point)(i, need))
            return hypot(x-a, y-b)

        i = min(range(max(need, self.total)), key=distance)
        return i if distance(i) < (24 if i < SLOTS and self.step == PADDLES else 14) else None

    def choose_click(self, g, p):
        if super().choose_click(g, p):
            return True
        if not HOTSPOTS[self.step].collidepoint(p):
            return False
        if self.step in (PADDLES, TOWLINE, CRANK):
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
