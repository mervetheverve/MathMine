"""The cave mouth in simple shapes: the overflow gate and the mooring.

Positions and timing come from caverns.py. Nothing here changes the game, and
nothing here asks for a problem's numbers except through m.sub_at, which never
fixes a level.
"""
from math import cos, pi, sin

from pygame.draw import circle, ellipse, line, polygon

from .art import GOLD, INK, IVORY, box, panel, star, text
from .caverns import (ACTIONS, DONE, GATE, LIP, MOOR, POOL, POST, SHELF, SINK, TITLES,
                      WATER, WHEEL, mark_x, stream_x)
from .site_art import actors, blink, frame, guide

ROCK, DEEP, CRYSTAL, CRYSTAL2 = '#3a3354', '#221d36', '#7fd8e6', '#b49cf0'
POOL_BLUE, FALL, FOAM, RED = '#3f8fc4', '#8fd3f4', '#dff4ff', '#d8674f'
TIMBER = '#b86f3d'


def backdrop(s, t):
    s.fill(DEEP)
    polygon(s, ROCK, [(0, 0), (800, 0), (800, 90), (700, 60), (600, 40), (200, 40), (90, 80),
                      (0, 130)])
    polygon(s, ROCK, [(0, 130), (60, 260), (40, 440), (0, 460)])
    polygon(s, ROCK, [(800, 90), (740, 220), (770, 430), (800, 440)])
    for i, (x, y) in enumerate(((70, 120), (120, 70), (690, 70), (740, 150), (40, 300),
                                (760, 300), (650, 40), (160, 50))):
        glow = (i+int(t/500)) % 4 == 0
        color = CRYSTAL if i % 2 else CRYSTAL2
        polygon(s, IVORY if glow else color, [(x, y-14), (x+7, y), (x, y+10), (x-7, y)])


def pool(s, m, t):
    """The upper pool and its lip, with every stream falling from it."""
    box(s, ROCK, (POOL[0]-30, LIP-14, POOL[1]-POOL[0]+60, 22), 6)
    box(s, POOL_BLUE, (POOL[0]-20, LIP-40, POOL[1]-POOL[0]+40, 30), 8)
    for x in range(POOL[0], POOL[1], 34):
        box(s, FOAM, (x+int(t*.05) % 20, LIP-30, 10, 2))


def shutters(m):
    """How many streams are diverted on screen now. Only a test or a finished gate moves them."""
    sub = m.sub_at(GATE)
    if m.step > GATE:
        return sub.take
    if m.phase in ('flood', 'dry') or m.tested:  # a wrong try stays on show until the number changes
        return m.last_try
    return 0


def streams(s, m, t):
    sub = m.sub_at(GATE)
    gone = shutters(m)
    for i in range(sub.start):
        x = stream_x(i, sub.start)
        diverted = i < gone
        if diverted:  # its shutter tips it into the gutter toward the sinkhole
            polygon(s, GOLD, [(x-12, LIP+10), (x+12, LIP+4), (x+12, LIP+10), (x-12, LIP+16)])
            box(s, FALL, (x-4, LIP+16, 8, 8))
        else:
            box(s, FALL, (x-4, LIP+8, 8, 246-LIP-8))
            for k in range(3):
                y = LIP+12+(int(t*.2)+k*40+i*17) % (246-LIP-20)
                box(s, FOAM, (x-2, y, 4, 8))
        box(s, INK, (x-14, LIP+2, 28, 6), 2)
    # The gutter under the lip runs to the sinkhole.
    if gone:
        line(s, FALL, (stream_x(gone-1, sub.start), LIP+22), (SINK[0]+20, SINK[1]-40), 6)
        line(s, FALL, (SINK[0]+20, SINK[1]-40), (SINK[0], SINK[1]-8), 6)
    ellipse(s, INK, (SINK[0]-40, SINK[1]-16, 80, 30))
    ellipse(s, '#110e1c', (SINK[0]-34, SINK[1]-11, 68, 20))


def channel(s, m, t):
    """The channel under the falls carries what is left to the wheel."""
    box(s, '#5b4a3b', (POOL[0]-30, 246, WHEEL[0]-POOL[0]-10, 18), 4)
    box(s, POOL_BLUE, (POOL[0]-26, 248, WHEEL[0]-POOL[0]-18, 10), 3)
    box(s, '#5b4a3b', (WHEEL[0]-58, 230, 24, 34), 4)  # the chute onto the wheel


