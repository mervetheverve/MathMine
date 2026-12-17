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


def chip_rect(i, start=0):
    """The chosen numbers in the bottom bar."""
    return pg.Rect((324 if start else 298)+i*48, 551, 36, 30)


class Piles(Site):
    rack_at = 14, 290
    misses = ()  # phases that show a wrong try

    def __init__(self):
        super().__init__()
        self.placed = []      # pile numbers, in the order they were chosen
        self.last_try = None

    @property
    def job(self):
        """The Job to solve now, or None."""

    def missed(self):
        """Count one new wrong try."""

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

    def rack_rect(self, i):
        """Parts lie side by side, so a pile's width is its quantity."""
        x, y = self.rack_at
        return pg.Rect(x+sum(n*15+18 for n in self.job.rack[:i]), y, self.job.rack[i]*15+10, 46)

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
