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
        self.misses = {}  # wrong tries at each unfinished problem

    @property
    def slips(self):
        return sum(self.misses.values())

    def record(self):
        return dict(level=self.level, streak=self.streak, misses=self.misses.copy())

    def restore(self, data):
        misses = data.get('misses', {}) if isinstance(data, dict) else None
        if not isinstance(data, dict) or not whole(data.get('level', 0), TOP_LEVEL+1) or not whole(
                data.get('streak', 0), 10**6) or not isinstance(misses, dict) or not all(
                isinstance(k, str) and whole(v, 10**6) for k, v in misses.items()):
            raise ValueError
        self.level, self.streak = data.get('level', 0), data.get('streak', 0)
        self.misses = misses.copy()  # older saves kept one count for every problem: drop it

    def slip(self, problem=''):
        self.misses[problem] = self.misses.get(problem, 0)+1
        self.streak = 0

    def solved(self, problem=''):
        """Right first time makes the sums grow. Two or more misses make them shrink.

        Misses count only against the problem they were made on, so leaving one house
        for the other cannot lower the level (an audit finding).
        """
        slips = self.misses.pop(problem, 0)
        if not slips:
            self.streak += 1
            if self.streak >= STREAK:
                self.level, self.streak = min(TOP_LEVEL, self.level+1), 0
        elif slips > 1:
            self.level = max(0, self.level-1)

    def ease(self):
        """A new game starts a little easier than the last one ended."""
        self.level, self.streak, self.misses = max(0, self.level-1), 0, {}


def rack_for(keep, near, need, turn):
    """Four different piles: the ones that fit and some close to them."""
    rack = list(keep)
    for n in (*near, *range(2, 10)):
        if len(rack) < 4 and 1 <= n <= 9 and n not in rack and n != need:
            rack.append(n)
    turn %= 4
    return tuple(rack[turn:]+rack[:turn])


def harder(job, level, order, variant, most, avoid=None):
    """The same kind of job with bigger piles. order tells the problems apart.

    The child always joins two piles, as at level 0, and the piles never shrink
    as the level rises. When some are already in, those stay and the two piles
    add on top (the audit found levels 1 to 3 had turned into one-pile picks).
    """
    # Keep the start as it is, so the targets differ from problem to problem. Squeezing
    # the start instead once made every problem 2 + ? + ? = 16.
    for start in dict.fromkeys((job.start, min(job.start, 2), min(job.start, 1))):
        for lv in range(level, 0, -1):
            facts = [f for f in FACTS[lv]
                     if start+sum(f) <= most and (job.start or sum(f) >= job.need)
                     and (start, start+sum(f)) != avoid]  # never the sum just before
            if facts:
                break
        if facts:
            break
    else:
        return job
    a, b = facts[(order+variant*3) % len(facts)]
    return Job(start+a+b, rack_for((a, b), (b+1, a-1, a+1, b-1), start+a+b, order+variant),
               job.part, start)


SMALLEST = 8  # px for one part in a pile, so the parts can still be counted


