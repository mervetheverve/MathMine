"""Simple shapes for the mill. Finished sprites replace these one beat at a time.

Positions and timing come from mill.py. Nothing here changes the game.
"""
from math import sin, cos, pi, tau
import pygame as pg
from pygame.draw import line, lines, circle, polygon, ellipse
from .art import INK, NAVY, IVORY, GOLD, BROWN, LIGHT, box, panel, text, timber, star
from .mill import (CHANNEL, HOTSPOTS, PADDLES, RADIUS, TOWLINE, WHEEL, WINCH, UNLASH, CRANK, DONE, RACKS, ACTIONS,
                   GOALS, TIMES, TITLES, chip_rect, rack_rect, slot_point)
from .site_art import FOAM, WATER, SHADES, actors, blink, chip, cross, frame, guide, river, sky, spotlight

SMALL, LARGE = (526, 268), (588, 268)
PULLEY = (705, 440)


def backdrop(s, t):
    sky(s)
    box(s, '#5f9a3f', (0, 280, 800, 165))
    box(s, '#78b04a', (0, 340, 800, 92))
    river(s, t)
    for x, y in ((60, 470), (96, 528), (236, 530)):  # rocks holding the raft
        ellipse(s, INK, (x-26, y-14, 52, 30))
        ellipse(s, '#77748c', (x-23, y-13, 46, 24))


def falls(s, t):
    box(s, '#5b5872', (0, 96, 112, 190), 8)
    box(s, WATER, (18, 96, 74, 190))
    for i in range(12):
        box(s, FOAM, (24+(i*29) % 60, 100+(i*41+t*.16) % 172, 4, 14), 2)
    ellipse(s, FOAM, (8, 274, 94, 16))


def trough(s, x, y, shade):
    """One countable section, 46 px long."""
    timber(s, x+1, y+12, 44, 16, shade)
    for dx in (1, 40):
        box(s, INK, (x+dx, y, 5, 18), 2)
        box(s, '#d58543', (x+dx+1, y+1, 3, 15), 1)


def falling(s, x, top, bottom, t):
    box(s, WATER, (x-2, top, 12, bottom-top), 4)
    for i in range(3):
        box(s, FOAM, (x+i*3, top+(t*.2+i*31) % max(1, bottom-top-8), 2, 8))
    for i in range(5):
        a = (t/260+i/5) % 1
        circle(s, FOAM, (x+4+(i-2)*9*a, bottom-14*sin(pi*a)), 3)


def channel(s, m, t):
    # Intake box, gate and its long handle.
    timber(s, 86, 164, 74, 16)
    box(s, INK, (140, 118, 20, 60), 3)
    box(s, '#8f8ca6', (143, 120 if m.wet else 140, 14, 34), 2)
    line(s, BROWN, (150, 178), (150, 280), 4)
    box(s, GOLD, (142, 274, 16, 8), 3)
    groups = (3, 2) if m.step > CHANNEL else m.groups
    laid = [g for g, n in enumerate(groups) for _ in range(n)]
    for i in range(5):
        x = 160+46*i
        line(s, BROWN, (x+23, 180), (x+23, 284), 4)
        if i >= len(laid):
            if blink(m, t):
                box(s, GOLD, (x+2, 162, 42, 17), 3)
            for a in range(0, 44, 11):
                box(s, IVORY, (x+a+2, 162, 6, 3))
                box(s, IVORY, (x+a+2, 176, 6, 3))
    if m.wet:
        # The front of the water runs along the channel to the first gap.
        p = min(1, m.age/500) if m.phase in ('spill', 'flow', 'start') else 1
        end = 160+46*len(laid)
        front = 92+(end-92)*p
        box(s, WATER, (92, 154, front-92, 11))
        for x in range(96, int(front)-12, 22):
            box(s, FOAM, (x+int(t*.08) % 12, 157, 8, 2))
        if p == 1:
            falling(s, end+2, 156, 300 if m.phase == 'spill' else 190, t)
    for i, g in enumerate(laid):
        x = 160+46*i
        extra = i >= 5 and m.tested
        trough(s, x, 152, 0 if extra else SHADES[g % 2])
        if extra:  # these carried the water past the wheel
            cross(s, x+23, 166)
    if m.step == CHANNEL:
        # The water has to land here.
        y = 122+round(3*sin(t/300))
        polygon(s, INK, [(380, y-14), (410, y-14), (395, y+9)])
        polygon(s, GOLD, [(385, y-11), (405, y-11), (395, y+4)])