def wheel(s, m, t):
    turning = m.step > GATE or m.phase in ('drain', 'flood')
    slow = m.phase == 'dry'
    # Water from the chute lands on the near side, so the wheel turns that way (against the clock).
    angle = (-t/400 if turning else .2*sin(t/300) if slow else 0)
    circle(s, INK, WHEEL, 52)
    circle(s, '#6f4a31', WHEEL, 48, 6)
    for i in range(4):
        a = angle+i*pi/2
        x, y = WHEEL[0]+44*cos(a), WHEEL[1]+44*sin(a)
        line(s, '#8c5a34', WHEEL, (x, y), 5)
        box(s, TIMBER, (x-12, y-9, 24, 18), 3)
    circle(s, GOLD, WHEEL, 9)
    if turning or slow:  # the chute pours onto the near paddles
        box(s, FALL, (WHEEL[0]-50, 252, 10 if turning else 4, 30))
    # The pump house beside it waits for World 2's next step.
    box(s, '#4b3a4e', (WHEEL[0]+58, WHEEL[1]-40, 70, 90), 6)
    box(s, INK, (WHEEL[0]+80, WHEEL[1]-10, 26, 26), 4)


def lever(s, m, t):
    """The shutter lever on the cave wall, linked up to the shutters by a chain."""
    x = 214
    line(s, '#8f8ca6', (x, 330), (POOL[0]-24, LIP+6), 2)
    box(s, INK, (x-6, 330, 12, 70), 3)
    lit = m.step == GATE and m.choice is not None and not m.tested and blink(m, t)
    tip = (x+22, 322) if m.step > GATE else (x-14, 324)
    line(s, INK, (x, 360), tip, 8)
    line(s, GOLD if lit else '#8f8ca6', (x, 360), tip, 4)


def shelf(s, m, t):
    """The ledge where everyone must stand. It floods until the gate is right."""
    polygon(s, ROCK, [(SHELF, 432), (800, 432), (800, 600), (SHELF-40, 600)])
    box(s, '#4a4166', (SHELF, 426, 330, 10), 3)
    flooded = m.step == GATE and m.phase not in ('drain', 'dry')
    if m.phase == 'drain':
        flooded = m.progress('drain') < .6
    if flooded:
        rise = 6*sin(t/250) if m.phase == 'flood' else 0
        box(s, POOL_BLUE, (SHELF-10, 396-rise, 340, 34+rise), 4)
        for x in range(SHELF, 790, 40):
            box(s, FOAM, (x+int(t*.06) % 30, 404-rise, 12, 3))
    # The mooring post and winch, with the marks the drum holds.
    sub = m.sub_at(MOOR)
    box(s, INK, (POST[0]-8, 378, 16, 56), 3)
    box(s, '#8c5a34', (POST[0]-5, 381, 10, 50))
    circle(s, INK, (POST[0]+40, 402), 22)
    circle(s, '#6f4a31', (POST[0]+40, 402), 18)
    text(s, sub.take, POST[0]+40, 400, 18, GOLD, True)


def river(s, t):
    box(s, '#2b5f8a', (0, WATER, 800, 600-WATER))
    for i in range(9):
        x = (i*97+t*.04) % 820-10
        box(s, '#4b86b5', (x, WATER+18+(i*23) % 60, 30, 3))


def line_marks(s, m, t):
    """The mooring line is a number line, counted out from the post."""
    if m.step < MOOR:
        return
    sub = m.sub_at(MOOR)
    boat = mark_x(m.ferry_mark, sub.start)
    line(s, '#e8d9b0', (POST[0], 404), (boat+70, WATER-12), 3)
    for i in range(1, sub.start+1):
        x = mark_x(i, sub.start)
        box(s, INK, (x-11, WATER+14, 22, 20), 4)
        box(s, '#c9b58a', (x-9, WATER+16, 18, 16), 3)
        text(s, i, x, WATER+23, 13, INK)
    # The walkway out from the shelf: the child's number, before anything moves.
    reach = m.choice if m.step == MOOR and m.choice is not None else (
        sub.left if m.step > MOOR else m.last_try if m.phase == 'splash' else None)
    if reach is not None:
        end = mark_x(reach, sub.start)
        box(s, INK, (end-4, WATER-10, POST[0]-end+8, 14), 3)
        box(s, GOLD if m.step == MOOR and m.phase == 'roam' else TIMBER,
            (end-2, WATER-8, POST[0]-end+4, 10), 2)
        for x in range(end+10, POST[0], 18):
            line(s, INK, (x, WATER-8), (x, WATER+1), 1)
    elif m.step == MOOR and blink(m, t):
        box(s, GOLD, (POST[0]-60, WATER-8, 56, 10), 2, 2)