def fit(rack, room):
    """Rows and part width for a row of piles. Big piles go onto two rows before they squeeze."""
    one = (room-18*len(rack))/sum(rack)
    if one >= 12:
        return 1, min(15, one)
    return 2, min(15, (room-18*len(rack))/sum((n+1)//2 for n in rack))


def spread(job, seed, room=306):
    """Up to two more piles that do not fit, one small and one big, so the child has to think.

    Gabe found the piles on offer always added up to the answer. A new pile is never
    the whole answer by itself, and is left out if the parts would get too narrow to count.
    """
    rack = list(job.rack)
    for half in ((1, 2, 3, 4), (5, 6, 7, 8, 9), range(1, 10), range(1, 10)):
        free = [n for n in half if n not in rack and n != job.need-job.start]
        free = [n for n in free if fit(rack+[n], room)[1] >= SMALLEST]
        if free and len(rack) < 6:
            rack.insert((seed*3+len(rack)) % (len(rack)+1), free[seed % len(free)])
    return Job(job.need, tuple(rack), job.part, job.start)


BUSY = 4  # this many chosen numbers or more take the whole bar


def chip_rect(i, start=0, chosen=0):
    """The chosen numbers in the bottom bar, clear of the button however many there are."""
    left = (324 if start else 298) if chosen < BUSY else (88 if start else 40)
    return pg.Rect(left+i*48, 551, 36, 30)


class Piles(Site):
    rack_at = 14, 290
    rack_room = 306  # widest the row of piles may be
    misses = ()  # phases that show a wrong try

    def __init__(self):
        super().__init__()
        self.placed = []      # pile numbers, in the order they were chosen
        self.last_try = None
        self.skill = Skill()  # the scene shares one between its sites
        self.levels = {}      # level each problem was first worked on at, so it never changes
        self.opening = False  # only working on a problem may set its level

    def pick(self, key, job, order, most=16, before=None):
        """The job at the level this problem was met at, never the same sum as the one before."""
        # Loading a save or drawing a later step must not fix a level (engine review P0).
        level = (self.levels.setdefault if self.opening else self.levels.get)(key, self.skill.level)
        if level:
            job = harder(job, level, order, self.variant, most,
                         (before.start, before.need) if before else None)
        return spread(job, order+self.variant*7, self.rack_room) if job else job

    def open_problem(self):
        """The child has started on the problem in front of them: fix its level now."""
        self.opening = True
        try:
            return self.job
        finally:
            self.opening = False

    def unopened(self):
        """Keys of problems not started yet. Older saves fixed their levels too early."""
        return ()

    @property
    def untouched(self):
        """Nothing has been tried on the problem in front of the child yet."""
        return not self.placed and self.last_try is None

    def restore_levels(self, data):
        levels = data.get('levels', {})
        if not isinstance(levels, dict) or not all(
                whole(v, TOP_LEVEL+1) for v in levels.values()):
            raise ValueError
        self.levels = levels.copy()

    def forget_unopened(self):
        for key in self.unopened():
            self.levels.pop(key, None)

    @property
    def problem(self):
        """Names the problem being worked on, so its misses stay with it."""
        return f"{type(self).__name__}:{self.step}:{getattr(self, 'target', '')}:{self.job}"

    @property
    def job(self):
        """The Job to solve now, or None."""

    def missed(self):
        """Count one new wrong try."""
        self.skill.slip(self.problem)

    def restore_piles(self, data):
        placed = data.get('placed', [])
        last = data.get('last_try')
        piles = len(self.job.rack) if self.job else 0
        if not isinstance(placed, list) or not all(whole(n, piles) for n in placed) or len(
                set(placed)) != len(placed):
            raise ValueError
        if last is not None and (not isinstance(last, list) or not all(
                whole(n, piles) for n in last) or last != sorted(set(last))):
            raise ValueError
        self.placed, self.last_try = placed.copy(), last  # a reload never counts a miss twice
        self.forget_unopened()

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
        """Width of one part. Big piles go onto two rows, then squeeze up to fit."""
        return fit(self.job.rack, self.rack_room)[1]

    @property
    def rows(self):
        return fit(self.job.rack, self.rack_room)[0]

    def rack_rect(self, i):
        """Parts lie side by side, so a pile's width is its quantity."""
        x, y = self.rack_at
        cols = [-(-n//self.rows) for n in self.job.rack]
        left = x+sum(n*self.unit+18 for n in cols[:i])
        return pg.Rect(round(left), y, round(cols[i]*self.unit)+10, 46)

    def clear(self):
        self.placed, self.last_try = [], None

    def helpful(self):
        """Unused piles that can be part of a right answer together with the ones chosen."""
        free = [i for i in range(len(self.job.rack)) if i not in self.placed]
        short = self.job.need-self.total

        def sums(piles):
            made = {0}
            for i in piles:
                made |= {n+self.job.rack[i] for n in made}
            return made
        return [i for i in free if short-self.job.rack[i] in sums(j for j in free if j != i)]

    def toggle(self, g, i):
        """Put a pile in place or take it back. This is never a mistake."""
        if self.phase != 'roam' or not self.job:
            return
        self.open_problem()
        if i in self.placed:
            self.placed.remove(i)
        else:
            self.placed.append(i)
        g.cue('select')
        g.save()

    def fits(self, g, miss):
        """Test the piles. A wrong try plays the miss phase and changes nothing else."""
        self.open_problem()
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
            self.skill.solved(self.problem)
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
            if chip_rect(i, self.job.start, len(self.groups)).inflate(8, 10).collidepoint(p):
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
