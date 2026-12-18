"""Simple shapes for the mill. Finished sprites replace these one beat at a time.

Positions and timing come from mill.py. Nothing here changes the game.
"""
from math import sin, cos, pi, tau
import pygame as pg
from pygame.draw import line, lines, circle, polygon, ellipse
from .art import INK, IVORY, GOLD, BROWN, LIGHT, box, text, timber, star
from .boardwalk import BUNDLES
from .mill import (ACTIONS, CHANNEL, CRANK, DIAL, DONE, GOALS, HOIST, HOTSPOTS, KNOTS, LANDING,
                   PADDLES, RADIUS, RISE, SLUICE, TIMES, TITLES, TOWLINE, WHEEL, WINCH,
                   dial_point, gauge_rect, hoist_rect, rope_point, slot_point)
from .site_art import (COLORS, FOAM, SHADES, WATER, actors, blink, cross, extra, frame, guide, laid,
                       pile_alert, pile_pointers, pile_sum, rack, river, sky, spotlight)

SMALL, LARGE = (530, 268), (588, 268)  # clear of the paddles
PULLEY = KNOTS[0]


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


SPOUT = 390, 452  # the fixed lip that carries the water past the top of the wheel
MAST = 298        # holds up the far end on stays, clear of the paddles


def channel(s, m, t):
    """The channel runs above the paddles and pours past the top of the wheel.

    Water landing on the far side fills those paddles, so they drop and the wheel turns.
    Every post stands clear of the wheel. Ropes from a mast hold up the far end.
    """
    # Intake box, gate and its long handle.
    timber(s, 86, 140, 74, 16)
    box(s, INK, (140, 94, 20, 60), 3)
    lift = 20 if m.wet else 0
    if m.phase == 'stick':  # rises as far as it was turned, then drops
        lift = round(20*min(1, m.total/m.job.need)*max(0, sin(pi*min(1, m.age/TIMES['stick']))))
    box(s, '#8f8ca6', (143, 116-lift, 14, 34), 2)
    line(s, BROWN, (150, 154), (150, 280), 4)
    box(s, GOLD, (142, 274, 16, 8), 3)
    for x in (183, 229, 275):
        line(s, BROWN, (x, 156), (x, 284), 4)
    line(s, INK, (MAST, 70), (MAST, 286), 8)
    line(s, '#8c5a34', (MAST, 72), (MAST, 285), 4)
    for x in (360, SPOUT[1]-6):  # the stays
        line(s, '#e8d9b0', (MAST, 74), (x, 130), 2)
    boards = laid(m) if m.step == CHANNEL else [1, 1, 1, 2, 2]
    full = len(boards) >= 5 and not (m.step == CHANNEL and m.phase == 'spill')
    for i in range(5):
        x = 160+46*i
        if i >= len(boards):
            if blink(m, t):
                box(s, GOLD, (x+2, 138, 42, 17), 3)
            for a in range(0, 44, 11):
                box(s, IVORY, (x+a+2, 138, 6, 3))
                box(s, IVORY, (x+a+2, 152, 6, 3))
    # The spout was never washed away.
    box(s, INK, (SPOUT[0]-2, 138, SPOUT[1]-SPOUT[0]+4, 18), 3)
    box(s, '#a86a3a', (SPOUT[0], 141, SPOUT[1]-SPOUT[0], 12), 2)
    if m.wet:
        # The front of the water runs along the channel to the first gap.
        p = min(1, m.age/500) if m.phase in ('spill', 'flow', 'start') else 1
        end = SPOUT[1] if full else 160+46*min(5, len(boards))
        front = 92+(end-92)*p
        box(s, WATER, (92, 130, front-92, 11))
        for x in range(96, int(front)-12, 22):
            box(s, FOAM, (x+int(t*.08) % 12, 133, 8, 2))
        if p == 1:
            falling(s, end+2, 132, 205 if full else 300, t)
    for i, shade in enumerate(boards):
        x = 160+46*i
        over = m.step == CHANNEL and extra(m, i)
        trough(s, x, 128, 0 if over else shade)
        if over:  # these carried the water past the wheel
            cross(s, x+23, 142)
    if m.step == CHANNEL:
        # The water has to land here, on the far side of the top.
        y = 98+round(3*sin(t/300))
        polygon(s, INK, [(SPOUT[1]-12, y-14), (SPOUT[1]+18, y-14), (SPOUT[1]+3, y+9)])
        polygon(s, GOLD, [(SPOUT[1]-7, y-11), (SPOUT[1]+13, y-11), (SPOUT[1]+3, y+4)])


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
    fitted = [1]*4+[2]*4 if m.step > PADDLES else laid(m) if m.step == PADDLES else []
    for i in range(8):
        a = angle+i*tau/8
        if i < len(fitted):
            paddle(s, a, fitted[i])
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
        if extra(m, i):
            cross(s, px, 387, 6)
    # Paddles on the far side catch the water, so they are heavier going down.
    if m.speed:
        for i in range(len(fitted)):
            a = angle+i*tau/8
            if cos(a) > .3 and sin(a) < .8:
                circle(s, WATER, (round(x+(RADIUS+2)*cos(a)), round(y+(RADIUS+2)*sin(a))-4), 5)


