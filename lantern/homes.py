"""F5: finish two homes in either order and walk each family in.

State and clock only. The child looks at a house, decides how many supports it
is missing and carries that many over. Seven supports are exactly enough. Then
each roof takes shingles and each ladder takes the rungs it lost.
"""
import pygame as pg
from .piles import Job, Piles
from .site import whole

PIP, ROPE = range(2)
SUPPORTS, ROOF, FAMILY, HOME = range(4)  # what a house needs next
FULL = 5, 7
STANDING = (2, 3), (1, 4), (3, 2)  # one row for each set of numbers, 5 in all
STOCK = 9  # two spare, so the second house can be given too many as well
# Pip's house, then the treehouse. Each has one job for each set of numbers.
ROOFS = ((Job(6, (4, 3, 2, 5), 'shingle'), Job(6, (5, 2, 3, 1), 'shingle'),
          Job(6, (3, 5, 2, 3), 'shingle')),
         (Job(10, (6, 3, 4, 2), 'shingle'), Job(10, (7, 2, 3, 4), 'shingle'),
          Job(10, (8, 3, 2, 4), 'shingle')))
LADDERS = ((Job(6, (3, 2, 1, 2), 'rung', 2), Job(6, (2, 4, 1, 2), 'rung', 3),
            Job(6, (3, 4, 2, 2), 'rung', 1)),
           (Job(8, (4, 2, 3, 1), 'rung', 3), Job(8, (2, 1, 4, 2), 'rung', 5),
            Job(8, (5, 4, 3, 2), 'rung', 2)))
CENTERS, HALF = (310, 600), (80, 96)
DECK, FLOOR = 424, 290
SPOTS = ((196, DECK), (472, DECK))
WAITING = (58, 122)  # where each family stands until its house is ready
ACTIONS = ('Set the supports', 'Raise the roof', 'Bring them home', '')
TIMES = dict(slip=1300, lean=1600, prop=900, roof=900, home=2200)

CHIP = pg.Rect(424, 551, 44, 30)  # the number being carried, in the bottom bar


def support_rect(i):
    return pg.Rect(250+i*44, 448, 34, 72)


def house_rect(h):
    return pg.Rect(CENTERS[h]-HALF[h], 120, 2*HALF[h], 280)


