"""Courtyard progression and animation clock. The bridge owns the checkpoint."""
from math import hypot
from dataclasses import dataclass
import pygame as pg


@dataclass(frozen=True)
class Puzzle:
    title: str
    start: int
    goal: int
    choices: tuple

    @property
    def answer(self):
        return abs(self.start - self.goal)

    def result(self, choice):
        return self.start + choice if self.goal > self.start else self.start - choice


TREE, MILL, CASTLE = range(3)
TASKS = (
    (Puzzle('Plant 6 seeds', 2, 6, (3, 4, 5)),
     Puzzle('Light 8 windows', 5, 8, (3, 4, 2))),
    (Puzzle('Leave 5 drops in the pool', 8, 5, (2, 4, 3)),
     Puzzle('Leave 6 drops for the wheel', 10, 6, (4, 3, 5))),
    (Puzzle('Light 10 gate lanterns', 6, 10, (3, 5, 4)),
     Puzzle('Gather 12 stars', 7, 12, (4, 5, 6))),
)
NAMES = ('Treehouse', 'Watermill', 'Castle')
SPOTS = ((192, 381), (574, 365), (333, 372))
LABELS = ((126, 290), (636, 323), (400, 270))
RETURN = pg.Rect(14, 14, 114, 44)
COURT_PAUSE = pg.Rect(745, 12, 46, 44)
ACTION = pg.Rect(233, 530, 334, 54)
CLOSE = pg.Rect(724, 435, 54, 50)


def answer_rect(i):
    return pg.Rect(438 + 94*i, 488, 78, 74)


def label_rect(i):
    return pg.Rect(0,0,158,48).move(LABELS[i][0]-79,LABELS[i][1]-24)