def chain(s, m):
    """From a sprocket on the wheel's axle to the small gear, on the near side."""
    (ax, ay), (bx, by) = WHEEL, SMALL
    for dy in (-12, 12):
        line(s, INK, (ax, ay+dy), (bx, by+dy*.7), 5)
        line(s, '#8f8ca6', (ax, ay+dy), (bx, by+dy*.7), 2)
    for k in range(6):
        p = (k/6+m.angle*.15) % 1
        circle(s, LIGHT, (round(ax+(bx-ax)*p), ay-12+round(3.6*p)), 2)
    circle(s, INK, WHEEL, 14)
    circle(s, GOLD, WHEEL, 10)
    circle(s, INK, SMALL, 9)
    circle(s, '#e0a94d', SMALL, 6)


def winch(s, m):
    line(s, INK, LARGE, (LARGE[0], 372), 14)
    line(s, '#8c5a34', LARGE, (LARGE[0], 372), 8)
    gear(s, LARGE, 40, 16, -m.angle/2, '#c0883f')
    gear(s, SMALL, 15, 7, m.angle, '#e0a94d')
    # The rope drum only turns while the winch is pulling.
    circle(s, INK, LARGE, 24)
    circle(s, '#6f4a31', LARGE, 21)
    if m.step > TOWLINE:
        for r in (20, 16):
            circle(s, '#f9b846', LARGE, r, 3)
    for i in range(3):
        a = m.drum+i*tau/3
        circle(s, LIGHT, (LARGE[0]+9*cos(a), LARGE[1]+9*sin(a)), 3)
    tip = (562, 316) if m.phase in ('tow', 'drift') else (530, 316)
    line(s, INK, (546, 364), tip, 9)
    line(s, '#8f8ca6', (546, 364), tip, 4)
    circle(s, INK, tip, 9)
    circle(s, GOLD if m.step == WINCH else '#d8674f', tip, 7)
    box(s, INK, (534, 358, 24, 16), 4)


def rope(s, points, sag):
    for (a, b), (c, d) in zip(points, points[1:]):
        curve = [(a+(c-a)*i/12, b+(d-b)*i/12+sag*sin(pi*i/12)) for i in range(13)]
        lines(s, INK, False, curve, 6)
        lines(s, '#f9b846', False, curve, 3)


