"""Subtraction for World 2: pick a number first, then see the machine act.

The ground truth is docs/Worlds-2-4-Logic-Design.md. A problem shows its whole
start on screen, the child picks one number (how many to take away, or how many
are left), and nothing on the scene moves until the button is pressed. So the
answer can't be found by counting down while choosing.
"""
from typing import NamedTuple

import pygame as pg

from .piles import TOP_LEVEL
from .site import Site, whole

MOST = 16  # the biggest start that still fits and can be counted


class Sub(NamedTuple):
    start: int    # what is there at the beginning
    take: int     # how many go away
    part: str     # what one of them is called
    ask: str      # 'take' (start − ? = left) or 'left' (start − take = ?)

    @property
    def left(self):
        return self.start-self.take

    @property
    def answer(self):
        return self.take if self.ask == 'take' else self.left

    def parts(self, n=2):
        return self.part+('' if n == 1 else 's')


# Facts past level 0, as (start, take). Level 1 stays in the teens without crossing ten,
# level 2 crosses ten with a small take, level 3 crosses ten with a big take.
FACTS = {1: ((13, 2), (14, 3), (15, 4), (16, 5), (12, 1), (15, 3), (16, 4), (14, 2), (13, 1)),
         2: ((11, 3), (12, 4), (13, 5), (11, 2), (12, 3), (13, 4), (14, 5), (12, 5), (11, 4)),
         3: ((15, 7), (16, 8), (14, 7), (16, 9), (15, 8), (13, 8), (14, 9), (16, 7), (15, 9),
             (13, 7), (14, 6))}


def crosses_ten(start, take):
    return start > 10 and start-take < 10


def harder(sub, level, order, variant, avoid=None):
    """The same question with numbers for this level, never the sum just before."""
    facts = [f for f in FACTS[level] if (f[0], f[0]-f[1]) != avoid]
    start, take = facts[(order*2+variant*3) % len(facts)]
    return Sub(start, take, sub.part, sub.ask)


class TakeAway(Site):
    """A site whose problems are subtractions answered with one number."""
    misses = ()  # phases that show a wrong try

    def __init__(self):
        super().__init__()
        self.choice = None      # the number picked, or None
        self.typed = ''         # digits typed so far, so 12 can be keyed in
        self.last_try = None    # the last wrong answer, so a reload never counts it twice
        self.levels = {}        # level each problem was first worked on at
        self.opening = False
        self.tries = {}         # wrong tries at each problem, by key
        from .piles import Skill
        self.skill = Skill()    # the scene shares its subtraction skill with every cave

    # Each site says which problems it has.
    def problem_at(self, step):
        """(key, order, level 0 Sub for each variant), or None if this step has no problem."""
        return None

    def pick(self, step):
        found = self.problem_at(step)
        if not found:
            return None
        key, order, base = found
        get = self.levels.setdefault if self.opening else self.levels.get
        level = get(key, self.skill.level)
        sub = base[self.variant]
        if not level:
            return sub
        before = self.pick(step-1) if step else None
        return harder(sub, level, order, self.variant,
                      (before.start, before.left) if before else None)

    @property
    def sub(self):
        """The problem in front of the child, or None."""
        return self.pick(self.step)

    @property
    def problem_key(self):
        found = self.problem_at(self.step)
        return found[0] if found else ''

    def open_problem(self):
        self.opening = True
        try:
            return self.sub
        finally:
            self.opening = False

    @property
    def choosing(self):
        return bool(self.sub) and self.phase in ('roam', *self.misses)

    @property
    def tested(self):
        """This same answer was just tried and did not work."""
        return self.choice is not None and self.choice == self.last_try

    @property
    def most(self):
        """The biggest number on offer: everything that is there."""
        return self.sub.start

    def choose(self, g, n):
        """Pick a number, or pick it again to take it back. Never a mistake."""
        if self.phase != 'roam' or not self.sub or not 0 <= n <= self.most:
            return
        self.open_problem()
        self.choice = None if self.choice == n else n
        g.cue('select')
        g.save()

    def choose_key(self, g, k):
        if not self.sub:
            return
        if k == pg.K_BACKSPACE:
            self.typed = ''
            if self.choice is not None:
                self.choose(g, self.choice)
        elif pg.K_0 <= k <= pg.K_9:
            digits = (self.typed+chr(k))[-2:]
            n = int(digits)
            if n > self.most:  # a second digit that makes too much starts again
                digits, n = chr(k), k-pg.K_0
            self.typed = digits
            if n != self.choice:
                self.choose(g, n)

    def number_rect(self, n):
        """The number buttons, 0 up to everything there is, in one row."""
        count = self.most+1
        wide = min(42, 700//count)
        left = 400-count*wide//2
        return pg.Rect(left+n*wide+2, 492, wide-4, 34)

    def choose_click(self, g, p):
        if not self.choosing:
            return False
        for n in range(self.most+1):
            if self.number_rect(n).collidepoint(p):
                self.choose(g, n)
                return True
        return False

    def check(self, g, miss):
        """Test the number. A wrong try plays its miss and changes nothing else."""
        sub = self.open_problem()
        self.typed = ''
        if self.choice is None:
            self.ask_for_hint()
            return False
        if self.choice != sub.answer:
            if not self.tested:
                self.skill.slip(f'{self.name}:{self.problem_key}')
                self.tries[self.problem_key] = self.tries.get(self.problem_key, 0)+1
                self.last_try = self.choice
            self.begin(miss)
            g.cue('miss')
            g.save()
            return False
        self.skill.solved(f'{self.name}:{self.problem_key}')
        self.choice = self.last_try = None
        return True

    def unopened(self):
        """Problems not started yet. Their levels are not fixed."""
        keys = [self.problem_at(s)[0] for s in range(self.last) if self.problem_at(s)]
        here = self.problem_key if self.choice is None and self.last_try is None else None
        later = [self.problem_at(s)[0] for s in range(self.step+1, self.last)
                 if self.problem_at(s)]
        return [k for k in keys if k == here or k in later]

    def record(self):
        return dict(step=self.step, choice=self.choice, last_try=self.last_try,
                    levels=self.levels, tries=self.tries)

    def restore(self, data):
        super().restore(data)
        levels, tries = data.get('levels', {}), data.get('tries', {})
        for values, limit in ((levels, TOP_LEVEL+1), (tries, 10**6)):
            if not isinstance(values, dict) or not all(
                    isinstance(k, str) and whole(v, limit) for k, v in values.items()):
                raise ValueError
        self.levels, self.tries = levels.copy(), tries.copy()
        most = self.sub.start if self.sub else 0
        for name in ('choice', 'last_try'):
            value = data.get(name)
            if value is not None and not whole(value, most+1):
                raise ValueError
            setattr(self, name, value)
        for key in self.unopened():
            self.levels.pop(key, None)