def paddle(s, angle, shade):
    c, n = pg.Vector2(cos(angle), sin(angle)), pg.Vector2(-sin(angle), cos(angle))
    at = pg.Vector2(WHEEL)+c*(RADIUS-2)
    for grow, color in ((3, INK), (0, ('#e99543', '#f5ae51', '#44ad8b')[shade])):
        w, h = 13+grow, 8+grow
        polygon(s, color, [at+c*w+n*h, at+c*w-n*h, at-c*w-n*h, at-c*w+n*h])


def gear(s, center, r, teeth, angle, color):
    x, y = center
    for i in range(teeth):
        a = angle+i*tau/teeth
        circle(s, INK, (x+r*cos(a), y+r*sin(a)), 6)
        circle(s, color, (x+r*cos(a), y+r*sin(a)), 4)
    circle(s, INK, center, r)
    circle(s, color, center, r-2)
    for i in range(4):
        a = angle+i*pi/2
        line(s, INK, center, (x+(r-6)*cos(a), y+(r-6)*sin(a)), 3)


def wheel(s, m, t):
    x, y = WHEEL
    for dx in (-46, 46):
        line(s, INK, WHEEL, (x+dx, 372), 14)
        line(s, '#8c5a34', WHEEL, (x+dx, 372), 8)
    # Water on a bare rim only rocks it.
    angle = m.angle-pi/2+(.05*sin(m.age/70) if m.phase == 'flow' and m.age > 600 else 0)
    circle(s, INK, WHEEL, RADIUS-4, 12)
    circle(s, '#a86a3a', WHEEL, RADIUS-6, 7)
    for i in range(8):
        a = angle+i*tau/8
        end = x+(RADIUS-10)*cos(a), y+(RADIUS-10)*sin(a)
        line(s, INK, WHEEL, end, 8)
        line(s, '#a86a3a', WHEEL, end, 4)
    groups = (4, 4) if m.step > PADDLES else m.groups if m.step == PADDLES else ()
    fitted = [g for g, n in enumerate(groups) for _ in range(n)]
    for i in range(8):
        a = angle+i*tau/8
        if i < len(fitted):
            paddle(s, a, SHADES[fitted[i] % 2])
        else:
            at = x+RADIUS*cos(a), y+RADIUS*sin(a)
            flash = (int(m.age/180) % 2 if m.phase == 'loose' else
                     m.step == PADDLES and blink(m, t))
            circle(s, INK, at, 14 if flash else 10)
            circle(s, GOLD if flash else INK, at, 12 if flash else 8)
            circle(s, IVORY, at, 12 if flash else 8, 2)
    for i in range(8, len(fitted)):  # paddles with no slot lie in front
        px = slot_point(i)[0]
        box(s, INK, (px-11, 378, 22, 18), 3)
        box(s, GOLD if m.phase == 'loose' else '#f5ae51', (px-9, 380, 18, 14), 2)
        if m.tested:
            cross(s, px, 387, 6)
    circle(s, INK, WHEEL, 12)
    circle(s, GOLD, WHEEL, 8)


def winch(s, m):
    line(s, INK, WHEEL, SMALL, 10)
    line(s, '#8f8ca6', WHEEL, SMALL, 5)
    line(s, INK, LARGE, (LARGE[0], 372), 14)
    line(s, '#8c5a34', LARGE, (LARGE[0], 372), 8)
    gear(s, LARGE, 40, 16, -m.angle/2, '#c0883f')
    gear(s, SMALL, 19, 8, m.angle, '#e0a94d')
    # The rope drum only turns while the winch is pulling.
    circle(s, INK, LARGE, 24)
    circle(s, '#6f4a31', LARGE, 21)
    if m.step > TOWLINE:
        for r in (20, 16):
            circle(s, '#f9b846', LARGE, r, 3)
    for i in range(3):
        a = m.drum+i*tau/3
        circle(s, LIGHT, (LARGE[0]+9*cos(a), LARGE[1]+9*sin(a)), 3)
    tip = (668, 304) if m.phase == 'tow' else (636, 304)
    line(s, INK, (652, 350), tip, 9)
    line(s, '#8f8ca6', (652, 350), tip, 4)
    circle(s, INK, tip, 9)
    circle(s, GOLD if m.step == WINCH else '#d8674f', tip, 7)
    box(s, INK, (640, 344, 24, 16), 4)


def rope(s, points, sag):
    for (a, b), (c, d) in zip(points, points[1:]):
        curve = [(a+(c-a)*i/12, b+(d-b)*i/12+sag*sin(pi*i/12)) for i in range(13)]
        lines(s, INK, False, curve, 6)
        lines(s, '#f9b846', False, curve, 3)


