"""F4: build two equal ramp rails, lay the steps, push the cart up, mend the walkway.

State and clock only. The four bundles fill both rails, so one wrong pairing
leaves one rail short and the other long. The steps and the walkway are partly
there already, so the child works out how many are missing.
"""
from math import pi, sin
import pygame as pg
from .piles import Job, Piles, rack_for, spread
from .site import whole

RAILS, PIP, ROPE, DONE = range(4)
LENGTH = 10
BUNDLES = ((6, 7, 4, 3), (9, 6, 1, 4), (8, 3, 2, 7))  # one row for each set of numbers
STEPS = (Job(10, (4, 5, 2, 3), 'step', 4), Job(10, (5, 4, 3, 1), 'step', 3),
         Job(10, (4, 2, 3, 3), 'step', 5))
# One push moves the cart one step.
PUSHES = (Job(10, (7, 4, 3, 5), 'push'), Job(10, (6, 2, 5, 4), 'push'),
          Job(10, (8, 5, 2, 3), 'push'))
WALKWAY = (Job(8, (4, 2, 1, 3), 'board', 3), Job(8, (5, 3, 1, 4), 'board', 2),
           Job(8, (3, 1, 2, 5), 'board', 4))
FOOT, TOP = (170, 424), (510, 262)  # the ramp runs between these points
PLOTS = (598, 722)                  # Pip's loft, then the rope maker's treehouse
SPOTS = ((112, 424), (PLOTS[0]-52, 262), (PLOTS[1]-52, 262), (PLOTS[1]-52, 262))
CAUSES = ((340, 320), (PLOTS[0], 200), (PLOTS[1], 200), (PLOTS[1], 200))
ACTIONS = ('Fasten the rails', 'Roll the cart', 'Roll the cart', 'To the houses')
GOALS = ('Make two rails, each 10 long.',
         'Push the cart to the top.',
         'Walkway mended! Roll the cart across.',
         'The wood is at both houses!')
TIMES = dict(tilt=1700, slide=2600, rise=1500, unload=900)
OFFSETS = (4, -52)  # the front and back rails while they are being built
CART_START = 118


def bundle_rect(i, variant=0):
    """Planks lie side by side on the raft, so a bundle's width is its quantity."""
    left = 32+sum(n*15+22 for n in BUNDLES[variant][:i])
    return pg.Rect(left, 462, BUNDLES[variant][i]*15+10, 50)


def path(x):
    """Height of the walkway at x once the ramp stands."""
    p = max(0, min(1, (x-FOOT[0])/(TOP[0]-FOOT[0])))
    return FOOT[1]+(TOP[1]-FOOT[1])*p