def towline(s, m, t):
    x, y = m.raft
    ring = x+58, y-6
    line(s, INK, (PULLEY[0], 470), PULLEY, 10)
    if m.step <= TOWLINE:
        rope(s, [PULLEY, ring], 12)
        pieces = laid(m) if m.step == TOWLINE else []
        need = m.job.need if m.step == TOWLINE else 7
        (a, b), (c, d) = KNOTS
        dx, dy = (c-a)/need, (d-b)/need
        for i in range(max(need, len(pieces))):
            px, py = rope_point(i, need)
            if i >= need:  # no gap left for these
                ends = (px-7, py), (px+7, py)
            else:
                ends = (px-dx*.42, py-dy*.42), (px+dx*.42, py+dy*.42)
            if i < len(pieces):
                line(s, INK, *ends, 12)
                line(s, COLORS[pieces[i]], *ends, 7)
            else:
                line(s, GOLD if m.step == TOWLINE and blink(m, t) else IVORY, *ends,
                     12 if m.step == TOWLINE and blink(m, t) else 2)
            if m.step == TOWLINE and extra(m, i):
                cross(s, px, py, 6)
    elif m.step < CRANK or m.phase == 'tow':  # the winch lets go once the raft is in
        rope(s, [(LARGE[0]+18, LARGE[1]+8), PULLEY, ring], 0 if m.phase in ('tow', 'drift') else 10)
    circle(s, INK, PULLEY, 10)
    circle(s, '#8f8ca6', PULLEY, 6)


def mark(s, m, r, i, marks, t, number=True):
    """One numbered space on a line the child is measuring."""
    box(s, INK, r.inflate(4, 4), 4)
    if i < len(marks):
        box(s, COLORS[marks[i]], r, 3)
    else:
        box(s, GOLD if blink(m, t) else '#c9b58a', r, 3)
    if number:
        size = 14 if r.h >= 15 else max(10, r.h+2)  # stays inside short marks
        text(s, i+1, r.centerx, r.centery-1, size, INK if i >= len(marks) else IVORY)
    if extra(m, i):
        cross(s, *r.center, 6)


def distance(s, m, t):
    """The bank is a number line: one space for each pull of the winch."""
    if m.step != WINCH or not m.choosing:
        return
    pulls, job = laid(m), m.job
    end = LANDING[1]
    line(s, INK, (end, 440), (end, 396), 6)
    polygon(s, INK, [(end, 392), (end+32, 403), (end, 416)])
    polygon(s, GOLD, [(end+3, 397), (end+25, 403), (end+3, 411)])
    for i in range(job.start-1, max(job.need, len(pulls))):
        r = m.space_rect(i)
        if r.right < 770:
            mark(s, m, r, i, pulls, t)


def gauge(s, m, t):
    """How far the gate is up. It opens at the top mark."""
    if m.step != SLUICE or not m.choosing:
        return
    turns = laid(m)
    for i in range(max(m.job.need, len(turns))):
        r = gauge_rect(i, m.job.need)
        if r.y > 66:
            mark(s, m, r, i, turns, t)


def dial(s, m, t):
    """Turns of the lathe."""
    turning = m.phase == 'lathe'
    if not turning and (m.step != CRANK or not m.choosing):
        return
    x, y = DIAL
    circle(s, INK, DIAL, 62)
    circle(s, '#4b3a4e', DIAL, 58)
    if turning:  # the turns that were just worked out
        need = m.job_at(CRANK).need
        turns, angle = [1]*need, m.age/90
    else:
        need, turns = m.job.need, laid(m)
        angle = .2*sin(m.age/40) if m.phase == 'jam' else 0
    for i in range(max(need, len(turns))):
        at = dial_point(i, need)
        lit = i >= len(turns) and blink(m, t)
        r = 8 if need <= 12 else 6
        circle(s, INK, at, r+3)
        circle(s, COLORS[turns[i]] if i < len(turns) else GOLD if lit else '#272039', at, r)
        circle(s, IVORY, at, r, 1)
        if not turning and extra(m, i):
            cross(s, *at, 6)
    tip = x+28*sin(angle), y-28*cos(angle)
    line(s, INK, DIAL, tip, 10)
    line(s, '#c9c6da', DIAL, tip, 5)
    circle(s, INK, tip, 9)
    circle(s, '#d8674f', tip, 6)


def part(m):
    """Draws one part in a pile."""
    def icon(s, x, y, i):
        if m.step == CHANNEL:
            timber(s, x, y+1, 14, 18, i % 2)
        elif m.step == PADDLES:
            box(s, INK, (x+1, y, 12, 20), 3)
            box(s, '#f5ae51', (x+3, y+2, 8, 16), 2)
        elif m.step == TOWLINE:
            line(s, INK, (x+3, y+17), (x+10, y+3), 8)
            line(s, '#f9b846', (x+3, y+17), (x+10, y+3), 4)
        else:
            polygon(s, GOLD, [(x+2, y+2), (x+12, y+10), (x+2, y+18)])
    return icon


