"""What every World 1 building site shares: walking, testing, hints and saves.

A site is a list of steps. The hero walks to the current step's spot and works
there. A finished step is saved before its animation plays.
"""
from math import hypot
import pygame as pg

RETURN = pg.Rect(14, 14, 114, 44)
SITE_PAUSE = pg.Rect(745, 12, 46, 44)
ACTION = pg.Rect(556, 547, 226, 42)
SPEED = .235
HINT_AFTER = 6000
NUDGE = 3000
VARIANTS = 3  # sets of numbers, so a replay is not the same sums


def whole(value, limit):
    """A saved count or index that is really a number from 0 up to limit."""
    return type(value) is int and 0 <= value < limit


class Site:
    name = ''          # Scene mode, also the key in the save
    back = 'field'     # where the top left button goes
    last = 0           # the step that means everything here is finished
    start = (90, 424)
    spots = ()         # where the hero stands for each step
    causes = ()        # what the beetle lands on when the child is stuck
    times = {}         # length of each phase
    proud = ()         # phases that end with the success sound
    variant = 0        # which set of numbers this game uses

    def __init__(self):
        self.step = 0
        self.phase = 'roam'
        self.now = self.began = 0
        self.pos = self.start
        self.destination = None
        self.working = False  # act when the destination is reached
        self.walking = False
        self.facing = 0
        self.beetle = (self.start[0]-30, self.start[1]-74)
        self.idle_since = 0
        self.nudged_at = -NUDGE

    # Each site fills these in.
    def record(self):
        return dict(step=self.step)

    def restore(self, data):
        if not isinstance(data, dict) or not whole(data.get('step', 0), self.last+1):
            raise ValueError
        self.step = data.get('step', 0)

    def work(self, g):
        raise NotImplementedError

    def choose_key(self, g, k):
        """A key the site may use. Space, Escape and B are taken."""

    def choose_click(self, g, p):
        """True if the click was used."""
        return False

    def ground(self, x, y):
        """Closest place to stand."""
        return max(40, min(755, x)), max(404, min(428, y))

    def animate(self, dt):
        """Move anything that keeps its own angle."""

    @property
    def spot(self):
        return self.spots[self.step]

    @property
    def cause(self):
        return self.causes[self.step]

    # Shared behavior.
    @property
    def age(self):
        return self.now-self.began

    @property
    def hinting(self):
        return (self.phase == 'roam' and self.step < self.last
                and self.now-self.idle_since > HINT_AFTER)

    def stir(self):
        self.idle_since = self.now

    @property
    def nudged(self):
        """The child just clicked an empty spot, so show again what goes there."""
        return self.now-self.nudged_at < NUDGE

    def nudge(self):
        self.nudged_at = self.now

    def ask_for_hint(self):
        self.idle_since = self.now-HINT_AFTER-1

    def enter(self, g):
        self.phase = 'roam'
        self.destination, self.working = None, False
        self.pos, self.facing = self.start, 0
        self.beetle = (self.start[0]-30, self.start[1]-74)
        self.stir()
        g.enter(self.name)
        g.save()

    def leave(self, g):
        if self.back in g.sites:
            g.sites[self.back].enter(g)
        else:
            g.enter(self.back)
            g.save()

    def begin(self, phase):
        self.phase, self.began = phase, self.now
        self.destination, self.working = None, False

    def finish(self, g, phase, cue):
        self.step += 1
        self.begin(phase)
        g.cue(cue)
        g.save()

    def visit(self):
        """Walk to the current job and do it."""
        if self.phase == 'roam':
            self.destination, self.working = self.spot, True

    def key(self, g, k):
        self.stir()
        if k == pg.K_ESCAPE:
            g.previous, g.mode, g.focus = self.name, 'pause', 0
        elif self.phase != 'roam':
            return
        elif k in (pg.K_SPACE, pg.K_RETURN, pg.K_e):
            self.visit()
        elif k == pg.K_b:
            self.leave(g)
        elif not self.working:  # the answer is fixed once the button is pressed
            self.choose_key(g, k)

    def click(self, g, p):
        self.stir()
        if SITE_PAUSE.collidepoint(p):
            self.key(g, pg.K_ESCAPE)
        elif self.phase != 'roam':
            return
        elif RETURN.collidepoint(p):
            self.leave(g)
        elif ACTION.collidepoint(p):
            self.visit()
        elif self.working:  # on the way to test what was chosen: no changes now
            return
        elif not self.choose_click(g, p) and p[1] < 538:
            self.destination, self.working = self.ground(*p), False

    def update(self, g, dt, direction):
        self.now += dt
        self.animate(dt)
        self.walking = False
        if self.phase == 'roam':
            self.travel(g, dt, direction)
        elif self.age >= (150 if g.reduced else self.times[self.phase]):
            if self.phase in self.proud:
                g.cue('correct')
            self.phase = 'roam'
            self.stir()
        x, y = self.pos
        target = self.cause if self.hinting else (x-52, y-70)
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
