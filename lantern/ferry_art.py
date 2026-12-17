"""Simple shapes for the ferry. Sprites replace these one beat at a time.

Positions and timing come from ferry.py. Nothing here changes the game.
"""
from math import cos, pi, sin
import pygame as pg
from pygame.draw import circle, ellipse, line, polygon
from .art import BROWN, GOLD, INK, IVORY, box, star, text, timber
from .ferry import (ACTIONS, DONE, GOALS, HAUL, HULL, LINE, RUDDER, TIMES, TITLES,
                    patch_rect, peg_point, pull_rect, ring_point)
from .homes_art import CORAL, MINT, animal
from .mill_art import crank, millwright
from .site_art import (COLORS, FOAM, actors, blink, cross, extra, frame, guide, laid, pile_alert,
                       pile_pointers, pile_sum, rack, river, sky)

CAVE = 742, 372


def homes(s):
    """The two finished homes, with their lights on."""
    for x, color in ((404, '#a4562c'), (476, '#8c6a3c')):
        for dx in (-18, 0, 18):
            line(s, INK, (x+dx, 262), (x+dx, 296), 5)
        box(s, INK, (x-25, 232, 50, 34), 3)
        box(s, color, (x-22, 235, 44, 28), 2)
        polygon(s, INK, [(x-33, 236), (x, 206), (x+33, 236)])
        polygon(s, '#44ad8b', [(x-25, 233), (x, 211), (x+25, 233)])
        box(s, '#ffd98a', (x-7, 243, 14, 13), 2)


def caves(s, m, t):
    """The cliff upstream. Two lanterns answer once the ferry lands."""
    polygon(s, INK, [(652, 446), (668, 300), (700, 190), (740, 150), (800, 130), (800, 446)])
    polygon(s, '#5b5872', [(658, 446), (674, 303), (705, 195), (743, 156), (800, 137), (800, 446)])
    for i in range(12):
        x, y = 690+(i*37) % 96, 214+(i*53) % 70
        box(s, '#6d6a85', (x, y, 20, 5), 2)
    x, y = CAVE
    ellipse(s, INK, (x-48, y-64, 96, 130))
    ellipse(s, '#15122a', (x-42, y-58, 84, 120))
    box(s, '#77748c', (660, 424, 140, 20), 3)
    box(s, INK, (660, 441, 140, 4))
    if m.step == DONE and m.phase == 'roam':
        # Two flashes, then a rest. With reduced motion they stay lit.
        lit = not t or t % 2200 < 250 or 550 < t % 2200 < 800
        for dx, color in ((-17, CORAL), (17, MINT)):
            animal(s, x+dx, y+52, 28, '#c8c4dc', color, 4)
            if lit:
                circle(s, GOLD, (x+dx, y-20), 15)
            circle(s, INK, (x+dx, y-20), 9)
            circle(s, '#fff3c4' if lit else '#6b5a3a', (x+dx, y-20), 6)


def hull(s, m, t):
    """The ferry. Its boards stay countable after the hole is mended."""
    x, y = map(round, m.boat)
    if m.step > HULL and m.phase != 'launch':
        y += round(2*sin(t/210))
    elif m.phase == 'leak':
        x += round(3*sin(m.age/45))
    polygon(s, INK, [(x-114, y-4), (x+124, y-10), (x+92, y+48), (x-98, y+48)])
    polygon(s, '#8c5a34', [(x-107, y), (x+114, y-5), (x+88, y+44), (x-94, y+44)])
    need = m.job_at(HULL).need
    boards = laid(m) if m.step == HULL else [None]*need
    shift = x-410, y-360
    box(s, INK, pg.Rect(319, 364, 182, 38).move(shift), 3)
    for i in range(max(need, len(boards))):
        r = patch_rect(i, need)
        r = r.move(shift) if i < need else r
        if i < len(boards):
            if i >= need:
                box(s, INK, r.inflate(4, 4), 3)
            box(s, COLORS[boards[i]], r, 2)
            if m.step == HULL and extra(m, i):
                cross(s, *r.center, 5)
        else:
            box(s, GOLD if blink(m, t) else '#1b2140', r, 2)
            box(s, IVORY, r, 2, 1)
    line(s, INK, (x-112, y-5), (x+122, y-11), 7)
    line(s, '#e99543', (x-110, y-5), (x+120, y-11), 3)
    line(s, INK, (x+104, y-10), (x+104, y-46), 6)  # the bow lantern
    circle(s, INK, (x+104, y-52), 9)
    circle(s, GOLD, (x+104, y-52), 6)
    if m.step > RUDDER and m.phase != 'hang':
        blade(s, x-122, y+4)


