"""F5: finish two homes in either order and walk each family in.

State and clock only. The child looks at a house, decides how many supports it
is missing and carries that many over. Seven supports are exactly enough.
"""
import pygame as pg
from .site import Site, whole

PIP, ROPE = range(2)
SUPPORTS, ROOF, FAMILY, HOME = range(4)  # what a house needs next
STANDING, FULL = (2, 3), (5, 7)
STOCK = 7
CENTERS, HALF = (310, 600), (80, 96)
DECK, FLOOR = 424, 290
SPOTS = ((196, DECK), (472, DECK))
WAITING = (58, 122)  # where each family stands until its house is ready
ACTIONS = ('Set the supports', 'Raise the roof', 'Bring them home', '')
TIMES = dict(lean=1600, prop=900, roof=900, home=2200)

CHIP = pg.Rect(424, 551, 44, 30)  # the number being carried, in the bottom bar


def support_rect(i):
    return pg.Rect(250+i*44, 448, 34, 72)


def house_rect(h):
    return pg.Rect(CENTERS[h]-HALF[h], 120, 2*HALF[h], 280)


class Homes(Site):
    name = 'homes'
    back = 'boardwalk'
    last = 6
    start = (186, DECK)
    times = TIMES
    proud = ('roof', 'home')

    def __init__(self):
        super().__init__()
        self.stages = [SUPPORTS, SUPPORTS]
        self.target = PIP
        self.carry = 0
        self.tries = [0, 0]
        self.last_try = None
        self.leading = False
        self.families = list(WAITING)

    def record(self):
        return dict(stages=self.stages, target=self.target, tries=self.tries)

    def restore(self, data):
        if not isinstance(data, dict):
            raise ValueError
        stages, tries = data.get('stages', [0, 0]), data.get('tries', [0, 0])
        for values, limit in ((stages, HOME+1), (tries, 10**6)):
            if not isinstance(values, list) or len(values) != 2 or not all(
                    whole(n, limit) for n in values):
                raise ValueError
        if not whole(data.get('target', 0), 2):
            raise ValueError
        self.stages, self.tries = stages.copy(), tries.copy()
        self.target = data.get('target', 0)
        self.step = sum(stages)
        self.move_on()

    def move_on(self):
        """Once a family is in, turn to the house that still needs work."""
        if self.stage == HOME and self.stages[1-self.target] < HOME:
            self.target = 1-self.target

    @property
    def stage(self):
        return self.stages[self.target]

    @property
    def missing(self):
        return FULL[self.target]-STANDING[self.target]

    @property
    def stock(self):
        """Supports still on the deck, including those being carried."""
        return STOCK-sum(FULL[h]-STANDING[h] for h in (PIP, ROPE) if self.stages[h] > SUPPORTS)

    @property
    def tested(self):
        return self.carry > 0 and self.last_try == (self.target, self.carry)

    @property
    def spot(self):
        return SPOTS[self.target]

    @property
    def cause(self):
        x = CENTERS[self.target]
        return {SUPPORTS: (x+30, 340), ROOF: (x, 150), FAMILY: (WAITING[self.target], 350),
                HOME: (x, 240)}[self.stage]

    def enter(self, g):
        self.carry, self.leading, self.last_try = 0, False, None
        self.families = list(WAITING)
        super().enter(g)

    def select(self, g, h):
        """Either house may come first. Changing your mind is free."""
        if self.phase == 'roam' and h != self.target and self.stages[h] < HOME:
            self.target, self.carry = h, 0
            self.leading, self.destination, self.working = False, None, False
            self.families = list(WAITING)
            g.cue('select')
            g.save()

    def take(self, g, count):
        if self.phase == 'roam' and self.stage == SUPPORTS and 0 <= count <= self.stock:
            self.carry = count
            g.cue('select')

    def visit(self):
        super().visit()
        if self.phase == 'roam' and self.step < self.last and self.stage == FAMILY:
            self.leading = False
            self.destination = self.families[self.target]+46, DECK

    def finish(self, g, phase, cue):
        self.stages[self.target] += 1
        super().finish(g, phase, cue)

    def work(self, g):
        self.facing = 2
        if self.step == self.last:
            self.leave(g)
        elif self.stage == SUPPORTS:
            if not self.carry:
                self.ask_for_hint()
            elif self.carry == self.missing:
                self.carry, self.last_try = 0, None
                self.finish(g, 'prop', 'wood')
            else:
                if not self.tested:
                    self.tries[self.target] += 1
                    self.last_try = self.target, self.carry
                self.begin('lean')
                g.cue('miss')
                g.save()
        elif self.stage == ROOF:
            self.finish(g, 'roof', 'wood')
        elif not self.leading:
            self.leading = self.working = True
            self.destination = self.spot
        else:
            self.leading = False
            self.finish(g, 'home', 'chime')

    def choose_key(self, g, k):
        if k == pg.K_TAB:
            self.select(g, 1-self.target)
        elif k == pg.K_BACKSPACE:
            self.take(g, self.carry-1)
        elif pg.K_0 <= k <= pg.K_9:
            self.take(g, k-pg.K_0)

    def choose_click(self, g, p):
        if self.step < self.last and self.stage == SUPPORTS:
            if self.carry and CHIP.inflate(8, 10).collidepoint(p):
                self.take(g, 0)
                return True
            for i in range(self.stock):
                if support_rect(i).inflate(8, 16).collidepoint(p):
                    self.take(g, self.carry+(-1 if i < self.carry else 1))
                    return True
        for h in (PIP, ROPE):
            if house_rect(h).collidepoint(p) and self.stages[h] < HOME:
                if h == self.target:
                    self.visit()
                else:
                    self.select(g, h)
                return True
        return False

    def update(self, g, dt, direction):
        before = self.phase
        super().update(g, dt, direction)
        if direction is not None:
            self.leading = False
        if self.leading:  # the family keeps up behind the hero
            x = self.families[self.target]
            self.families[self.target] = max(x, self.pos[0]-46)
        if before == 'home' and self.phase == 'roam':
            self.move_on()
            g.save()
