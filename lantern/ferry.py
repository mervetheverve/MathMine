"""The end of World 1: mend the ferry and pull it upstream to the caves.

State and clock only. Pip's family brings the boards and the rudder, the rope
maker brings the line, and the child works out how much of each it takes.
"""
from math import pi, sin
import pygame as pg
from .piles import Job, Piles
from .site import whole

HULL, RUDDER, LINE, HAUL, DONE = range(5)
# One job for each set of numbers.
JOBS = {
    HULL: (Job(9, (5, 4, 3, 2), 'board'), Job(9, (6, 3, 4, 1), 'board'),
           Job(9, (7, 2, 5, 3), 'board')),
    RUDDER: (Job(6, (4, 2, 3, 5), 'peg'), Job(6, (5, 1, 3, 2), 'peg'),
             Job(6, (3, 4, 1, 2), 'peg')),
    LINE: (Job(10, (4, 2, 3, 5), 'ring', 4), Job(10, (5, 2, 4, 1), 'ring', 3),
           Job(10, (3, 2, 4, 1), 'ring', 5)),
    HAUL: (Job(10, (7, 3, 4, 2), 'pull'), Job(10, (6, 4, 5, 2), 'pull'),
           Job(10, (8, 2, 3, 5), 'pull'))}
# Each has a save key, a place in the list of sums and the biggest total that fits.
GROWS = {HULL: ('hull', 11, 16), RUDDER: ('rudder', 12, 12), LINE: ('line', 13, 12),
         HAUL: ('haul', 14, 16)}
# What a wrong try looks like, in the order the tries are saved.
MISS = {HULL: 'leak', RUDDER: 'wobble', LINE: 'slack', HAUL: 'drift'}
SPOTS = (270, 424), (270, 424), (190, 424)
CAUSES = (410, 350), (410, 380), (440, 385), (600, 420), (740, 330)
HOTSPOTS = {HULL: pg.Rect(294, 350, 232, 76), RUDDER: pg.Rect(290, 350, 300, 76),
            LINE: pg.Rect(200, 380, 500, 54), HAUL: pg.Rect(60, 440, 620, 98)}
ACTIONS = ('Launch the ferry', 'Fit the rudder', 'Tie the line', 'Pull the line', 'Into the caves')
TITLES = ('Patch the hole in the ferry', 'Fit a rudder so it can steer',
          'Run the line up to the caves', 'Pull the ferry to the caves', 'World 1 is finished!')
GOALS = ('The hole needs {} boards.', 'The rudder needs {} pegs.',
         '{} rings are done. How many more?', 'The caves are {} pulls away.',
         'Two lights! The cave keepers are safe.')
TIMES = dict(leak=1200, launch=1900, wobble=1200, hang=1300, slack=1300, board=1700,
             drift=3000, haul=4600)
# The phase and sound that follow each finished step.
RESULTS = ('launch', 'wood'), ('hang', 'wood'), ('board', 'select'), ('haul', 'chime')
CRADLE = 410, 360   # the deck of the ferry while it is on land
DOCK, CAVES = 170, 600  # where the ferry floats, and where it lands
AFLOAT = 468


def patch_rect(i, need):
    """Board i in the hull. Extra ones lie on the grass."""
    if i >= need:
        return pg.Rect(530+(i-need)*14, 402, 10, 22)
    wide = 176/need
    return pg.Rect(round(CRADLE[0]-88+i*wide), CRADLE[1]+7, round(wide)-2, 32)


def peg_point(i, need):
    """Peg holes along the rudder's strap."""
    if i >= need:
        return 530+(i-need)*18, 416
    return round(306+(i+.5)*210/need), 388


def ring_point(i, need):
    """Rings on posts along the bank, from the dock to the caves."""
    if i >= need:
        return 360+(i-need)*22, 362
    return round(206+(i+.5)*460/need), 396


def pull_rect(i, need):
    """The way upstream, one space for each pull."""
    wide = (CAVES-DOCK)/need
    return pg.Rect(round(DOCK+i*wide)+2, 516, round(wide)-4, 18)


PLACES = {HULL: patch_rect, RUDDER: peg_point, LINE: ring_point, HAUL: pull_rect}


