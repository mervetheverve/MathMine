"""World 2, the Crystal Caverns: the first two problems, in simple shapes.

State and clock only; caverns_art.py draws it. The ground truth is
docs/Worlds-2-4-Logic-Design.md (section 2 and "First playtest and stop
condition"): build the overflow gate and the mooring, then stop for a playtest
before the rest of the caves.

1. The overflow gate. Streams pour from the upper pool and flood the shelf. The
   pump wheel takes only some of them. The child works out how many to divert
   into the sinkhole: start − ? = left. Too few and the extra flood the shelf;
   too many and the wheel can't turn.
2. The mooring. The ferry rides out on its line. The winch drum holds a set
   number of marks of rope. The child works out where the ferry will stop and
   puts the boarding plank there: start − take = ?.
"""
from math import pi, sin

import pygame as pg

from .takeaway import Sub, TakeAway

GATE, MOOR, DONE = range(3)
PROBLEMS = {
    GATE: ('gate', 0, (Sub(10, 6, 'stream', 'take'), Sub(9, 5, 'stream', 'take'),
                       Sub(10, 7, 'stream', 'take'))),
    MOOR: ('moor', 1, (Sub(9, 5, 'mark', 'left'), Sub(8, 3, 'mark', 'left'),
                       Sub(10, 4, 'mark', 'left')))}
MISS = {GATE: ('flood', 'dry'), MOOR: ('splash',)}
TIMES = dict(flood=2600, dry=2400, drain=3200, splash=2600, moor=3000)
RESULTS = {GATE: ('drain', 'chime'), MOOR: ('moor', 'wood')}
ACTIONS = ('Set the shutters', 'Reel in the ferry', 'More caves soon')
TITLES = ('Divert streams from the wheel', 'Bring the ferry in to the shelf',
          'The ferry is moored!')

POOL = 236, 560        # left and right ends of the upper pool's lip
LIP, CHANNEL = 118, 246  # heights of the pool's lip and of the channel under it
SINK = 160, 300        # the sinkhole the diverted streams drop into
WHEEL = 662, 286       # the pump wheel at the end of the channel
SHELF = 470            # where the dry shelf starts, at the right
POST = 500, 420        # the mooring post on the shelf
WATER = 452            # river surface


def stream_x(i, start):
    """Where stream i falls from the lip."""
    return round(POOL[0]+(i+.5)*(POOL[1]-POOL[0])/start)


def mark_x(i, start):
    """Mark i on the mooring line, counted out from the post. Mark 0 is the post."""
    return round(POST[0]-i*(POST[0]-110)/start)


class Caverns(TakeAway):
    name = 'caverns'
    back = 'ferry'
    last = DONE
    start = (120, 424)
    times = TIMES
    causes = ((400, 150), (300, 470), (620, 380))
    proud = ('drain', 'moor')
    misses = ('flood', 'dry', 'splash')

    def problem_at(self, step):
        return PROBLEMS.get(step)

    def progress(self, phase):
        return min(1, self.age/TIMES[phase]) if self.phase == phase else 1

    @property
    def tried(self):
        """The number that was just tested, while its result plays."""
        return self.last_try if self.phase in self.misses else None

    @property
    def ferry_mark(self):
        """How far out the ferry rides, in marks from the post."""
        sub = self.sub_at(MOOR)
        if self.phase == 'moor':
            return sub.start-sub.take*sin(pi/2*self.progress('moor'))
        if self.phase == 'splash':  # it stops where the winch says, then drifts out again
            return sub.start-sub.take*sin(pi*self.progress('splash'))
        return sub.left if self.step > MOOR else sub.start

    def sub_at(self, step):
        return self.pick(step)

    @property
    def aboard(self):
        return self.step <= MOOR

    @property
    def spot(self):
        if self.step == GATE:
            return 150, 424    # the shutter lever, reached from the deck
        if self.step == MOOR:
            return 170, 424    # the winch is worked from the deck too
        return 620, 424

    def ground(self, x, y):
        if self.aboard:  # the shelf is flooded or out of reach until the ferry is moored
            return max(60, min(180, x)), max(410, min(428, y))
        return max(SHELF+20, min(755, x)), max(404, min(428, y))

    def work(self, g):
        self.facing = 0
        if self.step == DONE:
            self.leave(g)
            return
        sub = self.sub
        miss = MISS[self.step][0]
        if self.step == GATE and self.choice is not None and self.choice > sub.take:
            miss = 'dry'
        if self.check(g, miss):
            self.finish(g, *RESULTS[self.step])

    def update(self, g, dt, direction):
        super().update(g, dt, direction)
        if self.phase in ('moor', 'splash'):  # the hero rides the ferry in
            self.pos = (mark_x(self.ferry_mark, self.sub_at(MOOR).start)+40, 424)
        if self.step == DONE and self.phase == 'roam' and self.pos[0] < SHELF:
            self.pos = (SHELF+50, 424)  # stepped over the plank onto the shelf
