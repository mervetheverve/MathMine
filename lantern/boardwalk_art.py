"""Simple shapes for the high boardwalk. Sprites replace these one beat at a time.

Positions and timing come from boardwalk.py. Nothing here changes the game.
"""
from math import cos, pi, sin
import pygame as pg
from pygame.draw import circle, line, polygon
from .art import BROWN, GOLD, INK, IVORY, LIGHT, box, panel, text, timber, star
from .boardwalk import (ACTIONS, BUNDLES, DONE, FOOT, GOALS, LENGTH, OFFSETS, PIP, PLOTS, RAILS,
                        ROPE, TIMES, TOP, bundle_rect, chip_rect, path, plot_rect)
from .site_art import SHADES, actors, blink, chip, frame, guide, river, sky, spotlight

UNIT = (TOP[0]-FOOT[0])/LENGTH
SLOPE = (TOP[1]-FOOT[1])/(TOP[0]-FOOT[0])
HOMES = ((5, 2), (7, 3))  # all supports, supports still standing


def backdrop(s, t):
    sky(s)
    box(s, '#5f9a3f', (0, 300, 800, 145))
    box(s, '#78b04a', (0, 350, 800, 82))
    # The village stands on a bank too steep to climb.
    polygon(s, INK, [(506, 440), (518, 262), (800, 262), (800, 440)])
    polygon(s, '#7a5a3a', [(510, 440), (522, 270), (800, 270), (800, 440)])
    for i in range(16):
        x, y = 530+(i*61) % 250, 296+(i*37) % 126
        box(s, '#936f49', (x, y, 22, 5), 2)
    river(s, t)
    box(s, INK, (504, 260, 300, 16), 3)
    for i in range(12):
        timber(s, 506+i*25, 262, 24, 12, i % 2)