def raft(s, m, t):
    x, y = round(m.raft[0]), m.raft[1]
    if m.phase in ('tow', 'drift'):
        for i in range(5):
            box(s, FOAM, (x-78-i*15, y+18+(i % 2)*8, 12, 3), 1)
    y += round(2*sin(t/190))
    box(s, INK, (x-66, y-10, 132, 44), 6)
    for i in range(6):
        timber(s, x-62+i*21, y-6, 19, 34, i % 2)
    # Twenty planks in four bundles, seven supports, two roofs, two family bundles.
    for j, n in enumerate(BUNDLES[m.variant]):
        for i in range(n):
            box(s, '#ffcd70' if j % 2 else '#e99543', (x-58+j*18, y-12-i*4, 15, 3))
    if not m.load:
        house_parts(s, x, y)


def house_parts(s, x, y):
    """Seven supports, two roofs and two family bundles. x, y is the raft under them."""
    for i in range(7):
        box(s, '#a86a3a', (x+15+i*4, y-28, 3, 24))
    for i in range(2):
        cx = x+25+i*18
        polygon(s, INK, [(cx-10, y-29), (cx, y-43), (cx+10, y-29)])
        polygon(s, '#44ad8b', [(cx-6, y-31), (cx, y-39), (cx+6, y-31)])
        circle(s, INK, (x+52, y-4-i*17), 9)
        circle(s, ('#f37344', '#67d4ac')[i], (x+52, y-4-i*17), 7)


def hoist(s, m, t):
    """A post with a mark for each turn. It cannot lift until it has a crank."""
    timber(s, 666, 290, 24, 196, 1)
    for w, color in ((14, INK), (8, '#a86a3a')):
        line(s, color, (626, 298), (694, 298), w)
    line(s, INK, (650, 302), (668, 322), 6)
    circle(s, INK, (637, 302), 9)
    circle(s, '#c9c6da', (637, 302), 5)
    socket = 702, 392
    line(s, INK, (686, 392), socket, 12)
    needed = m.step == CRANK and (m.phase != 'roam' or blink(m, t))
    circle(s, INK, socket, 12)
    circle(s, GOLD if needed else '#4b3a4e', socket, 9)
    circle(s, IVORY, socket, 9, 2)
    if m.step == HOIST and m.phase == 'lathe':  # from the shed to the socket
        p = max(0, min(1, (m.age/TIMES['lathe']-.5)/.4))
        if p:
            crank(s, 741+(718-741)*p, 262+(398-262)*p)
    elif m.step >= HOIST:
        crank(s, 718, 398, m.age/110 if m.cranking else 0)


def cart(s, m):
    """Rolls up while the raft comes in."""
    x = 637+170*max(0, 1-m.age/900) if m.step == CRANK and m.phase == 'roam' else 637
    line(s, INK, (x+30, 410), (x+44, 394), 5)
    box(s, INK, (x-34, 404, 68, 16), 4)
    box(s, '#a86a3a', (x-31, 407, 62, 10), 3)
    for dx in (-20, 20):
        circle(s, INK, (x+dx, 422), 10)
        circle(s, '#c0883f', (x+dx, 422), 6)


def lifted(s, m):
    """The house parts on their way from the raft to the cart."""
    if not m.load:
        return
    y = 492-RISE*m.load
    if m.phase in ('load', 'drop') and (m.phase == 'drop' or m.age < TIMES['load']*.95):
        line(s, INK, (637, 302), (637, y-52), 5)
        line(s, '#f9b846', (637, 302), (637, y-52), 2)
        for dx in (-24, 24):
            line(s, '#f9b846', (637, y-52), (637+dx, y-26), 3)
    house_parts(s, 600, round(y))