def on_rail(rail, p):
    """Number of the plank place at p on this rail, or None. Long rails run past 10."""
    run = (TOP[0]-FOOT[0])/LENGTH
    i = int((p[0]-FOOT[0])//run)
    y = FOOT[1]+OFFSETS[rail]+(p[0]-FOOT[0])*(TOP[1]-FOOT[1])/(TOP[0]-FOOT[0])
    return i if 0 <= i < 16 and abs(p[1]-y) < 24 else None


def rail_chip(rail, i):
    """The chosen numbers in the bottom bar, back rail on top."""
    return pg.Rect(352+i*58, (569, 546)[rail], 42, 20)


def plot_rect(i):
    return pg.Rect(PLOTS[i]-54, 100, 108, 158)


def board_rect(i, need):
    """Walkway board i, between the two houses. Extra ones run on past the treehouse."""
    wide = min(13, 186/need)
    return pg.Rect(round(606+i*wide), 256, round(wide), 26)


def pushes_for(need, variant):
    """Two numbers that climb a ramp of this many steps."""
    a = max(need-9, min(9, need-2)-variant)
    if 2*a == need:
        a += 1
    b = need-a
    return Job(need, rack_for((a, b), (b+1, a-1, a+1, b-1), need, variant), 'push')


class Boardwalk(Piles):
    name = 'boardwalk'
    back = 'mill'
    last = DONE
    start = (100, 424)
    spots, causes, times = SPOTS, CAUSES, TIMES
    proud = ('rise', 'unload')
    rack_at = 24, 466
    rack_room = 390
    misses = ('tilt', 'slide')

    def __init__(self):
        super().__init__()
        self.rails = [[], []]  # bundle numbers in the front and back rail
        self.active = 0        # the rail the next bundle goes to
        self.tries = 0
        self.last_rails = None
        self.laid = False    # this step's boards are in
        self.pushed = False  # the pushes up the ramp are worked out
        self.cart = CART_START
        self.rolling = False

    def unopened(self):
        return [k for k, s in (('steps', PIP), ('walkway', ROPE))
                if self.step < s or self.step == s and not self.laid and self.untouched]

    def record(self):
        return dict(step=self.step, rails=self.rails, tries=self.tries, placed=self.placed,
                    laid=self.laid, pushed=self.pushed, levels=self.levels, last_try=self.last_try)

    @property
    def job(self):
        if self.step in (PIP, ROPE) and not self.laid:
            return self.steps if self.step == PIP else self.pick(
                'walkway', WALKWAY[self.variant], 6)
        if self.step == PIP and not self.pushed:  # one push for each step
            return spread(pushes_for(self.steps.need, self.variant) if self.levels['steps'] else
                          PUSHES[self.variant], 6+self.variant*7, self.rack_room)

    @property
    def steps(self):
        if self.step > PIP:  # older saves did not say
            self.levels.setdefault('steps', 0)
        return self.pick('steps', STEPS[self.variant], 5)

    @property
    def open(self):
        """The ramp can be walked on."""
        return self.step > PIP or self.step == PIP and self.laid

    def missed(self):
        super().missed()
        self.tries += 1

    def restore(self, data):
        super().restore(data)
        rails, tries = data.get('rails', [[], []]), data.get('tries', 0)
        if not isinstance(rails, list) or len(rails) != 2 or not whole(tries, 10**6):
            raise ValueError
        if not all(isinstance(r, list) and len(r) <= 2 for r in rails):
            raise ValueError
        used = rails[0]+rails[1]
        if not all(whole(i, len(self.bundles)) for i in used) or len(set(used)) != len(used):
            raise ValueError
        self.rails, self.tries = [r.copy() for r in rails], tries
        self.laid = data.get('laid') is True and self.step in (PIP, ROPE)
        self.pushed = data.get('pushed') is True and self.laid and self.step == PIP
        self.restore_levels(data)
        if self.laid:
            self.levels.setdefault('steps', 0)
        self.restore_piles(data)
        if self.step > RAILS and self.totals != [LENGTH, LENGTH]:
            raise ValueError
        self.active = int(len(self.rails[0]) == 2)
        self.settle()

    @property
    def bundles(self):
        return BUNDLES[self.variant]

    @property
    def rail_groups(self):
        return [[self.bundles[i] for i in rail] for rail in self.rails]

    @property
    def totals(self):
        return [sum(g) for g in self.rail_groups]

    @property
    def rails_tested(self):
        return any(self.rails) and self.last_rails == self.shape

    @property
    def shape(self):
        """The same pairing counts once, whichever rail or order it is in."""
        return sorted(sorted(r) for r in self.rails)

    @property
    def parked(self):
        """Where the cart waits at the start of each step."""
        return (CART_START, CART_START, PLOTS[0]-14, PLOTS[1]-14)[self.step]

    def enter(self, g):
        super().enter(g)
        self.settle()

    def settle(self):
        """Put the cart where it waits, with the hero beside it once it is up."""
        self.cart, self.rolling = self.parked, False
        if self.step > PIP:
            x = self.cart-38
            self.pos = x, path(x)
            self.beetle = (x-52, path(x)-70)

    def carry(self, g, i):
        """Move a bundle onto a rail or back to the raft. Never a mistake."""
        if self.phase != 'roam' or self.step != RAILS:
            return
        for r, rail in enumerate(self.rails):
            if i in rail:
                rail.remove(i)
                if len(self.rails[self.active]) == 2:
                    self.active = r  # keep filling the rail already open
                break
        else:
            if len(self.rails[self.active]) == 2:
                self.active = 1-self.active
            self.rails[self.active].append(i)
            if len(self.rails[self.active]) == 2 and len(self.rails[1-self.active]) < 2:
                self.active = 1-self.active
        g.cue('select')
        g.save()

    def choose_key(self, g, k):
        if self.step != RAILS:
            super().choose_key(g, k)
        elif k == pg.K_TAB:
            self.active = 1-self.active
        elif k == pg.K_BACKSPACE:
            rail = self.rails[self.active] or self.rails[1-self.active]
            if rail:
                self.carry(g, rail[-1])
        elif k-pg.K_0 in self.bundles:
            self.carry(g, self.bundles.index(k-pg.K_0))

    def choose_click(self, g, p):
        if self.step == RAILS:
            for i in range(len(self.bundles)):
                if bundle_rect(i, self.variant).inflate(10, 14).collidepoint(p):
                    self.carry(g, i)
                    return True
            for r, rail in enumerate(self.rails):
                for i, bundle in enumerate(rail):
                    if rail_chip(r, i).inflate(8, 3).collidepoint(p):
                        self.carry(g, bundle)
                        self.active = r
                        return True
            for r, rail in enumerate(self.rails):
                place = on_rail(r, p)
                owners = [b for b in rail for _ in range(self.bundles[b])]
                if place is None or place >= max(LENGTH, len(owners)):
                    continue
                if place < len(owners):  # take this bundle back
                    self.carry(g, owners[place])
                else:
                    g.cue('select')
                    self.nudge()
                self.active = r
                return True
        elif super().choose_click(g, p):
            return True
        elif self.step < DONE and not self.job and plot_rect(self.step-PIP).collidepoint(p):
            self.visit()
            return True
        elif self.step < DONE and pg.Rect(self.cart-34, path(self.cart)-70, 68, 80).collidepoint(p):
            self.visit()
            return True
        return False

    def place_at(self, p):
        x, y = p
        for i in range(max(self.job.need, self.total)):
            if self.step == ROPE:
                if board_rect(i, self.job.need).collidepoint(p):
                    return i
            else:
                wide = (TOP[0]-FOOT[0])/self.job.need
                left = FOOT[0]+i*wide
                if left <= x < left+wide and abs(y-path(x)+6) < 22:
                    return i

    def visit(self):
        """With the ramp up, walk to the cart first, then push it."""
        super().visit()
        if self.phase == 'roam' and self.step in (PIP, ROPE):
            x = self.cart-38
            self.destination, self.rolling = (x, path(x)), False

    def work(self, g):
        self.facing = 2
        if self.step == RAILS:
            if not any(self.rails):
                self.ask_for_hint()
            elif self.totals == [LENGTH, LENGTH]:
                self.last_rails = None
                self.skill.solved(self.problem)
                self.finish(g, 'rise', 'wood')
            else:
                if not self.rails_tested:
                    self.missed()
                    self.last_rails = self.shape
                self.begin('tilt')
                g.cue('miss')
                g.save()
        elif self.step == DONE:
            g.sites['homes'].enter(g)
        elif self.job and not self.fits(g, 'slide' if self.step == PIP and self.laid else 'tilt'):
            pass
        elif self.step == PIP and not self.laid:
            self.laid = True
            self.clear()
            g.cue('correct')
            g.save()
        elif not self.rolling:
            if self.job:
                self.laid, self.pushed = True, self.step == PIP
                self.clear()
                g.cue('wood')
                g.save()
            self.rolling = self.working = True
            self.facing = 0
            self.destination = self.spots[self.step]
        else:
            self.rolling = self.laid = self.pushed = False
            self.finish(g, 'unload', 'wood')
            self.cart = self.parked

    def ground(self, x, y):
        if not self.open:
            return max(40, min(470, x)), max(404, min(428, y))
        x = max(40, min(590 if self.step == ROPE and self.job else 760, x))
        return x, path(x)

    def update(self, g, dt, direction):
        before = self.phase
        super().update(g, dt, direction)
        if self.phase == 'slide':  # goes as far as it was pushed, then rolls back
            # Too many pushes slam it into the stop at the top, and it bounces back down.
            reach = FOOT[0]+min(1, self.total/self.job.need)*(TOP[0]-FOOT[0])
            p = max(0, sin(pi*min(1, self.age/TIMES['slide'])))
            self.cart = CART_START+(reach-CART_START)*p
            self.pos, self.facing = (self.cart-38, path(self.cart-38)), 0
        elif before == 'slide':
            self.cart = self.parked
            self.pos = self.cart-38, path(self.cart-38)

    def travel(self, g, dt, direction):
        if direction is not None:
            self.rolling = False
            if self.open and direction in (1, 2):
                direction = None if self.pos[0] < FOOT[0] or self.pos[0] > TOP[0] else (
                    0 if direction == 2 else 3)  # up and down follow the ramp
        super().travel(g, dt, direction)
        if self.open:
            self.pos = self.pos[0], path(self.pos[0])
        if self.rolling:
            self.cart = max(self.cart, min(self.pos[0]+38, PLOTS[self.step-1]-14))
