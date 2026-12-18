"""Simple shapes for the high boardwalk. Sprites replace these one beat at a time.

Positions and timing come from boardwalk.py. Nothing here changes the game.
"""
from math import cos, pi, sin
import pygame as pg
from pygame.draw import circle, line, polygon
from .art import BROWN, GOLD, INK, IVORY, LIGHT, box, panel, text, timber, star
from .boardwalk import (ACTIONS, DONE, FOOT, GOALS, LENGTH, OFFSETS, PIP, PLOTS, RAILS,
                        ROPE, TIMES, TOP, board_rect, bundle_rect, path, plot_rect, rail_chip)
from .homes import FULL, STANDING
from .site_art import (COLORS, SHADES, actors, blink, chip, cross, extra, frame, guide, laid, pile_alert,
                       pile_pointers, pile_sum, rack, river, sky, spotlight)

UNIT = (TOP[0]-FOOT[0])/LENGTH
SLOPE = (TOP[1]-FOOT[1])/(TOP[0]-FOOT[0])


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


def home(s, m, i):
    """Dashed outline of a lost house above the supports that are left."""
    x = PLOTS[i]
    total, left = FULL[i], STANDING[m.variant][i]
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
        planks = [g for g, n in enumerate(m.rail_groups[r]) for _ in range(n)]
        misfit = m.phase == 'tilt' and len(planks) != LENGTH
        flash = misfit and int(m.age/180) % 2
        dy = 4*sin(m.age/70) if misfit else 0
        for i in range(max(LENGTH, len(planks))):
            if i < len(planks):
                plank(s, r, i, 2 if flash and i >= LENGTH else planks[i] % 2, dy)
            else:
                slot(s, r, i, flash or blink(m, t))
        if m.phase == 'roam' and m.active == r and len(m.rails[r]) < 2:
            # The arrow shows where the next bundle will go.
            x, y = FOOT[0]-16, FOOT[1]+OFFSETS[r]
            polygon(s, INK, [(x-15, y-11), (x+7, y), (x-15, y+11)])
            polygon(s, GOLD, [(x-12, y-7), (x+3, y), (x-12, y+7)])


def ramp(s, m, t):
    """Steps are laid across the two rails. One push moves the cart one step."""
    p = min(1, m.age/(TIMES['rise']*.8)) if m.phase == 'rise' else 1
    for x in (TOP[0]-90, TOP[0]-210):
        line(s, INK, (x, path(x)), (x, 432), 10)
        line(s, '#8c5a34', (x, path(x)), (x, 432), 6)
    steps = laid(m) if m.step == PIP and m.job else [None]*m.steps.need
    pushing = m.step == PIP and m.laid  # the steps are in, now they measure the way up
    if m.phase == 'rise':
        steps = steps[:round(len(steps)*p)]
    shake = 3*sin(m.age/60) if m.phase == 'tilt' and m.step == PIP else 0
    wide = (TOP[0]-FOOT[0])/m.steps.need
    for i in range(max(m.steps.need, len(steps))):
        x = FOOT[0]+i*wide
        y, ny = path(x)+shake, path(x+wide)+shake
        w = wide-3
        if i >= len(steps):
            polygon(s, GOLD if blink(m, t) else '#b86f3d' if pushing else '#33507a',
                    [(x+2, y-18), (x+w-1, ny-18), (x+w-1, ny+6), (x+2, y+6)])
            polygon(s, IVORY, [(x+2, y-18), (x+w-1, ny-18), (x+w-1, ny+6), (x+2, y+6)], 2)
            if pushing and m.choosing:
                text(s, i+1, round(x+w/2), round((y+ny)/2-6), 14, INK)
            continue
        polygon(s, INK, [(x, y-20), (x+w, ny-20), (x+w, ny+9), (x, y+9)])
        polygon(s, COLORS[steps[i]],
                [(x+2, y-18), (x+w-1, ny-18), (x+w-1, ny+6), (x+2, y+6)])
        if pushing and m.choosing:  # number the steps, so the pushes can be counted
            text(s, i+1, round(x+w/2), round((y+ny)/2-6), 14, IVORY, True)
        if m.step == PIP and extra(m, i):
            cross(s, x+w/2, (y+ny)/2-6, 7)
    for r, dy in ((0, 8), (1, -20)):
        for g, i in enumerate([g for g, n in enumerate(m.rail_groups[r]) for _ in range(n)]):
            x = FOOT[0]+g*UNIT
            y, ny = path(x)+dy, path(x+UNIT)+dy
            line(s, INK, (x, y), (x+UNIT, ny), 8)
            line(s, '#ffcd70' if i % 2 == 0 else '#44ad8b', (x, y), (x+UNIT-2, ny), 4)