def lift_marks(s, m, t):
    if m.step != HOIST or not m.choosing:
        return
    turns = laid(m)
    for i in range(max(m.job.need, len(turns))):
        r = hoist_rect(i, m.job.need)
        if r.y > 66:
            mark(s, m, r, i, turns, t)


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


def millwright(s, t, at=(778, 424)):
    """Placeholder badger in a red apron, holding a wrench."""
    x, y = at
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


def draw(s, g, painter):
    m = g.mill
    t = 0 if g.reduced else m.now
    backdrop(s, t)
    falls(s, t)
    shed(s, m, t)
    winch(s, m)
    if m.step > WINCH and m.phase not in ('tow', 'drift'):  # it comes once the rope is off
        cart(s, m)
    hoist(s, m, t)
    wheel(s, m, t)
    chain(s, m)
    channel(s, m, t)
    rack(s, m, part(m))
    raft(s, m, t)
    lifted(s, m)
    towline(s, m, t)
    lift_marks(s, m, t)
    distance(s, m, t)
    gauge(s, m, t)
    dial(s, m, t)
    millwright(s, t)
    actors(s, g, m, painter, t, m.phase in ('reseat', 'seat') or m.cranking)
    if m.phase in ('seat', 'reseat') and not g.reduced:
        x, y = {'seat': WHEEL, 'reseat': LARGE}[m.phase]
        p = m.age/TIMES[m.phase]
        for i in range(10):
            star(s, x+80*p*sin(i*2.4), y-20+70*p*cos(i*2.4), 6*(1-p))


def status(m):
    """One line: what just happened, or what is in the way."""
    if m.phase == 'flow':
        return 'The channel works!' if m.age < 1200 else 'Next, give the water something to push.'
    if m.phase == 'tow':
        return ('The wheel winds in the rope!' if m.age < 2600 else
                'House parts! Too heavy to carry.')
    if m.phase == 'lathe':
        return 'The crank fits the hoist!'
    if m.phase == 'load':
        return 'Up it goes!' if m.load < 1 and m.cranking else 'Down onto the cart.'
    return ''


pointers = pile_pointers


def alert(m):
    """Why the wheel is still not turning."""
    if m.phase == 'flow' and m.age >= 1200:
        return "The wheel can't turn yet. It has no paddles!"
    gap = m.total-m.job.need if m.choosing and m.tested else 0
    many = 's' if abs(gap) > 1 else ''
    if gap and m.step == CHANNEL:
        return (f"{abs(gap)} board{many} too {'long' if gap > 0 else 'short'}! "
                'Water misses the wheel.')
    if gap and m.step == WINCH:
        return (f"{abs(gap)} pull{many} too {'many! It floats past.' if gap > 0 else 'few! It drifts back.'}")
    if gap and m.step == HOIST:
        return (f"{abs(gap)} turn{many} too {'many! It bumps the top.' if gap > 0 else 'few! It slides back down.'}")
    return pile_alert(m)


def mill_overlay(s, g, button):
    m = g.mill
    t = 0 if g.reduced else m.now
    title = TITLES[m.step].format(m.job.need if m.job else '')
    frame(s, g, m, button, 'Bridge', title, ACTIONS[m.step],
          not m.job or bool(m.placed) and not m.tested, alert(m), not m.job)
    need = m.job.need if m.job else 0
    goal = GOALS[m.step].format(need)
    if m.job and m.job.start:
        goal = {SLUICE: 'The gate is at {}. How many more?',
                WINCH: 'The raft is at {}. How many pulls?',
                CRANK: '{} turns done. How many more?'}[m.step].format(m.job.start)
    if not pile_sum(s, m, goal):
        text(s, goal if m.phase == 'roam' else status(m), 278, 566, 18)
    if not m.job and m.step < DONE:  # where this job happens
        spotlight(s, HOTSPOTS[m.step], blink(m, t))
    rects, words = pointers(m)
    if rects:
        if m.step == SLUICE:  # keep the gauge clear
            guide(s, t, rects, words, (m.rack_rect(len(m.job.rack)-1).right+42, 313), False)
        else:
            guide(s, t, rects, words, (20, 246))