def towline(s, m):
    x, y = m.raft
    ring = x+58, y-6
    line(s, INK, (PULLEY[0], 470), PULLEY, 10)
    if m.step <= TOWLINE or m.phase == 'reseat' and m.age < 250:
        rope(s, [(560, 398), PULLEY, ring], 12)
        for r in (16, 10):
            circle(s, INK, (556, 398), r+1, 5)
            circle(s, '#f9b846', (556, 398), r, 3)
    else:
        rope(s, [(LARGE[0]+18, LARGE[1]+8), PULLEY, ring], 0 if m.phase == 'tow' else 10)
    circle(s, INK, PULLEY, 10)
    circle(s, '#8f8ca6', PULLEY, 6)


def raft(s, m, t):
    x, y = round(m.raft[0]), m.raft[1]
    if m.phase == 'tow':
        for i in range(5):
            box(s, FOAM, (x-78-i*15, y+18+(i % 2)*8, 12, 3), 1)
    y += round(2*sin(t/190))
    box(s, INK, (x-66, y-10, 132, 44), 6)
    for i in range(6):
        timber(s, x-62+i*21, y-6, 19, 34, i % 2)
    # Twenty planks in four bundles, seven supports, two roofs, two family bundles.
    for j, n in enumerate((6, 4, 7, 3)):
        for i in range(n):
            box(s, '#ffcd70' if j % 2 else '#e99543', (x-58+j*18, y-12-i*4, 15, 3))
    for i in range(7):
        box(s, '#a86a3a', (x+15+i*4, y-28, 3, 24))
    for i in range(2):
        cx = x+25+i*18
        polygon(s, INK, [(cx-10, y-29), (cx, y-43), (cx+10, y-29)])
        polygon(s, '#44ad8b', [(cx-6, y-31), (cx, y-39), (cx+6, y-31)])
        circle(s, INK, (x+52, y-4-i*17), 9)
        circle(s, ('#f37344', '#67d4ac')[i], (x+52, y-4-i*17), 7)
    if m.step <= UNLASH:
        for dx in (-34, 2):
            line(s, INK, (x+dx-18, y-2), (x+dx+18, y-34), 5)
            line(s, '#f9b846', (x+dx-18, y-2), (x+dx+18, y-34), 2)


def crank(s, x, y, angle=0):
    k = cos(angle)
    for w, color in ((8, INK), (4, '#c9c6da')):
        lines(s, color, False, [(x-20, y), (x-4, y), (x-4, y-14*k), (x+18, y-14*k)], w)
    box(s, '#e99543', (x+9, y-14*k-4, 13, 8), 2)


def shed(s, m, t):
    box(s, INK, (690, 206, 112, 158), 4)
    box(s, '#8c5a34', (694, 210, 110, 150), 2)
    polygon(s, INK, [(676, 214), (745, 152), (810, 200), (810, 218)])
    polygon(s, '#2f8f7c', [(686, 209), (745, 158), (810, 206), (810, 212)])
    box(s, INK, (706, 250, 70, 80), 4)
    box(s, '#ffd98a' if m.step >= WINCH else '#4b3a4e', (710, 254, 62, 72), 2)
    box(s, INK, (706, 318, 70, 12), 2)
    if m.step == CRANK or m.phase == 'lathe':
        turning = m.phase == 'lathe'
        crank(s, 741, 304, t/40 if turning else 0)
        for i in range(6 if turning else 0):
            a = (m.age/400+i/6) % 1
            box(s, LIGHT, (741+(i-3)*12*a, 310+20*a, 5, 2))


