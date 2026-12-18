"""F2 and F3: mend the mill, pull the raft in and hoist the house parts onto a cart.

State and clock only. Every quantity is a pile of real parts.
"""
from math import cos, hypot, pi, sin
import pygame as pg
from .piles import Job, Piles, spread
from .site import whole

(CHANNEL, PADDLES, TOWLINE, SLUICE, WINCH, CRANK, HOIST, DONE) = range(8)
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
            Job(10, (6, 4, 3, 2), 'pull', 1)),
    CRANK: (Job(10, (5, 2, 3, 1), 'turn', 4), Job(10, (4, 3, 2, 1), 'turn', 5),
            Job(10, (6, 4, 3, 2), 'turn', 3)),
    HOIST: (Job(8, (5, 4, 3, 2), 'turn'), Job(8, (6, 3, 1, 2), 'turn'),
            Job(8, (7, 3, 4, 1), 'turn'))}
SLOTS = 8  # paddles on the wheel
# The channel and the wheel are fixed sizes. The rest grow with the player.
# Each has a save key, a place in the list of sums and the biggest total that fits.
GROWS = {TOWLINE: ('rope', 0, 16), SLUICE: ('gate', 1, 16), WINCH: ('raft', 2, 16),
         CRANK: ('crank', 3, 16), HOIST: ('hoist', 4, 12)}
# What a wrong try looks like, in the order the tries are saved.
MISS = {CHANNEL: 'spill', PADDLES: 'loose', TOWLINE: 'snap', WINCH: 'drift', SLUICE: 'stick',
        CRANK: 'jam', HOIST: 'drop'}
# Where the hero stands to work on each step.
SPOTS = ((128, 424), (470, 424), (565, 424), (128, 424), (580, 424), (728, 424), (728, 424),
         (728, 424))
# What the beetle lands on when the child is stuck.
CAUSES = ((280, 126), (405, 190), (560, 390), (146, 116), (545, 330), (735, 300), (700, 385),
          (700, 385))
ACTIONS = ('Open the sluice', 'Fasten paddles', 'Tie the rope', 'Open the sluice',
           'Pull the winch', 'Make a crank', 'Turn the crank', 'To the landing')
GOALS = ('Click boards to fill all 5 gaps.', 'Click paddles to fill all 8 slots.',
         'The rope snapped! Fill all {} gaps.', '', '', '',
         'It takes {} turns to reach the top.', 'The house parts are on the cart!')
TITLES = ('Bring water to the wheel', 'Give the wheel 8 paddles', 'Tie the raft to the winch',
          'Open the gate to turn the wheel', 'Pull the house parts ashore',
          'Make a crank for the hoist', 'Lift the parts onto the cart', 'Take the cart to the landing')
TIMES = dict(spill=1900, loose=1100, flow=3400, seat=800, snap=1100, reseat=500, start=1200,
             stick=1500, tow=3800, drift=3000, jam=1200, lathe=2600, drop=2600,
             load=4200)
# The phase and sound that follow each finished step.
RESULTS = (('flow', 'wood'), ('seat', 'wood'), ('reseat', 'wood'), ('start', 'chime'),
           ('tow', 'select'), ('lathe', 'wood'), ('load', 'wood'))
SECTION = 46                        # length of one board in the channel, from x = 160
WHEEL, RADIUS = (405, 268), 84
GATE = pg.Rect(128, 94, 34, 186)
HOTSPOTS = (GATE, pg.Rect(318, 180, 174, 174), pg.Rect(535, 225, 100, 200), GATE,
            pg.Rect(520, 300, 52, 78), pg.Rect(680, 160, 120, 190), pg.Rect(608, 296, 110, 184),
            pg.Rect(0, 0, 0, 0))
LANDING = 150, 600  # where the raft starts and where it lands
DIAL = 741, 262
RISE = 132  # how far the hoist lifts
CART = 93/RISE  # height of the cart on the bank
KNOTS = (650, 440), (606, 276)  # the snapped rope ran from the pulley to the winch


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