def roof(s, x, y, size=26):
    polygon(s, INK, [(x-size-3, y+2), (x, y-size), (x+size+3, y+2)])
    polygon(s, '#44ad8b', [(x-size+3, y-1), (x, y-size+5), (x+size-3, y-1)])
    line(s, '#98edb7', (x-size//2, y-size//2), (x, y-size+6), 2)


def home(s, i):
    """Dashed outline of a lost house above the supports that are left."""
    x = PLOTS[i]
    total, left = HOMES[i]
    for j in range(total):
        px = round(x-44+j*88/(total-1))
        if j < left:
            timber(s, px-5, 206, 10, 56, j % 2)
        else:
            for y in range(208, 258, 12):
                box(s, IVORY, (px-1, y, 3, 6))
    for a in range(-48, 48, 14):
        box(s, IVORY, (x+a, 202, 8, 3))
    for y in range(142, 200, 14):
        box(s, IVORY, (x-44, y, 3, 8))
        box(s, IVORY, (x+42, y, 3, 8))
    for a in range(0, 50, 12):
        box(s, IVORY, (x-50+a, 138-a*.7, 7, 3))
        box(s, IVORY, (x+44-a, 138-a*.7, 7, 3))
    # Pip's cooking pot or the rope maker's coil says whose house it was.
    circle(s, INK, (x, 170), 19)
    circle(s, '#3b3159', (x, 170), 17)
    if i == 0:
        box(s, '#c9c6da', (x-10, 166, 20, 13), 5)
        line(s, '#c9c6da', (x-13, 166), (x+12, 166), 3)
        line(s, GOLD, (x+3, 164), (x+10, 156), 3)
    else:
        for r in (12, 7):
            circle(s, '#f9b846', (x, 170), r, 3)


def plank(s, rail, i, color, dy=0):
    """One countable plank along the slope."""
    x, y = FOOT[0]+i*UNIT, FOOT[1]+OFFSETS[rail]+i*UNIT*SLOPE+dy
    ex, ey = x+UNIT-2, y+(UNIT-2)*SLOPE
    outer, inner = (('#e99543', '#ffcd70'), ('#2f8f7c', '#98edb7'), (GOLD, LIGHT))[color]
    polygon(s, INK, [(x, y-7), (ex, ey-7), (ex, ey+8), (x, y+8)])
    polygon(s, outer, [(x+2, y-5), (ex-2, ey-5), (ex-2, ey+5), (x+2, y+5)])
    line(s, inner, (x+4, y-4), (ex-4, ey-4), 2)


def slot(s, rail, i, bright):
    x, y = FOOT[0]+i*UNIT, FOOT[1]+OFFSETS[rail]+i*UNIT*SLOPE
    ex, ey = x+UNIT-5, y+(UNIT-5)*SLOPE
    color = GOLD if bright else IVORY
    if bright:
        polygon(s, GOLD, [(x+3, y-6), (ex-2, ey-6), (ex-2, ey+6), (x+3, y+6)])
    for dy in (-6, 6):
        line(s, color, (x+3, y+dy+3*SLOPE), (ex-3, ey+dy-3*SLOPE), 2)
    for px, py in ((x, y), (ex, ey)):
        line(s, color, (px, py-3), (px, py+3), 2)


def rails(s, m, t):
    for r in (1, 0):  # back rail first
        laid = [g for g, n in enumerate(m.groups[r]) for _ in range(n)]
        misfit = m.phase == 'tilt' and len(laid) != LENGTH
        flash = misfit and int(m.age/180) % 2
        dy = 4*sin(m.age/70) if misfit else 0
        for i in range(max(LENGTH, len(laid))):
            if i < len(laid):
                plank(s, r, i, 2 if flash and i >= LENGTH else laid[i] % 2, dy)
            else:
                slot(s, r, i, flash or blink(m, t))
        if m.phase == 'roam' and m.active == r and len(m.rails[r]) < 2:
            # The arrow shows where the next bundle will go.
            x, y = FOOT[0]-16, FOOT[1]+OFFSETS[r]
            polygon(s, INK, [(x-15, y-11), (x+7, y), (x-15, y+11)])
            polygon(s, GOLD, [(x-12, y-7), (x+3, y), (x-12, y+7)])


def ramp(s, m):
    """The finished ramp. Steps are laid across the two rails."""
    p = min(1, m.age/(TIMES['rise']*.8)) if m.phase == 'rise' else 1
    for x in (TOP[0]-90, TOP[0]-210):
        line(s, INK, (x, path(x)), (x, 432), 10)
        line(s, '#8c5a34', (x, path(x)), (x, 432), 6)
    for i in range(round(2*LENGTH*p)):
        x = FOOT[0]+i*UNIT/2
        y, ny = path(x), path(x+UNIT/2)
        w = UNIT/2-1
        polygon(s, INK, [(x, y-20), (x+w, ny-20), (x+w, ny+9), (x, y+9)])
        polygon(s, '#f5ae51' if i % 2 else '#e99543',
                [(x+2, y-18), (x+w-1, ny-18), (x+w-1, ny+6), (x+2, y+6)])
    for r, dy in ((0, 8), (1, -20)):
        for g, i in enumerate([g for g, n in enumerate(m.groups[r]) for _ in range(n)]):
            x = FOOT[0]+g*UNIT
            y, ny = path(x)+dy, path(x+UNIT)+dy
            line(s, INK, (x, y), (x+UNIT, ny), 8)
            line(s, '#ffcd70' if i % 2 == 0 else '#44ad8b', (x, y), (x+UNIT-2, ny), 4)


def raft(s, m):
    bob = 0
    box(s, INK, (14, 450, 416, 78), 8)
    for i in range(16):
        timber(s, 18+i*25+bob, 454, 24, 68, i % 2)
    if m.step > RAILS:
        return
    for i, n in enumerate(BUNDLES):
        r = bundle_rect(i)
        used = any(i in rail for rail in m.rails)
        box(s, INK, r.inflate(4, 4), 6)
        box(s, '#4a3a3a' if used else '#272039', r, 5)
        if used:
            box(s, IVORY, r, 5, 2)
        else:
            for j in range(n):
                timber(s, r.x+5+j*15, r.y+20, 14, 26, j % 2)
        text(s, n, r.centerx, r.y+10, 17, IVORY if used else GOLD)


def cart(s, m):
    x, y = round(m.cart), path(m.cart)
    image = pg.Surface((96, 96), pg.SRCALPHA)
    box(image, INK, (14, 54, 68, 18), 4)
    box(image, '#a86a3a', (17, 57, 62, 12), 3)
    if m.step <= ROPE:
        for i in range(7):  # supports for both houses
            timber(image, 22+i*8, 26, 7, 30, i % 2)
        roof(image, 48, 28, 18)
        if m.step <= PIP:
            roof(image, 48, 18, 18)
    for wx in (28, 68):
        circle(image, INK, (wx, 76), 10)
        circle(image, '#c0883f', (wx, 76), 7)
        a = m.cart/9
        line(image, INK, (wx-6*cos(a), 76-6*sin(a)), (wx+6*cos(a), 76+6*sin(a)), 2)
    line(image, INK, (14, 58), (2, 44), 5)
    if FOOT[0] < x < TOP[0]:
        image = pg.transform.rotate(image, 25)
    s.blit(image, image.get_rect(center=(x, y-36)))


def deliveries(s, m):
    if m.step > PIP:
        roof(s, PLOTS[0]+6, 260, 24)
    if m.step > ROPE:
        roof(s, PLOTS[1]+34, 260, 24)
        for i in range(7):
            timber(s, 632+i*8, 232, 7, 30, i % 2)


def draw(s, g, painter):
    m = g.boardwalk
    t = 0 if g.reduced else m.now
    backdrop(s, t)
    for i in (0, 1):
        home(s, i)
    raft(s, m)
    if m.step == RAILS:
        rails(s, m, t)
    else:
        ramp(s, m)
    deliveries(s, m)
    cart(s, m)
    actors(s, g, m, painter, t, m.phase in ('rise', 'unload'))
    if m.phase in ('rise', 'unload') and not g.reduced:
        x, y = (340, 330) if m.phase == 'rise' else (m.cart, 220)
        p = m.age/TIMES[m.phase]
        for i in range(12):
            star(s, x+110*p*sin(i*2.4), y+70*p*cos(i*2.4), 6*(1-p))


def status(m):
    if m.phase == 'rise':
        return 'Both rails match. The ramp is steady!'
    if m.step == RAILS and any(m.rails):
        return 'Make each rail 10 long.'
    return GOALS[m.step]


def alert(m):
    """Why the ramp did not hold."""
    if m.step != RAILS or not m.tested:
        return ''
    short = any(n < LENGTH for n in m.totals)
    if short and any(n > LENGTH for n in m.totals):
        return 'One rail is short and one is long. Swap!'
    return f"The ramp wobbles. A rail is too {'short' if short else 'long'}!"


def pointers(m):
    """What to click next and the words beside it. Empty when only the button is left."""
    if m.phase != 'roam' or m.step != RAILS or any(m.rails) and not m.tested and not m.nudged:
        return [], ''
    used = m.rails[0]+m.rails[1]
    full = len(used) == len(BUNDLES)
    rects = [bundle_rect(i) for i in range(len(BUNDLES)) if full or i not in used]
    return rects, 'Click to take one back' if full else 'Click the planks'


def boardwalk_overlay(s, g, button):
    m = g.boardwalk
    frame(s, g, m, button, 'Mill', 'Build a way up to the houses', ACTIONS[m.step],
          m.step != RAILS or any(m.rails) and not m.tested, alert(m), m.step != RAILS)
    t = 0 if g.reduced else m.now
    if m.step in (PIP, ROPE):
        spotlight(s, plot_rect(m.step-PIP), blink(m, t))
    rects, words = pointers(m)
    if rects:
        guide(s, t, rects, words, (470, 487), False)
    if m.step == RAILS and any(m.rails) and m.phase in ('roam', 'tilt'):
        text(s, status(m), 150, 566, 15)
        for r, y in ((1, 555), (0, 578)):
            text(s, ('Front', 'Back')[r], 322, y, 16, GOLD)
            for i, n in enumerate(m.groups[r]):
                chip(s, chip_rect(r, i), n)
            if len(m.groups[r]) == 2:
                text(s, '+', chip_rect(r, 0).right+8, y, 16, GOLD)
            # Totals appear only after a test, so adding stays the child's job.
            if m.tested:
                text(s, f'= {m.totals[r]}', 478, y, 17, GOLD)
            elif not m.groups[r]:
                text(s, '?', 372, y, 17, GOLD)
    else:
        text(s, status(m), 282, 566, 17)
