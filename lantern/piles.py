"""Filling a build with piles of parts. State only.

Some places may be filled already. The child adds piles until the rest are.
Picking piles is free. Only the site's button tests them.
"""
from typing import NamedTuple
import pygame as pg
from .site import Site, whole


class Job(NamedTuple):
    need: int       # places in all
    rack: tuple     # the piles on offer
    part: str       # what one thing in a pile is called
    start: int = 0  # places filled before the child begins

    def parts(self, n=2):
        return self.part+('' if n == 1 else 'es' if self.part.endswith('sh') else 's')


# Sums for each level past the first. Level 0 is the hand-made set at each site.
# Level 1 makes 9 or 10, level 2 just crosses ten, level 3 crosses it with two big numbers.
FACTS = {1: ((6, 3), (7, 3), (5, 4), (8, 2), (6, 4), (7, 2)),
         2: ((8, 4), (9, 2), (7, 5), (8, 3), (9, 4), (7, 4), (8, 5), (9, 3), (7, 6)),
         3: ((7, 8), (8, 6), (9, 5), (9, 7), (6, 8), (9, 6), (8, 7), (5, 9))}
TOP_LEVEL = 3
STREAK = 2  # right first time, twice running, moves up a level


class Skill:
    """How hard the sums are for this player."""

    def __init__(self):
        self.level = self.streak = 0
        self.slips = 0  # wrong tries at the current problem

    def record(self):
        return dict(level=self.level, streak=self.streak, slips=self.slips)

    def restore(self, data):
        if not isinstance(data, dict) or not whole(data.get('level', 0), TOP_LEVEL+1) or not all(
                whole(data.get(k, 0), 10**6) for k in ('streak', 'slips')):
            raise ValueError
        self.level = data.get('level', 0)
        self.streak, self.slips = data.get('streak', 0), data.get('slips', 0)

    def slip(self):
        self.slips += 1
        self.streak = 0

    def solved(self):
        """Right first time makes the sums grow. Two or more misses make them shrink."""
        if not self.slips:
            self.streak += 1
            if self.streak >= STREAK:
                self.level, self.streak = min(TOP_LEVEL, self.level+1), 0
        elif self.slips > 1:
            self.level = max(0, self.level-1)
        self.slips = 0

    def ease(self):
        """A new game starts a little easier than the last one ended."""
        self.level, self.streak, self.slips = max(0, self.level-1), 0, 0


def rack_for(keep, near, need, turn):
    """Four different piles: the ones that fit and some close to them."""
    rack = list(keep)
    for n in (*near, *range(2, 10)):
        if len(rack) < 4 and 1 <= n <= 9 and n not in rack and n != need:
            rack.append(n)
    turn %= 4
    return tuple(rack[turn:]+rack[:turn])


def harder(job, level, order, variant, most):
    """The same kind of job with bigger numbers. order tells the problems apart."""
    facts = [f for f in FACTS[level] if sum(f) <= most] or [
        f for f in FACTS[level-1] if sum(f) <= most]
    a, b = facts[(order+variant*3) % len(facts)]
    if job.start:
        return Job(a+b, rack_for((b,), (b-1, b+1, b+2, b-2), a+b, order+variant), job.part, a)
    return Job(a+b, rack_for((a, b), (b+1, a-1, a+1, b-1), a+b, order+variant), job.part)


def spread(job, seed):
    """Two more piles that do not fit, one small and one big, so the child has to think.

    Gabe found the piles on offer always added up to the answer.
    """
    rack = list(job.rack)
    for half in ((1, 2, 3, 4), (5, 6, 7, 8, 9), range(1, 10), range(1, 10)):
        free = [n for n in half if n not in rack]
        if free and len(rack) < 6:
            rack.insert((seed*3+len(rack)) % (len(rack)+1), free[seed % len(free)])
    return Job(job.need, tuple(rack), job.part, job.start)


def chip_rect(i, start=0):
    """The chosen numbers in the bottom bar."""
    return pg.Rect((324 if start else 298)+i*48, 551, 36, 30)