def millwright(s, t):
    """Placeholder badger in a red apron, holding a wrench."""
    x, y = 752, 424
    up = round(sin(t/430))
    ellipse(s, '#4f8038', (x-22, y-7, 44, 12))
    box(s, INK, (x-17, y-48-up, 34, 48), 10)
    box(s, '#77748c', (x-14, y-45-up, 28, 42), 8)
    box(s, '#d8674f', (x-10, y-32-up, 20, 28), 4)
    circle(s, INK, (x, y-58-up), 18)
    circle(s, '#dedbe8', (x, y-58-up), 15)
    for dx in (-8, 8):
        line(s, '#4b4a63', (x+dx, y-70-up), (x+dx, y-50-up), 5)
        circle(s, INK, (x+dx//2, y-57-up), 2)
    line(s, INK, (x-17, y-26-up), (x-26, y-44-up), 7)
    line(s, '#c9c6da', (x-17, y-26-up), (x-26, y-44-up), 3)


def rack(s, m):
    if not m.need or m.phase not in ('roam', 'spill', 'loose'):
        return
    for i, n in enumerate(RACKS[m.step]):
        r = rack_rect(m.step, i)
        used = i in m.placed
        if used:
            box(s, '#4f8038', r, 6)
            box(s, IVORY, r, 6, 2)
        else:
            box(s, INK, r.move(0, 3), 6)
            box(s, NAVY, r, 6)
            for j in range(n):
                x = r.x+5+j*15
                if m.step == CHANNEL:
                    timber(s, x, r.y+22, 14, 18, j % 2)
                else:
                    box(s, INK, (x+1, r.y+21, 12, 20), 3)
                    box(s, '#f5ae51', (x+3, r.y+23, 8, 16), 2)
        text(s, n, r.centerx, r.y+11, 17, IVORY if used else GOLD)


def draw(s, g, painter):
    m = g.mill
    t = 0 if g.reduced else m.now
    backdrop(s, t)
    falls(s, t)
    shed(s, m, t)
    winch(s, m)
    wheel(s, m, t)
    channel(s, m, t)
    rack(s, m)
    raft(s, m, t)
    towline(s, m)
    millwright(s, t)
    actors(s, g, m, painter, t, m.phase in ('reseat', 'seat', 'unlash'))
    if m.phase in ('seat', 'reseat', 'unlash') and not g.reduced:
        x, y = {'seat': WHEEL, 'reseat': LARGE, 'unlash': m.raft}[m.phase]
        p = m.age/TIMES[m.phase]
        for i in range(10):
            star(s, x+80*p*sin(i*2.4), y-20+70*p*cos(i*2.4), 6*(1-p))


def status(m):
    """One line: what just happened, or what is in the way."""
    if m.phase == 'flow':
        return 'The channel works!' if m.age < 1200 else 'Next, give the water something to push.'
    if m.phase == 'tow':
        return 'The wheel winds in the rope!'
    if m.phase == 'lathe':
        return 'The millwright makes a crank.'
    if m.need and m.tested:
        return ('Add or swap a pile.' if m.total < m.need else
                'Click a number to take it back.')
    if m.placed:
        return f'Fill all {m.need}, then press the button.'
    return GOALS[m.step]


def alert(m):
    """Why the wheel is still not turning."""
    if m.phase == 'flow' and m.age >= 1200:
        return "The wheel can't turn yet. It has no paddles!"
    if not m.need or not m.tested:
        return ''
    gap = m.total-m.need
    n, many = abs(gap), 's' if abs(gap) > 1 else ''
    if m.step == CHANNEL:
        return f"{n} board{many} too {'long' if gap > 0 else 'short'}! Water misses the wheel."
    return f'{n} paddle{many} too many!' if gap > 0 else f'{n} slot{many} still empty!'


def pointers(m):
    """What to click next and the words beside it. Empty when only the button is left."""
    if m.phase != 'roam' or not m.need or m.placed and not m.tested and not m.nudged:
        return [], ''
    long = m.tested and m.total > m.need
    rects = [rack_rect(m.step, i) for i in range(len(RACKS[m.step]))
             if (i in m.placed) == long]
    if long:
        return rects, 'Click one to take it back'
    if m.tested and rects:
        return rects, 'Add one of these'
    return rects, 'Click the boards' if m.step == CHANNEL else 'Click the paddles'


def mill_overlay(s, g, button):
    m = g.mill
    frame(s, g, m, button, 'Bridge', TITLES[m.step], ACTIONS[m.step],
          not m.need or bool(m.placed) and not m.tested, alert(m), not m.need)
    t = 0 if g.reduced else m.now
    if not m.need and m.step < DONE:  # where this job happens
        spot = {TOWLINE: pg.Rect(LARGE[0]-46, LARGE[1]-46, 92, 92),
                CRANK: pg.Rect(706, 250, 70, 80)}.get(m.step, HOTSPOTS[m.step])
        spotlight(s, spot, blink(m, t))
    rects, words = pointers(m)
    if rects:
        guide(s, t, rects, words, (20, 246))
    if m.step == DONE and m.phase == 'roam':
        panel(s, (672, 12, 66, 44))
        crank(s, 704, 40)
    if m.groups and m.phase in ('roam', 'spill', 'loose'):
        # The total appears only after a test, so adding stays the child's job.
        text(s, status(m), 150, 566, 15)
        for i, n in enumerate(m.groups):
            r = chip_rect(i)
            chip(s, r, n)
            last = i == len(m.groups)-1
            if not last:
                text(s, '+', r.right+8, 565, 20, GOLD)
            elif m.tested:
                text(s, f'= {m.total}', r.right+24, 565, 20, GOLD)
    else:
        text(s, status(m), 278, 566, 18)