class Ferry(Piles):
    name = 'ferry'
    back = 'homes'
    last = DONE
    start = (160, 424)
    times = TIMES
    causes = CAUSES
    proud = ('launch', 'hang', 'board', 'haul')
    misses = tuple(MISS.values())

    def __init__(self):
        super().__init__()
        self.tries = [0]*len(MISS)

    @property
    def job(self):
        if self.step in JOBS:
            return self.job_at(self.step)

    def job_at(self, step):
        key, order, most = GROWS[step]
        earlier = [k for k in GROWS if GROWS[k][1] < order]
        before = self.job_at(max(earlier, key=lambda k: GROWS[k][1])) if earlier else None
        return self.pick(key, JOBS[step][self.variant], order, most, before)

    def missed(self):
        super().missed()
        self.tries[self.step] += 1

    def unopened(self):
        return [GROWS[s][0] for s in GROWS if s > self.step or s == self.step and self.untouched]

    def record(self):
        return dict(step=self.step, placed=self.placed, tries=self.tries, levels=self.levels, last_try=self.last_try)

    def restore(self, data):
        super().restore(data)
        self.restore_levels(data)
        self.restore_piles(data)
        tries = data.get('tries', [0]*len(MISS))
        if not isinstance(tries, list) or len(tries) != len(MISS) or not all(
                whole(n, 10**6) for n in tries):
            raise ValueError
        self.tries = tries.copy()
        self.ride()

    def progress(self, phase):
        """How far through a phase, from 0 to 1. It is 1 at any other time."""
        return min(1, self.age/TIMES[phase]) if self.phase == phase else 1

    @property
    def trip(self):
        """Travel upstream from 0 (the dock) to 1 (the caves)."""
        if self.phase == 'drift':  # as far as it was pulled, then the river wins
            far = min(1, self.total/self.job.need)  # too many runs it onto the rocks
            return far*max(0, sin(pi*self.progress('drift')))
        return self.progress('haul') if self.step == DONE else 0.0

    @property
    def boat(self):
        """Middle of the deck."""
        if self.step == HULL:
            return CRADLE
        p = self.progress('launch')
        return (CRADLE[0]+(DOCK-CRADLE[0])*p+(CAVES-DOCK)*self.trip,
                CRADLE[1]+(AFLOAT-CRADLE[1])*p*p)

    @property
    def aboard(self):
        return self.step >= HAUL

    @property
    def spot(self):
        return (self.boat[0]+34, AFLOAT+4) if self.aboard else SPOTS[self.step]

    def ride(self):
        """Keep the hero on the deck once everyone is aboard."""
        if self.aboard:
            p = self.progress('board')
            (a, b), (c, d) = SPOTS[LINE], self.spot
            self.pos = a+(c-a)*p, b+(d-b)*p-40*sin(pi*p)

    def enter(self, g):
        super().enter(g)
        self.ride()

    def work(self, g):
        self.facing = 0 if self.aboard else 2
        if self.step == DONE:  # World 2 starts at the cave mouth
            g.sites['caverns'].enter(g)
        elif self.fits(g, MISS[self.step]):
            self.clear()
            self.finish(g, *RESULTS[self.step])

    def ground(self, x, y):
        return self.spot if self.aboard else (max(40, min(640, x)), max(404, min(428, y)))

    def place_at(self, p):
        need = self.job.need
        for i in range(self.job.start if self.step == LINE else 0, max(need, self.total)):
            at = PLACES[self.step](i, need)
            if self.step in (HULL, HAUL):
                hit = at.inflate(2, 4).collidepoint(p)
            else:
                hit = abs(p[0]-at[0]) < 9 and abs(p[1]-at[1]) < 14
            if hit:
                return i

    def choose_click(self, g, p):
        if super().choose_click(g, p):
            return True
        if self.step in HOTSPOTS and HOTSPOTS[self.step].collidepoint(p):
            self.nudge()
            return True
        return False

    def update(self, g, dt, direction):
        super().update(g, dt, direction)
        if g.mode == self.name:
            self.ride()
            if self.aboard:
                self.walking = False