class Piles(Site):
    rack_at = 14, 290
    rack_room = 306  # widest the row of piles may be
    misses = ()  # phases that show a wrong try

    def __init__(self):
        super().__init__()
        self.placed = []      # pile numbers, in the order they were chosen
        self.last_try = None
        self.skill = Skill()  # the scene shares one between its sites
        self.levels = {}      # level each problem was first shown at, so it never changes

    def pick(self, key, job, order, most=16):
        """The job at the level this problem was met at."""
        level = self.levels.setdefault(key, self.skill.level)
        job = harder(job, level, order, self.variant, most) if level else job
        return spread(job, order+self.variant*7) if job else job

    def restore_levels(self, data):
        levels = data.get('levels', {})
        if not isinstance(levels, dict) or not all(
                whole(v, TOP_LEVEL+1) for v in levels.values()):
            raise ValueError
        self.levels = levels.copy()

    @property
    def job(self):
        """The Job to solve now, or None."""

    def missed(self):
        """Count one new wrong try."""
        self.skill.slip()

    def restore_piles(self, data):
        placed = data.get('placed', [])
        piles = len(self.job.rack) if self.job else 0
        if not isinstance(placed, list) or not all(whole(n, piles) for n in placed) or len(
                set(placed)) != len(placed):
            raise ValueError
        self.placed = placed.copy()

    @property
    def groups(self):
        return [self.job.rack[i] for i in self.placed] if self.job else []

    @property
    def total(self):
        return self.job.start+sum(self.groups) if self.job else 0

    @property
    def owners(self):
        """The pile that filled each place, counting on from the ones already there."""
        return [i for i in self.placed for _ in range(self.job.rack[i])] if self.job else []

    @property
    def tested(self):
        """These same piles were just tested and did not fit."""
        return bool(self.placed) and self.last_try == sorted(self.placed)

    @property
    def choosing(self):
        return bool(self.job) and self.phase in ('roam', *self.misses)

    @property
    def unit(self):
        """Width of one part. Big piles squeeze up to fit."""
        return min(15, (self.rack_room-18*len(self.job.rack))/sum(self.job.rack))

    def rack_rect(self, i):
        """Parts lie side by side, so a pile's width is its quantity."""
        x, y = self.rack_at
        left = x+sum(n*self.unit+18 for n in self.job.rack[:i])
        return pg.Rect(round(left), y, round(self.job.rack[i]*self.unit)+10, 46)

    def clear(self):
        self.placed, self.last_try = [], None

    def toggle(self, g, i):
        """Put a pile in place or take it back. This is never a mistake."""
        if self.phase != 'roam' or not self.job:
            return
        if i in self.placed:
            self.placed.remove(i)
        else:
            self.placed.append(i)
        g.cue('select')
        g.save()

    def fits(self, g, miss):
        """Test the piles. A wrong try plays the miss phase and changes nothing else."""
        if not self.placed:
            self.ask_for_hint()
        elif self.total != self.job.need:
            if not self.tested:
                self.missed()
                self.last_try = sorted(self.placed)
            self.begin(miss)
            g.cue('miss')
            g.save()
        else:
            self.skill.solved()
            return True
        return False

    def choose_key(self, g, k):
        if not self.job:
            return
        if k == pg.K_BACKSPACE and self.placed:
            self.toggle(g, self.placed[-1])
        elif pg.K_1 <= k <= pg.K_9:
            # Keys name the number on a pile. Take a free one, else put one back.
            same = [i for i, n in enumerate(self.job.rack) if n == k-pg.K_0]
            free = [i for i in same if i not in self.placed]
            if same:
                self.toggle(g, (free or same[::-1])[0])

    def place_at(self, p):
        """Number of the place to fill at p, or None. Extra parts count on past the last."""

    def choose_click(self, g, p):
        if not self.job:
            return False
        for i, pile in enumerate(self.placed):
            if chip_rect(i, self.job.start).inflate(8, 10).collidepoint(p):
                self.toggle(g, pile)
                return True
        for i in range(len(self.job.rack)):
            if self.rack_rect(i).inflate(8, 10).collidepoint(p):
                self.toggle(g, i)
                return True
        place = self.place_at(p)
        if place is None:
            return False
        # A placed part goes back with its pile. An empty place shows what fits it.
        place -= self.job.start
        if 0 <= place < len(self.owners):
            self.toggle(g, self.owners[place])
        else:
            self.nudge()
        return True