def extra_rect(h, i):
    """Parts with nowhere to go lie beside the house."""
    return pg.Rect(CENTERS[h]+HALF[h]+12+(i % 6)*15, 330+(i//6)*20, 14, 18)


def roof_rows(need):
    """How many shingles go in each row, longest at the bottom."""
    k = 3 if need < 8 else 4 if need < 12 else 5
    ideal = [need*2*(k-r)/(k*(k+1)) for r in range(k)]
    rows = [max(1, int(n)) for n in ideal]
    for r in sorted(range(k), key=lambda r: rows[r]-ideal[r])[:need-sum(rows)]:
        rows[r] += 1
    return rows


def shingle_rect(h, i, need):
    if i >= need:
        return extra_rect(h, i-need)
    rows, row = roof_rows(need), 0
    while i >= rows[row]:
        i -= rows[row]
        row += 1
    tall = 66/len(rows)
    across = (2*HALF[h]+16)*(1-row/len(rows))
    w = across/rows[row]
    return pg.Rect(round(CENTERS[h]-across/2+w*i)+1, round(200-tall*(row+1)),
                   round(w)-2, round(tall)-1)


def rung_rect(h, i, need):
    """Rungs count up from the deck."""
    if i >= need:
        return extra_rect(h, i-need)
    gap = 88/need
    return pg.Rect(CENTERS[h]-19, round(394-(i+1)*gap), 38, min(8, round(gap)-1))


class Homes(Piles):
    name = 'homes'
    back = 'boardwalk'
    last = 6
    start = (186, DECK)
    times = TIMES
    proud = ('roof', 'home')
    rack_at = 212, 462
    rack_room = 290
    misses = ('slip',)

    def __init__(self):
        super().__init__()
        self.stages = [SUPPORTS, SUPPORTS]
        self.target = PIP
        self.carry = 0
        self.tries = [0, 0]
        self.last_carry = None
        self.laid = [False, False]  # ladders that are mended
        self.leading = False
        self.families = list(WAITING)

    def unopened(self):
        return [f'{k}{h}' for h in (PIP, ROPE) for k, s in (('roof', ROOF), ('ladder', FAMILY))
                if self.stages[h] < s or self.stages[h] == s and (h != self.target or self.untouched)
                and not (s == FAMILY and self.laid[h])]

    def record(self):
        return dict(stages=self.stages, target=self.target, tries=self.tries,
                    placed=self.placed, laid=self.laid, levels=self.levels, last_try=self.last_try)

    @property
    def job(self):
        if self.stage == ROOF:
            return self.roof(self.target)
        if self.stage == FAMILY and not self.laid[self.target]:
            return self.ladder(self.target)

    def roof(self, h):
        return self.pick(f'roof{h}', ROOFS[h][self.variant], 7+h)

    def ladder(self, h):  # more than 12 rungs would be too close to count
        return self.pick(f'ladder{h}', LADDERS[h][self.variant], 9+h, 12)

    def missed(self):
        super().missed()
        self.tries[self.target] += 1

    @property
    def standing(self):
        return STANDING[self.variant]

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
        laid = data.get('laid', [False, False])
        if not isinstance(laid, list) or len(laid) != 2 or not all(type(v) is bool for v in laid):
            raise ValueError
        self.laid = laid.copy()
        self.step = sum(stages)
        self.restore_levels(data)
        for h in (PIP, ROPE):  # older saves did not say
            if stages[h] > ROOF:
                self.levels.setdefault(f'roof{h}', 0)
            if laid[h] or stages[h] == HOME:
                self.levels.setdefault(f'ladder{h}', 0)
        self.restore_piles(data)
        self.move_on()

    def move_on(self):
        """Once a family is in, turn to the house that still needs work."""
        if self.stage == HOME and self.stages[1-self.target] < HOME:
            self.target = 1-self.target
            self.clear()

    @property
    def stage(self):
        return self.stages[self.target]

    @property
    def missing(self):
        return FULL[self.target]-self.standing[self.target]

    @property
    def stock(self):
        """Supports still on the deck, including those being carried."""
        return STOCK-sum(FULL[h]-self.standing[h] for h in (PIP, ROPE) if self.stages[h] > SUPPORTS)

    @property
    def carry_tested(self):
        return self.carry > 0 and self.last_carry == (self.target, self.carry)

    @property
    def spot(self):
        return SPOTS[self.target]

    @property
    def cause(self):
        x = CENTERS[self.target]
        return {SUPPORTS: (x+30, 340), ROOF: (x, 150), FAMILY: (WAITING[self.target], 350),
                HOME: (x, 240)}[self.stage]

    def enter(self, g):
        self.carry, self.leading, self.last_carry = 0, False, None
        self.families = list(WAITING)
        super().enter(g)

    def select(self, g, h):
        """Either house may come first. Changing your mind is free."""
        if self.phase == 'roam' and h != self.target and self.stages[h] < HOME:
            self.target, self.carry = h, 0
            self.clear()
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
        if self.phase == 'roam' and self.step < self.last and self.stage == FAMILY and not self.job:
            self.leading = False
            self.destination = self.families[self.target]+46, DECK

    def finish(self, g, phase, cue):
        self.stages[self.target] += 1
        super().finish(g, phase, cue)

    def work(self, g):
        self.facing = 2
        if self.step == self.last:
            g.sites['ferry'].enter(g)
        elif self.stage == SUPPORTS:
            if not self.carry:
                self.ask_for_hint()
            elif self.carry == self.missing:
                self.carry, self.last_carry = 0, None
                self.skill.solved(self.problem)
                self.finish(g, 'prop', 'wood')
            else:
                if not self.carry_tested:
                    self.missed()
                    self.last_carry = self.target, self.carry
                self.begin('lean')
                g.cue('miss')
                g.save()
        elif self.job:
            if self.fits(g, 'slip'):
                self.clear()
                if self.stage == ROOF:
                    self.finish(g, 'roof', 'wood')
                else:
                    self.laid[self.target] = True
                    g.cue('wood')
                    g.save()
                    self.visit()  # straight on to fetch the family
        elif not self.leading:
            self.leading = self.working = True
            self.destination = self.spot
        else:
            self.leading = False
            self.finish(g, 'home', 'chime')

    def choose_key(self, g, k):
        if k == pg.K_TAB:
            self.select(g, 1-self.target)
        elif self.job:
            super().choose_key(g, k)
        elif k == pg.K_BACKSPACE:
            self.take(g, self.carry-1)
        elif pg.K_0 <= k <= pg.K_9:
            self.take(g, k-pg.K_0)

    def place_at(self, p):
        rect = shingle_rect if self.stage == ROOF else rung_rect
        for i in range(max(self.job.need, self.total)):
            if rect(self.target, i, self.job.need).inflate(2, 4).collidepoint(p):
                return i

    def choose_click(self, g, p):
        if super().choose_click(g, p):
            return True
        if self.step < self.last and self.stage == SUPPORTS:
            if self.carry and CHIP.inflate(8, 10).collidepoint(p):
                self.take(g, 0)
                return True
            for i in range(self.stock):
                if support_rect(i).inflate(8, 16).collidepoint(p):
                    self.take(g, i if i < self.carry else i+1)  # up to the one clicked
                    return True
        for h in (PIP, ROPE):
            if house_rect(h).collidepoint(p) and self.stages[h] < HOME:
                if h == self.target and self.job:
                    self.nudge()
                elif h == self.target:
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