class Court:
    def __init__(self):
        self.levels = [0,0,0]
        self.misses = [0,0,0]
        self.hatched = False
        self.pos = (400, 463)
        self.destination = None
        self.facing = 1
        self.phase = 'roam'
        self.site = None
        self.now = self.began = 0
        self.focus = 0
        self.walking = False
        self.failed = None
        self.missed = [None,None,None]  # last wrong choice at each site
        self.locked_until = 0
        self.arrival = 0
        self.dropped = False
        self.dragon = (492, 376)
        self.beetle = (345, 417)

    def record(self):
        return dict(levels=self.levels, misses=self.misses, missed=self.missed,
                    hatched=self.hatched)

    def restore(self, data):
        if not isinstance(data, dict):
            raise ValueError
        for name in ('levels','misses'):
            values = data.get(name, [0,0,0])
            if not isinstance(values,list) or len(values)!=3 or any(
                    type(n) is not int or not 0 <= n <= 2 for n in values):
                raise ValueError
            setattr(self,name,values.copy())
        if self.levels[CASTLE] and not self.unlocked:
            raise ValueError
        missed = data.get('missed')
        for site in range(3):
            choice = missed[site] if isinstance(missed,list) and len(missed) == 3 else None
            if type(choice) is int and 0 <= choice <= 2 and self.misses[site]:
                self.missed[site] = choice
            else:
                self.misses[site] = 0  # never hold a miss the child cannot see
        self.hatched = bool(data.get('hatched')) and self.complete

    @property
    def unlocked(self):
        return self.levels[TREE] == self.levels[MILL] == 2

    @property
    def complete(self):
        return self.levels[CASTLE] == 2

    @property
    def task(self):
        return TASKS[self.site][self.levels[self.site]]

    @property
    def age(self):
        return self.now-self.began

    def enter(self, g):
        self.phase = 'roam'
        self.destination = self.site = self.failed = None
        self.arrival = self.now
        self.pos = (400,463)
        self.beetle, self.dragon = (346,410), (477,435)
        self.facing = 2
        g.enter('kingdom')
        g.save()

    def leave(self, g):
        g.enter('field')
        g.save()

    def begin(self, phase):
        self.phase, self.began = phase, self.now
        self.destination = self.failed = None
        self.focus = 0

    def visit(self, site):
        if self.phase != 'roam':
            return
        if site == CASTLE and not self.unlocked:
            self.locked_until = self.now+2300
            return
        self.site = site
        self.destination = SPOTS[site]

    @property
    def next_site(self):
        if self.unlocked:
            return CASTLE
        available = [i for i in (TREE,MILL) if self.levels[i] < 2]
        return min(available,key=lambda i: abs(self.pos[0]-SPOTS[i][0]))

    def interact(self,g):
        self.facing = 2
        if self.site == CASTLE and self.complete:
            if self.hatched:
                self.begin('festival')
                g.cue('festival')
            else:
                self.begin('egg')
                g.cue('chime')
        elif self.levels[self.site] == 2:
            self.begin('bloom')
            g.cue('chime')
        else:
            self.begin('puzzle')
            self.failed = self.missed[self.site]  # keep the warning on show
            g.cue('select')

    def answer(self,g,i):
        if self.phase != 'puzzle' or self.failed == i:
            return
        self.focus = i
        site = self.site
        if self.task.choices[i] != self.task.answer:
            self.failed = self.missed[site] = i
            self.misses[site] = min(2,self.misses[site]+1)
            if self.misses[site] == 2 and self.levels[site]:
                # Only the unfinished local stage unbuilds. Other sites are safe.
                self.levels[site] -= 1
                self.misses[site], self.missed[site] = 0, None
                self.dropped = True
                self.begin('reveal')
                g.cue('loose')
            else:
                g.cue('miss')
        else:
            self.levels[site] += 1
            self.misses[site], self.missed[site] = 0, None
            self.dropped = False
            self.begin('reveal')
            g.cue('chime')
        g.save()

    def hatch(self, g):
        if self.phase != 'egg':
            return
        self.hatched = True
        self.begin('hatching')
        self.dragon = (451,367)
        g.cue('wood')
        g.save()

    def back(self,g):
        if self.phase in ('puzzle','egg'):
            self.begin('roam')
        elif self.phase == 'roam':
            self.leave(g)

    def key(self,g,k):
        if k == pg.K_ESCAPE:
            if self.phase == 'puzzle':
                self.back(g)
            else:
                g.previous, g.mode, g.focus = 'kingdom','pause',0
            return
        action = k in (pg.K_SPACE,pg.K_RETURN,pg.K_e)
        if self.phase == 'roam':
            if k in (pg.K_b,pg.K_BACKSPACE):
                self.leave(g)
            elif pg.K_1 <= k <= pg.K_3:
                self.visit(k-pg.K_1)
            elif action:
                self.visit(self.next_site)
        elif self.phase == 'puzzle':
            if k in (pg.K_LEFT,pg.K_RIGHT,pg.K_TAB):
                self.focus = (self.focus+(-1 if k == pg.K_LEFT else 1))%3
            elif k-pg.K_0 in self.task.choices:
                self.answer(g,self.task.choices.index(k-pg.K_0))
            elif action:
                self.answer(g,self.focus)
        elif self.phase == 'egg' and action:
            self.hatch(g)

    def click(self,g,p):
        x,y = p
        if self.phase in ('egg','roam') and COURT_PAUSE.collidepoint(p):
            return self.key(g,pg.K_ESCAPE)
        if self.phase == 'puzzle':
            if CLOSE.collidepoint(p):
                self.back(g)
            for i in range(3):
                if answer_rect(i).collidepoint(p):
                    self.answer(g,i)
            return
        if self.phase == 'egg':
            if ACTION.collidepoint(p) or hypot(x-451,y-331)<52:
                self.hatch(g)
            return
        if self.phase != 'roam':
            return
        if RETURN.collidepoint(p):
            self.leave(g)
        elif ACTION.collidepoint(p):
            self.visit(self.next_site)
        elif label_rect(MILL).collidepoint(p):
            self.visit(MILL)
        elif x<232 and y<335:
            self.visit(TREE)
        elif x>583 and y<355:
            self.visit(MILL)
        elif 232<=x<=583 and y<315:
            self.visit(CASTLE)
        else:
            self.site = None
            self.destination = (max(96,min(x,589)),max(336,min(y,482)))

    def update(self,g,dt,direction):
        self.now += dt
        self.walking = self.phase == 'roam' and direction is not None
        if self.phase == 'roam':
            if self.walking:
                # Keys move the hero only while held. Clicks set a destination.
                dx,dy = ((1,0),(0,1),(0,-1),(-1,0))[direction]
                self.site = self.destination = None
                self.facing = direction
                self.pos = (min(589,max(96,self.pos[0]+dx*.235*dt)),
                            min(482,max(336,self.pos[1]+dy*.235*dt)))
            if self.destination:
                dx, dy = (b-a for a,b in zip(self.pos,self.destination))
                self.facing = (0 if dx>0 else 3) if abs(dx)>abs(dy) else (1 if dy>0 else 2)
                dist = hypot(dx,dy)
                if dist <= dt*.235:
                    self.pos = self.destination
                    self.destination = None
                    if self.site is not None:
                        self.interact(g)
                else:
                    self.pos = self.pos[0]+dx*.235*dt/dist, self.pos[1]+dy*.235*dt/dist
        elif self.phase == 'reveal':
            duration = 1050 if self.dropped else 2100 if self.levels[self.site]==2 else 1350
            if self.age >= (180 if g.reduced else duration):
                if self.levels[self.site] < 2:
                    self.begin('puzzle')
                elif self.complete:
                    self.interact(g)
                else:
                    self.begin('roam')
        elif self.phase == 'hatching':
            if self.age >= (220 if g.reduced else 2720):
                self.begin('festival')
                g.cue('festival')
        elif self.phase in ('festival','bloom'):
            if self.age >= (500 if g.reduced else 4800 if self.phase=='festival' else 1600):
                self.begin('roam')
        x,y = self.pos
        follow = 1 if g.reduced else 1-0.001**(dt/1000)
        self.beetle = tuple(a+follow*(b-a) for a,b in zip(self.beetle,(x-57,y-60)))
        if self.hatched and self.phase != 'hatching':
            self.dragon = tuple(a+follow*(b-a) for a,b in zip(self.dragon,(x+92,y-5)))

