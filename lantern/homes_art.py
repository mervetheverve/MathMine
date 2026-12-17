"""Simple shapes for the two homes. Sprites replace these one beat at a time.

Positions and timing come from homes.py. Nothing here changes the game.
"""
from math import cos, pi, sin
import pygame as pg
from pygame.draw import circle, ellipse, line, polygon
from .art import CYAN, GOLD, INK, IVORY, LIGHT, NAVY, box, panel, text, timber, star
from .homes import (ACTIONS, CENTERS, CHIP, DECK, FAMILY, FLOOR, FULL, HALF, HOME, PIP, ROOF, ROPE,
                    STANDING, SUPPORTS, TIMES, WAITING, support_rect)
from .site_art import actors, blink, chip, frame, guide, river, sky, spotlight

NAMES = ("Pip's house", 'The treehouse')
CORAL, MINT = '#fa7358', '#67d4ac'
FLAGS = (CORAL, MINT)


def backdrop(s, t):
    sky(s)
    box(s, '#5f9a3f', (0, 330, 800, 80))
    river(s, t)
    box(s, INK, (0, 396, 800, 136))
    for i in range(27):
        timber(s, i*30-2, 400, 30, 128, i % 2)
    box(s, INK, (0, 436, 800, 96))
    box(s, '#5a3527', (0, 440, 800, 88))


def emblem(s, x, y, h):
    circle(s, INK, (x, y), 17)
    circle(s, NAVY, (x, y), 15)
    if h == PIP:
        box(s, '#c9c6da', (x-9, y-3, 18, 11), 4)
        line(s, '#c9c6da', (x-12, y-3), (x+11, y-3), 3)
        line(s, GOLD, (x+3, y-5), (x+9, y-12), 3)
    else:
        for r in (11, 6):
            circle(s, '#f9b846', (x, y), r, 3)


def flag(s, x, y, color, t):
    d = round(2*sin(t/270))
    line(s, INK, (x, y), (x, y-40), 5)
    polygon(s, INK, [(x, y-42), (x+29, y-32+d), (x, y-20)])
    polygon(s, color, [(x+2, y-38), (x+24, y-32+d), (x+2, y-24)])