def blade(s, x, y):
    """The rudder, hanging on the stern."""
    line(s, INK, (x+8, y-18), (x+8, y+10), 8)
    polygon(s, INK, [(x-14, y+6), (x+16, y+6), (x+16, y+46), (x-8, y+46)])
    polygon(s, '#e99543', [(x-9, y+10), (x+12, y+10), (x+12, y+42), (x-5, y+42)])


def cradle(s, m):
    if m.step == HULL or m.phase == 'launch':
        for x in (340, 410, 480):
            line(s, INK, (x-16, 430), (x+10, 402), 10)
            line(s, INK, (x+16, 430), (x-10, 402), 10)
            line(s, BROWN, (x-15, 429), (x+9, 403), 5)
            line(s, BROWN, (x+15, 429), (x-9, 403), 5)


def rudder(s, m, t):
    """The new rudder on the bank, with a hole for every peg."""
    if m.step != RUDDER and m.phase != 'hang' or m.phase == 'launch':
        return
    if m.phase == 'hang':  # carried over and dropped on the stern
        p = m.progress('hang')
        x, y = m.boat
        blade(s, round(540+(x-122-540)*p), round(370+(y+4-370)*p-60*sin(pi*p)))
        return
    shake = round(3*sin(m.age/45)) if m.phase == 'wobble' else 0
    polygon(s, INK, [(512, 362+shake), (592, 352+shake), (592, 424+shake), (512, 414+shake)])
    polygon(s, '#e99543', [(514, 367+shake), (587, 358+shake), (587, 418+shake), (514, 409+shake)])
    box(s, INK, (294, 372+shake, 226, 32), 6)
    box(s, '#8c5a34', (298, 376+shake, 218, 24), 4)
    pegs, need = laid(m), m.job.need
    r = 8 if need < 11 else 7
    for i in range(max(need, len(pegs))):
        x, y = peg_point(i, need)
        y += shake if i < need else 0
        circle(s, INK, (x, y), r+2)
        circle(s, COLORS[pegs[i]] if i < len(pegs) else GOLD if blink(m, t) else '#1b2140',
               (x, y), r)
        circle(s, IVORY, (x, y), r, 1)
        if extra(m, i):
            cross(s, x, y, 5)


def haul_line(s, m, t):
    """The line runs from ring to ring. It ends where the rings have none."""
    if m.step < LINE or m.phase == 'hang':
        return
    need = m.job_at(LINE).need
    rings = laid(m) if m.step == LINE else [None]*need
    sag = 14*abs(sin(m.age/170)) if m.phase == 'slack' else 3
    points = [ring_point(i, need) for i in range(min(need, len(rings)))]
    for i in range(need):
        x, y = ring_point(i, need)
        line(s, INK, (x, y+6), (x, 434), 7)
        line(s, '#a86a3a', (x, y+6), (x, 433), 3)
    x, y = m.boat
    bow = round(x+112), round(y-12)
    # The boat leaves the rings it has passed behind.
    route = [p for p in points if p[0] > bow[0]] if m.step > LINE else points
    route = [bow, *route]
    if m.step > LINE and bow[0] < 680:
        route.append((690, 404))
    for (a, b), (c, d) in zip(route, route[1:]):
        curve = [(a+(c-a)*k/6, b+(d-b)*k/6+sag*sin(pi*k/6)) for k in range(7)]
        pg.draw.lines(s, INK, False, curve, 6)
        pg.draw.lines(s, '#f9b846', False, curve, 3)
    for i in range(max(need, len(rings))):
        x, y = ring_point(i, need)
        done = i < len(rings)
        lit = not done and blink(m, t)
        circle(s, INK, (x, y), 12 if lit else 10)
        circle(s, COLORS[rings[i]] if done else GOLD if lit else IVORY, (x, y), 9 if lit else 8, 4)
        if m.step == LINE and extra(m, i):
            cross(s, x, y, 5)


def way(s, m, t):
    """The trip as a number line, one space for each pull."""
    if m.step != HAUL or not m.choosing:
        return
    pulls, need = laid(m), m.job.need
    for i in range(max(need, len(pulls))):
        r = pull_rect(i, need)
        if r.right > 790:
            break
        box(s, INK, r.inflate(4, 4), 4)
        done = i < len(pulls)
        box(s, COLORS[pulls[i]] if done else GOLD if blink(m, t) else '#c9b58a', r, 3)
        text(s, i+1, r.centerx, r.centery-1, 14, IVORY if done else INK)
        if extra(m, i):
            cross(s, *r.center, 6)