def hoist_rect(i, need):
    """Marks up the hoist's post, one for each turn of the crank."""
    tall = RISE/need
    return pg.Rect(667, round(478-(i+1)*tall), 22, round(tall)-2)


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
    proud = ('tow', 'lathe', 'load')
    misses = tuple(MISS.values())

    def __init__(self):
        super().__init__()
        self.tries = [0]*len(MISS)  # different wrong tries at each problem
        self.angle = self.drum = 0.0

    @property
    def job(self):
        if self.step in JOBS:
            return self.job_at(self.step)

    def job_at(self, step):
        job = JOBS[step][self.variant]
        if step not in GROWS:
            return spread(job, step+self.variant*7, self.rack_room)
        key, order, most = GROWS[step]
        earlier = [k for k in GROWS if GROWS[k][1] < order]
        before = self.job_at(max(earlier, key=lambda k: GROWS[k][1])) if earlier else None
        return self.pick(key, job, order, most, before)

    def unopened(self):
        return [GROWS[s][0] for s in GROWS if s > self.step or s == self.step and self.untouched]

    def missed(self):
        super().missed()
        self.tries[list(MISS).index(self.step)] += 1

    def record(self):
        return dict(step=self.step, placed=self.placed, tries=self.tries,
                    levels=self.levels, last_try=self.last_try)

    def restore(self, data):
        super().restore(data)
        self.restore_levels(data)
        self.restore_piles(data)
        tries = data.get('tries', [0, 0])
        if not isinstance(tries, list) or len(tries) not in (2, 4, 6, len(MISS)) or not all(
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
        return float(self.step >= CRANK)

    @property
    def load(self):
        """Height of the house parts: 0 on the raft, 1 at the top of the hoist."""
        p = min(1, self.age/TIMES[self.phase]) if self.phase in ('load', 'drop') else 1
        if self.phase == 'drop':  # as high as it was cranked, then back down
            return min(1.07, self.total/self.job.need)*max(0, sin(pi*p))
        if self.step < DONE:
            return 0.0
        # All the way up, a short wait, then down onto the cart.
        return p/.55 if p < .55 else 1-(1-CART)*max(0, min(1, (p-.65)/.3))

    @property
    def cranking(self):
        return self.phase == 'drop' or self.phase == 'load' and self.age < TIMES['load']*.55

    @property
    def raft(self):
        return 150+450*self.tow, 492

    def work(self, g):
        self.facing = 2
        if self.step == DONE:
            g.sites['boardwalk'].enter(g)
        elif not self.job or self.fits(g, MISS[self.step]):
            self.clear()
            self.finish(g, *RESULTS[self.step])

    def space_rect(self, i):
        """Space i on the bank. The raft waits at the last one already passed."""
        start, need = self.job.start, self.job.need
        size = (LANDING[1]-LANDING[0])/(need-start)
        return pg.Rect(round(LANDING[0]+(i-start)*size)+2, 426, round(size)-4, 18)

    def place_at(self, p):
        x, y = p
        if self.step in (SLUICE, WINCH, HOIST):
            need = self.job.need
            rect = {SLUICE: gauge_rect, HOIST: hoist_rect}.get(
                self.step, lambda i, _: self.space_rect(i))
            return next((i for i in range(self.job.start, max(need, self.total))
                         if rect(i, need).collidepoint(p)), None)
        if self.step == CHANNEL:
            i = int((x-160)//SECTION)
            return i if 116 <= y <= 168 and 0 <= i < max(5, self.total) else None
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
        if self.step in (PADDLES, TOWLINE, CRANK, HOIST):
            self.nudge()
        else:
            self.visit()
        return True

    def ground(self, x, y):
        """The raft is ground once it has docked."""
        if self.step >= CRANK and self.phase != 'tow' and 548 <= x <= 652 and y > 428:
            return x, min(496, y)
        return super().ground(x, y)

    def animate(self, dt):
        self.angle += dt*.003*self.speed
        if self.phase in ('tow', 'drift'):
            self.drum += dt*.006