def house(s, m, h, t):
    cx, half, stage = CENTERS[h], HALF[h], m.stages[h]
    mine = m.target == h
    phase = m.phase if mine else 'roam'
    p = min(1, m.age/TIMES[m.phase]) if phase != 'roam' else 1
    full = FULL[h] if stage > SUPPORTS else STANDING[h]
    trying = m.carry if phase == 'lean' else 0
    lean = 5*sin(m.age/80) if phase == 'lean' else 0
    lit_up = mine and blink(m, t)  # the place that needs something
    # Supports. Every missing one is a countable gap.
    for i in range(FULL[h]):
        x = round(cx-half+14+i*(2*half-28)/(FULL[h]-1))
        new = phase == 'prop' and i >= STANDING[h]
        rise = round(40*(1-p)) if new else 0
        if i < full or i < STANDING[h]+trying:
            timber(s, x-7, FLOOR+10+rise, 14, 104-rise, 2 if i >= STANDING[h] else i % 2)
        else:
            flash = phase == 'lean' and int(m.age/180) % 2
            box(s, GOLD if lit_up else NAVY, (x-8, FLOOR+13, 16, 100), 3)
            box(s, GOLD if flash else IVORY, (x-8, FLOOR+13, 16, 100), 3, 2)
    extra = STANDING[h]+trying-FULL[h]
    for i in range(max(0, extra)):  # supports with nowhere to go
        box(s, INK, (cx+half+8+i*16, 340, 14, 56), 3)
        box(s, GOLD, (cx+half+10+i*16, 342, 10, 52), 2)
    # Floor and walls.
    tilt = lean if m.carry < m.missing else 0
    floor = [(cx-half-8, FLOOR-tilt), (cx+half+8, FLOOR+tilt),
             (cx+half+8, FLOOR+12+tilt), (cx-half-8, FLOOR+12-tilt)]
    polygon(s, INK, [(x+dx, y+dy) for (x, y), dx, dy in zip(floor, (-3, 3, 3, -3), (-3, -3, 3, 3))])
    polygon(s, '#e99543', floor)
    walls = pg.Rect(cx-half+6, 196, 2*half-12, FLOOR-198)
    if stage == SUPPORTS:
        for x in range(walls.x, walls.right, 14):
            box(s, IVORY, (x, walls.y, 8, 3))
        for y in range(walls.y, walls.bottom, 14):
            box(s, IVORY, (walls.x, y, 3, 8))
            box(s, IVORY, (walls.right-3, y, 3, 8))
        emblem(s, cx, 236, h)
    else:
        box(s, INK, walls.inflate(6, 4), 4)
        box(s, ('#a4562c', '#8c6a3c')[h], walls, 2)
        for x in range(walls.x+16, walls.right, 16):
            line(s, '#7a4326', (x, walls.y+2), (x, walls.bottom-3))
        lit = stage == HOME and (phase != 'home' or p > .75)
        box(s, INK, (cx-16, 230, 32, 60), 3)
        box(s, '#3b2a3e' if phase == 'home' and p < .75 else '#216157', (cx-13, 233, 26, 57), 2)
        for dx in (-half//2-4, half//2+4):
            box(s, INK, (cx+dx-15, 226, 30, 30), 3)
            box(s, '#ffd98a' if lit else '#4b3a4e', (cx+dx-12, 229, 24, 24), 2)
            line(s, INK, (cx+dx, 229), (cx+dx, 252), 2)
        for y in range(FLOOR+18, 396, 16):  # ladder
            line(s, INK, (cx-10, y), (cx+10, y), 5)
            line(s, LIGHT, (cx-9, y), (cx+9, y), 2)
        if lit:
            # The family's workshop opens under the house.
            box(s, INK, (cx+18, 318, half-24, 46), 4)
            box(s, '#ffd98a', (cx+21, 321, half-30, 40), 2)
            emblem(s, cx+half//2+6, 342, h)
    y = 196
    if stage > ROOF:
        if phase == 'roof':
            y -= round(90*(1-min(1, p*1.6)))
        polygon(s, INK, [(cx-half-12, y+4), (cx, y-70), (cx+half+12, y+4)])
        polygon(s, '#2f8f7c', [(cx-half-4, y), (cx, y-63), (cx+half+4, y)])
        line(s, '#98edb7', (cx-half//2, y-30), (cx, y-60), 3)
    else:
        for i in range(0, 10, 2):
            a, b = i/10, (i+1)/10
            for side in (-1, 1):
                line(s, GOLD if lit_up and stage == ROOF else IVORY, (cx+side*(half+6)*a, y-68*(1-a)),
                     (cx+side*(half+6)*b, y-68*(1-b)), 6 if lit_up and stage == ROOF else 2)
        # The roof kit waits beside the house.
        x = cx+half+50
        polygon(s, INK, [(x-32, 398), (x, 372), (x+32, 398)])
        polygon(s, '#2f8f7c', [(x-25, 396), (x, 377), (x+25, 396)])
    if stage == FAMILY:
        spotlight(s, pg.Rect(cx-13, 233, 26, 57), lit_up)
    if stage == HOME and (phase != 'home' or p > .75):
        flag(s, cx, 136, FLAGS[h], t)
    if m.phase == 'roam' and m.step < m.last and mine:
        top = 88+round(3*sin(t/300))
        polygon(s, INK, [(cx-15, top-13), (cx+15, top-13), (cx, top+9)])
        polygon(s, GOLD, [(cx-10, top-10), (cx+10, top-10), (cx, top+4)])


def animal(s, x, y, size, fur, shirt, ears):
    """Placeholder villager."""
    ellipse(s, '#6d3c22', (x-size*.5, y-5, size, 9))
    box(s, INK, (x-size*.36, y-size*.95, size*.72, size*.95), 7)
    box(s, shirt, (x-size*.28, y-size*.87, size*.56, size*.8), 6)
    for side in (-1, 1):
        box(s, INK, (x+side*size*.2-4, y-size*1.5-ears, 8, ears+14), 4)
        box(s, fur, (x+side*size*.2-2, y-size*1.5-ears+2, 4, ears+10), 2)
    circle(s, INK, (x, y-size*1.2), size*.42)
    circle(s, fur, (x, y-size*1.2), size*.42-3)
    for side in (-1, 1):
        circle(s, INK, (x+side*size*.15, y-size*1.23), 2)


def family(s, m, h, t):
    stage = m.stages[h]
    moving = m.phase == 'home' and m.target == h
    if stage == HOME and not moving:
        return
    x, y = m.families[h], DECK-4
    if moving:
        p = min(1, m.age/TIMES['home'])
        if p > .75:
            return
        cx = CENTERS[h]
        if p < .4:
            x += (cx-x)*p/.4
        else:  # up the ladder
            x, y = cx, y-(DECK-4-FLOOR)*(p-.4)/.35
    bounce = abs(round(3*sin(t/90))) if moving or m.leading and m.target == h else 0
    y -= bounce
    if h == PIP:
        animal(s, x-15, y, 38, '#b98657', CORAL, 2)
        animal(s, x+13, y, 26, '#c99a68', '#f9b846', 2)
        bundle = x-32, y-20
    else:
        animal(s, x-8, y, 38, '#dedbe8', MINT, 16)
        bundle = x+17, y-16
    circle(s, INK, bundle, 10)
    circle(s, FLAGS[h], bundle, 8)


def supports(s, m):
    if m.phase not in ('roam', 'lean') or m.step == m.last or m.stage != SUPPORTS:
        return
    for i in range(m.stock):
        r = support_rect(i)
        taken = i < m.carry
        if m.phase == 'lean' and taken:
            continue
        if taken:
            r = r.move(0, -8)
            box(s, CYAN, r.inflate(8, 8), 6)
        box(s, INK, r.inflate(2, 2), 4)
        timber(s, r.x+2, r.y+2, r.w-4, r.h-4, 2 if taken else i % 2)
        if taken:
            text(s, i+1, r.centerx, r.centery, 20, IVORY, True)


def draw(s, g, painter):
    m = g.homes
    t = 0 if g.reduced else m.now
    backdrop(s, t)
    for h in (PIP, ROPE):
        house(s, m, h, t)
    for h in (PIP, ROPE):
        if m.stages[h] < HOME:
            flag(s, WAITING[h]-30, 330, FLAGS[h], t)
        family(s, m, h, t)
    supports(s, m)
    actors(s, g, m, painter, t, m.phase in ('prop', 'roof'))
    if m.phase in ('prop', 'roof', 'home') and not g.reduced:
        p = m.age/TIMES[m.phase]
        for i in range(12):
            star(s, CENTERS[m.target]+120*p*sin(i*2.4), 240+90*p*cos(i*2.4), 6*(1-p))


def status(m):
    name = NAMES[m.target]
    if m.phase == 'home':
        return 'Home again!'
    if m.step == m.last:
        return 'Both families are home! Look, the workshops are open.'
    if m.stage == SUPPORTS:
        if m.carry:
            return f'{name} needs {FULL[m.target]} in all.'
        return f'{name}: how many are missing?'
    if m.stage == ROOF:
        return f'{name} stands! Now the roof.'
    return f'{name} is ready. Fetch the family.'


def alert(m):
    """Why the house did not stand."""
    if m.step == m.last or m.stage != SUPPORTS or not m.tested:
        return ''
    gap = m.missing-m.carry
    thing = f"{abs(gap)} support{'s' if abs(gap) > 1 else ''}"
    return f'The house leans! {thing} still missing.' if gap > 0 else f'{thing} too many!'


def pointers(m):
    """What to click next and the words beside it. Empty when only the button is left."""
    if m.phase != 'roam' or m.step == m.last or m.stage != SUPPORTS or m.carry and not m.tested:
        return [], ''
    long = m.carry > m.missing
    rects = [support_rect(i).move(0, -8 if i < m.carry else 0) for i in range(m.stock)
             if (i < m.carry) == long]
    return rects, 'Put some back' if long else 'Add more' if m.carry else 'Click the supports'


def homes_overlay(s, g, button):
    m = g.homes
    done = m.step == m.last
    sums = not done and m.stage == SUPPORTS and m.phase in ('roam', 'lean')
    frame(s, g, m, button, 'Ramp', 'Bring both families home',
          'To the ramp' if done else ACTIONS[m.stage],
          not sums or m.carry > 0 and not m.tested, alert(m), not sums)
    rects, words = pointers(m)
    if rects:
        guide(s, 0 if g.reduced else m.now, rects, words, (588, 484), False)
    if sums:
        text(s, status(m), 182, 566, 15)
        start = STANDING[m.target]
        total = start+m.carry if m.tested else FULL[m.target]
        # Before a test the goal is shown. After a miss, what was really built.
        text(s, f'{start}  +', 392, 565, 22, GOLD)
        if m.carry:
            chip(s, CHIP, m.carry)
        else:
            text(s, '?', CHIP.centerx, 565, 22, GOLD)
        if m.tested or not m.carry:
            text(s, f'=  {total}', 506, 565, 22, GOLD)
    else:
        text(s, status(m), 278, 566, 17)