def ferry(s, m, t):
    sub = m.sub_at(MOOR)
    x = mark_x(m.ferry_mark, sub.start)
    bob = 0 if not t else 2*sin(t/400)
    hull = [(x-80, WATER-18+bob), (x+72, WATER-18+bob), (x+56, WATER+10+bob),
            (x-64, WATER+10+bob)]
    polygon(s, INK, [(a-3, b-3) for a, b in hull[:2]]+[(a+3, b+3) for a, b in hull[2:]])
    polygon(s, '#9a6034', hull)
    for k in range(5):
        box(s, TIMBER, (x-62+k*25, WATER-12+bob, 20, 16), 2)
    # The millwright rides along with the crank from World 1.
    box(s, INK, (x-60, WATER-66+bob, 22, 48), 6)
    box(s, '#8f8ca6', (x-57, WATER-63+bob, 16, 42), 5)
    circle(s, IVORY, (x-49, WATER-76+bob), 11)


def keepers(s, t):
    """Two lanterns deep in the cave: the keepers are still trapped."""
    for i, x in enumerate((676, 712)):
        glow = 4 if not t else 4+2*sin(t/300+i)
        circle(s, GOLD, (x, 176), round(6+glow))
        circle(s, IVORY, (x, 176), 4)


def draw(s, g, painter):
    m = g.caverns
    t = 0 if g.reduced else m.now
    backdrop(s, t)
    keepers(s, t)
    pool(s, m, t)
    channel(s, m, t)
    streams(s, m, t)
    wheel(s, m, t)
    lever(s, m, t)
    river(s, t)
    shelf(s, m, t)
    line_marks(s, m, t)
    ferry(s, m, t)
    actors(s, g, m, painter, t, m.phase in ('moor', 'splash'))
    if m.phase in ('drain', 'moor') and not g.reduced:
        p = m.progress(m.phase)
        cx, cy = (WHEEL if m.phase == 'drain' else POST)
        for i in range(8):
            star(s, cx+80*p*sin(i*2.4), cy+60*p*cos(i*2.4), 6*(1-p))


def alert(m):
    """Why the last try did not work, while it plays and until the number changes."""
    sub, tried = m.sub, m.last_try
    if not sub or tried is None or not (m.tested or m.phase in m.misses):
        return ''
    if m.step == GATE:
        left = sub.start-tried
        if left > sub.left:
            return f'{left-sub.left} too many streams! The shelf floods.'
        return f"{sub.left-left} too few streams! The wheel can't turn."
    gap = tried-sub.left
    parts = sub.parts(abs(gap))
    if gap > 0:
        return f'{gap} {parts} too long! The ferry hit the walkway.'
    return f'{-gap} {parts} too short! Nobody can step across.'


def goal(m):
    sub = m.sub
    if m.step == GATE:
        return f'The wheel takes {sub.left} of the {sub.start} streams.'
    if m.step == MOOR:
        return f'{sub.start} marks out. The winch pulls in {sub.take}.'
    return "The keepers' lanterns are deep inside."


def equation(s, m):
    """The sum in the bottom bar from the start. Only the child's number fills the gap."""
    sub = m.sub
    pick = '?' if m.choice is None else str(m.choice)
    words = (f'{sub.start}  −  {pick}  =  {sub.left}' if sub.ask == 'take'
             else f'{sub.start}  −  {sub.take}  =  {pick}')
    text(s, words, 440, 565, 22, GOLD)


def numbers(s, m, t):
    """The number buttons. The chosen one is lit; picking it again takes it back."""
    if not m.choosing:
        return
    for n in range(m.most+1):
        r = m.number_rect(n)
        chosen = n == m.choice
        box(s, INK, r.move(0, 3), 6)
        box(s, GOLD if chosen else '#2c2a4a', r, 6)
        box(s, IVORY if chosen else '#5d5a86', r, 6, 2)
        text(s, n, r.centerx, r.centery-1, 17 if r.w > 24 else 13, INK if chosen else IVORY)


def caverns_overlay(s, g, button):
    m = g.caverns
    t = 0 if g.reduced else m.now
    ready = m.step == DONE or m.choice is not None and not m.tested
    frame(s, g, m, button, 'Ferry', TITLES[m.step], ACTIONS[m.step] if m.step < DONE
          else 'Back to the ferry', ready, alert(m), m.step == DONE)
    numbers(s, m, t)
    if m.sub:
        text(s, goal(m), 196, 566, 15)
        equation(s, m)
    else:
        text(s, goal(m)+' More caves soon.', 282, 566, 16)
    if m.choosing and m.choice is None and m.phase == 'roam' and (m.hinting or m.nudged):
        rects = [m.number_rect(n) for n in range(m.most+1)]
        guide(s, t, rects, 'Pick a number', (20, 430), False)