def walkway(s, m, t):
    """The boards between the two houses. The storm took some."""
    if m.step != ROPE or m.phase == 'unload' or not m.job:
        return
    boards = laid(m)
    shake = round(2*sin(m.age/60)) if m.phase == 'tilt' else 0
    box(s, INK, (603, 253, board_rect(m.job.need-1, m.job.need).right-600, 32), 3)
    for i in range(max(m.job.need, len(boards))):
        r = board_rect(i, m.job.need).inflate(-2, -2)
        if i < len(boards):
            box(s, COLORS[boards[i]], r.move(0, shake), 2)
            if extra(m, i):
                cross(s, *r.center, 5)
        else:
            box(s, GOLD if blink(m, t) else '#272039', r, 2)
            box(s, IVORY, r, 2, 1)


def board(s, x, y, i):
    timber(s, x, y+1, 14, 18, i % 2)


def push(s, x, y, i):
    polygon(s, GOLD, [(x+2, y+2), (x+12, y+10), (x+2, y+18)])


def raft(s, m):
    bob = 0
    box(s, INK, (14, 450, 416, 78), 8)
    for i in range(16):
        timber(s, 18+i*25+bob, 454, 24, 68, i % 2)
    if m.step > RAILS:
        rack(s, m, push if m.step == PIP and m.laid else board)
        return
    for i, n in enumerate(m.bundles):
        r = bundle_rect(i, m.variant)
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
        home(s, m, i)
    raft(s, m)
    if m.step == RAILS:
        rails(s, m, t)
    else:
        ramp(s, m, t)
        walkway(s, m, t)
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
    if m.step != RAILS:
        return pile_alert(m)
    if not m.rails_tested:
        return ''
    short = any(n < LENGTH for n in m.totals)
    if short and any(n > LENGTH for n in m.totals):
        return 'One rail is short and one is long. Swap!'
    return f"The ramp wobbles. A rail is too {'short' if short else 'long'}!"


def pointers(m):
    """What to click next and the words beside it. Empty when only the button is left."""
    if m.step != RAILS:
        return pile_pointers(m)
    if m.phase != 'roam' or any(m.rails) and not m.rails_tested and not m.nudged:
        return [], ''
    used = m.rails[0]+m.rails[1]
    full = len(used) == len(m.bundles)
    rects = [bundle_rect(i, m.variant) for i in range(len(m.bundles)) if full or i not in used]
    return rects, 'Click to take one back' if full else 'Click the planks'


def boardwalk_overlay(s, g, button):
    m = g.boardwalk
    t = 0 if g.reduced else m.now
    if m.step == RAILS:
        ready = any(m.rails) and not m.rails_tested
    else:
        ready = not m.job or bool(m.placed) and not m.tested
    title = 'Build a way up to the houses'
    if m.job:
        title = f"The {'ramp' if m.step == PIP else 'walkway'} needs {m.job.need} {m.job.parts()}"
    action = ('Lay the steps', 'Lay the boards')[m.step-PIP] if m.job else ACTIONS[m.step]
    goal = f'{m.job.start} {m.job.parts()} are in. How many more?' if m.job else ''
    if m.job and m.step == PIP and m.laid:
        title, action = 'Push the cart to the top', 'Push the cart'
        goal = 'One push moves the cart one step.'
    words = alert(m)
    if m.job and m.step == PIP and m.laid and m.tested and m.total > m.job.need:
        words = f'{m.total-m.job.need} too many! The cart hit the top and rolled back.'
    frame(s, g, m, button, 'Mill', title, action, ready, words, m.step != RAILS and not m.job)
    if m.step == RAILS and m.phase in ('roam', 'tilt'):  # the sums show before the first click
        text(s, status(m), 150, 566, 15)
        for r, y in ((1, 555), (0, 578)):
            text(s, ('Front', 'Back')[r], 322, y, 16, GOLD)
            for i, n in enumerate(m.rail_groups[r]):
                chip(s, rail_chip(r, i), n)
            if len(m.rail_groups[r]) == 2:
                text(s, '+', rail_chip(r, 0).right+8, y, 16, GOLD)
            # Totals appear only after a test, so adding stays the child's job.
            if m.rails_tested:
                text(s, f'= {m.totals[r]}', 478, y, 17, GOLD)
            elif not m.rail_groups[r]:
                text(s, f'?  +  ?  =  {LENGTH}', 400, y, 17, GOLD)
    elif not pile_sum(s, m, goal):
        text(s, status(m), 282, 566, 17)
    if m.step in (PIP, ROPE) and not m.job:
        spotlight(s, plot_rect(m.step-PIP), blink(m, t))
    rects, words = pointers(m)
    if rects:
        guide(s, t, rects, words, (470, 487), False)