def people(s, m, t):
    """Each helper stands by the part they brought, then waves from the dock."""
    wave = 0 if not t else abs(round(3*sin(t/150)))
    leaving = m.step >= HAUL
    parent, pip = ((34, 426), (66, 426)) if m.step >= LINE else ((606, 426), (640, 426))
    hop = wave if leaving else 0
    animal(s, parent[0], parent[1]-hop, 38, '#b98657', CORAL, 2)
    animal(s, pip[0], pip[1]-hop, 26, '#c99a68', '#f9b846', 2)
    if m.step >= LINE:
        x = 104
        animal(s, x, 426-hop, 38, '#dedbe8', MINT, 16)
        if m.step == LINE:  # the coil of line
            for r in (15, 10):
                circle(s, INK, (x+34, 412), r+1, 5)
                circle(s, '#f9b846', (x+34, 412), r, 3)


def crew(s, m, t):
    """The millwright comes along with the crank."""
    if not m.aboard:
        return
    x, y = m.boat
    p = m.progress('board')
    at = round(20+(x-52-20)*p), round(424+(y+2-424)*p-30*sin(pi*p))
    millwright(s, t, at)
    crank(s, at[0]+34, at[1]-24)


def icon(m):
    """Draws one part in a pile."""
    def one(s, x, y, i):
        if m.step == HULL:
            timber(s, x, y+1, 14, 18, i % 2)
        elif m.step == RUDDER:
            circle(s, INK, (x+7, y+10), 7)
            circle(s, '#f5ae51', (x+7, y+10), 5)
        elif m.step == LINE:
            circle(s, GOLD, (x+7, y+10), 7, 3)
        else:
            polygon(s, GOLD, [(x+2, y+2), (x+12, y+10), (x+2, y+18)])
    return one


def draw(s, g, painter):
    m = g.ferry
    t = 0 if g.reduced else m.now
    sky(s)
    box(s, '#5f9a3f', (0, 290, 800, 155))
    box(s, '#78b04a', (0, 350, 800, 82))
    homes(s)
    river(s, t)
    for i in range(7):  # the river runs back toward the village
        x = 800-(i*131+t*.12) % 860
        line(s, FOAM, (x, 456+(i*29) % 56), (x+26, 456+(i*29) % 56), 2)
    caves(s, m, t)
    cradle(s, m)
    people(s, m, t)
    rudder(s, m, t)
    rack(s, m, icon(m))
    on_land = m.step == HULL or m.phase == 'launch'
    if on_land:
        hull(s, m, t)
    haul_line(s, m, t)
    if m.aboard:
        crew(s, m, t)
        actors(s, g, m, painter, t, m.phase in ('haul', 'drift'))
    if not on_land:
        hull(s, m, t)
    if not m.aboard:
        actors(s, g, m, painter, t, False)
    way(s, m, t)
    moving = m.phase == 'haul' or m.phase == 'drift' and m.age < TIMES['drift']/2
    if moving or m.phase == 'launch' and m.progress('launch') > .8:
        x = round(m.boat[0])
        for i in range(5):
            box(s, FOAM, (x-128-i*15, 494+(i % 2)*8, 12, 3), 1)
    if m.phase in ('launch', 'hang') and not g.reduced:
        p = m.progress(m.phase)
        for i in range(10):
            star(s, m.boat[0]+100*p*sin(i*2.4), m.boat[1]+70*p*cos(i*2.4), 6*(1-p))


def status(m):
    """What just happened."""
    return {'launch': 'No leaks! It floats.', 'hang': 'Now it can steer.',
            'board': 'All aboard! Bring the crank.',
            'haul': 'Upstream we go!'}.get(m.phase, GOALS[m.step])


pointers = pile_pointers


def alert(m):
    """Why the last try did not work."""
    if not m.choosing or not m.tested:
        return ''
    gap = m.total-m.job.need
    if m.step == HULL and gap < 0:
        return f'{-gap} more {m.job.parts(-gap)} needed! Water would get in.'
    if m.step == HAUL:
        return (f"{abs(gap)} {m.job.parts(abs(gap))} too "
                f"{'many! It missed the caves.' if gap > 0 else 'few! The river took it back.'}")
    return pile_alert(m)


def ferry_overlay(s, g, button):
    m = g.ferry
    t = 0 if g.reduced else m.now
    title = TITLES[HAUL if m.phase == 'haul' else m.step]
    frame(s, g, m, button, 'Homes', title, ACTIONS[m.step],
          not m.job or bool(m.placed) and not m.tested, alert(m), not m.job)
    goal = GOALS[m.step].format((m.job.start or m.job.need) if m.job else '')
    if not pile_sum(s, m, goal):
        text(s, goal if m.phase == 'roam' else status(m), 278, 566, 18)
    rects, words = pointers(m)
    if rects:
        guide(s, t, rects, words, (20, 246))
